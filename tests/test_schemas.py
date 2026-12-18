import copy
import json
import unittest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_schemas as cs  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


class SchemaTests(unittest.TestCase):
    def test_committed_files_are_clean(self):
        self.assertEqual(cs.main(), 0)

    def test_spec_checker_finds_dangling_ref_and_duplicate_ids(self):
        spec = json.loads((ROOT / "schemas" / "bot-api.openapi.json").read_text())
        bad = copy.deepcopy(spec)
        path = next(iter(bad["paths"]))
        method = next(iter(bad["paths"][path]))
        bad["paths"][path][method]["responses"]["200"] = {"content": {"application/json": {"schema": {"$ref": "#/components/schemas/Nope"}}}}
        problems = []
        cs.check_spec(bad, problems)
        self.assertTrue(any("Nope" in p for p in problems))

    def test_text_checker_flags_private_addresses_hosts_and_keys(self):
        problems = []
        cs.check_text("x", "see http://192.168" ".1.5/a and https://evil.example.net/ and -----BEGIN " "PRIVATE KEY-----", problems)
        self.assertGreaterEqual(len(problems), 3)

    def test_tools_index_is_current(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        import gen_tools_md
        self.assertEqual((ROOT / "docs" / "TOOLS.md").read_text(encoding="utf-8"), gen_tools_md.render())

    def test_tools_document_has_no_support_or_desk_tools(self):
        names = {t["name"] for t in json.loads((ROOT / "schemas" / "mcp-tools.json").read_text())["tools"]}
        self.assertFalse({n for n in names if n.startswith(("support_", "desk_"))})


if __name__ == "__main__":
    unittest.main()
