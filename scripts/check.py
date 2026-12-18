"""检查知识库，可选从 case.json 重建案例索引。Python 3.10+。"""
import argparse
import csv
import json
import posixpath
import re
from collections import Counter
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

from jsonschema import Draft202012Validator, FormatChecker
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "02-信息图形类型案例"
STYLE = ROOT / "03-通用视觉风格分析与克隆系统"
INDEX = CASES / "案例索引.md"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def validator(path):
    schema = read_json(path)
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def form_dir(form):
    # 沿用已有的文字列表型目录名。
    return ("文字型列表型" if form == "文字列表型" else form) + "信息图形"


def check_csv(path, key):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        header = next(rows, [])
        if not header or any(not c.strip() for c in header) or len(set(header)) != len(header):
            raise ValueError(f"{path.name} 表头空白或重复")
        if not set(key) <= set(header):
            raise ValueError(f"{path.name} 缺少主键列 {key}")
        indexes = [header.index(k) for k in key]
        seen = set()
        for row in rows:
            if len(row) != len(header):
                raise ValueError(f"{path.name}:{rows.line_num} 列数不符")
            identity = tuple(row[i].strip() for i in indexes)
            if not all(identity) or identity in seen:
                raise ValueError(f"{path.name}:{rows.line_num} 主键空白或重复 {identity}")
            seen.add(identity)
        if not seen:
            raise ValueError(f"{path.name} 只有表头")


def validate_data(schema, data):
    errors = [f"{err.json_path} {err.message}" for err in schema.iter_errors(data)]
    if errors:
        raise ValueError(" / ".join(errors))


def check_source(url):
    src = urlsplit(url)
    if not src.hostname or src.username is not None or re.search(r"\s", url):
        raise ValueError("请提供作品公开网址")


def check_case(folder, schema):
    data = read_json(folder / "case.json")
    validate_data(schema, data)
    if not folder.name.startswith(data["id"] + "-") or folder.parent.name != form_dir(data["forms"][0]):
        raise ValueError("目录与案例 ID 或首个形式标签不一致")
    if not (folder / "README.md").read_text(encoding="utf-8").strip():
        raise ValueError("案例报告为空")
    check_source(data["source_url"])
    tables = {p.name for p in folder.glob("*.csv")}
    listed = [t["file"] for t in data["datasets"]]
    if set(listed) != tables or len(listed) != len(tables):
        raise ValueError("datasets 与同目录 CSV 文件未一一对应")
    for table in data["datasets"]:
        check_csv(folder / table["file"], table["key"])
    return data


def check_profile(profile, schema):
    validate_data(schema, profile)
    groups = list(profile["controls"].values()) + profile["extensions"]
    rules = [rule for group in groups for rule in group["rules"]]
    genes = profile["style_identity"]["core_gene"]
    anchors = profile["consistency_anchors"]
    for items in [profile["references"], profile["evidence_notes"], genes, anchors,
                  profile["extensions"], rules]:
        counts = Counter(item["id"] for item in items)
        if duplicate := [k for k, n in counts.items() if n > 1]:
            raise ValueError(f"重复 ID {duplicate}")
    evidence = {item["id"] for item in profile["evidence_notes"]}
    for item in genes + rules + profile["extensions"]:
        if missing := set(item["evidence_ids"]) - evidence:
            raise ValueError(f"{item['id']} 引用了不存在的证据 {sorted(missing)}")
    rule_ids = {r["id"] for r in rules}
    for item in rules + anchors:
        refs = item.get("rule_ids", []) + item.get("depends_on", []) + item.get("excludes", [])
        if missing := set(refs) - rule_ids:
            raise ValueError(f"{item['id']} 引用了不存在的规则 {sorted(missing)}")


def cell(value):
    return re.sub(r"([\\`*_{}\[\]<>|])", r"\\\1", " ".join(value.split()))


def link_path(path):
    # 保留中文路径可读性，仅转义可能打断 Markdown 链接的字符。
    return re.sub(r"[^\w./-]", lambda match: quote(match[0], safe=""), path)


