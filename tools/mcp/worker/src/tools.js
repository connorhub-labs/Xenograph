// The six tools, ported from the Python server (tools/mcp/src/xenograph_mcp/tools.py). Same names, arguments and
// result shapes; descriptions and the neutrality notice come from tooldefs.js, generated from the Python.

import { NotFound } from "./source.js";
import { KIND_NOTES, NOTICE, TOOL_DEFS, TYPES } from "./tooldefs.js";

export class ToolError extends Error {}

// ------------------------------------------------------------------------------------------------ helpers
function toInt(v, dflt, lo, hi, name) {
  if (v === undefined || v === null || v === "") return dflt;
  // As strict as Python's int(): integers, or strings of digits.
  if (!(Number.isInteger(v) || (typeof v === "string" && /^\s*[-+]?\d+\s*$/.test(v)))) {
    throw new ToolError(`${name} must be an integer`);
  }
  let out = typeof v === "string" ? parseInt(v, 10) : v;
  if (lo !== null && lo !== undefined) out = Math.max(lo, out);
  if (hi !== null && hi !== undefined) out = Math.min(hi, out);
  return out;
}

function yearOf(v) {
  if (!v) return null;
  const m = /^-?\d{1,4}/.exec(String(v));
  return m ? parseInt(m[0], 10) : null;
}

function absUrl(src, url) {
  if (!url) return null;
  return /^https?:\/\//.test(url) ? url : src.site + url;
}

const cite = (rid, release) => `xenograph:${rid}@${release}`;

async function envelope(src, body) {
  return { archive: "Xenograph", release: await src.release(), notice: NOTICE, ...body };
}

function terms(q) {
  return String(q || "").toLowerCase().trim().split(/\s+/).filter(Boolean);
}

function lower(s) {
  return String(s || "").trim().toLowerCase();
}

function dropEmpty(obj) {
  const out = {};
  for (const [k, v] of Object.entries(obj)) if (v !== null && v !== undefined && v !== "") out[k] = v;
  return out;
}

function refsOf(entries, ...keys) {
  const seen = [];
  for (const e of entries || []) {
    for (const k of keys) {
      const v = e[k];
      for (let x of Array.isArray(v) ? v : [v]) {
        if (x && typeof x === "object") x = x.ref;
        if (typeof x === "string" && x && !seen.includes(x)) seen.push(x);
      }
    }
  }
  return seen;
}

async function loadEvent(src, eventId) {
  if (!eventId) throw new ToolError("event_id is required");
  let p;
  try {
    p = await src.record(eventId);
  } catch (e) {
    if (e instanceof NotFound) {
      throw new ToolError(`no record '${eventId}'; use search or list_events to find event IDs (they start 'evt-')`);
    }
    throw e;
  }
  if (p.type !== "event") throw new ToolError(`'${eventId}' is a ${p.type}, not an event`);
  return p;
}

async function eventHead(src, p) {
  const rec = p.record || {};
  const head = {
    event_id: p.id,
    title: p.title,
    cite_as: p.cite_as || cite(p.id, await src.release()),
    url: absUrl(src, p.page),
    event_kind: rec.event_kind || "encounter",
    record_status: rec.record_status || "complete",
  };
  if (head.record_status === "stub") {
    head.stub_note = "This event is a stub: a placeholder that has not been compiled. Its description has not been checked.";
  }
  return head;
}

// ------------------------------------------------------------------------------------------------ search
const TYPE_BONUS = { topic: 2, claim: 2, collection: 2, event: 2, proceeding: 2, report: 1, analysis: 1 };
const LIST_OF_TYPE = {
  event: "events", proceeding: "events", report: "reports", document: "documents", analysis: "analyses",
  claim: "claims", collection: "collections",
};

function typeOk(rowType, want) {
  if (!want) return true;
  want = lower(want);
  if (want === "stub") return rowType.endsWith("(stub)");
  if (want === "event") return rowType.startsWith("event");
  return rowType.split(" ")[0] === want;
}

