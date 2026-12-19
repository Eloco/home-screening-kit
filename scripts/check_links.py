#!/usr/bin/env python3
"""巡检 data/ 所有链接列，结果写回 data/links.csv。

按 repo-agent-playbook policy/data-index.md 的口径分四档：
  ok       200–299
  warn     401/403/405/406/429/999 等反爬或需登录（不判定为死链）
  fail     404/410 等明确不存在
  unknown  超时、DNS、SSL、连接重置（多为本地网络或代理问题，先复核再下结论）

默认永远以 0 退出（结果入仓供人看）；加 --strict 才在出现 fail 时返回 1。
"""
import argparse
import csv
import datetime as dt
import socket
import ssl
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) home-screening-kit link-check"
WARN_CODES = {401, 403, 405, 406, 407, 409, 429, 451, 500, 502, 503, 504, 999}


def classify(code):
    if 200 <= code < 300:
        return "ok"
    if code in WARN_CODES:
        return "warn"
    if code in (404, 410):
        return "fail"
    return "warn"


def check(url):
    for method, tmo in (("HEAD", 8), ("GET", 12)):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=tmo) as r:
                return r.status, classify(r.status), ""
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (400, 403, 405, 406):
                continue
            return e.code, classify(e.code), e.reason or ""
        except urllib.error.URLError as e:
            reason = str(e.reason)
            if method == "HEAD":
                continue
            if isinstance(e.reason, (socket.timeout, ssl.SSLError)):
                return "", "unknown", reason[:120]
            return "", "unknown", reason[:120]
        except Exception as e:  # noqa: BLE001
            return "", "unknown", f"{type(e).__name__}: {e}"[:120]
    return "", "unknown", "HEAD/GET 均失败"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true", help="出现 fail 时返回 1")
    ap.add_argument("--limit", type=int, default=0, help="只检查前 N 个链接（调试用）")
    args = ap.parse_args()

    urls = {}
    for path in sorted(DATA.glob("*.csv")):
        if path.name == "links.csv":
            continue
        with path.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                for col in reader.fieldnames or []:
                    if col == "url" or col.endswith("_url"):
                        u = (row.get(col) or "").strip()
                        if u.startswith(("http://", "https://")):
                            urls.setdefault(u, []).append(f"{path.stem}:{row.get('id', '?')}")

    items = sorted(urls.items())
    if args.limit:
        items = items[: args.limit]

    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out = []
    # 并发检查；逐个链接最坏 8s + 12s，串行会把全量巡检拖到十分钟以上
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = [(url, refs, pool.submit(check, url)) for url, refs in items]
        for url, refs, fut in futures:
            code, result, msg = fut.result()
            out.append({
                "url": url,
                "status_code": code,
                "result": result,
                "referenced_by": ";".join(refs)[:300],
                "checked_at": now,
                "error": msg,
            })
            print(f"{result:7} {str(code):>4} {url[:110]}")

    with (DATA / "links.csv").open("w", newline="", encoding="utf-8") as f:
        cw = csv.DictWriter(f, fieldnames=["url", "status_code", "result",
                                           "referenced_by", "checked_at", "error"])
        cw.writeheader()
        cw.writerows(out)

    counts = {}
    for o in out:
        counts[o["result"]] = counts.get(o["result"], 0) + 1
    print(f"\n{len(out)} 个链接：{counts}")
    if args.strict and counts.get("fail"):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
