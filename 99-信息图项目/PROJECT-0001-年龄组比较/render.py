"""用 CASE-0002 的八个年龄组重建 SVG。仅需 Python 标准库。"""
import argparse
import csv
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = (HERE.parents[1] / "02-信息图形类型案例" / "单一图表型信息图形"
          / "CASE-0002-休闲与运动" / "hours.csv")
OUTPUT = HERE / "age.svg"
AGES = ("15-19", "20-24", "25-34", "35-44", "45-54", "55-64", "65-74", "75+")


def load_hours():
    with SOURCE.open(encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["dimension"] == "age"]
    values = {r["group"]: Decimal(r["hours_per_day"]) for r in rows}
    if len(rows) != len(AGES) or set(values) != set(AGES):
        raise ValueError("年龄组重复或缺失，请检查来源")
    if any(not v.is_finite() or not 0 <= v <= 8 or v != round(v, 2) for v in values.values()):
        raise ValueError("超出刻度或精度，请复核数据和版式")
    return values


def render(values):
    high = max(values, key=values.get)
    low = min(values, key=values.get)
    if any(list(values.values()).count(values[k]) > 1 for k in (high, low)):
        raise ValueError("极值并列，请调整标题")
    gap = values[high] - values[low]
    labels = {k: k.replace("-", "–").replace("+", " 岁及以上") for k in AGES}
    title = f"日均休闲与运动时间，年龄组间最多相差 {gap:.2f} 小时"
    desc = "2024 年美国各年龄组的日均小时数。" + "，".join(
        f"{labels[k]}：{values[k]:.2f}" for k in AGES)
    svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="960" height="790"
  viewBox="0 0 960 790" role="img" aria-labelledby="title desc">
  <title id="title">{title}</title>
  <desc id="desc">{desc}。</desc>
  <rect width="960" height="790" fill="#f9f8f3"/>
  <g font-family="Microsoft YaHei, PingFang SC, Noto Sans CJK SC, sans-serif" fill="#152f3b">
    <path d="M48 45h35" stroke="#b94927" stroke-width="6"/>
    <text x="96" y="51" font-size="18" font-weight="bold">美国时间利用调查　/　2024</text>
    <text x="48" y="112" font-size="36" font-weight="bold">{title}</text>
    <text x="48" y="156" font-size="21">各年龄组在同一年的均值，不能据此推断个人随年龄增长的变化。</text>
    <text x="48" y="218" font-size="18">年龄（岁）</text>
    <text x="912" y="218" font-size="18" text-anchor="end">小时 / 日</text>"""]
    for hour in range(0, 9, 2):
        x = 192 + 78 * hour
        color = "#7d9299" if hour == 0 else "#d0d9da"
        svg.append(f'    <path d="M{x} 234V659" stroke="{color}"/>')
        svg.append(f'    <text x="{x}" y="218" font-size="18" text-anchor="middle">{hour}</text>')
    for i, key in enumerate(AGES):
        y = 256 + 54 * i
        v = values[key]
        width = v * 78
        color = "#ae421f" if key in (high, low) else "#246977"
        marker = " 最多" if key == high else " 最少" if key == low else ""
        svg.append(f"""    <g transform="translate(0 {y})" font-size="20">
      <text x="48" y="7">{labels[key]}</text>
      <rect x="192" y="-13" width="{width:.2f}" height="26" fill="{color}"/>
      <rect x="{198 + width:.2f}" y="-13" width="{108 if marker else 58}" height="26" fill="#f9f8f3"/>
      <text x="{204 + width:.2f}" y="7" fill="{color}" font-weight="bold">{v:.2f}{marker}</text>
    </g>""")
    svg.append("""    <path d="M48 690H912" stroke="#bdcbce"/>
    <g font-size="17" fill="#405c65">
      <text x="48" y="728">来源　美国劳工统计局（BLS），The Economics Daily，2025 年 9 月 15 日</text>
      <text x="48" y="758">口径　仅取年龄组，按原表两位小数计算差值。数字使用十进制小时。</text>
    </g>
  </g>
</svg>""")
    return "\n".join(svg) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="仅检查成图是否与数据一致")
    args = parser.parse_args()
    result = render(load_hours())
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text(encoding="utf-8") != result:
            raise SystemExit("age.svg 与数据或脚本不一致，请重绘后检查")
    else:
        OUTPUT.write_text(result, encoding="utf-8", newline="\n")
