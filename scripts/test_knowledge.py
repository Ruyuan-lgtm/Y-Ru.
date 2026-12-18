"""结构、故障路径及两份案例的回归测试。"""
import csv
import shutil
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

import check
from new_case import create_case

CASES = check.CASES
FORM = CASES / "单一图表型信息图形"
FIRST = FORM / "CASE-0001-站点月度访问量"
SECOND = FORM / "CASE-0002-休闲与运动"
PROJECT = check.ROOT / "99-信息图项目/PROJECT-0001-年龄组比较"


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


class Records(unittest.TestCase):
    def setUp(self):
        self.schema = check.validator(CASES / "case.schema.json")
        self.data = check.read_json(FIRST / "case.json")

    def test_duplicate_across_folders(self):
        records = [("a", self.data), ("b", self.data)]
        self.assertEqual(check.duplicate_ids(records), ["CASE-0001"])

    def test_invalid_categories(self):
        for key, value in [("primary_logic", ["地理", "编年"]), ("primary_logic", "混合型"),
                           ("forms", ["ISOTYPE"]), ("forms", ["比较型", "比较型"]),
                           ("accessed", "2026-02-30")]:
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                check.validate_data(self.schema, {**self.data, key: value})

    def test_review_evidence(self):
        self.data["status"] = "已复核"
        with self.assertRaises(ValueError):
            check.validate_data(self.schema, self.data)
        self.data["review"] = dict(reviewer="test", date="2026-12-18", evidence="test")
        check.validate_data(self.schema, self.data)
        self.data["status"] = "已验证"
        with self.assertRaises(ValueError):
            check.validate_data(self.schema, self.data)

    def test_create_without_overwriting(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ["case.schema.json", "案例分析报告模板.md"]:
                shutil.copyfile(CASES / name, root / name)
            for number, form in enumerate(["时间轴型", "文字列表型"], 1):
                path = create_case(root, "测试 / 样例", "编年", form, "https://example.org", "2026-01-01")
                case = check.check_case(path, self.schema)
                self.assertEqual(case["id"], f"CASE-{number:04d}")
                self.assertIn(case["id"], (path / "README.md").read_text(encoding="utf-8"))
            self.assertFalse(list(check.broken_links(root)))

    def test_csv_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.csv"
            for bad in ["a,b\n1,x\n1,y", "a,b\n,x", "a,b\n1", "a,a\n1,x", "a,b\n"]:
                path.write_text(bad, encoding="utf-8")
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    check.check_csv(path, ["a"])

    def test_links_in_tables_and_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "x.md").write_text(
                "| A |\n|---|\n| [有效](x.md) [大小写](X.md) |\n\n"
                "![缺失](path.png)\n\n`[示范](test)`\n", encoding="utf-8")
            self.assertEqual(len(list(check.broken_links(root))), 2)

    def test_style_schema_and_references(self):
        schema = check.validator(check.STYLE / "schemas/style-profile-master.schema.json")
        profile = check.read_json(check.STYLE / "templates/style-profile-master.template.json")
        check.check_profile(profile, schema)
        with self.assertRaises(ValueError):
            check.check_profile({**profile, "typo": True}, schema)
        profile["style_identity"]["core_gene"][0]["evidence_ids"] = ["MISSING"]
        with self.assertRaisesRegex(ValueError, "MISSING"):
            check.check_profile(profile, schema)


class PublishedExamples(unittest.TestCase):
    def test_quarter_discrepancy_is_preserved(self):
        values = {(r["site"], r["period"]): int(r["visitors_thousands"])
                  for r in rows(FIRST / "visitors.csv")}
        self.assertEqual(len(values), 12)
        self.assertEqual(values["3", "2025-Q1"], 308)
        derived = rows(FIRST / "totals.csv")
        self.assertEqual({r["site"] for r in derived}, {"1", "2", "3"})
        for row in derived:
            site = row["site"]
            total = sum(values[site, f"2025-0{m}"] for m in (1, 2, 3))
            diff = total - values[site, "2025-Q1"]
            self.assertEqual(total, int(row["sum_months_thousands"]))
            self.assertEqual(diff, int(row["difference_thousands"]))
            self.assertEqual(diff, 9 if site == "3" else 0)

    def test_age_groups_and_chart(self):
        data = rows(SECOND / "hours.csv")
        self.assertEqual(len(data), 11)
        age = {r["group"]: Decimal(r["hours_per_day"]) for r in data if r["dimension"] == "age"}
        self.assertEqual(len(age), 8)
        self.assertEqual(max(age, key=age.get), "75+")
        self.assertEqual(min(age, key=age.get), "35-44")
        self.assertEqual(max(age.values()) - min(age.values()), Decimal("3.76"))
        report = (PROJECT / "README.md").read_text(encoding="utf-8")
        for group, value in age.items():
            label = group.replace("-", "–").replace("+", " 及以上")
            self.assertIn(f"| {label} | {value:.2f} |", report)
        subprocess.run([sys.executable, str(PROJECT / "render.py"), "--check"], check=True)


if __name__ == "__main__":
    unittest.main()
