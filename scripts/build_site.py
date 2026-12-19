#!/usr/bin/env python3
"""由 data/*.csv 与 rules/*.yaml 生成静态 wiki 站点到 site/。

用法：python3 scripts/build_site.py
站点由 Cloudflare Workers 静态资产托管（见 wrangler.jsonc）。
"""
from __future__ import annotations

import csv
import html
import shutil
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site"
UPDATED = date.today().isoformat()

NAV = [
    ("index.html", "总览", "为什么是这套东西", "Overview", "Why this exists"),
    ("logic.html", "逻辑链", "从死亡概率到试纸覆盖", "Logic chain", "From risk to strip"),
    ("check.html", "结果复盘", "填数 → 判定 → 追踪", "Review", "Enter, judge, track"),
    ("kits.html", "试纸与自采盒", "一次性，几十到几百元", "Test strips", "Single use"),
    ("devices.html", "可复用设备", "买一次，长期用", "Devices", "Buy once"),
    ("analytes.html", "指标覆盖度", "哪些能自测，哪些不能", "Coverage", "What home can reach"),
    ("cancer.html", "癌症早期覆盖", "12 个癌种的现实边界", "Cancer", "12 sites, honestly"),
    ("chronic.html", "慢性病监控", "13 个难治病的恶化前兆", "Chronic", "13 conditions"),
    ("rules.html", "判读规则", "阈值、停止信号、急诊指征", "Rules", "Thresholds"),
    ("evidence.html", "风险基数", "值不值得查的分母", "Denominators", "What is worth testing"),
    ("about.html", "关于与方法", "数据口径、局限、许可", "About", "Methods and limits"),
]


