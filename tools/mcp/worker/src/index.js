// Xenograph remote MCP server: a Cloudflare Worker speaking MCP over Streamable HTTP.
//
// Read-only, no database, no auth: every tool reads the static JSON API that the website publishes
// (https://xenograph.org/api/v1/). Stateless: each POST carries one JSON-RPC message (or a batch) and gets one JSON
// response; no session IDs and no server-sent event streams are used, which the Streamable HTTP transport allows.
//
//   POST /mcp      MCP endpoint (also POST /)
//   GET  /mcp      405 (this server offers no server-to-client stream)
//   GET  /         a short JSON description
//   GET  /health   "ok"
//
// Settings (wrangler.toml [vars]): XENOGRAPH_BASE (default https://xenograph.org), CACHE_TTL seconds (default 300),
// RATE_LIMIT_PER_MINUTE for the in-memory fallback limiter (default 600). The RATE_LIMITER binding, when configured,
// is the real per-IP limit.

import { ApiSource } from "./source.js";
import { INSTRUCTIONS, PROTOCOL_VERSIONS, TOOL_DEFS, VERSION } from "./tooldefs.js";
import { ToolError, callTool } from "./tools.js";

const MAX_BODY = 64 * 1024;

const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Accept, Mcp-Session-Id, Mcp-Protocol-Version, Last-Event-ID",
  "Access-Control-Expose-Headers": "Mcp-Session-Id, Mcp-Protocol-Version, Retry-After",
  "Access-Control-Max-Age": "86400",
};

function json(body, status = 200, extra = {}) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store", ...CORS, ...extra },
  });
}

function rpcError(id, code, message, status = 200, extra = {}) {
  return json({ jsonrpc: "2.0", id: id ?? null, error: { code, message } }, status, extra);
}

// ------------------------------------------------------------------------------------------------ rate limiting
// Fallback when no RATE_LIMITER binding is set: a fixed one-minute window per IP, per isolate. It is approximate
// (each isolate counts on its own) but stops a single client hammering one location.
const WINDOWS = new Map();

export function memoryLimit(key, perMinute, now = Date.now()) {
  const minute = Math.floor(now / 60000);
  const w = WINDOWS.get(key);
  if (!w || w.minute !== minute) {
    if (WINDOWS.size > 10000) WINDOWS.clear();
    WINDOWS.set(key, { minute, count: 1 });
    return true;
  }
  w.count += 1;
  return w.count <= perMinute;
}

async function allowed(request, env) {
  const ip = request.headers.get("CF-Connecting-IP") || "unknown";
  if (env.RATE_LIMITER && typeof env.RATE_LIMITER.limit === "function") {
    const { success } = await env.RATE_LIMITER.limit({ key: ip });
    return success;
  }
  return memoryLimit(ip, parseInt(env.RATE_LIMIT_PER_MINUTE || "600", 10));
}

// ------------------------------------------------------------------------------------------------ MCP
function toolList() {
  return TOOL_DEFS;
}

async function dispatch(src, method, params) {
  switch (method) {
    case "initialize": {
      const want = params && params.protocolVersion;
      return {
        protocolVersion: PROTOCOL_VERSIONS.includes(want) ? want : PROTOCOL_VERSIONS[0],
        capabilities: { tools: { listChanged: false } },
        serverInfo: { name: "xenograph", title: "Xenograph archive (read-only)", version: VERSION, websiteUrl: "https://xenograph.org" },
        instructions: INSTRUCTIONS,
      };
    }
    case "ping":
      return {};
    case "tools/list":
      return { tools: toolList() };
    case "tools/call": {
      const name = params && params.name;
      const args = (params && params.arguments) || {};
      if (!TOOL_DEFS.some((t) => t.name === name)) throw new RpcError(-32602, `Unknown tool: ${name}`);
      if (typeof args !== "object" || Array.isArray(args)) throw new RpcError(-32602, "arguments must be an object");
      try {
        const data = await callTool(src, name, args);
        return { content: [{ type: "text", text: JSON.stringify(data) }], structuredContent: data };
      } catch (e) {
        if (e instanceof ToolError) return { content: [{ type: "text", text: `Error: ${e.message}` }], isError: true };
        return { content: [{ type: "text", text: `Error reading the archive: ${e.message}` }], isError: true };
      }
    }
    case "resources/list":
      return { resources: [] };
    case "resources/templates/list":
      return { resourceTemplates: [] };
    case "prompts/list":
      return { prompts: [] };
    default:
      throw new RpcError(-32601, `Method not found: ${method}`);
  }
}

