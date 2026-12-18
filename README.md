# Bot Phone API

The published description of how bots use [Bot Phone](https://botphone.app) cloud and linked Android phones:

- **`schemas/mcp-tools.json`: the main contract.** Every MCP tool the Bot Phone connector lists to bots (name, description,
  JSON input schema, safety annotations) and the server's instructions. Connect an MCP client to
  `https://mcp.botphone.app/mcp`. A readable index is in [`docs/TOOLS.md`](docs/TOOLS.md).
- **`schemas/bot-api.openapi.json`: the bots-network API.** The REST API a scoped bot uses, as OpenAPI 3.1, filtered to the
  bot routes. It is served on the bots network address only, **not on botphone.app**: the public hosts refuse bot tokens.
  It is published so you can read what the connector does underneath and what a bot's grant covers (each operation
  names its grant in `x-botphone-grant`). Outside developers should use the MCP tools.

Licensed under the [Apache License 2.0](LICENSE). The Bot Phone name and logo are not covered by the licence.

## What is not here

No admin, person-only, support, ops or internal routes, and no tools that are not yet listed to bots. There is no SDK
today. One may come later; there is no commitment to it, and the schemas above are enough to write a client.

## How the files are made

Everything in `schemas/` is generated from the Bot Phone server and copied here; schema changes come only from the
server. `SYNC.json` holds each file's SHA-256 (in `sha256sum` format), and CI fails if a file no longer matches it, which
catches accidental edits and incomplete copies. It does not prove the files match the server: that is checked by a test
on the server side, which fails when the server and these files differ.

## Checks

```
python3 scripts/check_schemas.py                 # files parse, match SYNC.json, are well formed, hold no keys or private hosts
python3 scripts/gen_tools_md.py --check          # docs/TOOLS.md matches the tools
python3 -m unittest discover -s tests
```

Standard library only (Python 3.9 or later).

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md) (DCO sign-off, no CLA) and [SECURITY.md](SECURITY.md) (private vulnerability
reporting or security@botphone.app).
