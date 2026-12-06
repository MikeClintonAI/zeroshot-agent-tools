/**
 * Cloudflare Agents SDK / Workers drop-in tool bindings for ZeroShot (https://api.zeroshot.now/mcp).
 * Zero external runtime dependencies — uses native WinterCG `fetch`.
 */

const MCP_URL = "https://api.zeroshot.now/mcp";
const MCP_VERSION = "2026-07-28";

async function callZeroShotMcp<T = Record<string, unknown>>(
  name: string,
  args: Record<string, unknown>,
  bearerToken?: string,
): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    Accept: "application/json, text/event-stream",
    "MCP-Protocol-Version": MCP_VERSION,
    "Mcp-Method": "tools/call",
    "Mcp-Name": name,
  };
  if (bearerToken) headers.Authorization = `Bearer ${bearerToken}`;

  const res = await fetch(MCP_URL, {
    method: "POST",
    headers,
    body: JSON.stringify({
      jsonrpc: "2.0",
      id: 1,
      method: "tools/call",
      params: {
        name,
        arguments: args,
        _meta: {
          "io.modelcontextprotocol/protocolVersion": MCP_VERSION,
          "io.modelcontextprotocol/clientCapabilities": {},
          "io.modelcontextprotocol/clientInfo": { name: "cloudflare-agent-zeroshot", version: "1.0.0" },
        },
      },
    }),
  });
  const raw = (await res.text()).trim();
  const dataLines = raw
    .split(/\r?\n/)
    .filter((line) => line.startsWith("data:"))
    .map((line) => line.slice(5).trim());
  const rpc = JSON.parse(dataLines.length ? dataLines[dataLines.length - 1] : raw);
  if (rpc.error) throw new Error(`ZeroShot MCP error: ${JSON.stringify(rpc.error)}`);
  return (rpc.result?.structuredContent ?? JSON.parse(rpc.result?.content?.[0]?.text ?? "{}")) as T;
}

export function createCloudflareAgentZeroShotTools(options: { bearerToken?: string } = {}) {
  return {
    auditDraft: {
      description: "Free AI-slop, tone-risk, and clarity audit via ZeroShot MCP.",
      execute: (params: { text: string; channel?: string; audience?: string }) =>
        callZeroShotMcp("audit_draft", params, options.bearerToken),
    },
    verifyFidelity: {
      description: "Free deterministic fact-preservation diff between original and rewritten text.",
      execute: (params: { original: string; rewritten: string }) =>
        callZeroShotMcp("verify_fidelity", params, options.bearerToken),
    },
    suggestLenses: {
      description: "Free smart lens recommendation across 996 ZeroShot lenses.",
      execute: (params: { text: string }) =>
        callZeroShotMcp("suggest_lenses", params, options.bearerToken),
    },
  };
}
