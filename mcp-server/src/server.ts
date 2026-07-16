/**
 * FinSight AI MCP server -- STUB.
 *
 * This file intentionally does not start a real MCP server yet. It exists
 * to document the intended shape (tools/resources/prompts) so a future pass
 * can wire it up to `@modelcontextprotocol/sdk`'s Server class and forward
 * calls to the FastAPI backend at NEXT_PUBLIC_API_BASE_URL / a dedicated
 * MCP_BACKEND_URL env var.
 *
 * See README.md in this folder for the integration plan.
 */
import { TOOL_STUBS } from "./tools/tools.js";
import { RESOURCE_STUBS } from "./resources/resources.js";
import { PROMPT_STUBS } from "./prompts/prompts.js";

function main() {
  console.log("FinSight MCP server stub -- not yet a running MCP server.");
  console.log(`Planned tools (${TOOL_STUBS.length}):`, TOOL_STUBS.map((t) => t.name));
  console.log(`Planned resources (${RESOURCE_STUBS.length}):`, RESOURCE_STUBS.map((r) => r.uriTemplate));
  console.log(`Planned prompts (${PROMPT_STUBS.length}):`, PROMPT_STUBS.map((p) => p.name));
  console.log("\nSee mcp-server/README.md for the plan to wire this into a real MCP Server.");
}

main();
