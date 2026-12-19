#!/usr/bin/env python3
"""按个人档案 + rules/screening.yaml 生成一份可执行的年度计划（markdown）。

用法：
    python3 scripts/plan.py profiles/example.yml
    python3 scripts/plan.py profiles/example.yml -o plan.md
"""
import argparse
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

# 建议排期（月份）。一年内多次的项按季度分散，避免同月叠加。
SCHEDULE = {
    "r-bp-baseline": [1, 4, 7, 10],
    "r-metabolic-panel": [3],
    "r-lipid-selfmeter": [5, 8, 11],
    "r-uric-acid": [3, 9],
    "r-fit": [4],
    "r-hp-screen": [6],
    "r-hpv-self": [5],
    "r-urine-dip": [1, 4, 7, 10],
    "r-rhythm-watch": list(range(1, 13)),
    "r-body-trend": list(range(1, 13)),
    "h-ldct": [11],
    "h-colonoscopy": [11],
    "h-liver-us": [3, 9],
}

MONTH_NAME = {i: f"{i}月" for i in range(1, 13)}


def applies(rule_when, profile):
    if not rule_when:
        return False
    age = profile.get("age")
    if "age_min" in rule_when and (age is None or age < rule_when["age_min"]):
        return False
    if "age_max" in rule_when and (age is None or age > rule_when["age_max"]):
        return False
    sex = rule_when.get("sex")
    if sex and profile.get("sex") != sex:
        return False
    has_any = rule_when.get("has_any")
    if has_any:
        flags = set(profile.get("flags") or [])
        if not flags & set(has_any):
            return False
    return True


def load():
    rules = yaml.safe_load((ROOT / "rules" / "screening.yaml").read_text(encoding="utf-8"))
    chronic_path = ROOT / "rules" / "chronic.yaml"
    chronic = yaml.safe_load(chronic_path.read_text(encoding="utf-8")) if chronic_path.exists() else {}
    devices = {}
    import csv
    for name in ("devices.csv", "kits.csv"):
        with (ROOT / "data" / name).open(newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                devices[row["id"]] = row
    return rules, chronic, devices


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("profile")
    ap.add_argument("-o", "--out", default="-")
    args = ap.parse_args()

    profile = yaml.safe_load(Path(args.profile).read_text(encoding="utf-8"))["subject"]
    rules, chronic, items = load()

    home = [r for r in rules["rules"] if applies(r.get("when"), profile)]
    hosp = [r for r in rules["hospital_only"] if applies(r.get("when"), profile)]
    home.sort(key=lambda r: r["priority"])
    hosp.sort(key=lambda r: r["priority"])
    dx = set(profile.get("conditions") or [])
    chronic_rules = sorted(
        [r for r in chronic.get("rules", []) if r.get("condition") in dx],
        key=lambda r: r["priority"])

    L = []
    L.append(f"# 年度筛查计划：{profile.get('label', '未命名')}")
    L.append("")
    L.append(f"- 年龄：{profile.get('age')}｜性别：{profile.get('sex')}")
    L.append(f"- 个人标记：{', '.join(profile.get('flags') or []) or '无'}")
    L.append(f"- 适用居家项目：{len(home)} 项｜必须去医院：{len(hosp)} 项｜慢性病监控：{len(chronic_rules)} 项")
    L.append("- 本文件由 `scripts/plan.py` 生成，规则来自 `rules/screening.yaml`，不是诊断建议。")
    L.append("")

    L.append("## 月份排期")
    L.append("")
    L.append("| 月份 | 项目 | 频率 |")
    L.append("| --- | --- | --- |")
    by_month = {m: [] for m in range(1, 13)}
    daily, yearly = [], []
    for r in home + hosp:
        months = SCHEDULE.get(r["id"], [3])
        if len(months) >= 12:
            daily.append(r["title"])
            continue
        if len(months) == 1:
            yearly.append(r["title"])
        for m in months:
            by_month[m].append(r["title"])
    for m in range(1, 13):
        if by_month[m]:
            L.append(f"| {MONTH_NAME[m]} | {'；'.join(by_month[m])} | — |")
    L.append("")
    if daily:
        L.append(f"**全年日常**：{'；'.join(daily)}")
        L.append("")
    if yearly:
        L.append(f"**一次性或年度**：{'；'.join(yearly)}")
        L.append("")

    L.append("## 居家项目与判读阈值")
    L.append("")
    for r in home:
        dev = items.get(r.get("device", ""), {})
        L.append(f"### {r['priority']}. {r['title']}（{r['tier']} 级）")
        L.append("")
        L.append(f"- 怎么做：{r['do']}")
        if dev:
            L.append(f"- 用什么：{dev['name_cn']}（价格带 {dev['price_band_cny']} 元，"
                     f"价格已核：{'是' if dev.get('price_verified') == 'true' else '否'}）")
        th = r.get("threshold") or {}
        if th:
            L.append(f"- 正常：{th.get('normal')}")
            L.append(f"- 异常：{th.get('abnormal')}")
        L.append(f"- 频率：{r['cadence']}")
        L.append(f"- 何时升级：{r['escalate_if']}")
        if r.get("note"):
            L.append(f"- 注意：{r['note']}")
        L.append(f"- 依据：{r['evidence'] or '无（见 note）'}")
        L.append("")

    if chronic_rules:
        L.append("## 慢性病日常监控")
        L.append("")
        L.append("| 频率 | 监控项 | 正常 | 预警 | 预警后动作 |")
        L.append("| --- | --- | --- | --- | --- |")
        for r in chronic_rules:
            th = r.get("threshold") or {}
            L.append(f"| {r['cadence']} | {r['title']} | {th.get('normal','')} | "
                     f"{th.get('warn','')} | {r.get('action','')} |")
        L.append("")
        for r in chronic_rules:
            th = r.get("threshold") or {}
            L.append(f"- **{r['title']}**：{r['do']}。急诊指征：{th.get('emergency','—')}")
            if r.get("note"):
                L.append(f"  - 注意：{r['note']}")
        L.append("")

    if hosp:
        L.append("## 必须去医院的部分")
        L.append("")
        for r in hosp:
            L.append(f"- **{r['title']}**（{r['cadence']}）：{r['do']}。不可居家原因：{r['why_not_home']}")
        L.append("")

    L.append("## 主动剔除")
    L.append("")
    for x in rules.get("excluded", []):
        L.append(f"- {x['item']}：{x['reason']}")
    L.append("")

    L.append("## 停止自测、直接就医的信号")
    L.append("")
    for s in rules.get("stop_rules", []):
        L.append(f"- {s}")
    L.append("")

    L.append("---")
    L.append("")
    L.append("价格带为量级区间，除标注“价格已核”外均未逐项核价；下单前以电商实时页面为准。")
    L.append("所有阈值来自本仓 `data/` 中列出的原始来源，日期见各表 `captured_at`。")

    text = "\n".join(L) + "\n"
    if args.out == "-":
        sys.stdout.write(text)
    else:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"已写入 {args.out}（{len(text)} 字节）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
