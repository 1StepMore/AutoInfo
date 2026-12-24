# AutoInfo agent pack

One portable package that makes a harness able to *work in this repo*:
entry doc + skills (progressive disclosure) + the MCP server config.

```
agent-pack/
  pack.json    # manifest: name, entry (AGENTS.md, skills dir), MCP server spec
  install.sh   # wires the pack into opencode / codebuddy (and anything else MCP-speaking)
  README.md
```

## What is in a pack

| Part | Source inside the repo | Why |
|:--|:--|:--|
| Entry doc | `AGENTS.md` (repo root) | first thing an agent reads; kept small, links go on-demand |
| Skills | `.opencode/skills/*/SKILL.md` (name + description = the always-on index; body loaded only when the skill fires) | progressive disclosure — no context tax until needed |
| MCP server | `python -m autoinfo.mcp.server` (stdio, `AUTOINFO_MCP_SURFACE=workflow` → 8 workflow tools instead of 144 flat tools) | the tool surface, without the 26k-token flat tax |

## Install

```bash
./agent-pack/install.sh                 # detect and install into every harness found
./agent-pack/install.sh --harness opencode
./agent-pack/install.sh --harness codebuddy
./agent-pack/install.sh --dry-run       # show what would change
./agent-pack/install.sh --uninstall     # remove the symlinks + MCP entry
```

What the script does per harness:

- **opencode** — `opencode mcp add autoinfo --env AUTOINFO_MCP_SURFACE=workflow --global -- <python> -m autoinfo.mcp.server`
  + symlinks each skill dir into `~/.config/opencode/skills/<name>`
- **codebuddy** — `codebuddy mcp add -s user -e AUTOINFO_MCP_SURFACE=workflow autoinfo -- <python> -m autoinfo.mcp.server`
  + symlinks each skill dir into `~/.codebuddy/skills/<name>`

Interpreter: `$PACK_PYTHON`（兼容 `$AUTOINFO_PYTHON`）, else `<repo>/.venv/bin/python`, else `python3`.
Skills are symlinked, not copied — one source of truth (`.opencode/skills/`).

## Other harnesses

`pack.json` is plain data; any MCP-speaking harness can be wired by hand:

```json
{"mcpServers": {"autoinfo": {"command": "/path/to/python", "args": ["-m", "autoinfo.mcp.server"],
                             "env": {"AUTOINFO_MCP_SURFACE": "workflow"}}}}
```