// id -> {year, place, category}, built only from the lists the candidate hits need (keeps CPU low on a Worker).
async function metaFor(src, hits) {
  const meta = {};
  const evCat = {};
  for (const row of await src.list("events")) {
    meta[row.id] = { year: yearOf(row.start), place: row.region, category: row.category };
    evCat[row.id] = row.category;
  }
  const needed = new Set();
  for (const h of hits) {
    const name = LIST_OF_TYPE[h.type.split(" ")[0]];
    if (name && name !== "events") needed.add(name);
  }
  for (const name of needed) {
    let rows;
    try {
      rows = await src.list(name);
    } catch (e) {
      if (e instanceof NotFound) continue;
      throw e;
    }
    for (const row of rows) {
      const evs = Array.isArray(row.events) ? row.events : [];
      const cats = [...new Set(evs.map((e) => evCat[e]).filter(Boolean))].sort();
      meta[row.id] = {
        year: yearOf(row.start || row.date || row.first_appeared),
        place: row.location,
        category: cats.length ? cats : null,
      };
    }
  }
  return meta;
}

async function search(src, { query = "", type = null, year_from = null, year_to = null, place = null, category = null, limit = 20, offset = 0 } = {}) {
  const ts = terms(query);
  if (!ts.length && !(type || year_from || year_to || place || category)) {
    throw new ToolError("give a query or at least one filter");
  }
  if (type && !TYPES.includes(lower(type))) throw new ToolError(`type must be one of ${TYPES.join(", ")}`);
  limit = toInt(limit, 20, 1, 100, "limit");
  offset = toInt(offset, 0, 0, null, "offset");
  const yf = toInt(year_from, null, null, null, "year_from");
  const yt = toInt(year_to, null, null, null, "year_to");
  const placeL = lower(place);
  const catL = lower(category);
  let hits = [];
  const rows = await src.searchRows();
  for (let pos = 0; pos < rows.length; pos++) {
    const [rid, rtype, title, text, page] = rows[pos];
    if (!typeOk(rtype, type)) continue;
    const ht = String(title || "").toLowerCase();
    const hi = String(rid).toLowerCase();
    const hx = String(text || "").toLowerCase();
    let score = 0;
    let ok = true;
    for (const t of ts) {
      const s = 3 * ht.includes(t) + 2 * hi.includes(t) + hx.includes(t);
      if (!s) { ok = false; break; }
      score += s;
    }
    if (!ok) continue;
    score += TYPE_BONUS[rtype.split(" ")[0]] || 0;
    hits.push({ score, pos, id: rid, type: rtype, title, text, page });
  }
  let meta = {};
  if (yf !== null || yt !== null || placeL || catL) {
    meta = await metaFor(src, hits);
    hits = hits.filter((h) => {
      const m = meta[h.id] || {};
      if (yf !== null || yt !== null) {
        const y = m.year;
        if (y === null || y === undefined || (yf !== null && y < yf) || (yt !== null && y > yt)) return false;
      }
      if (placeL) {
        const where = [m.place, h.title, h.text].filter(Boolean).join(" ").toLowerCase();
        if (!where.includes(placeL)) return false;
      }
      if (catL) {
        const cats = Array.isArray(m.category) ? m.category : [m.category];
        if (!cats.filter(Boolean).map((c) => String(c).toLowerCase()).includes(catL)) return false;
      }
      return true;
    });
  }
  hits.sort((a, b) => b.score - a.score || a.pos - b.pos);
  const release = await src.release();
  const results = hits.slice(offset, offset + limit).map((h) => {
    const m = meta[h.id] || {};
    const r = { id: h.id, type: h.type, title: h.title, snippet: h.text, url: absUrl(src, h.page), cite_as: cite(h.id, release) };
    if (m.year !== null && m.year !== undefined) r.year = m.year;
    if (m.place) r.place = m.place;
    return r;
  });
  return envelope(src, {
    query,
    filters: dropEmpty({ type, year_from: yf, year_to: yt, place, category }),
    total: hits.length, offset, count: results.length, results,
    next: "Call get_record with an id for the full record and its sources.",
  });
}

