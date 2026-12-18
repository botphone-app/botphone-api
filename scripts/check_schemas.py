#!/usr/bin/env python3
"""Check the generated schema files in schemas/: they parse, match SYNC.json, are well formed, and hold nothing private.

Standard library only. Exit 0 when clean; otherwise print each problem and exit 1.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMAS = ROOT / "schemas"
OK_HOSTS = {"botphone.app", "mcp.botphone.app", "bots-network-address", "developercertificate.org", "example.org"}
SECRETISH = [
    re.compile(r"bpk_[0-9A-Z]{12}_[A-Za-z0-9_-]{43}[0-9A-Za-z]{6}"),
    re.compile(r"bpa_[A-Za-z0-9_-]{43}"),
    re.compile(r"bpt_[A-Za-z0-9_-]{20,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"gh[pousr]_[A-Za-z0-9]{36,}"),
    re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\."),
]
PRIVATE_ADDR = re.compile(r"\b(?:10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+|172\.(?:1[6-9]|2\d|3[01])\.\d+\.\d+|127\.0\.0\.1)\b|localhost|\.local\b")
HOST = re.compile(r"https?://([A-Za-z0-9.-]+)")
METHODS = {"get", "put", "post", "delete", "patch", "head", "options"}


def refs(node, out):
    if isinstance(node, dict):
        r = node.get("$ref")
        if isinstance(r, str):
            out.add(r)
        for v in node.values():
            refs(v, out)
    elif isinstance(node, list):
        for v in node:
            refs(v, out)


def check_spec(spec, problems):
    if not str(spec.get("openapi", "")).startswith("3."):
        problems.append("spec: openapi version missing")
    ids = []
    for path, item in spec.get("paths", {}).items():
        if not path.startswith("/"):
            problems.append(f"spec: path {path!r} does not start with /")
        for method, op in item.items():
            if method not in METHODS:
                problems.append(f"spec: {path} has unknown method {method}")
                continue
            if "operationId" not in op:
                problems.append(f"spec: {method} {path} has no operationId")
            ids.append(op.get("operationId"))
            if "responses" not in op:
                problems.append(f"spec: {method} {path} has no responses")
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        problems.append(f"spec: duplicate operationId {sorted(dup)}")
    found = set()
    refs(spec, found)
    schemas = spec.get("components", {}).get("schemas", {})
    for r in found:
        if not r.startswith("#/components/schemas/") or r.rsplit("/", 1)[1] not in schemas:
            problems.append(f"spec: unresolved reference {r}")


def check_tools(doc, problems):
    names = [t.get("name") for t in doc.get("tools", [])]
    if not names:
        problems.append("tools: none")
    if len(set(names)) != len(names):
        problems.append("tools: duplicate tool names")
    for t in doc.get("tools", []):
        n = t.get("name")
        s = t.get("inputSchema", {})
        if s.get("type") != "object":
            problems.append(f"tools: {n}: inputSchema is not an object")
        missing = [r for r in s.get("required", []) if r not in s.get("properties", {})]
        if missing:
            problems.append(f"tools: {n}: required but not defined: {missing}")
        if not t.get("description"):
            problems.append(f"tools: {n}: no description")


def check_text(name, text, problems):
    for rx in SECRETISH:
        if rx.search(text):
            problems.append(f"{name}: looks like a credential ({rx.pattern[:20]}...)")
    for m in PRIVATE_ADDR.finditer(text):
        problems.append(f"{name}: private address or local host name {m.group(0)!r}")
    for h in sorted(set(HOST.findall(text)) - OK_HOSTS):
        problems.append(f"{name}: unexpected host {h}")


def main():
    problems = []
    lines = json.loads((SCHEMAS / "SYNC.json").read_text(encoding="utf-8"))["sha256sum"]
    sync = {line.split("  ", 1)[1]: line.split("  ", 1)[0] for line in lines}
    texts = {}
    for name in ("bot-api.openapi.json", "mcp-tools.json"):
        data = (SCHEMAS / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != sync.get(name):
            problems.append(f"{name}: does not match SYNC.json (generated files are not edited by hand)")
        texts[name] = data.decode("utf-8")
    check_spec(json.loads(texts["bot-api.openapi.json"]), problems)
    check_tools(json.loads(texts["mcp-tools.json"]), problems)
    for name, text in texts.items():
        check_text(name, text, problems)
    for p in problems:
        print(p, file=sys.stderr)
    if not problems:
        print("schemas ok")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
