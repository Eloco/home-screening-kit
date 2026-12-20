#!/usr/bin/env python3
"""校验多语言覆盖率。

规则：
- 标题类字段（名称、类别、癌种、规则标题）**必须**有译文，缺失即失败。
- 说明类字段（analyte、measures、home_option）为建议项，缺失只报 warn。
- 长 note 不要求翻译，避免为了凑覆盖率而牺牲准确度。
- i18n/en.yml 中多余的键（对应数据里已不存在的记录）也报出来，防止翻译文件腐化。
"""
import csv
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
I18N = ROOT / "i18n"

# (表名, i18n 路径段, 输出字段, 源字段, 是否必填)
FIELD_MAP = [
    ("kits.csv", "kits", "name", "name_cn", True),
    ("kits.csv", "kits", "analyte", "analyte", False),
    ("devices.csv", "devices", "name", "name_cn", True),
    ("devices.csv", "devices", "measures", "measures", True),
    ("analytes.csv", "analytes", "category", "category", True),
    ("analytes.csv", "analytes", "home_option", "home_option", False),
    ("cancer-early.csv", "cancer_early", "cancer", "cancer_cn", True),
    ("cancer-early.csv", "cancer_early", "home_early_path", "home_early_path", True),
    ("cancer-early.csv", "cancer_early", "institutional_path", "institutional_path", True),
    ("chronic-monitor.csv", "chronic", "condition", "condition_cn", True),
    ("chronic-monitor.csv", "chronic", "home_signal", "home_signal", True),
    ("chronic-monitor.csv", "chronic", "warn_threshold", "warn_threshold", True),
]


def load_rows(name):
    p = DATA / name
    if not p.exists():
        return []
    with p.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    locales = sorted(p.stem for p in I18N.glob("*.yml"))
    if not locales:
        print("i18n/ 下没有任何语言文件", file=sys.stderr)
        return 1

    errors, warns = [], []
    exit_code = 0

    for loc in locales:
        trans = yaml.safe_load((I18N / f"{loc}.yml").read_text(encoding="utf-8")) or {}
        req_hit = req_total = opt_hit = opt_total = 0

        for table, section, out_key, src_key, required in FIELD_MAP:
            rows = load_rows(table)
            block = trans.get(section) or {}
            for row in rows:
                rid = row.get("id")
                if not rid:
                    continue
                # 空的中文字段不要求翻译（例如某些癌种无人群筛查手段）
                if not (row.get(src_key) or "").strip():
                    continue
                val = ((block.get(rid) or {}).get(out_key) or "").strip()
                if required:
                    req_total += 1
                    if val:
                        req_hit += 1
                    else:
                        errors.append(f"[{loc}] 缺少必填译文 {section}.{rid}.{out_key}")
                else:
                    opt_total += 1
                    if val:
                        opt_hit += 1
                    else:
                        warns.append(f"[{loc}] 缺少建议译文 {section}.{rid}.{out_key}")

        # 规则标题
        rules = yaml.safe_load((ROOT / "rules" / "screening.yaml").read_text(encoding="utf-8"))
        chronic_path = ROOT / "rules" / "chronic.yaml"
        chronic = yaml.safe_load(chronic_path.read_text(encoding="utf-8")) if chronic_path.exists() else {}
        checks = [("rules", rules.get("rules", [])),
                  ("hospital_only", rules.get("hospital_only", [])),
                  ("chronic_rules", chronic.get("rules", []))]
        for section, rule_list in checks:
            for rule in rule_list:
                req_total += 1
                val = ((trans.get(section) or {}).get(rule["id"]) or {}).get("title", "").strip()
                if val:
                    req_hit += 1
                else:
                    errors.append(f"[{loc}] 缺少必填译文 {section}.{rule['id']}.title")

        # 多余键检查
        known = {s: set() for _, s, _, _, _ in FIELD_MAP}
        for table, section, _, _, _ in FIELD_MAP:
            known[section] |= {r.get("id") for r in load_rows(table) if r.get("id")}
        for section, block in trans.items():
            if isinstance(block, dict) and section in known:
                for rid in block:
                    if rid not in known[section]:
                        warns.append(f"[{loc}] 多余键 {section}.{rid}（数据中已无此记录）")

        req_pct = 100.0 * req_hit / req_total if req_total else 0.0
        opt_pct = 100.0 * opt_hit / opt_total if opt_total else 0.0
        print(f"{loc}: 必填 {req_hit}/{req_total}（{req_pct:.0f}%），建议 {opt_hit}/{opt_total}（{opt_pct:.0f}%）")
        if req_hit < req_total:
            exit_code = 1

    for w in warns:
        print("WARN " + w)
    for e in errors:
        print("FAIL " + e)
    print(f"\n{len(errors)} 个必填缺失，{len(warns)} 个提示")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
