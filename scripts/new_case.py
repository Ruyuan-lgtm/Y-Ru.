"""根据报告模板建立一份草案，不改动已存在的案例。"""
import argparse
import json
import re
from datetime import date

from check import CASES, check_source, form_dir, validate_data, validator


def create_case(root, title, logic, form, url, accessed):
    title = " ".join(title.split())
    slug = re.sub(r"[^\w-]+", "-", title).strip("-")[:32]
    if not slug:
        raise ValueError("标题需要包含文字或数字")
    used = [int(m[1]) for p in root.rglob("CASE-*") if p.is_dir()
            if (m := re.match(r"CASE-(\d+)-", p.name))]
    case_id = f"CASE-{max(used, default=0)+1:04d}"
    data = {
        "id": case_id, "title": title, "primary_logic": logic,
        "forms": [form], "methods": [], "status": "草案",
        "source_url": url, "accessed": accessed, "archive": "仅外链",
        "open_issues": ["待补充分析并复核来源、判型和证据"], "datasets": [],
    }
    validate_data(validator(root / "case.schema.json"), data)
    check_source(url)
    report = (root / "案例分析报告模板.md").read_text(encoding="utf-8")
    report = report.replace("# 信息图形案例分析报告", f"# {case_id} · {title}", 1)
    folder = root / form_dir(form) / f"{case_id}-{slug}"
    folder.mkdir(parents=True, exist_ok=False)
    (folder / "case.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (folder / "README.md").write_text(report, encoding="utf-8", newline="\n")
    return folder


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("title", help="作品短标题")
    parser.add_argument("logic", help="五类主逻辑之一")
    parser.add_argument("form", help="表现形式速查表中的一个标签")
    parser.add_argument("url", help="原始作品的公开网址")
    parser.add_argument("--accessed", default=date.today().isoformat(), help="访问日期，默认今天")
    args = parser.parse_args()
    try:
        folder = create_case(CASES, args.title, args.logic, args.form, args.url, args.accessed)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(f"已建草案 {folder}\n补全报告和 case.json 后运行 python scripts/check.py --write-index")
