// Tests for the Worker over the same fixtures as the Python suite (tools/mcp/tests/fixtures/site).
// Run: cd tools/mcp/worker && node --test test/      (Node 18+; no packages needed)

import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { dirname, join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import worker, { memoryLimit } from "../src/index.js";
import { clearMemory } from "../src/source.js";

const HERE = dirname(fileURLToPath(import.meta.url));
const SITE = join(HERE, "..", "..", "tests", "fixtures", "site");
const EVENT = "evt-mantell-kentucky-1948-01-07";
const CITE = /^xenograph:[^@\s]+@[^@\s]+$/;

// Serve https://xenograph.org/<path> from the fixture folder.
async function fakeFetch(url) {
  const path = new URL(url).pathname;
  try {
    const body = await readFile(join(SITE, ...path.split("/").filter(Boolean)), "utf-8");
    return new Response(body, { status: 200, headers: { "Content-Type": "application/json" } });
  } catch {
    return new Response("not found", { status: 404 });
  }
}

const ENV = { XENOGRAPH_BASE: "https://xenograph.org", CACHE_TTL: "300", RATE_LIMIT_PER_MINUTE: "1000" };
let nextIp = 1;

async function post(body, { env = ENV, ip = null, headers = {} } = {}) {
  clearMemory();
  const req = new Request("https://mcp.example/mcp", {
    method: "POST",
    headers: { "Content-Type": "application/json", Accept: "application/json, text/event-stream",
      "CF-Connecting-IP": ip || `10.0.0.${nextIp++ % 250}`, ...headers },
    body: typeof body === "string" ? body : JSON.stringify(body),
  });
  return worker.fetch(req, env, {}, fakeFetch);
}

async function rpc(method, params, id = 1) {
  const resp = await post({ jsonrpc: "2.0", id, method, params });
  assert.equal(resp.status, 200);
  assert.equal(resp.headers.get("Access-Control-Allow-Origin"), "*");
  return resp.json();
}

async function call(name, args) {
  const msg = await rpc("tools/call", { name, arguments: args });
  const r = msg.result;
  assert.ok(!r.isError, r.content && r.content[0].text);
  assert.deepEqual(JSON.parse(r.content[0].text), r.structuredContent);
  const data = r.structuredContent;
  assert.equal(data.archive, "Xenograph");
  assert.ok(data.release);
  assert.match(data.notice, /neutral/);
  return data;
}

test("initialize and tools/list", async () => {
  const init = (await rpc("initialize", { protocolVersion: "2025-03-26", capabilities: {}, clientInfo: { name: "t", version: "0" } })).result;
  assert.equal(init.protocolVersion, "2025-03-26");
  assert.equal(init.serverInfo.name, "xenograph");
  assert.match(init.instructions, /verdict/);
  const tools = (await rpc("tools/list", {})).result.tools;
  assert.deepEqual(tools.map((t) => t.name).sort(), ["get_drift", "get_record", "get_timeline", "list_conflicts", "list_events", "search"]);
  for (const t of tools) assert.match(t.description, /no verdicts/);
});

test("notification gets 202, GET /mcp is 405, OPTIONS has CORS", async () => {
  const r = await post({ jsonrpc: "2.0", method: "notifications/initialized" });
  assert.equal(r.status, 202);
  const g = await worker.fetch(new Request("https://mcp.example/mcp"), ENV, {}, fakeFetch);
  assert.equal(g.status, 405);
  const o = await worker.fetch(new Request("https://mcp.example/mcp", { method: "OPTIONS" }), ENV, {}, fakeFetch);
  assert.equal(o.status, 204);
  assert.match(o.headers.get("Access-Control-Allow-Headers"), /Mcp-Protocol-Version/);
});

test("bad requests", async () => {
  assert.equal((await post("{not json")).status, 400);
  const m = await (await post({ jsonrpc: "2.0", id: 3, method: "nope" })).json();
  assert.equal(m.error.code, -32601);
  const t = await (await post({ jsonrpc: "2.0", id: 4, method: "tools/call", params: { name: "get_record", arguments: { id: "evt-none" } } })).json();
  assert.equal(t.result.isError, true);
});

test("search", async () => {
  const d = await call("search", { query: "mantell" });
  assert.equal(d.results[0].id, EVENT);
  for (const r of d.results) {
    assert.match(r.cite_as, CITE);
    assert.ok(r.url.startsWith("https://xenograph.org/"));
  }
  const f = await call("search", { query: "mantell", type: "report", year_from: 1948, year_to: 1948 });
  assert.ok(f.results.length > 0);
  for (const r of f.results) assert.equal(r.year, 1948);
  const p = await call("search", { query: "", place: "kentucky", category: "uap" });
  assert.ok(p.results.some((r) => r.id === EVENT));
});

test("get_record", async () => {
  const d = await call("get_record", { id: EVENT });
  assert.equal(d.type, "event");
  assert.match(d.cite_as, CITE);
  assert.ok(d.source_refs.length > 0);
  assert.ok(d.source_refs.every((x) => x.startsWith("doc-")));
  const p = await call("get_record", { id: "group:clarksville-1948-01-07-observers" });
  assert.equal(p.record.display, undefined);
  const s = await call("get_record", { id: "evt-tunguska-1908" });
  assert.ok(s.stub_note);
  const f = await call("get_record", { id: EVENT, fields: ["description"] });
  assert.deepEqual(Object.keys(f.record).sort(), ["description", "id", "record_type"]);
});

test("list_conflicts, get_timeline, get_drift, list_events", async () => {
  const c = await call("list_conflicts", { event_id: EVENT });
  assert.ok(c.total > 0);
  for (const x of c.conflicts) {
    assert.ok(x.id.startsWith("cf-"));
    assert.ok(x.refs.length > 0);
    assert.ok(x.url.includes(`#${x.id}`));
  }
  const all = await call("list_conflicts", { status: "open", limit: 500 });
  assert.ok(all.conflicts.every((x) => x.status === "open"));
  const t = await call("get_timeline", { event_id: EVENT });
  assert.ok(t.count > 0 && t.refs.length > 0);
  const d = await call("get_drift", { event_id: EVENT });
  assert.ok(d.count > 0 && d.refs.length > 0);
  const e = await call("list_events", { year_from: 1948, year_to: 1948 });
  assert.ok(e.events.some((x) => x.id === EVENT));
  for (const x of e.events) assert.match(x.cite_as, CITE);
});

test("rate limit (fallback limiter)", async () => {
  // Fixed clock: two allowed in a minute, the third refused, a new minute starts again.
  const t0 = 1_800_000_000_000 - (1_800_000_000_000 % 60000);
  assert.equal(memoryLimit("198.51.100.7", 2, t0), true);
  assert.equal(memoryLimit("198.51.100.7", 2, t0 + 1000), true);
  assert.equal(memoryLimit("198.51.100.7", 2, t0 + 2000), false);
  assert.equal(memoryLimit("198.51.100.7", 2, t0 + 60000), true);
  // Over HTTP: a limit of 0 refuses at once, with JSON-RPC error, 429 and Retry-After.
  const r = await post({ jsonrpc: "2.0", id: 1, method: "ping" }, { env: { ...ENV, RATE_LIMIT_PER_MINUTE: "0" } });
  assert.equal(r.status, 429);
  assert.equal(r.headers.get("Retry-After"), "60");
  assert.equal((await r.json()).error.code, -32000);
  // A rate-limit binding, when present, decides.
  const env = { ...ENV, RATE_LIMITER: { limit: async () => ({ success: false }) } };
  assert.equal((await post({ jsonrpc: "2.0", id: 2, method: "ping" }, { env })).status, 429);
});

test("integer arguments are strict", async () => {
  const msg = await rpc("tools/call", { name: "list_events", arguments: { limit: "0x10" } });
  assert.equal(msg.result.isError, true);
  const ok = await call("list_events", { limit: "2" });
  assert.equal(ok.count, 2);
});