def make_index(records, logics):
    lines = ["# 案例索引", "",
             "按主类查找，或在本页搜索形式、方法和编号。每件作品只建一份报告。",
             "状态与链接来自各案的 `case.json`。[录入规范](./案例录入与知识回写规范.md) · [标签表](./表现形式速查.md)",
             "", "| 主类 | 案例 | 形式（主项在前） | 方法 | 状态 | 数据 |",
             "|---|---|---|---|---|---|"]
    for logic in logics:
        group = [(path, data) for path, data in records if data["primary_logic"] == logic]
        if not group:
            lines.append(f"| {logic} | 暂无 | — | — | — | — |")
        for path, data in sorted(group, key=lambda pair: pair[1]["id"]):
            base = "./" + link_path(path)
            report = f"[{data['id']} · {cell(data['title'])}]({base}/README.md)"
            tables = [f"[{t['level']}]({base}/{link_path(t['file'])})" for t in data["datasets"]]
            tags = "、".join(data["forms"])
            methods = cell("、".join(data["methods"])) or "—"
            status = f"[{data['status']}]({base}/case.json)"
            lines.append(f"| {logic} | {report} | {tags} | {methods} | {status} | {' · '.join(tables) or '—'} |")
    lines += ["", "## 待核验事项", ""]
    issues = [f"- {data['id']} · {cell(issue)}"
              for _, data in sorted(records) for issue in data["open_issues"]]
    return "\n".join(lines + (issues or ["暂无登记事项。"])) + "\n"


def broken_links(root):
    # 比对原始路径字符串，在 Windows 上也能发现大小写错误。
    paths = {p.relative_to(root).as_posix() for p in root.rglob("*")
             if all(not part.startswith(".") for part in p.relative_to(root).parts)}
    md = MarkdownIt().enable("table")
    for name in sorted(paths):
        if not name.endswith(".md"):
            continue
        for token in md.parse((root / name).read_text(encoding="utf-8-sig")):
            for child in token.children or []:
                if child.type not in {"link_open", "image"}:
                    continue
                url = urlsplit(child.attrGet("href") or child.attrGet("src") or "")
                if url.scheme or url.netloc or not url.path:
                    continue
                target = unquote(url.path)
                rel = posixpath.normpath(posixpath.join(posixpath.dirname(name), target))
                if rel != "." and rel not in paths:
                    yield f"{name}:{token.map[0]+1} 找不到 {target}"


def duplicate_ids(records):
    counts = Counter(d["id"] for _, d in records)
    return [key for key, n in counts.items() if n > 1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-index", action="store_true", help="重新生成案例索引")
    args = parser.parse_args()
    cases = validator(CASES / "case.schema.json")
    styles = validator(STYLE / "schemas/style-profile-master.schema.json")
    records, errors = [], []
    folders = {p for p in CASES.rglob("CASE-*") if p.is_dir()}
    folders.update(p.parent for p in CASES.rglob("case.json"))
    for folder in sorted(folders):
        try:
            if len(folder.relative_to(CASES).parts) != 2:
                raise ValueError("应使用 02/形式目录/CASE-编号-短标题/")
            records.append((folder.relative_to(CASES).as_posix(), check_case(folder, cases)))
        except (ValueError, OSError, csv.Error) as exc:
            errors.append(f"{folder.name} {exc}")
    for key in duplicate_ids(records):
        errors.append(f"跨目录重复案例 ID {key}")

    if not errors:
        index = make_index(records, cases.schema["properties"]["primary_logic"]["enum"])
        if args.write_index:
            INDEX.write_text(index, encoding="utf-8", newline="\n")
        elif not INDEX.exists() or INDEX.read_text(encoding="utf-8") != index:
            errors.append("索引需要同步，请运行 python scripts/check.py --write-index")

    master = STYLE / "templates/style-profile-master.template.json"
    profiles = [master, *STYLE.rglob("profile.json")]
    for path in profiles:
        try:
            check_profile(read_json(path), styles)
        except (ValueError, OSError) as exc:
            errors.append(f"{path.relative_to(ROOT)} {exc}")
    for path in (STYLE / "templates").glob("*.json"):
        try:
            read_json(path)
        except ValueError as exc:
            errors.append(f"{path.name} {exc}")

    errors.extend(broken_links(ROOT))
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"检查通过：{len(records)} 个案例，{sum(len(d['datasets']) for _, d in records)} 份数据表，"
          f"{len(profiles)} 份风格主档案（含模板），索引及 Markdown 相对路径。")


if __name__ == "__main__":
    main()