def read_csv(name: str) -> list[dict]:
    with (ROOT / "data" / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def esc(v) -> str:
    return html.escape(str(v or ""), quote=True)


def tier_badge(t: str) -> str:
    t = (t or "").strip().upper()
    cls = {"A": "tier-a", "B": "tier-b", "C": "tier-c"}.get(t, "tier-x")
    return f'<span class="tier {cls}">{esc(t or "—")}</span>'


def link(url: str, text: str = "来源") -> str:
    url = (url or "").strip()
    if not url:
        return '<span class="muted">—</span>'
    return f'<a class="src" href="{esc(url)}" target="_blank" rel="noopener">{esc(text)}</a>'


def table(headers: list[str], rows: list[list[str]], cls: str = "") -> str:
    th = "".join(f"<th>{h}</th>" for h in headers)
    trs = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'


CSS = """
:root{
  --ink:#16181d; --ink-2:#4a5058; --muted:#8b929c; --line:#e6e8ec;
  --bg:#fbfbfa; --panel:#fff; --accent:#1f5f4e; --accent-soft:#eaf3ef;
  --warn:#a8451f; --warn-soft:#fdf0e9;
  --mono:ui-monospace,SFMono-Regular,Menlo,monospace;
  --sans:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
  --serif:"Songti SC","Noto Serif SC",Georgia,serif;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;overflow-x:hidden;background:var(--bg);color:var(--ink);font:16px/1.75 var(--sans);
  -webkit-font-smoothing:antialiased}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
.layout{display:grid;grid-template-columns:264px minmax(0,1fr);min-height:100vh;
  max-width:1320px;margin:0 auto}
nav.side{border-right:1px solid var(--line);padding:28px 20px 40px;position:sticky;
  top:0;height:100vh;overflow-y:auto;background:var(--bg)}
nav.side .brand{font-family:var(--serif);font-size:19px;line-height:1.35;margin:0 0 4px}
nav.side .brand small{display:block;font-family:var(--sans);font-size:11.5px;
  letter-spacing:.14em;text-transform:uppercase;color:var(--muted);margin-top:8px}
nav.side ul{list-style:none;margin:26px 0 0;padding:0}
nav.side li{margin:0 0 2px}
nav.side li.lang{display:flex;flex-wrap:wrap;gap:2px 10px;padding:9px 10px 3px;font-size:12.5px}
nav.side li.lang a{display:inline;padding:0;color:var(--muted)}
nav.side li.lang a:hover{color:var(--accent);background:none}
nav.side a{display:block;padding:7px 10px;border-radius:7px;color:var(--ink-2);
  font-size:14.5px;line-height:1.4}
nav.side a span{display:block;font-size:11.5px;color:var(--muted);margin-top:2px}
nav.side a:hover{background:#f0f1f3;text-decoration:none}
nav.side a.on{background:var(--accent-soft);color:var(--accent);font-weight:600}
nav.side a.on span{color:var(--accent);opacity:.72}
.side-foot{margin-top:28px;padding-top:18px;border-top:1px solid var(--line);
  font-size:11.5px;color:var(--muted);line-height:1.7}
main{padding:44px 52px 96px;max-width:900px}
main.wide{max-width:1040px}
table.dense{font-size:12px}
table.dense th,table.dense td{padding:9px 10px}
table.dense th{white-space:normal;letter-spacing:.04em}
.crumb{font-size:12px;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);
  margin:0 0 14px}
h1{font-family:var(--serif);font-size:34px;line-height:1.28;margin:0 0 18px;
  letter-spacing:-.01em}
h2{font-family:var(--serif);font-size:22px;margin:52px 0 14px;padding-top:22px;
  border-top:1px solid var(--line)}
h2:first-of-type{border-top:0;padding-top:0;margin-top:36px}
h3{font-size:15px;letter-spacing:.02em;margin:30px 0 10px}
p{margin:0 0 16px;color:var(--ink-2)}
p.lead{font-size:18px;line-height:1.72;color:var(--ink)}
ul,ol{color:var(--ink-2);padding-left:22px;margin:0 0 16px}
li{margin:0 0 7px}
strong{color:var(--ink)}
code{font-family:var(--mono);font-size:13px;background:#f2f3f5;padding:1px 5px;
  border-radius:4px}
.hero{border:1px solid var(--line);background:var(--panel);border-radius:12px;
  padding:26px 28px;margin:0 0 34px}
.hero .num{font-family:var(--serif);font-size:52px;line-height:1;color:var(--accent);
  letter-spacing:-.02em}
.hero .cap{font-size:13.5px;color:var(--muted);margin:10px 0 0}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(238px,1fr));
  gap:12px;margin:22px 0 8px}
.card{border:1px solid var(--line);background:var(--panel);border-radius:10px;
  padding:16px 18px;display:block;color:inherit}
.card:hover{border-color:#c9cfd6;text-decoration:none;transform:translateY(-1px)}
.card b{display:block;font-size:15px;margin-bottom:5px}
.card span{font-size:13px;color:var(--muted);line-height:1.55;display:block}
.chain{display:flex;align-items:center;gap:10px;margin:22px 0 8px;flex-wrap:wrap}
.chain .step{flex:1 1 180px;border:1px solid var(--line);border-radius:10px;padding:14px 16px;background:var(--panel);
  display:flex;gap:10px;align-items:baseline}
.chain .step b{font-family:var(--mono);font-size:12px;color:var(--accent);letter-spacing:.06em}
.chain .step span{font-size:13.5px;color:var(--ink-2);line-height:1.5}
.chain .arrow{color:var(--muted);font-size:15px}
.stepnum{font-size:11.5px;letter-spacing:.1em;color:var(--accent);
  text-transform:uppercase;margin:34px 0 -6px}
.verdict{border-left:3px solid var(--accent);background:var(--accent-soft);padding:12px 16px;
  border-radius:0 8px 8px 0;margin:14px 0 6px;font-size:14px;color:#1c4638}
.tw{overflow-x:auto;margin:18px 0 26px;border:1px solid var(--line);border-radius:10px;
  background:var(--panel)}
table{border-collapse:collapse;width:100%;min-width:700px;font-size:13.5px;line-height:1.6}
th{text-align:left;font-weight:600;font-size:11.5px;letter-spacing:.08em;
  text-transform:uppercase;color:var(--muted);padding:12px 14px;
  border-bottom:1px solid var(--line);white-space:nowrap;background:#fcfcfb}
td{padding:11px 14px;border-bottom:1px solid #f0f1f3;color:var(--ink-2);
  vertical-align:top}
tr:last-child td{border-bottom:0}
td:first-child{color:var(--ink);font-weight:500;white-space:nowrap}
.tier{display:inline-block;min-width:20px;text-align:center;font-family:var(--mono);
  font-size:11.5px;font-weight:700;padding:1px 6px;border-radius:5px}
.tier-a{background:var(--accent-soft);color:var(--accent)}
.tier-b{background:#eef2f8;color:#2f4d80}
.tier-c{background:#f6f6f4;color:#7d7a72}
.tier-x{background:#f6f6f4;color:var(--muted)}
.muted{color:var(--muted)}
a.src{font-size:12px;white-space:nowrap}
.note{background:var(--warn-soft);border-left:3px solid var(--warn);border-radius:0 8px 8px 0;
  padding:14px 18px;margin:20px 0;font-size:14px;color:#5d3a28}
.note b{color:var(--warn)}
.rule{border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:12px 0;
  background:var(--panel)}
.rule h4{margin:0 0 6px;font-size:15px}
.rule .meta{font-size:12.5px;color:var(--muted);font-family:var(--mono)}
footer{margin-top:64px;padding-top:22px;border-top:1px solid var(--line);
  font-size:12.5px;color:var(--muted);line-height:1.8}
@media (max-width:1160px){
  .layout{grid-template-columns:220px minmax(0,1fr)}
  main{padding:36px 32px 80px}
  nav.side{padding:24px 16px 32px}
}
@media (max-width:860px){
  .layout{grid-template-columns:1fr}
  nav.side{position:static;height:auto;border-right:0;border-bottom:1px solid var(--line);
    padding:20px 18px}
  nav.side ul{display:flex;flex-wrap:wrap;gap:6px;margin-top:14px}
  nav.side li{margin:0}
  nav.side a{padding:6px 10px;font-size:13.5px}
  nav.side a span{display:none}
  main{padding:28px 20px 72px}
  h1{font-size:27px}
  .hero .num{font-size:42px}
}
"""


def page(slug: str, title: str, crumb: str, body: str, lead: str = "",
         lang: str = "zh", brand: tuple[str, str] | None = None) -> str:
    en = lang == "en"
    up = "../" if en else ""
    nav = []
    for href, zh_label, zh_sub, en_label, en_sub in NAV:
        on = ' class="on"' if href == slug else ""
        label, sub = (en_label, en_sub) if en else (zh_label, zh_sub)
        nav.append(f'<li><a href="{href}"{on}>{esc(label)}<span>{esc(sub)}</span></a></li>')
    langs = [("zh", "中文", ""), ("en", "English", "en/"), ("ja", "日本語", "ja/"),
             ("ar", "العربية", "ar/"), ("ru", "Русский", "ru/")]
    cur = "en" if en else "zh"
    switch = "".join(
        f'<a href="{up}{pref}{slug}"{" class=\"on\"" if code == cur else ""}>{esc(label)}</a>'
        for code, label, pref in langs)
    nav.append(f'<li class="lang">{switch}</li>')
    main_cls = ' class="wide"' if en else ''
    title_main, brand_sub = brand or (("Home screening kit" if en else "居家体检平替"),
                                      ("home screening kit" if en else "HOME SCREENING KIT"))
    foot = (f'Prototype · updated {UPDATED}<br>Data from public statistics and published research<br>'
            f'Not a medical device. Not medical advice.' if en else
            f'原型 · {UPDATED} 更新<br>数据来自公开统计与已发表研究<br>不是医疗器械，不构成医疗建议')
    return f"""<!doctype html>
<html lang="{'en' if en else 'zh-CN'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} · {'Home screening kit' if en else '居家体检平替'}</title>
<meta name="description" content="{'A minimal home-testing substitute for routine check-ups: tests you can buy and devices you can reuse, with graded evidence, thresholds and limits.' if en else '不去医院的前提下，用可购买试纸与可复用设备覆盖常规体检的最小方案；附证据、阈值与边界。'}">
<link rel="stylesheet" href="{up}assets/style.css">
</head>
<body>
<div class="layout">
<nav class="side">
  <p class="brand">{esc(title_main)}<small>{esc(brand_sub)}</small></p>
  <ul>{''.join(nav)}</ul>
  <div class="side-foot">{foot}</div>
</nav>
<main{main_cls}>
  <p class="crumb">{esc(crumb)}</p>
  <h1>{esc(title)}</h1>
  {f'<p class="lead">{lead}</p>' if lead else ''}
  {body}
  <footer>
    {'Repository: Eloco/home-screening-kit (public) · generated by scripts/build_site.py · methods in' if en else '仓库：Eloco/home-screening-kit（公开）· 生成脚本 scripts/build_site.py · 数据口径与局限见'} <a href="about.html">{'About' if en else '关于与方法'}</a>
  </footer>
</main>
</div>
</body>
</html>
"""


def build_index() -> str:
    kits = read_csv("kits.csv")
    cancer = read_csv("cancer-early.csv")
    chronic = read_csv("chronic-monitor.csv")
    tier_a = [c for c in chronic if c["tier"].strip().upper() == "A"]
    body = f"""
<div class="hero">
  <div class="num">11.5%</div>
  <p class="cap">按 2022 年中国癌症死亡构成，居家手段能真正覆盖的比例：结直肠 9.3% + 宫颈 2.2%。<br>
  胃癌的 10.1% 只能覆盖幽门螺杆菌感染环节。<strong>剩下约 78% 没有居家手段。</strong></p>
</div>

<p>范围限于体检中<b>可在家庭完成、误判代价较小</b>的项目；需要设备的项目单独列为医院项，可逐项核对。</p>

<p>三条判断原则：</p>
<ul>
<li><b>只做输出能改变行动的检测。</b>测出来无论高低都不改变下一步的项目，不做。</li>
<li><b>优先选敏感度明确、假阳性后果轻的。</b>肿瘤标志物、全身 PET-CT 之所以被剔除，是因为阳性之后引出的侵入性检查代价远大于收益。</li>
<li><b>不可逆的病，监控恶化前兆而不是监控病本身。</b>心衰盯体重、肝硬化盯腹围，比盯"病情"更能提前几天发现问题。</li>
</ul>

<h2>从哪里开始</h2>
<div class="cards">
  <a class="card" href="kits.html"><b>试纸与自采盒</b><span>{len(kits)} 类，一次性，几十到几百元。适合每年几次的周期检测。</span></a>
  <a class="card" href="devices.html"><b>可复用设备</b><span>买一次长期用。血压计、体脂秤这类的东西，一次投入覆盖最多指标。</span></a>
  <a class="card" href="cancer.html"><b>癌症早期覆盖</b><span>{len(cancer)} 个癌种，逐个说明居家能做什么、机构能做什么、差多少。</span></a>
  <a class="card" href="chronic.html"><b>慢性病监控</b><span>{len(chronic)} 个难治病，其中 {len(tier_a)} 个能做到真正的居家闭环。</span></a>
</div>

<h2>最小起步组合</h2>
<p>如果只买三样：<b>上臂式电子血压计</b> + <b>体脂秤</b> + <b>尿常规 10 项试纸</b>。
覆盖血压、体重趋势、肾脏与代谢的粗筛，总价通常不超过 500 元，且这三样的假阳性后果最轻。</p>
<p>再往上一步是加 <b>FIT 便隐血自采盒</b>（结直肠癌是唯一有明确居家早筛证据的癌种）和
<b>幽门螺杆菌粪便抗原</b>（覆盖胃癌的感染环节）。</p>

<div class="note"><b>先读这一块：</b>按 2022 年中国癌症死亡 257.42 万例的构成，居家手段能改变结局的约占 11.5%
（结直肠 9.3% + 宫颈 2.2%）；胃癌的 10.1% 只覆盖幽门螺杆菌感染环节，不能替代胃镜。其余 78.4%（约 201.8 万例）
没有任何居家手段，拆开是：肺癌 28.5%、肝癌 12.3%、食管癌 7.3%、胰腺癌 4.1%、乳腺癌 2.9%、脑肿瘤 2.2%、
前列腺癌 1.9%、膀胱癌 1.6%，合计 60.8%；另外约 17.6% 分散在这份分癌种表未单列的癌种（如白血病、淋巴瘤、
肾癌、胆道癌、卵巢癌、子宫体癌）与甲状腺癌（该表未列其死亡占比）。这些癌种居家没有可用手段，需要低剂量 CT、
内镜、超声、病理，其中多数连有效的机构筛查方案也没有。逐癌种清单与来源见 <a href="cancer.html">癌症覆盖</a>。</div>

<h2>站点怎么读</h2>
<p>左侧按"买什么 → 测什么 → 判什么"排列。<a href="rules.html">判读规则</a> 是最该先看的一页：
它写明哪些信号意味着停止自测、直接就医。</p>
"""
    return page("index.html", "不去医院，能查到什么程度", "总览", body)


def build_kits() -> str:
    rows = read_csv("kits.csv")
    trs = [[esc(r["name_cn"]), esc(r["analyte"]), esc(r["sample"]),
            esc(r["price_band_cny"]) + ('' if r["price_verified"].lower() == "true"
                                        else ' <span class="muted">(量级)</span>'),
            tier_badge(r["accuracy_tier"]), esc(r["accuracy_note"]),
            link(r["source_url"]), esc(r["note"])] for r in rows]
    body = table(["项目", "检测物", "样本", "价格带 ¥", "精度档", "已知误差", "来源", "注意"], trs)
    body = """
<p>一次性耗材。精度档的含义：<b>A</b> = 有独立验证研究或明确的国际标准体系；
<b>B</b> = 有厂商说明书与少量验证数据；<b>C</b> = 只有品类级证据。</p>
""" + body + """
<h2>怎么挑</h2>
<ul>
<li><b>看假阳性代价，不只看准确率。</b>尿常规试纸的特异度只有 88% 左右，但阳性后复查成本极低，所以值得做；
肿瘤标志物同样假阳性，复查却是 CT 和穿刺。</li>
<li><b>便隐血（FIT）是唯一有硬证据的癌症居家早筛。</b>敏感度 74–81%，特异度 93–94%；但 50 岁以下阳性预测值只有 2.2%，年轻人做它的意义主要是排除。</li>
<li><b>HPV 自采样</b>的相对敏感度 0.96–0.99，和医生取样差距很小，是宫颈癌筛查里最值得居家化的一个。</li>
<li><b>血脂自测仪</b>是这一类里最弱的：只有 Accutrend Plus 达到 92/89，CardioChek 的总胆固醇敏感性只有 57.1%。真要查血脂，静脉血更划算。</li>
</ul>
"""
    return page("kits.html", "试纸与自采盒", "买什么 / 一次性", body,
                "8 类可个人购买的一次性检测，含价格带、精度档与已知误差。")


def build_devices() -> str:
    rows = read_csv("devices.csv")
    trs = [[esc(r["name_cn"]), esc(r["measures"]),
            esc(r["price_band_cny"]) + ('' if r["price_verified"].lower() == "true"
                                        else ' <span class="muted">(量级)</span>'),
            esc(r["certification_cn"]) or '<span class="muted">—</span>',
            tier_badge(r["accuracy_tier"]), esc(r["accuracy_note"]),
            link(r["source_url"]), esc(r["note"])] for r in rows]
    body = table(["设备", "测量项", "价格带 ¥", "境内认证", "精度档", "已知误差", "来源", "注意"], trs)
    body = """
<p>买一次长期用的东西。这一类的价值在于<b>把单点测量变成趋势</b>：单次血压 142 说明不了什么，
连续 7 天的均值 142 才算数。</p>
""" + body + """
<h2>两条经验</h2>
<ul>
<li><b>血压计选上臂式，不选腕式。</b>腕式受姿势影响大，家用场景下重复性差。唯一例外是带医疗器械注册证的腕式手表（如 HUAWEI WATCH D2，粤械注准 20242071034），它把袖带做进了表带。</li>
<li><b>手表的房颤提示只能当提示。</b>厂商宣称的 98.5%/99.3% 是自家研究；独立 meta 分析的敏感度/特异度约 0.79/0.91。收到提示该去做心电图，而不是自己判断没事。</li>
</ul>
"""
    return page("devices.html", "可复用设备", "买什么 / 长期", body,
                "6 类值得一次投入的设备，按能否把单点测量变成趋势来选。")


def build_analytes() -> str:
    rows = read_csv("analytes.csv")
    trs = [[esc(r["category"]), esc(r["examples"]), esc(r["hospital_method"]),
            esc(r["home_option"]), tier_badge(r["coverage"]),
            esc(r["gap_reason"]), link(r["source_url"])] for r in rows]
    body = """
<p>把常规体检拆成 18 类指标，逐类回答一个问题：<b>这一项在家能做到什么程度。</b>
覆盖档 <b>A</b> 表示居家结果可直接用于决策，<b>B</b> 表示可做初筛但确诊需机构，<b>C</b> 表示居家无可行路径。</p>
""" + table(["类别", "代表项目", "机构方法", "居家选项", "覆盖", "缺口原因", "来源"], trs) + """
<h2>结构性的缺口</h2>
<p>18 类里有 6 类（影像、内镜、病理、心血管功能、骨密度、多数肿瘤标志物）在家完全没有可行路径——
不是设备不够便宜，而是<b>原理上需要穿透人体或需要侵入取样</b>。这一部分不该被"平替"叙事掩盖。</p>
"""
    return page("analytes.html", "指标覆盖度", "测什么", body,
                "18 类常规体检指标的居家可达性，A/B/C 三档。")


def build_cancer() -> str:
    rows = read_csv("cancer-early.csv")
    rows.sort(key=lambda r: -float(r["new_cases_wan"] or 0))
    trs = [[esc(r["cancer_cn"]),
            esc(r["new_cases_wan"]), esc(r["deaths_wan"]),
            esc(r["share_death_pct"]) + "%",
            esc(r["home_early_path"]) or '<span class="muted">无</span>',
            tier_badge(r["home_tier"]),
            esc(r["institutional_path"]), esc(r["early_detection_note"])] for r in rows]
    g = {r["id"]: r for r in read_csv("global-cancer.csv")}
    g_order = ["lung", "breast-female", "colorectal", "prostate", "stomach", "liver", "cervical"]
    gtrs = [[esc(g[i]["cancer_cn"]),
             f'{float(g[i]["new_cases"]) / 1e4:.1f}', f'{float(g[i]["deaths"]) / 1e4:.1f}',
             esc(g[i]["share_death_pct"]) + "%",
             tier_badge(g[i]["home_tier"]),
             link(g[i]["source_url"])] for i in g_order]
    gn, gd = float(g["all"]["new_cases"]), float(g["all"]["deaths"])
    body = """
<p>按 2022 年中国新发例数排序。<b>居家档 A</b> = 有明确证据的居家早筛路径；
<b>B</b> = 只能覆盖某个环节（如感染）；<b>C</b> = 无居家路径。</p>
""" + table(["癌种", "新发 万", "死亡 万", "占死亡", "居家路径", "档", "机构路径", "早诊现状"], trs) + f"""
<h2>同一年的全球分母</h2>
<p>2022 年全球新发 <b>{gn / 1e4:.1f} 万例</b>、死亡 <b>{gd / 1e4:.1f} 万例</b>（GLOBOCAN 2022，
含非黑素瘤皮肤癌口径）。中国占了全球新发的 <b>24.2%</b>、死亡的 <b>26.4%</b>。但真正要看的比值是
“死亡 / 新发”：全球 <b>48.8%</b>，中国 <b>53.4%</b>——中国每 100 个新发癌症里死掉 53 个，
全球 49 个。这 4 个百分点就是“发现时点”的差。</p>
""" + table(["癌种", "全球新发 万", "全球死亡 万", "占全球癌症死亡", "档", "来源"], gtrs) + f"""
<p>排位和中国的直觉一致又不完全一致：肺癌是全球第一（<b>181.7 万</b>死，占 18.7%），居家没有任何手段；
结直肠 9.3% + 宫颈 3.6% 合计 <b>12.8%</b> 有居家早筛证据；胃癌 6.8% 只覆盖 Hp 环节。</p>
<div class="verdict"><b>结论：换分母不换答案。</b>中国口径下居家能覆盖癌症死亡的 11.5%，全球口径下是
12.8%——都在 1/8 量级。上限来自方法本身：剩下七成多需要低剂量 CT、肠镜、超声与病理。</div>

<h2>这一页真正想说的话</h2>
<p>12 个癌种里只有 2 个（结直肠、宫颈）有拿得出手的居家早筛证据。肺癌虽然死亡最多（73.3 万，占 28.5%），
唯一的早诊手段是低剂量 CT——居家做不了，只能决定"要不要去拍"。</p>
<p>而比"漏查"更常见的伤害是<b>过度诊断</b>：中国城市女性甲状腺癌病例的 83.1%、男性 77.3% 归因于过度诊断。
本页按癌种列出有证据支持的手段与仅有提示作用的手段，并标注证据等级。</p>
"""
    return page("cancer.html", "癌症早期覆盖", "测什么 / 癌症", body,
                "12 个癌种：新发、死亡、居家路径、机构路径、早诊现状。")


GC_ORDER = ["htn", "t2dm", "hf", "chd", "ckd", "copd", "af",
            "gout", "depression", "osa", "ibd", "hypothyroid", "cirrhosis"]
GC_BADGE = {"sources-agree": "两源一致", "range-only": "区间/口径有别",
            "no-global-estimate": "无全球估计"}


def _gc_qty(v: str, unit: str) -> str:
    v = (v or "").strip()
    if not v:
        return '<span class="muted">—</span>'
    unit = (unit or "").strip()
    if unit == "百万":
        return f"{round(float(v) * 100, 1):g} 万"
    return f"{v} {unit}".strip()


def gc_chronic_section() -> str:
    by = {r["id"]: r for r in read_csv("global-chronic.csv")}
    trs = []
    for cid in GC_ORDER:
        r = by.get(cid)
        if not r:
            continue
        trs.append([esc(r["condition_cn"]),
                    _gc_qty(r["global_cases"], r["global_cases_unit"]),
                    _gc_qty(r["global_deaths"], r["global_deaths_unit"]),
                    esc(GC_BADGE.get(r["cross_check"], r["cross_check"])),
                    link(r["source_url"])])
    return """
<h2>同一年的全球分母</h2>
<p>这一页的患病数是中国的，阈值是全球指南的。补一列全球分母，是为了回答一个更硬的问题：
这些病在别处是不是也一样多、也一样致命。</p>
""" + table(["病种", "全球患病", "全球死亡/年", "证据", "来源"], trs) + """
<p>交叉验证放在明面上：高血压 2019 年 13 亿（WHO 2023 首份全球高血压报告）、2024 年 14 亿（WHO 2025 报告），
四年差 1 亿，方向一致；CKD 6.74 亿例、152.8 万死亡在 BMC Public Health 与 Frontiers in Medicine 两篇独立分析里逐位相同；
房颤 5255 万、33.9 万死亡在 Europace 与 Frontiers 两篇 GBD 2021 分析里一致；
心衰 5550 万对 5650 万，两源差 2%，表里标"区间"而不取平均、不挑好看的那个；
糖尿病 8.3 亿（WHO，18 岁以上）对 5.89 亿（IDF，20–79 岁）是口径差不是矛盾，两条都列。</p>
<p>也有查不到的：甲状腺功能减退被 GBD 并入"其他内分泌与代谢病"，WHO 只有碘缺乏的事实清单；
肝硬化的"年死约 140 万"只见于二手引用，找不到可核的一手表。这两格留空、标"无全球估计"。
留空比填一个好看的数字更符合这张表存在的理由。</p>
<div class="verdict">结论：全球口径与中国口径的病种排序一致，差别在绝对量。慢病在各地区都常见；
13 个病种中 5 个具备可被家用设备稳定量化的单一连续变量，其余不具备，这是 A 档只占 5 个的原因。</div>
"""


def build_chronic() -> str:
    rows = read_csv("chronic-monitor.csv")
    import re as _re

    def _num(v):
        m = _re.search(r"[\d.]+", v or "")
        return float(m.group()) if m else 0.0

    rows.sort(key=lambda r: (r["tier"] != "A", -_num(r["prevalence_cn"])))
    trs = [[esc(r["condition_cn"]),
            esc(r["prevalence_cn"]) or '<span class="muted">—</span>',
            esc(r["home_signal"]), esc(r["cadence"]),
            esc(r["warn_threshold"]), tier_badge(r["tier"]),
            link(r["evidence_url"])] for r in rows]
    body = """
<p>不可逆的病，居家监控的价值不在"早发现"，而在<b>在恶化之前抓住前兆</b>——
这类病恶化前几乎都有一个可以被家用设备稳定量化的指标。</p>
""" + table(["病种", "患病人数", "居家前兆", "频率", "预警阈值", "档", "证据"], trs) + gc_chronic_section() + """
<h2>只有 5 个真正闭环</h2>
<p>13 个病里 A 档的 5 个（心衰、高血压、2 型糖尿病、痛风、抑郁焦虑）有共同点：
<b>存在一个能被家用设备稳定量化的单一连续变量</b>。其余只能测代理指标——体重、心率、血氧，
能提前 3–7 天发现失代偿，但判断不了分期。</p>

<div class="note"><b>最值得记住的一条：</b>心衰患者 <b>3 天内体重涨 2 公斤</b>，
比喘憋和水肿更早提示水钠潴留（北京市卫健委 2026 年全国心衰日口径；加拿大版用"2 天 2 kg 或 1 周 2.5 kg"）。
一台秤加一张记录表就是全部成本。</div>

<h2>红色区：不要观察，直接去</h2>
<ul>
<li>心衰：体重骤增伴静息气促、不能平卧、下肢水肿加重</li>
<li>高血压：≥180/110 伴头痛、胸痛、视物模糊</li>
<li>糖尿病：血糖 &lt;3.0 mmol/L，或意识改变</li>
<li>肝硬化：呕血、黑便、意识障碍或性格改变</li>
<li>抑郁：PHQ-9 第 9 题任何非零答案</li>
</ul>
<p>各病种完整的急诊指征见 <code>rules/chronic.yaml</code> 的 <code>threshold.emergency</code> 字段，
或运行 <code>python3 scripts/plan.py profiles/&lt;档案&gt;.yml</code> 自动展开。</p>
"""
    return page("chronic.html", "慢性病监控", "测什么 / 慢性病", body,
                "13 个难治慢性病：盯什么、多频繁、什么数值算预警、什么时候直接去急诊。")


def build_rules() -> str:
    rules = yaml.safe_load((ROOT / "rules" / "screening.yaml").read_text(encoding="utf-8"))
    home = sorted(rules.get("rules", []), key=lambda r: r.get("priority", 0))
    hosp = sorted(rules.get("hospital_only", []), key=lambda r: r.get("priority", 0))
    stop = rules.get("stop_rules", [])
    excl = rules.get("excluded", [])

    def rule_block(r: dict) -> str:
        th = r.get("threshold") or {}
        parts = []
        if th.get("normal"):
            parts.append(f'正常：{esc(th["normal"])}')
        if th.get("warn"):
            parts.append(f'预警：{esc(th["warn"])}')
        if th.get("emergency"):
            parts.append(f'急诊：{esc(th["emergency"])}')
        return f"""<div class="rule"><h4>{esc(r.get("title",""))} {tier_badge(r.get("tier",""))}</h4>
<div class="meta">{esc(r.get("cadence",""))}</div>
<p>{esc(r.get("do",""))}</p>
<p class="meta">{' ｜ '.join(parts)}</p>
{f'<p>{esc(r["note"])}</p>' if r.get("note") else ''}</div>"""

    body = "<p>规则是这套东西的核心。<b>没有阈值的检测等于没有检测。</b></p>"
    body += "<h2>居家项目</h2>" + "".join(rule_block(r) for r in home)
    body += "<h2>必须去医院的部分</h2><p>以下项目无法在家完成，单独列出：</p>"
    body += "".join(rule_block(r) for r in hosp)
    body += "<h2>停止自测、直接就医的信号</h2><ul>"
    body += "".join(f"<li>{esc(s)}</li>" for s in stop)
    body += "</ul>"
    body += "<h2>主动剔除</h2><p>以下项目在无症状人群里弊大于利，本方案不纳入。</p><ul>"
    body += "".join(f"<li>{esc(e)}</li>" for e in excl)
    body += "</ul>"
    return page("rules.html", "判读规则", "判什么", body,
                "阈值、停止信号与急诊指征。这一页最该先读。")


def build_evidence() -> str:
    rows = read_csv("risk_denominators.csv")
    trs = [[esc(r["metric"]), esc(r["value"]), esc(r["unit"]), esc(r["population"]),
            esc(r["period"]), link(r["source_url"]), esc(r["note"])] for r in rows]
    body = """
<p>判断"这个项目值不值得查"，需要分母。<b>医院里的死亡率不是风险指标</b>——
住院死亡率高是收治重症的结果，不是医院致害的证据。</p>
""" + table(["指标", "数值", "单位", "人群", "年份", "来源", "备注"], trs) + """
<h2>三个容易被误读的数字</h2>
<ul>
<li><b>住院死亡率 0.16%</b>（苏州某三甲 54.6 万出院 886 例死亡）：反映的是收治人群的病重程度，不是医疗安全水平。</li>
<li><b>院感现患率 1.27%</b>（全国 5736 所机构）：ICU 是 10.02%。这是医疗相关伤害里最可量化的部分。</li>
<li><b>甲状腺癌过度诊断 83.1%（城市女性）</b>：这是"查得越多越好"最直接的反例。</li>
</ul>
<p>完整的方法与数据口径见仓库 <code>docs/methods.md</code>。</p>
"""
    return page("evidence.html", "风险基数", "依据", body,
                "发病率、死亡率、死因构成、院感率、过度诊断比例——用来判断值不值得查。")


def build_logic() -> str:
    d = {r["id"]: r for r in read_csv("risk_denominators.csv")}

    def v(k: str) -> str:
        u = d[k]["unit"]
        if not u:
            return esc(d[k]["value"])
        return esc(d[k]["value"] + ("" if u == "%" else " ") + u)

    def src(k: str) -> str:
        return link(d[k]["source_url"], "来源")

    def pop(k: str) -> str:
        return esc(d[k]["population"])

    causes = [
        ("death-share-circulatory", "循环系统疾病"),
        ("death-share-cancer", "恶性肿瘤"),
        ("death-share-respiratory", "呼吸系统疾病"),
        ("death-share-endocrine", "内分泌、营养和代谢疾病"),
        ("death-share-injury", "损伤和中毒"),
    ]
    cause_rows = [[esc(name), v(k), esc(d[k]["period"]), pop(k), esc(d[k]["note"]), src(k)]
                  for k, name in causes]

    hosp = [
        ("inpatient-mortality-3a", "出院患者死亡率"),
        ("low-risk-mortality", "低风险组病例死亡率"),
        ("ssi-class1", "Ⅰ类切口手术部位感染率"),
        ("postop-complication-3a", "手术患者并发症发生率"),
        ("hai-prevalence", "医院感染现患率"),
        ("hai-icu", "综合 ICU 医院感染现患率"),
    ]
    hosp_rows = [[esc(name), v(k), pop(k), esc(d[k]["note"]), src(k)] for k, name in hosp]

    grank = ["global-asmr-ihd", "global-asmr-covid", "global-asmr-stroke", "global-asmr-copd",
             "global-asmr-covid-other", "global-asmr-neonatal", "global-asmr-lri",
             "global-asmr-dementia", "global-asmr-lung-cancer", "global-asmr-diabetes",
             "global-asmr-ckd", "global-asmr-cirrhosis"]
    grank_rows = [[str(i + 1),
                   esc(d[k]["metric"].replace("年龄标化死亡率", "")),
                   esc(d[k]["value"] + "/10 万"),
                   esc(d[k]["period"]),
                   esc(d[k]["note"])] for i, k in enumerate(grank)]
    gvol = [("global-deaths", "全部死亡"), ("global-ncd-deaths", "非传染性疾病合计"),
            ("global-cvd-deaths", "心血管疾病"), ("global-cancer-deaths", "癌症"),
            ("global-resp-deaths", "慢性呼吸系统疾病"), ("global-diabetes-deaths", "糖尿病相关"),
            ("gbd2023-deaths", "全部死亡（GBD 2023）"), ("gbd2023-under5", "5 岁以下死亡（GBD 2023）"),
            ("gbd2023-mean-age-death", "全因平均死亡年龄"), ("gbd2023-life-female", "女性出生预期寿命"),
            ("gbd2023-life-male", "男性出生预期寿命"), ("cn2023-life", "人均预期寿命（中国）"),
            ("cn2022-premature-ncd", "重大慢性病过早死亡率（中国）"),
            ("cn2021-cvd-share-rural", "心血管病占农村死因（中国）"),
            ("cn2021-cvd-share-urban", "心血管病占城市死因（中国）"),
            ("us2024-deaths", "死亡总数（美国）"), ("us2024-asmr", "年龄调整死亡率（美国）"),
            ("us2024-heart", "心脏病死亡（美国）"), ("us2024-cancer", "恶性肿瘤死亡（美国）"),
            ("us2024-top10-share", "前十位死因占比（美国）"), ("us2024-life", "出生预期寿命（美国）"),
            ("jp2023-life-male", "男性平均寿命（日本）"), ("jp2023-life-female", "女性平均寿命（日本）")]
    gvol_rows = [[esc(name), v(k), esc(d[k]["period"]), pop(k), src(k)] for k, name in gvol]

    body = ("""
<p class="lead">这条链只有三步：你死于什么 → 哪个指标能改变结局 → 试纸能覆盖到哪一段。
每一步都用公开数据检验，每一步也可能断掉；断掉的位置，就是这套东西明确做不到的地方。</p>

<div class="chain">
  <div class="step"><b>01</b><span>死亡风险的分母<br>先看清是谁在死、死于什么</span></div>
  <div class="arrow">→</div>
  <div class="step"><b>02</b><span>指标优先级<br>可干预 × 可量化 × 有阈值</span></div>
  <div class="arrow">→</div>
  <div class="step"><b>03</b><span>试纸的实际覆盖<br>覆盖到哪一环，剩多少覆盖不到</span></div>
</div>

<p class="stepnum">STEP 1 / 死亡风险的分母</p>
<h2>先看死因，而不是先看"体检能查什么"</h2>
<p>体检项目的顺序通常由"能查什么"决定。但真正该决定顺序的是"什么在杀人"。按死因构成排，
循环系统、肿瘤、呼吸系统三项已经占了接近八成。</p>
""" + table(["死因", "占比", "年份", "口径", "说明", "来源"], cause_rows) + """
<p>癌症这一支单独看：2022 年中国新发恶性肿瘤 <b>{new}</b>、死亡 <b>{death}</b>；
0–74 岁累积癌症死亡风险 <b>{cum}</b>。这意味着一个普通人一生中死于癌症的概率约一成，
而不是"体检报告上一切正常"就等于没有风险。</p>

<p><b>顺带纠正一个常见的分母错误：</b>住院死亡率高不等于"医院危险"。三级公立医院低风险组病例死亡率
<b>{low}</b>、Ⅰ类切口感染率 <b>{ssi}</b>、院感现患率 <b>{hai}</b>（ICU 因收治重症而达 <b>{icu}</b>）。
这些数字低到反直觉，是因为分母里全是已经生病的人——把"进医院的人死得多"读成"进医院会死"，
是把选择偏倚当成了因果。</p>
""" + table(["院内指标", "数值", "口径", "说明", "来源"], hosp_rows) + """
<div class="verdict"><b>第一步的结论：</b>风险不在"去不去医院"，而在两段时间——慢病恶化到住院之前的那几周，
和少数几种能被早期发现、早期处理就改变结局的癌。居家要做的，正是这两段里能自主的那部分。</div>

<p class="stepnum">STEP 1b / 同一年的全球分母</p>
<h2>只看中国会漏掉一半信息</h2>
<p>上海那张表是地方口径，中国 2022 是国别口径，两者都回答不了"全世界在死于什么"。2021 年全球
<b>{gdeath}</b> 例死亡，前十大死因占 <b>{gtop10}</b>。按年龄标化死亡率排，前四位是缺血性心脏病、
COVID-19、卒中、慢阻肺——和中国"卒中与缺血性心脏病领先"的次序并不一致，2021 年的 COVID-19 直接把
卒中挤到了第三位。</p>
""" + table(["排位", "死因", "年龄标化死亡率", "年份", "说明"], grank_rows, "dense") + """
<p>按死亡量看更直观：心血管疾病一年 <b>{gcvd}</b>、癌症 <b>{gcancer}</b>、慢性呼吸系统疾病
<b>{gresp}</b>、糖尿病相关 <b>{gdm}</b>。非传染性疾病合计 <b>{gncd}</b>，占非大流行相关死亡的
<b>{gncdshare}</b>——全球范围内"慢病"才是分母的主体，传染病在没有大流行的年份排在其后。</p>
""" + table(["类别", "死亡数", "年份", "口径", "来源"], gvol_rows) + """
<p class="note">这张表混合了三个统计口径，年份与人群各自标明：GBD 2023（2025-10-12 发表于《柳叶刀》，
数据截至 2023 年）、美国 CDC 2024 年终死因数据（2026-01-29 发布）、中国国家统计局 2023 年公报与《中国心血管健康与疾病报告 2024》。
不同年份、不同口径的数字不直接相加；寿命值分别来自各国自报的生命表或模型估计（日本为简易生命表，
中国为国家统计局口径，美国为 CDC 期初预期寿命，全球为 GBD 模型估计），因此本表不用于跨国排名，
也不据寿命差推断任何死因或医疗水平的差异。</p>
<p><b>分布比总量更能说明问题：</b>非传染性疾病死亡的 <b>{glmic}</b> 发生在低收入与中等收入国家，
70 岁前死亡中的 <b>{gprem}</b> 也在那里；卒中死亡的 <b>{gstroke}</b> 同样如此。同一个死因，
在不同国家的可预防程度差别很大，这决定了"在家能做什么"不能照搬。</p>
<div class="verdict"><b>全球口径的结论：</b>死因排序在各国之间是稳定的（心血管 → 癌症 → 呼吸），
真正的差别在"死得多早"。居家能改变的是"多早"这一段：血压、血糖、体重、尿酸在哪都能量，
而它们对应的正是全球前四大死因里可以被家庭设备拦住的部分。</div>

<p class="stepnum">STEP 2 / 指标优先级</p>
<h2>用三个条件筛，而不是用"查得越多越好"</h2>
<p>一条指标要进入居家清单，必须同时满足三个条件：</p>
<ol>
  <li><b>存在一个能被家用设备稳定量化的单一连续变量</b>（体重、血压、血糖、尿酸、量表分值）；</li>
  <li><b>有权威阈值</b>，且阈值来自指南或共识，不是厂商宣传页；</li>
  <li><b>结果能改变下一步动作</b>——加药、复诊、去急诊，或什么都不做。</li>
</ol>
<p>按这三条筛 13 个难治慢性病，能在家闭环的只有 5 个：心衰（每日体重）、高血压（家庭血压）、
2 型糖尿病（HbA1c + 空腹血糖）、痛风（血尿酸）、抑郁焦虑（标准化量表）。其余 8 个只能测代理指标，
比如用体重和血氧去间接反映慢阻肺，用尿蛋白去间接反映肾病。</p>
<p><b>反证更重要：</b>能测不等于该测。中国 21 个城市登记处 20114 例甲状腺癌中，城市女性
<b>{thyf}</b>、男性 <b>{thym}</b> 归因于过度诊断。检测能力提升带来的不是寿命，而是更多被诊断、
却从不会造成症状的"癌"。这就是为什么本仓库把影像、内镜、病理类项目默认归到 C 级。</p>
<div class="verdict"><b>第二步的结论：</b>优先级判据是"可干预性 × 可量化性"，不是检测项目的数量。
一个能改变用药的血压值，胜过十个只让人焦虑的肿瘤标志物。</div>

<p class="stepnum">STEP 3 / 试纸的实际覆盖</p>
<h2>这条链在第三步断掉大部分</h2>
<p>把前面筛出来的手段落到具体商品上：9 类一次性试纸/自采盒 + 6 类可复用设备。它们对癌症死亡的覆盖是：</p>
<ul>
  <li>结直肠癌（占癌症死亡 <b>9.3%</b>）：FIT 每年一次，阳性后做肠镜——<b>覆盖</b>；</li>
  <li>宫颈癌（<b>2.2%</b>）：自采 HPV（PCR）——<b>覆盖</b>；</li>
  <li>胃癌（<b>10.1%</b>）：幽门螺杆菌粪便抗原只覆盖"感染"这一环，覆盖不了癌变本身——<b>半覆盖</b>；</li>
  <li>其余约 <b>78%</b>：肺癌、肝癌、胰腺癌等，居家没有任何被验证的手段。</li>
</ul>
<p>也就是说，居家手段对癌症死亡的实质覆盖约 <b>11.5%</b>。这不是"努力一下就能提高"的数字，
而是当前证据水平的上限。剩下的部分只能靠低剂量 CT、超声、内镜这类设备完成，
而它们恰恰需要去医院。</p>
<div class="verdict"><b>第三步的结论：</b>这套东西的价值不在覆盖面，而在把"该自己做的"和"必须去医院的"
分开——前者做到位，后者不拖延。</div>

<h2>整条链合起来</h2>
<ol>
  <li>死亡风险主要来自慢病与少数癌种，不来自"没做全套体检"；</li>
  <li>能进入居家清单的指标，必须同时可量化、有阈值、能改变动作；</li>
  <li>试纸真正覆盖的只有癌症死亡的约 11.5%，其余必须承认要交给医院。</li>
</ol>
<p class="muted">所有数字取自 <a href="evidence.html">风险基数</a> 页的同一份数据文件，
每行带 <code>source_url</code> 与口径说明；地方口径与单中心样本已在表中标注，不做外推。</p>
""").format(
        new=v("cancer-new-cases"), death=v("cancer-deaths"), cum=v("cancer-cum-mort-74"),
        gdeath=v("global-deaths"), gtop10=v("global-top10-share"),
        gcvd=v("global-cvd-deaths"), gcancer=v("global-cancer-deaths"),
        gresp=v("global-resp-deaths"), gdm=v("global-diabetes-deaths"),
        gncd=v("global-ncd-deaths"), gncdshare=v("global-ncd-share"),
        glmic=v("global-ncd-lmic-share"), gprem=v("global-premature-lmic-share"),
        gstroke=v("global-stroke-lmic-share"),
        low=v("low-risk-mortality"), ssi=v("ssi-class1"), hai=v("hai-prevalence"), icu=v("hai-icu"),
        thyf=v("thyroid-overdiag-female"), thym=v("thyroid-overdiag-male"),
    )
    return page("logic.html", "逻辑链：从死亡概率到试纸覆盖", "论证 / 逻辑链", body,
                lead="三步一条链，每步都有可核查的来源，也会明确写出断在哪里。")


def build_about() -> str:
    body = """
<h2>这套东西是什么</h2>
<p>一个索引仓：把"可以在家做的检测"和"必须去医院的检测"分开，并为每一个居家项目附上
<b>价格带、精度档、证据等级、判读阈值和来源链接</b>。</p>

<h2>数据从哪来</h2>
<ul>
<li>统计口径：国家癌症中心 2022 年肿瘤登记数据、《中国心血管健康与疾病报告》、IDF 糖尿病地图等。</li>
<li>器材精度：已发表的验证研究、系统评价、厂商说明书（IFU）。</li>
<li>阈值：国内外指南与监管口径，逐条注明来源。</li>
</ul>
<p>找不到可引用来源的数字，一律留空并在 <code>note</code> 里写明原因——<b>不编造</b>。
例如慢性肾脏病、痛风的全国患病率，本仓就没有填。</p>

<h2>明确不做的事</h2>
<ul>
<li>不给诊断，不给用药建议，不替代医生。</li>
<li>不做"全身筛查套餐"式的推荐。</li>
<li>不接 OCR 体检单、不做个人健康档案托管。</li>
</ul>

<h2>已知局限</h2>
<ul>
<li>价格带是量级，只有极少数条目核过实际在架价格（表中 <code>price_verified</code> 标注）。</li>
<li>证据多为单中心或小样本研究，条目里已注明。</li>
<li>只覆盖中国境内个人可购买的品类，境外产品未纳入。</li>
<li>链接巡检受反爬影响，403/429 记为 warn 而非失效。</li>
</ul>

<h2>许可证与免责</h2>
<p>本仓目前为私有原型。内容基于公开统计与已发表研究整理，<b>不是医疗器械，不构成医疗建议</b>。
引用文献与厂商说明书的版权归原作者，本站只做链接与结论摘录。</p>
<div class="note"><b>如果你只有 30 秒：</b>居家手段覆盖癌症死亡的 11.5%；剩下的 78% 要么做不了，
要么得去医院。这套东西的用处是让你少花冤枉钱，不是让你不去医院。</div>
"""
    return page("about.html", "关于与方法", "关于", body)


def build_404() -> str:
    body = """
<p>这个地址不在站点里。左侧是全部页面，或者回<a href="index.html">总览</a>。</p>
<p>如果你是从仓库里的 Markdown 链接过来的，那部分内容还没做成页面。</p>
"""
    return page("", "页面不存在", "404", body)


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    (OUT / "assets" / "style.css").write_text(CSS, encoding="utf-8")
    import site_en

    en_dir = OUT / "en"
    en_dir.mkdir(parents=True, exist_ok=True)
    ctx = {"page": page, "table": table, "read_csv": read_csv, "tier_badge": tier_badge,
           "link": link, "esc": esc,
           "en_yml": yaml.safe_load((ROOT / "i18n" / "en.yml").read_text(encoding="utf-8")),
           "screening": yaml.safe_load((ROOT / "rules" / "screening.yaml").read_text(encoding="utf-8"))}
    for name, html_out in site_en.build(ctx):
        (en_dir / name).write_text(html_out, encoding="utf-8")
        print("wrote en/" + name)

    import site_multi
    for lang in ("ja", "ar", "ru"):
        if not (ROOT / "i18n" / lang / "site.yml").exists():
            continue
        ld = OUT / lang
        ld.mkdir(exist_ok=True)
        for name, html_out in site_multi.build(ctx, lang):
            (ld / name).write_text(html_out, encoding="utf-8")
        print("wrote", lang + "/", "10 pages")

    for slug, builder in [
        ("index.html", build_index), ("logic.html", build_logic), ("kits.html", build_kits),
        ("devices.html", build_devices), ("analytes.html", build_analytes),
        ("cancer.html", build_cancer), ("chronic.html", build_chronic),
        ("rules.html", build_rules), ("evidence.html", build_evidence),
        ("about.html", build_about), ("404.html", build_404),
    ]:
        (OUT / slug).write_text(builder(), encoding="utf-8")
        print("wrote", slug)

    import build_check
    build_check.main()
    print("done:", OUT)


if __name__ == "__main__":
    main()
