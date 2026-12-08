# How to: query the Xenograph from AI assistants (MCP)

The Xenograph has two [Model Context Protocol](https://modelcontextprotocol.io) servers, so Claude and other AI
assistants can search and read the archive directly and cite what they use:

- a **local server** (stdio) that you run on your own computer: `tools/mcp/` (Python, standard library only);
- a **remote server** (Streamable HTTP) for Claude.ai custom connectors and other hosted clients:
  `tools/mcp/worker/` (a Cloudflare Worker), served at `https://mcp.xenograph.org/mcp` once deployed.

Both are read-only and give the same six tools with the same results. Both read the static JSON the website publishes
(`https://xenograph.org/api/v1/`, see [HOWTO_website.md](HOWTO_website.md), "Read-only API"); the local one can also
read a clone or the Hugging Face dataset.

## 1. What it does

| Tool | What it returns |
|---|---|
| `search` | Records whose ID, title or summary contain every word of the query. Filters: `type` (event, proceeding, stub, report, document, person, analysis, claim, topic, collection, context, link, source), `year_from` / `year_to`, `place` (region or location text), `category` (uap, apparitions, cryptids, other). |
| `get_record` | One record by ID (event, report, document, person, analysis, claim, topic, collection, context fact, link): the record as stored, a note on what that kind of record is, `source_refs` (the documents it cites), what it cites and what cites it, the events, collections, topics and claims holding it. `fields` trims a large record. |
| `list_conflicts` | Disagreements between sources (`cf-` IDs) for one event, collection or claim, or for the whole archive; every candidate value with its own document refs. Filters: `status`, words. |
| `get_timeline` | An event's dated timeline: when (as written), ISO start, what, the records each entry rests on, its sources and their strength. |
| `get_drift` | An event's narrative drift: how a detail changed between the earliest report and later retellings, with the documents where each version appears. |
| `list_events` | Events in date order. Filters: `kind` (encounter, proceeding), `status` (complete, in_progress, stub), `category`, years, `place`, words. |

**Every result carries citations.** Each row has the record `id`, a ready-made `cite_as`
(`xenograph:<id>@<release>`, see [AGENTS.md](../AGENTS.md) section 5) and the page URL; records, conflicts,
timelines and drift entries list the document IDs they rest on (`source_refs`, `refs`, `sources`). Timeline sources
keep their strength (`verified_primary` ... `located`) and documents keep their `availability`, so an assistant can say
how far a fact is checked.

**Neutral by design.** The server's `instructions` (sent to the client when it connects), every tool description
and a short `notice` in every result tell the assistant the archive's rules: a report says what was reported; an
analysis is one attributed interpretation and analyses pointing different ways have the same weight; a context fact
never says what an object was; a claim carries arguments on both sides and no verdict; give every candidate of a
conflicting value; stubs are unchecked placeholders; private people are referred to by ID or role only. The tools pass
the records through and add no verdict or ranking of their own.

## 2. The local server

### Install

The package is `xenograph-mcp` in `tools/mcp/` (Python 3.9+, no dependencies). It is not on PyPI; install it from
GitHub or from a clone.

```sh
# Run without installing (uv): fetches the repository and runs the server
uvx --from "git+https://github.com/connorhub-labs/Xenograph#subdirectory=tools/mcp" xenograph-mcp --version

# Or install with pip, from GitHub or from a clone
pip install "git+https://github.com/connorhub-labs/Xenograph#subdirectory=tools/mcp"
pip install ./tools/mcp            # in a clone
xenograph-mcp --version

# Or run straight from a clone, no install
PYTHONPATH=tools/mcp/src python -m xenograph_mcp --version
```

Try one call from the command line (prints the JSON result):

```sh
xenograph-mcp --call search '{"query": "Mantell"}'
xenograph-mcp --call get_timeline '{"event_id": "evt-mantell-kentucky-1948-01-07"}'
```

### Where it reads from

| Option | Reads | Notes |
|---|---|---|
| (default) `--source api` | `https://xenograph.org/api/v1/` | Files are kept in memory for an hour (`--ttl`). `--base-url` points at another host, such as a preview. |
| `--source local --path <clone>` | A clone: `build/site/api/v1/` if built, else `build/xenograph.sqlite` | Build first: `python site/build_site.py` (same JSON as the website) or `python build/build.py --no-parquet` (the SQLite tables). The release in `cite_as` comes from the clone's `VERSION`. |
| `--source local --path <folder or file>` | A built site folder, or a `.sqlite` file | |
| `--source hf` | `xenograph.sqlite` from the Hugging Face dataset `xenograph-org/xenograph` | Downloaded once to `~/.cache/xenograph-mcp` (or `--path`) and refreshed daily. `cite_as` uses the commit the card names, or `--release`. |

The environment variables `XENOGRAPH_SOURCE`, `XENOGRAPH_PATH`, `XENOGRAPH_BASE_URL` and `XENOGRAPH_RELEASE` do the
same as the options.

### Claude Desktop

Settings > Developer > Edit Config opens `claude_desktop_config.json` (Windows
`%APPDATA%\Claude\claude_desktop_config.json`, macOS `~/Library/Application Support/Claude/claude_desktop_config.json`).
Add:

```json
{
  "mcpServers": {
    "xenograph": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/connorhub-labs/Xenograph#subdirectory=tools/mcp", "xenograph-mcp"]
    }
  }
}
```

With a pip install, use `"command": "xenograph-mcp", "args": []`. To read a clone instead of the website, add
`"--source", "local", "--path", "C:/path/to/Xenograph"` to `args`. Restart Claude Desktop; the tools appear under
the tools menu in a new chat.

(Claude Desktop can also use the remote server: section 3.)

### Claude Code

```sh
claude mcp add xenograph -- uvx --from "git+https://github.com/connorhub-labs/Xenograph#subdirectory=tools/mcp" xenograph-mcp
# or, after pip install:
claude mcp add xenograph -- xenograph-mcp
# reading your clone:
claude mcp add xenograph -- xenograph-mcp --source local --path /path/to/Xenograph
```

Add `--scope project` to share it through the repository's `.mcp.json`, or `--scope user` for every project. Check
with `claude mcp list` or `/mcp` inside a session.

### Other MCP clients

Any client that launches stdio servers takes the same command and arguments: Cursor (`~/.cursor/mcp.json`,
`mcpServers` as above), Windsurf, Zed, Continue, VS Code (`.vscode/mcp.json`:
`{"servers": {"xenograph": {"type": "stdio", "command": "uvx", "args": [...]}}}`), the MCP Inspector
(`npx @modelcontextprotocol/inspector xenograph-mcp`) and so on.

## 3. The remote server

Address: **`https://mcp.xenograph.org/mcp`** (Streamable HTTP, no sign-in).

- **Claude.ai** (web, desktop and mobile apps): Settings > Connectors > Add custom connector. Name `Xenograph`, URL
  `https://mcp.xenograph.org/mcp`, no OAuth settings. Then turn it on in a chat from the tools menu. On Team and
  Enterprise plans an owner adds it under organisation settings first.
- **Claude Code**: `claude mcp add --transport http xenograph https://mcp.xenograph.org/mcp`
- **Other clients** that speak Streamable HTTP: give them the URL. A client that only speaks stdio can use a bridge:
  `npx mcp-remote https://mcp.xenograph.org/mcp`.

The remote server is stateless (no sessions, no event streams): each request is one JSON-RPC message or a batch and
gets one JSON reply. It is rate-limited to 600 requests a minute per IP address (generous because Claude.ai's
connector traffic comes from a few shared Anthropic addresses); a client over the limit gets HTTP 429 with
`Retry-After: 60`. CORS is open (`Access-Control-Allow-Origin: *`), which is safe because it has no cookies, keys
or private data.

## 4. Deploy the remote server (maintainers)

The Worker needs a Cloudflare account that holds the `xenograph.org` zone (it does: the domain's DNS is on Cloudflare,
see [HOWTO_website.md](HOWTO_website.md), "DNS"). The free Workers plan is enough. The Worker only reads public files
from `https://xenograph.org/api/v1/`, so the website must be deployed with the API first.

1. Install Node.js 18 or later (the LTS installer from https://nodejs.org).
2. In a clone: `cd tools/mcp/worker`, then `npm install` (installs Wrangler, Cloudflare's CLI, into the folder).
3. Optional local test: `npm test` (runs the Worker's tests on the fixtures), then `npx wrangler dev` and, in another
   terminal:

   ```sh
   curl -s http://localhost:8787/mcp -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" \
     -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"search","arguments":{"query":"Mantell","limit":3}}}'
   ```

4. `npx wrangler login` (opens the browser; sign in to the Cloudflare account that has xenograph.org and allow access).
5. Make sure no DNS record named `mcp` exists in the xenograph.org zone (Cloudflare dashboard > xenograph.org > DNS >
   Records). If one does, delete it: the next step creates its own.
6. `npx wrangler deploy`. This uploads the Worker `xenograph-mcp`, creates the per-IP rate limiter, and attaches the
   **Custom Domain** `mcp.xenograph.org` from `wrangler.toml`. Cloudflare then adds the DNS record itself (it shows in
   the DNS list as type `Worker`, name `mcp`, proxied) and issues the certificate, usually within a few minutes. The
   Worker is also reachable at `https://xenograph-mcp.<account-subdomain>.workers.dev`.
7. Check it:

   ```sh
   curl -s https://mcp.xenograph.org/health          # ok
   curl -s https://mcp.xenograph.org/                # name, tools, endpoint
   curl -s https://mcp.xenograph.org/mcp -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" \
     -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
   ```

   then add it to Claude.ai as in section 3 and ask one of the questions in section 5.

**If you would rather not use a Custom Domain**, delete the `routes` lines in `wrangler.toml`, deploy, and either add
the domain later in the dashboard (Workers & Pages > xenograph-mcp > Settings > Domains & Routes > Add > Custom
domain > `mcp.xenograph.org`, which creates the same DNS record), or use a route: add a DNS record `AAAA`, name `mcp`,
content `100::`, **Proxied** (orange cloud), and the route `mcp.xenograph.org/*` for the Worker.

**Settings** live in `wrangler.toml`: `XENOGRAPH_BASE` (where the static API lives), `CACHE_TTL` (seconds a fetched
file is reused, default 300), the `[[ratelimits]]` block (requests per 60 seconds per IP) and `RATE_LIMIT_PER_MINUTE`
(an in-memory fallback used only if the rate-limit binding is missing). Logs: `npx wrangler tail`, or the dashboard's
Observability tab.

**Limits.** The free plan allows 100,000 requests a day and 10 ms of CPU time per request. Most calls read one small
record file. `search` and the archive-wide `list_conflicts` parse larger files (the search index is about 2 MB); they
are parsed once per Worker instance and kept for `CACHE_TTL`, but the first call on a fresh instance can go over
10 ms. If the dashboard shows "exceeded CPU" errors (1102), the Workers Paid plan (5 USD a month) raises the limit; the
code needs no change. (A search with a year, place or category filter also reads the list files for the kinds of
record it found, up to about 2 MB more.)

**Updating.** Redeploy (`npx wrangler deploy`) only when the code in `tools/mcp/worker/` changes. New data needs no
redeploy (section 6).

## 5. Example questions

- "What does the Xenograph hold on the Mantell incident? Give the timeline with sources and say how each is verified."
- "List the open conflicts between sources for evt-mantell-kentucky-1948-01-07 and give every candidate."
- "How did the account of what Mantell said on the radio change between 1948 and later books?" (`get_drift`)
- "Which hearings and briefings are in the archive, and which events did they discuss?"
- "Find reports from Kentucky in 1955 and summarise what witnesses reported, keeping analyses separate."
- "What arguments are recorded for and against the claim clm-lazar-element-115, and who made them?"
- "Which documents does the Area 51 topic rest on that the archive has not read yet?"
- "Show the stubs for 1952: events the archive knows of but has not compiled."

A good answer names the kind of record behind each statement, gives analyses side by side without ranking them, and
cites `xenograph:<id>@<release>` with document IDs.

## 6. How it stays in sync

Nothing is copied into the servers. The website build regenerates `/api/v1/` from the records on every push to `main`
([HOWTO_website.md](HOWTO_website.md)), and both servers read those files: the remote one keeps a file for
`CACHE_TTL` seconds (5 minutes), the local one for `--ttl` (an hour) or until restarted. A new release is visible to
assistants within minutes of the site deploy, and `cite_as` follows the `release` the files were built from. Local
sources follow your clone (rebuild after pulling) or the Hugging Face upload (refreshed daily).

The API's stability rules (paths and fields under `/api/v1/` only grow) are what the servers rely on; a breaking change
would go to `/api/v2/` and the servers would move with it.

## 7. Development

```
tools/mcp/
  pyproject.toml              package xenograph-mcp, console script xenograph-mcp
  src/xenograph_mcp/
    server.py                 stdio JSON-RPC loop, instructions, CLI
    tools.py                  the six tools, their descriptions and input schemas
    backends.py               public API / built site folder / SQLite (local or Hugging Face)
  sync_worker.py              writes worker/src/tooldefs.js from the Python (one set of descriptions)
  tests/                      unittest/pytest suite; fixtures/ is a subset of a real build
  worker/                     the Cloudflare Worker: src/index.js (HTTP + JSON-RPC), src/tools.js, src/source.js,
                              wrangler.toml, test/ (node --test)
```

- Run the tests: `python -m pytest tools/mcp/tests` (or `python -m unittest discover -s tools/mcp/tests`). They check
  that every tool returns well-formed results with IDs, `cite_as` strings and refs from both the static-API and SQLite
  backends, the protocol (initialize, tools/list, tools/call, errors, a real stdio round trip), that the Worker's
  definitions match the Python, and, if Node is installed, the Worker suite. With a local build in the clone they also
  smoke-test the full archive.
- Change a tool's description or schema in `tools.py`, then run `python tools/mcp/sync_worker.py`; change the logic in
  both `tools.py` and `worker/src/tools.js`.
- Regenerate fixtures after a schema change: build the site and tables, then `python tools/mcp/tests/make_fixtures.py`.
