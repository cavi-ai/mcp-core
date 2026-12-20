import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { once } from "node:events";
import { readFile } from "node:fs/promises";
import { createInterface } from "node:readline";
import test from "node:test";
import { runStdio } from "../src/index.mjs";
import { connect, request, until } from "./harness.mjs";

test("negotiated servers without a skill directory advertise only tools", async () => {
  const server = connect(runStdio, { name: "plain", version: "1.0.0" });
  server.send(request(1, "initialize", {
    protocolVersion: "2025-11-25", capabilities: {}, clientInfo: { name: "test", version: "1" },
  }));
  await until(() => server.lines.length > 0);
  const [reply] = await server.finish();
  assert.equal(reply.result.protocolVersion, "2025-11-25");
  assert.ok(reply.result.capabilities.tools);
  assert.equal(reply.result.capabilities.extensions?.["io.modelcontextprotocol/skills"], undefined);
});

test("discover, verify and use the bundled status skill over stdio", { timeout: 10000 }, async (t) => {
  const examples = new URL("../../../examples/", import.meta.url);
  const child = spawn(process.execPath, ["status_server.mjs"], { cwd: examples, stdio: ["pipe", "pipe", "inherit"] });
  t.after(() => { if (child.exitCode === null) child.kill(); });
  const replies = createInterface({ input: child.stdout })[Symbol.asyncIterator]();
  const _meta = {
    "io.modelcontextprotocol/protocolVersion": "2026-07-28",
    "io.modelcontextprotocol/clientInfo": { name: "test", version: "1.0.0" },
    "io.modelcontextprotocol/clientCapabilities": {},
  };
  let id = 0;
  async function send(method, params) {
    child.stdin.write(JSON.stringify(request(++id, method, { _meta, ...params })) + "\n");
    const reply = JSON.parse((await replies.next()).value);
    assert.equal(reply.id, id);
    assert.equal(reply.error, undefined);
    return reply.result;
  }

  const info = await send("server/discover");
  assert.ok(info.capabilities.extensions["io.modelcontextprotocol/skills"]);
  const { skills: [entry], ttlMs, cacheScope } = await send("skills/list");
  assert.equal(typeof ttlMs, "number");
  assert.equal(cacheScope, "private");
  assert.equal(entry.uri, "skill://check-status/SKILL.md");
  assert.deepEqual((await send("skills/get", { uri: entry.uri })).skill, entry);
  assert.equal(entry.resources.length, 2);
  for (const path of ["SKILL.md", "references/readiness.md"]) {
    const uri = new URL(path, entry.uri).href;
    const file = entry.resources.find((item) => item.uri === uri);
    const bytes = await readFile(new URL("skills/check-status/" + path, examples));
    assert.equal(file.size, bytes.length);
    assert.equal(file.digest, "sha256:" + createHash("sha256").update(bytes).digest("hex"));
    const { contents: [content] } = await send("resources/read", { uri });
    assert.equal(content.text, bytes.toString());
  }
  assert.equal((await send("tools/list")).tools[0].name, "status");
  const result = await send("tools/call", { name: "status", arguments: {} });
  assert.deepEqual(result.structuredContent, { ready: true });
  child.stdin.end();
  assert.deepEqual(await once(child, "exit"), [0, null]);
});