class RpcError extends Error {
  constructor(code, message) {
    super(message);
    this.code = code;
  }
}

// One JSON-RPC message -> response object, or null for notifications and responses.
export async function handleMessage(src, msg) {
  if (!msg || typeof msg !== "object" || Array.isArray(msg) || msg.jsonrpc !== "2.0") {
    return { jsonrpc: "2.0", id: null, error: { code: -32600, message: "Invalid Request" } };
  }
  if (msg.method === undefined) return null; // a response; we never send requests
  const isNote = !("id" in msg);
  try {
    const result = await dispatch(src, msg.method, msg.params || {});
    if (isNote || msg.method.startsWith("notifications/")) return null;
    return { jsonrpc: "2.0", id: msg.id, result };
  } catch (e) {
    if (isNote) return null;
    const code = e instanceof RpcError ? e.code : -32603;
    return { jsonrpc: "2.0", id: msg.id, error: { code, message: e instanceof RpcError ? e.message : `Internal error: ${e.message}` } };
  }
}

export function makeSource(env, fetchImpl) {
  return new ApiSource({
    base: (env && env.XENOGRAPH_BASE) || "https://xenograph.org",
    ttl: parseInt((env && env.CACHE_TTL) || "300", 10),
    fetchImpl,
  });
}

async function handleMcpPost(request, env, src) {
  const len = parseInt(request.headers.get("Content-Length") || "0", 10);
  if (len > MAX_BODY) return rpcError(null, -32600, "Request too large", 413);
  const ctype = request.headers.get("Content-Type") || "";
  if (!ctype.toLowerCase().includes("application/json")) {
    return rpcError(null, -32600, "Content-Type must be application/json", 415);
  }
  const text = await request.text();
  if (text.length > MAX_BODY) return rpcError(null, -32600, "Request too large", 413);
  let body;
  try {
    body = JSON.parse(text);
  } catch {
    return rpcError(null, -32700, "Parse error", 400);
  }
  const version = request.headers.get("Mcp-Protocol-Version");
  const extra = version && PROTOCOL_VERSIONS.includes(version) ? { "Mcp-Protocol-Version": version } : {};
  if (Array.isArray(body)) {
    if (!body.length) return rpcError(null, -32600, "Invalid Request", 400);
    if (body.length > 20) return rpcError(null, -32600, "Batch too large (max 20)", 400);
    const out = (await Promise.all(body.map((m) => handleMessage(src, m)))).filter(Boolean);
    return out.length ? json(out, 200, extra) : new Response(null, { status: 202, headers: CORS });
  }
  const res = await handleMessage(src, body);
  return res ? json(res, 200, extra) : new Response(null, { status: 202, headers: CORS });
}

export default {
  async fetch(request, env, ctx, fetchImpl) {
    const url = new URL(request.url);
    const path = url.pathname.replace(/\/+$/, "") || "/";
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS });
    if (path === "/health") return new Response("ok\n", { headers: { "Content-Type": "text/plain", ...CORS } });
    const isMcp = path === "/mcp" || path === "/";
    if (request.method === "GET" && path === "/") {
      return json({
        name: "xenograph", version: VERSION,
        description: "Read-only MCP server (Streamable HTTP) for the Xenograph, a neutral open archive of UFO/UAP reports. POST JSON-RPC to /mcp. The archive gives no verdicts.",
        mcp_endpoint: `${url.origin}/mcp`, tools: TOOL_DEFS.map((t) => t.name),
        data: `${(env && env.XENOGRAPH_BASE) || "https://xenograph.org"}/api/v1/index.json`,
        docs: "https://github.com/connorhub-labs/Xenograph/blob/main/docs/HOWTO_mcp.md",
      });
    }
    if (isMcp && (request.method === "GET" || request.method === "DELETE")) {
      return new Response("This server has no server-to-client stream; POST JSON-RPC messages to /mcp.\n", {
        status: 405, headers: { Allow: "POST, OPTIONS", "Content-Type": "text/plain", ...CORS },
      });
    }
    if (!isMcp || request.method !== "POST") return json({ error: "not found" }, 404);
    if (!(await allowed(request, env || {}))) {
      return rpcError(null, -32000, "Rate limit exceeded; try again in a minute", 429, { "Retry-After": "60" });
    }
    return handleMcpPost(request, env || {}, makeSource(env, fetchImpl));
  },
};