// ------------------------------------------------------------------------------------------------ get_record
async function getRecord(src, { id, fields = null, max_links = 100 } = {}) {
  if (!id) throw new ToolError("id is required");
  let p;
  try {
    p = await src.record(String(id).trim());
  } catch (e) {
    if (e instanceof NotFound) {
      throw new ToolError(`no record '${id}'. IDs look like evt-..., rpt-.../bluebook-..., doc-..., ana-..., person:..., clm-..., top-..., col-...; use search to find one.`);
    }
    throw e;
  }
  let rec = { ...(p.record || {}) };
  const rtype = p.type;
  if (rtype === "person" && rec.public !== true) delete rec.display;
  if (fields) {
    if (typeof fields === "string") fields = fields.split(",").map((f) => f.trim()).filter(Boolean);
    const keep = new Set([...fields, "id", "record_type"]);
    rec = Object.fromEntries(Object.entries(rec).filter(([k]) => keep.has(k)));
  }
  max_links = toInt(max_links, 100, 1, 1000, "max_links");
  const cites = p.cites || [];
  const citedBy = p.cited_by || [];
  const out = {
    id: p.id, type: rtype, title: p.title, cite_as: p.cite_as || cite(p.id, await src.release()),
    url: absUrl(src, p.page), kind_note: KIND_NOTES[rtype] || null,
  };
  if (rtype === "event" && (p.record || {}).record_status === "stub") {
    out.stub_note = "A stub: a placeholder that has not been compiled; its description has not been checked.";
  }
  out.source_refs = cites.filter((c) => c.type === "document").map((c) => c.id).slice(0, max_links);
  out.cites = cites.slice(0, max_links);
  out.cited_by = citedBy.slice(0, max_links);
  if (cites.length > max_links || citedBy.length > max_links) {
    out.truncated = { cites: cites.length, cited_by: citedBy.length };
  }
  for (const k of ["in_events", "in_collections", "in_topics", "claims_citing", "yaml", "data"]) {
    if (p[k] && (!Array.isArray(p[k]) || p[k].length)) out[k] = p[k];
  }
  out.record = rec;
  return envelope(src, out);
}

// ------------------------------------------------------------------------------------------------ conflicts
async function listConflicts(src, { event_id = null, status = null, query = null, limit = 50, offset = 0 } = {}) {
  limit = toInt(limit, 50, 1, 500, "limit");
  offset = toInt(offset, 0, 0, null, "offset");
  status = lower(status) || null;
  let items;
  if (event_id) {
    // One record file instead of the whole conflicts list: far less to parse on a Worker.
    let p;
    try {
      p = await src.record(event_id);
    } catch (e) {
      if (e instanceof NotFound) throw new ToolError(`no record '${event_id}'; use search or list_events to find IDs`);
      throw e;
    }
    items = ((p.record || {}).conflicts || []).map((c) => ({
      parent_id: p.id, parent_type: p.type, parent_title: (p.record || {}).title || p.title,
      ...c, page: p.page && c.id ? `${p.page.replace(/#.*$/, "")}#${c.id}` : undefined,
    }));
  } else {
    items = await src.conflicts();
  }
  if (status) items = items.filter((c) => lower(c.status) === status);
  const ts = terms(query);
  if (ts.length) {
    items = items.filter((c) => {
      const hay = ["id", "field", "description", "parent_title"].map((k) => String(c[k] || "")).join(" ").toLowerCase();
      return ts.every((t) => hay.includes(t));
    });
  }
  const release = await src.release();
  const out = items.slice(offset, offset + limit).map((c) => {
    const cands = (c.candidates || []).map((x) => ({ ...x }));
    const row = {
      id: c.id, parent_id: c.parent_id, parent_type: c.parent_type, parent_title: c.parent_title,
      record: c.record, field: c.field, status: c.status, description: c.description, candidates: cands,
      refs: refsOf(cands, "refs", "ref"), cite_as: cite(c.parent_id, release),
    };
    if (c.next_step) row.next_step = c.next_step;
    if (c.page) row.url = absUrl(src, c.page);
    return row;
  });
  return envelope(src, {
    event_id, status, total: items.length, open: items.filter((c) => c.status === "open").length, offset,
    count: out.length, conflicts: out,
    how_to_read: "Each conflict lists every version the sources give (candidates), each with its own refs. Nothing is picked: report all candidates.",
  });
}

// ------------------------------------------------------------------------------------------------ timeline, drift
async function getTimeline(src, { event_id } = {}) {
  const p = await loadEvent(src, event_id);
  const entries = ((p.record || {}).timeline || []).map((e) => {
    const row = {};
    for (const k of ["when", "start", "end", "what"]) if (e[k] !== undefined && e[k] !== null) row[k] = e[k];
    row.records = e.records || [];
    row.sources = e.sources || [];
    return row;
  });
  const out = await eventHead(src, p);
  Object.assign(out, {
    count: entries.length, timeline: entries, refs: refsOf(entries, "sources"),
    how_to_read: "Each entry names the records it rests on and its sources, each with a strength (verified_primary, verified_ocr_or_transcription, secondary_only, computed, located). Surface the strength; a located source has not been read.",
  });
  if (!entries.length) out.note = "This event has no timeline yet.";
  return envelope(src, out);
}

