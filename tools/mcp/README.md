# xenograph-mcp

Read-only [Model Context Protocol](https://modelcontextprotocol.io) server for the
[Xenograph](https://xenograph.org), a neutral open archive of UFO/UAP reports. It lets AI assistants search and read
the archive and cite what they use (`xenograph:<id>@<release>`). The archive gives no verdicts, and neither does the
server.

Tools: `search`, `get_record`, `list_conflicts`, `get_timeline`, `get_drift`, `list_events`.

```sh
uvx --from "git+https://github.com/connorhub-labs/Xenograph#subdirectory=tools/mcp" xenograph-mcp   # stdio server
xenograph-mcp --call search '{"query": "Mantell"}'                                               # one call
```

By default it reads the static JSON API at https://xenograph.org/api/v1/; `--source local --path <clone>` reads a
clone and `--source hf` the Hugging Face dataset. Python 3.9+, standard library only.

`worker/` holds the remote version (Streamable HTTP) as a Cloudflare Worker, served at
`https://mcp.xenograph.org/mcp`.

Full guide (installing in Claude Desktop, Claude Code and other clients, adding the remote connector, deploying,
example questions): [docs/HOWTO_mcp.md](../../docs/HOWTO_mcp.md).
