#!/usr/bin/env python3
"""Write docs/TOOLS.md, an index of the MCP tools, from schemas/mcp-tools.json. With --check, fail if it is stale."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "TOOLS.md"


def first_sentence(text: str) -> str:
    text = " ".join(text.split())
    cut = text.find(". ")
    return (text[: cut + 1] if 0 < cut < 220 else text[:220]).replace("|", "\\|")


def render() -> str:
    doc = json.loads((ROOT / "schemas" / "mcp-tools.json").read_text(encoding="utf-8"))
    rows = ["# MCP tools", "",
            f"Generated from `schemas/mcp-tools.json` by `scripts/gen_tools_md.py`. {len(doc['tools'])} tools at {doc['server']['url']}.", "",
            "| Tool | Reads or changes | What it does | Inputs |", "|---|---|---|---|"]
    for t in sorted(doc["tools"], key=lambda t: t["name"]):
        a = t.get("annotations", {})
        kind = "reads only" if a.get("readOnlyHint") else ("can delete or overwrite" if a.get("destructiveHint") else "changes things")
        props = ", ".join(sorted(t["inputSchema"].get("properties", {}))) or "none"
        rows.append(f"| `{t['name']}` | {kind} | {first_sentence(t['description'])} | {props} |")
    return "\n".join(rows) + "\n"


if __name__ == "__main__":
    text = render()
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print("docs/TOOLS.md is stale: run python3 scripts/gen_tools_md.py", file=sys.stderr)
            sys.exit(1)
        print("docs/TOOLS.md ok")
    else:
        OUT.write_text(text, encoding="utf-8")
        print("wrote", OUT)