async function getDrift(src, { event_id } = {}) {
  const p = await loadEvent(src, event_id);
  const entries = ((p.record || {}).narrative_drift || []).map((e) => {
    const row = {};
    for (const k of ["topic", "earliest", "later", "note"]) if (e[k] !== undefined && e[k] !== null) row[k] = e[k];
    row.refs = e.refs || [];
    return row;
  });
  const out = await eventHead(src, p);
  Object.assign(out, {
    count: entries.length, narrative_drift: entries, refs: refsOf(entries, "refs"),
    how_to_read: "How a detail changed between the earliest report and later retellings, as the compiler traced it, with the documents where each version appears. It says where a version first appears in print, not which version is right.",
  });
  if (!entries.length) out.note = "This event has no narrative drift entries yet.";
  return envelope(src, out);
}

// ------------------------------------------------------------------------------------------------ list_events
async function listEvents(src, { kind = null, status = null, category = null, year_from = null, year_to = null, place = null, query = null, limit = 50, offset = 0 } = {}) {
  limit = toInt(limit, 50, 1, 500, "limit");
  offset = toInt(offset, 0, 0, null, "offset");
  const yf = toInt(year_from, null, null, null, "year_from");
  const yt = toInt(year_to, null, null, null, "year_to");
  kind = lower(kind) || null;
  status = lower(status) || null;
  const cat = lower(category) || null;
  const placeL = lower(place);
  const ts = terms(query);
  const rows = (await src.list("events")).filter((r) => {
    if (kind && (r.event_kind || "encounter") !== kind) return false;
    if (status && (r.record_status || "complete") !== status) return false;
    if (cat && lower(r.category) !== cat) return false;
    const y = yearOf(r.start);
    if ((yf !== null || yt !== null) && (y === null || (yf !== null && y < yf) || (yt !== null && y > yt))) return false;
    if (placeL && ![r.region, r.title].map((x) => String(x || "")).join(" ").toLowerCase().includes(placeL)) return false;
    if (ts.length) {
      const hay = ["id", "title", "region", "description"].map((k) => String(r[k] || "")).join(" ").toLowerCase();
      if (!ts.every((t) => hay.includes(t))) return false;
    }
    return true;
  });
  const release = await src.release();
  const events = rows.slice(offset, offset + limit).map((r) => {
    const row = {
      id: r.id, title: r.title, event_kind: r.event_kind || "encounter", record_status: r.record_status || "complete",
      category: r.category ?? null, region: r.region ?? null, start: r.start ?? null, end: r.end ?? null,
      url: absUrl(src, r.page), cite_as: cite(r.id, release),
    };
    for (const k of ["proceeding_type", "counts", "description"]) if (r[k]) row[k] = r[k];
    return row;
  });
  return envelope(src, {
    filters: dropEmpty({ kind, status, category, year_from: yf, year_to: yt, place, query }),
    total: rows.length, offset, count: events.length, events,
    note: "Events with record_status 'stub' are placeholders whose descriptions have not been checked.",
  });
}

// ------------------------------------------------------------------------------------------------ dispatch
const FUNCS = {
  search, get_record: getRecord, list_conflicts: listConflicts, get_timeline: getTimeline, get_drift: getDrift,
  list_events: listEvents,
};

export const TOOL_NAMES = TOOL_DEFS.map((t) => t.name);

export async function callTool(src, name, args) {
  const def = TOOL_DEFS.find((t) => t.name === name);
  if (!def || !FUNCS[name]) throw new ToolError(`unknown tool '${name}'`);
  args = { ...(args || {}) };
  const allowed = Object.keys(def.inputSchema.properties || {});
  const extra = Object.keys(args).filter((k) => !allowed.includes(k)).sort();
  if (extra.length) throw new ToolError(`unknown argument(s) for ${name}: ${extra.join(", ")}`);
  for (const req of def.inputSchema.required || []) {
    if (args[req] === undefined || args[req] === null || args[req] === "") throw new ToolError(`${req} is required`);
  }
  return FUNCS[name](src, args);
}
