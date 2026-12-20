import { join } from "node:path";
import { READ_ONLY, runStdio } from "@cavi-ai/mcp-core";

await runStdio({
  name: "status-example",
  version: "1.0.0",
  skills: join(import.meta.dirname, "skills"),
  tools: [{
    name: "status",
    description: "Report whether this example is ready.",
    annotations: READ_ONLY,
    inputSchema: { type: "object", properties: {}, additionalProperties: false },
    handler: async () => ({ ready: true }),
  }],
});
