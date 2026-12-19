#!/usr/bin/env python3
"""校验 data/ 下所有 CSV 的结构与取值。

规则来源：repo-agent-playbook policy/data-index.md
- 每张表必须有 id，且全表唯一
- 分级列只允许离散值
- 有链接的列必须能被机器识别（列名 url 或以 _url 结尾）
- 来源为空时必须写明原因，不允许留空后当作已核实
任何 error 都会让进程以非 0 退出，CI 不使用 `|| true`。
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

TIERS = {"A", "B", "C"}
EVIDENCE = {
    "official-guideline", "official-statistics", "consensus", "guideline",
    "primary-study", "meta-analysis", "review", "secondary-analysis",
    "secondary-report", "manufacturer-ifu", "manufacturer-page",
    "verified", "unverified",
}
PRICE_BANDS = {"<20", "20-50", "50-150", "150-500", "500-1500", ">1500"}
BOOLS = {"true", "false"}
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# 每张表必须出现的列
REQUIRED = {
    "kits.csv": ["id", "name_cn", "analyte", "price_band_cny", "price_verified",
                 "accuracy_tier", "evidence_level", "source_url", "captured_at", "note"],
    "devices.csv": ["id", "name_cn", "measures", "price_band_cny", "price_verified",
                    "accuracy_tier", "evidence_level", "source_url", "captured_at", "note"],
    "analytes.csv": ["id", "category", "hospital_method", "home_option",
                     "coverage", "gap_reason", "source_url", "note"],
    "risk_denominators.csv": ["id", "metric", "value", "unit", "period",
                              "source_url", "source_kind", "note"],
    "cancer-early.csv": ["id", "cancer_cn", "home_early_path", "home_tier",
                         "institutional_path", "source_url", "captured_at", "note"],
    "chronic-monitor.csv": ["id", "condition_cn", "home_signal", "home_tools",
                            "warn_threshold", "action", "tier", "hospital_marker",
                            "evidence_url", "captured_at", "note"],
    # 生成物，由 check_links.py 写出，没有 id 列
    "links.csv": ["url", "status_code", "result", "checked_at"],
}

LINK_RESULTS = {"ok", "warn", "fail", "unknown"}

errors, warnings = [], []


def err(table, rid, msg):
    errors.append(f"[{table}:{rid}] {msg}")


def warn(table, rid, msg):
    warnings.append(f"[{table}:{rid}] {msg}")


def check_rows(name, rows, cols):
    if name == "links.csv":
        for i, r in enumerate(rows, start=2):
            if r.get("result") not in LINK_RESULTS:
                err(name, f"line{i}", f"result 只允许 ok/warn/fail/unknown，实际 {r.get('result')!r}")
            if not (r.get("url") or "").startswith(("http://", "https://")):
                err(name, f"line{i}", "url 缺失或不是 http(s)")
        return
    seen = set()
    for i, r in enumerate(rows, start=2):
        rid = r.get("id", "")
        if not rid:
            err(name, f"line{i}", "缺少 id")
            continue
        if not ID_RE.match(rid):
            err(name, rid, "id 只允许小写字母、数字、连字符")
        if rid in seen:
            err(name, rid, "id 重复")
        seen.add(rid)

        tier = r.get("accuracy_tier") or r.get("coverage") or r.get("home_tier")
        if tier is not None and tier not in TIERS:
            err(name, rid, f"分级列只允许 A/B/C，实际 {tier!r}")

        ev = r.get("evidence_level") or r.get("source_kind")
        if ev and ev not in EVIDENCE:
            err(name, rid, f"evidence_level 不在枚举内：{ev!r}")

        pv = r.get("price_verified")
        if pv is not None and pv not in BOOLS:
            err(name, rid, f"price_verified 只允许 true/false，实际 {pv!r}")

        pb = r.get("price_band_cny")
        if pb is not None and pb not in PRICE_BANDS:
            err(name, rid, f"price_band_cny 不在枚举内：{pb!r}")

        cap = r.get("captured_at")
        if cap and not DATE_RE.match(cap):
            err(name, rid, f"captured_at 需 YYYY-MM-DD，实际 {cap!r}")

        for col in cols:
            if col == "url" or col.endswith("_url"):
                u = (r.get(col) or "").strip()
                if u and not u.startswith(("http://", "https://")):
                    err(name, rid, f"{col} 不是 http(s) 链接：{u[:60]}")
                if not u:
                    note = (r.get("note") or "")
                    if not any(k in note for k in ("留空", "未找到", "待补", "无官方", "不猜")):
                        err(name, rid, f"{col} 为空且 note 未说明原因")
                    else:
                        warn(name, rid, f"{col} 为空（note 已说明原因）")

        if r.get("price_verified") == "true" and not (r.get("price_note") or "").strip():
            err(name, rid, "price_verified=true 必须在 price_note 写出处与抓取日期")


def main():
    if not DATA.is_dir():
        print("找不到 data/ 目录", file=sys.stderr)
        return 1

    tables = {}
    for path in sorted(DATA.glob("*.csv")):
        with path.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            cols = reader.fieldnames or []
        tables[path.name] = rows
        need = REQUIRED.get(path.name, ["id"])
        if path.name == "links.csv" and not rows:
            continue
        missing = [c for c in need if c not in cols]
        if missing:
            err(path.name, "-", f"缺少必需列：{missing}")
        check_rows(path.name, rows, cols)
        if not rows:
            err(path.name, "-", "表为空")

    # 跨表外键：rules/screening.yaml 里引用的 device 必须存在于 devices.csv
    rules_path = ROOT / "rules" / "screening.yaml"
    if rules_path.exists():
        import yaml
        rules = yaml.safe_load(rules_path.read_text(encoding="utf-8"))
        dev_ids = {r["id"] for r in tables.get("devices.csv", [])}
        kit_ids = {r["id"] for r in tables.get("kits.csv", [])}
        for rule in rules.get("rules", []):
            d = rule.get("device")
            if d and d not in dev_ids | kit_ids:
                err("screening.yaml", rule.get("id", "?"), f"device/kit 引用不存在：{d}")

    for w in warnings:
        print("WARN " + w)
    for e in errors:
        print("FAIL " + e)

    total_rows = sum(len(v) for v in tables.values())
    if errors:
        print(f"\n{len(errors)} 个错误，{len(warnings)} 个警告，共 {total_rows} 行")
        return 1
    print(f"\nOK：{len(tables)} 张表、{total_rows} 行、{len(warnings)} 个警告")
    return 0


if __name__ == "__main__":
    sys.exit(main())
