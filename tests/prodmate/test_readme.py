import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
REFERENCES = REPO / "skills" / "prodmate" / "references"
sys.path.insert(0, str(REPO / "skills" / "prodmate" / "scripts"))

import lint_checklists
from audits import AUDITS

README = REPO / "README.md"
TIER_LABELS = {"blocker": "Launch blocker", "grow": "Before you grow", "polish": "Polish"}
# How each audit is named in the README's "How" column and its Audit tools table.
AUDIT_NAMES = {
    "osv-scanner": "osv-scanner",
    "gitleaks": "gitleaks",
    "lighthouse": "Lighthouse",
    "http-observatory": "HTTP Observatory",
    "checkdmarc": "checkdmarc",
    "codesign": "codesign",
}


def cells(row):
    return [cell.strip() for cell in row.strip().strip("|").split("|")]


def checklist_items():
    paths = sorted(p for p in REFERENCES.rglob("*.md") if p.name in lint_checklists.PREFIXES)
    return [item for path in paths for item in lint_checklists.parse_checklist(path.read_text(encoding="utf-8"))]


class ReadmeChecksTest(unittest.TestCase):
    """The README's "What ProdMate checks" tables must match the checklist files."""

    @classmethod
    def setUpClass(cls):
        lines = README.read_text(encoding="utf-8").splitlines()
        tier_row = re.compile(r"^\| (%s) \| `" % "|".join(TIER_LABELS.values()))
        cls.text = "\n".join(lines)
        cls.item_rows = [cells(line) for line in lines if tier_row.match(line)]
        audits = cls.text.split("### Audit tools", 1)[1].split("\n## ", 1)[0]
        cls.audit_rows = [cells(line) for line in audits.splitlines() if line.startswith("| ") and "`" in line]
        cls.items = checklist_items()

    def test_audit_names_cover_every_audit(self):
        self.assertEqual(set(AUDIT_NAMES), set(AUDITS))

    def test_every_item_listed_once_under_its_tier(self):
        for item in self.items:
            with self.subTest(item=item["id"]):
                rows = [row for row in self.item_rows if row[1] == f"`{item['id']}`"]
                self.assertEqual(len(rows), 1, f"{item['id']} should have exactly one row in the README")
                self.assertEqual(rows[0][0], TIER_LABELS[item["tier"]])

    def test_no_rows_for_items_that_dont_exist(self):
        ids = {f"`{item['id']}`" for item in self.items}
        for row in self.item_rows:
            with self.subTest(row=row[1]):
                self.assertIn(row[1], ids, "README lists a check that no checklist has")

    def test_audited_items_name_their_audit(self):
        for item in self.items:
            audit = item.get("audit", "none")
            if audit == "none":
                continue
            name = AUDIT_NAMES[audit]
            with self.subTest(item=item["id"]):
                row = next(row for row in self.item_rows if row[1] == f"`{item['id']}`")
                self.assertIn(name, row[-1], "the How column should name the audit")
                tool_rows = [r for r in self.audit_rows if name in r[0]]
                self.assertEqual(len(tool_rows), 1, f"Audit tools table needs one row for {name}")
                self.assertIn(f"`{item['id']}`", tool_rows[0][1])

    def test_audit_table_lists_only_audited_items(self):
        audited = {f"`{item['id']}`" for item in self.items if item.get("audit", "none") != "none"}
        for row in self.audit_rows:
            for item_id in re.findall(r"`[a-z]+\.[a-z-]+`", row[1]):
                with self.subTest(tool=row[0], item=item_id):
                    self.assertIn(item_id, audited)

    def test_check_count_matches(self):
        match = re.search(r"ProdMate has (\d+) checks", self.text)
        self.assertIsNotNone(match, "README should say how many checks ProdMate has")
        self.assertEqual(int(match.group(1)), len(self.items))


if __name__ == "__main__":
    unittest.main()
