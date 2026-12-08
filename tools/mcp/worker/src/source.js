// Reads the static read-only API (/api/v1/) that the website build publishes on xenograph.org.
// Parsed files are kept in isolate memory for `ttl` seconds, and Cloudflare's edge cache holds the raw responses,
// so repeated tool calls rarely reach the origin.

export class NotFound extends Error {}

export function safeId(rid) {
  // Same rule as site/build_site.py: every character outside A-Z a-z 0-9 . _ - becomes '-'.
  return String(rid).replace(/[^A-Za-z0-9._-]/g, "-");
}

const MEMORY = new Map(); // url -> {at, data}; shared by every request this isolate serves

export class ApiSource {
  constructor({ base = "https://xenograph.org", ttl = 300, fetchImpl = null, userAgent = "xenograph-mcp-worker/0.1" } = {}) {
    this.base = base.replace(/\/+$/, "");
    this.site = this.base;
    this.ttl = ttl;
    this.fetch = fetchImpl || ((url, init) => fetch(url, init));
    this.userAgent = userAgent;
  }

  async get(path) {
    const url = this.base + path;
    const hit = MEMORY.get(url);
    const now = Date.now();
    if (hit && now - hit.at < this.ttl * 1000) return hit.data;
    const resp = await this.fetch(url, {
      headers: { Accept: "application/json", "User-Agent": this.userAgent },
      cf: { cacheTtl: this.ttl, cacheEverything: true },
    });
    if (resp.status === 404) throw new NotFound(path);
    if (!resp.ok) throw new Error(`upstream ${resp.status} for ${path}`);
    const data = await resp.json();
    MEMORY.set(url, { at: now, data });
    return data;
  }

  async release() {
    return (await this.get("/api/v1/index.json")).release || "unknown";
  }

  async list(name) {
    return (await this.get(`/api/v1/${name}.json`)).items;
  }

  async record(rid) {
    return this.get(`/api/v1/records/${safeId(rid)}.json`);
  }

  async conflicts() {
    return (await this.get("/api/v1/conflicts.json")).items;
  }

  async searchRows() {
    return (await this.get("/api/v1/search.json")).items;
  }
}

export function clearMemory() {
  MEMORY.clear();
}
