# Write a server

## The server type

```python
from cavi_mcp_core.contracts import Result
from cavi_mcp_core.server import READ_ONLY, Server

mcp = Server("status-example", package="cavi-mcp-core", instructions="Read readiness.")


class Status(Result):
    ready: bool
    note: str | None = None


@mcp.tool(annotations=READ_ONLY)
async def status() -> Status:
    """Report readiness."""
    return Status(ready=True)


if __name__ == "__main__":
    mcp.run(transport="stdio")
```

`Server` extends `mcp.server.mcpserver.MCPServer`:

- `package` sets the reported server version from that distribution's metadata.
- Tool schemas are compacted (`compact=False` keeps the generated schemas unshortened); see
  [Schemas](../reference/schemas.md).
- Undeclared arguments are rejected before tool execution, including for tools with no parameters.
- A tool's docstring becomes its description, without the source indent.
- `ValueError`, `RuntimeError` and `OSError` raised by a tool reach the caller with their text; any other
  exception is logged on the server and reported without details. `anticipated=(...)` changes that list,
  and `anticipated=()` leaves tool errors to the SDK.
- Every tool error, including an unknown tool name, returns one structured result. Which exception to
  raise, and what the caller is told, is in [Results and errors](../reference/results-and-errors.md).

Called directly, `Server.call_tool` raises instead of returning a failure, and a decorated tool function
stays the original coroutine, so tests see the original exception types.

## Bundle Agent Skills

Use a skill for instructions that span several calls or need supporting files. Keep the
tool description short enough for a client that only lists tools.

Put each [Agent Skill](https://agentskills.io/specification) in its own directory under
`skills/`. For example, save this as `skills/check-status/SKILL.md` alongside the server.

```markdown
---
name: check-status
description: Check whether the server is ready to accept work.
---

Call the status tool with an empty object. Report ready only if it returns ready=true.
```

Include the whole directory in your server package. Keep references relative to
`SKILL.md`, for example `references/readiness.md`. Use the same directory in either runtime.
For Python, run `uv add "cavi-mcp-core[skills]"` first.

```python
from pathlib import Path
from cavi_mcp_core.server import Server

mcp = Server("status-example", skills=Path(__file__).with_name("skills"))
```

```js
import { join } from "node:path";
import { runStdio } from "@cavi-ai/mcp-core";

await runStdio({
  name: "status-example",
  version: "1.0.0",
  skills: join(import.meta.dirname, "skills"),
});
```

With `skills` set, both servers advertise the beta
[MCP Skills extension](https://skills.extensions.modelcontextprotocol.io/).
Hosts use `skills/list` or `skills/get` to obtain the manifest, then `resources/read` to fetch
each file and check its byte length and SHA-256 digest. Reading a skill runs no scripts.
Keep secrets and unrelated files outside skill directories. Omit `skills` to leave discovery off.

Node `runStdio` negotiates MCP by default, including `server/discover` for 2026-07-28 clients.
With skills enabled, let the SDK negotiate the version. A custom `route` owns its own resources.

## Annotations

`READ_ONLY`, `WRITES` and `DESTRUCTIVE` are the tool annotations, chosen by what a tool does to the world:

| Annotation | `readOnlyHint` | `destructiveHint` | `idempotentHint` |
|---|---|---|---|
| `READ_ONLY` | true | false | true |
| `WRITES` | false | false | unset |
| `DESTRUCTIVE` | false | true | unset |

`openWorldHint` is always false: no tool reaches beyond the local machine and the application it drives.

## Action-style arguments

`need(value, name, action)` returns `value`, or raises a `ValueError` naming the argument `action`
requires. `reject_foreign(action, given, allowed)` refuses the arguments in `given` that `action` does
not accept; a value of None counts as not passed, and the error lists the names in sorted order:
`Not valid for action=info: directory, graph`.

## A recovery tool

Override `Server.failure(name, error)` to point unknown outcomes at the tool that inspects your
application:

```python
from cavi_mcp_core.contracts import failure


class Recovering(Server):
    def failure(self, name, error):
        return failure(name, error, unknown_next_action="inspect_transaction")
```
