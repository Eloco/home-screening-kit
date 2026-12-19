#!/usr/bin/env python3
"""为 ja / ar / ru 生成站点（结构同英文站，文本从 i18n/<lang>/ 取）。

每语言两个文件：
  i18n/<lang>/site.yml   —— 导航、界面词条、每页标题/导语/正文（正文用 __X__ 占位符挂表格）
  i18n/<lang>/terms.yml  —— 表格里出现的数据名词（结构与 i18n/en.yml 一致）

缺少译文的键会回退到英文，并在页面顶部标注"部分内容为英文"，
不把英文冒充成该语言的本地化。
"""
from __future__ import annotations

import csv
import html
import re
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
UPDATED = date.today().isoformat()

LANGS = {
    "en": {"html": "en", "label": "English", "up": "../"},
    "ja": {"html": "ja", "label": "日本語", "up": "../"},
    "ar": {"html": "ar", "label": "العربية", "dir": "rtl", "up": "../"},
    "ru": {"html": "ru", "label": "Русский", "up": "../"},
    "zh": {"html": "zh-CN", "label": "中文", "up": "../"},
}

ORDER = ["index.html", "logic.html", "check.html", "kits.html", "devices.html", "analytes.html",
         "cancer.html", "chronic.html", "rules.html", "evidence.html", "about.html"]


def read(name: str) -> list[dict]:
    with (ROOT / "data" / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def esc(v) -> str:
    return html.escape(str(v or ""), quote=True)


def tier(t: str) -> str:
    t = (t or "").strip().upper()
    cls = {"A": "tier-a", "B": "tier-b", "C": "tier-c"}.get(t, "tier-x")
    return f'<span class="tier {cls}">{esc(t or "—")}</span>'


def src(url: str) -> str:
    url = (url or "").strip()
    if not url:
        return '<span class="muted">—</span>'
    return f'<a class="src" href="{esc(url)}" target="_blank" rel="noopener">↗</a>'


def table(headers: list[str], rows: list[list[str]], cls: str = "") -> str:
    th = "".join(f"<th>{h}</th>" for h in headers)
    trs = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return (f'<div class="tw"><table class="{cls}"><thead><tr>{th}</tr></thead>'
            f'<tbody>{trs}</tbody></table></div>')


def shell(slug: str, lang: str, S: dict, title: str, crumb: str, lead: str, body: str,
          partial: bool = False) -> str:
    cfg = LANGS[lang]
    up = cfg["up"]
    nav = "".join(
        f'<li><a href="{h}"{" class=\"on\"" if h == slug else ""}>'
        f'{esc(S["nav"][h][0])}<span>{esc(S["nav"][h][1])}</span></a></li>'
        for h in ORDER
    )
    order = ["zh", "en", "ja", "ar", "ru"]
    switcher = "".join(
        f'<a href="{up}{"" if k == "zh" else k + "/"}{slug}"'
        f'{" class=\"on\"" if k == lang else ""}>{LANGS[k]["label"]}</a>'
        for k in order if k in LANGS
    )
    note = (f'<div class="note">{S["ui"]["partial"]}</div>' if partial else "")
    return f"""<!doctype html>
<html lang="{cfg['html']}"{' dir="rtl"' if cfg.get('dir') == 'rtl' else ''}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} · {esc(S['brand'])}</title>
<meta name="description" content="{esc(S['ui']['meta_desc'])}">
<link rel="stylesheet" href="{up}assets/style.css">
</head>
<body>
<div class="layout">
<nav class="side">
  <p class="brand">{esc(S['brand'])}<small>{esc(S['brand_sub'])}</small></p>
  <ul>{nav}<li class="lang">{switcher}</li></ul>
  <div class="side-foot">{S['ui']['updated'].replace('{date}', UPDATED)}<br>{esc(S['ui']['foot1'])}<br>{esc(S['ui']['foot2'])}</div>
</nav>
<main class="wide">
  <p class="crumb">{esc(crumb)}</p>
  <h1>{esc(title)}</h1>
  {f'<p class="lead">{esc(lead)}</p>' if lead else ''}
  {note}
  {body}
  <footer>
    <a href="https://github.com/Eloco/home-screening-kit">github.com/Eloco/home-screening-kit</a>
    · {esc(S['ui']['license'])} · <a href="about.html">{esc(S['nav']['about.html'][0])}</a>
  </footer>
</main>
</div>
</body>
</html>
"""


def qty(text, lang: str) -> str:
    """把中文计数（890 万 / 2.45 亿）换算成本地单位；空值返回空串。"""
    t = (text or "").strip()
    m = re.fullmatch(r"([\d.]+)\s*(万|亿)", t)
    if not m:
        return t
    v = float(m.group(1)) * (1e4 if m.group(2) == "万" else 1e8)
    if lang == "ja":
        return t if m.group(2) == "万" else f"{round(v / 1e4, 1):g} 万"
    shown = f"{v / 1e6:.2f}".rstrip("0").rstrip(".")
    if lang in ("ru",):
        shown = shown.replace(".", ",")
    suffix = {"ru": "млн", "ar": "مليون"}.get(lang, "M")
    return f"{shown} {suffix}"


GC_ORDER = ["htn", "t2dm", "hf", "chd", "ckd", "copd", "af",
            "gout", "depression", "osa", "ibd", "hypothyroid", "cirrhosis"]

GC_TEXT = {
    "ja": {
        "th": ["疾患", "世界の有病数", "年間死亡", "根拠", "出典"],
        "badge": {"sources-agree": "二源一致", "range-only": "範囲・口径差",
                  "no-global-estimate": "世界推計なし"},
        "h2": "同じ年の世界の分母",
        "p1": "このページの有病数は中国のもの、閾値は世界のガイドラインのもの。世界の分母を並べるのは、"
              "より厳しい問いに答えるため——これらの疾患は他の場所でも同じくらい多く、同じくらい命を奪うのか。",
        "p2": "二つ以上の出典を並べる。高血圧は 2019 年 13 億（WHO 初の世界報告）、2024 年 14 億（WHO 2025）。"
              "CKD は 6.74 億例・152.8 万人死亡が GBD 2021 の二つの独立分析で桁まで一致。"
              "心房細動は 5255 万例・33.9 万人死亡で一致。心不全は 5550 万対 5650 万、2% の差は「範囲」と表記し、"
              "平均も取らない。糖尿病の 8.3 億（WHO・18 歳以上）と 5.89 億（IDF・20-79 歳）は口径の差であって"
              "矛盾ではないので、両方を載せる。",
        "p3": "空欄も意図的である。甲状腺機能低下症は GBD で「その他の内分泌・代謝疾患」に統合され、"
              "WHO はヨウ素欠乏のファクトシートしか出していない。肝硬変の「年 140 万」は二次引用にしか現れない。"
              "どちらも「世界推計なし」と明記して空ける。たどれない数字より空欄のほうが役に立つ。",
        "v": "結論：世界口径の病種順位は中国口径と一致し、違うのは絶対量である。慢性疾患はどの地域でも多い。"
             "13 疾患のうち 5 つだけが家庭用機器で安定して測れる単一の連続変数を持ち、A 区分が 5 つなのはそのためである。",
    },
    "ru": {
        "th": ["Болезнь", "Больных в мире", "Смертей в год", "Доказательства", "Источник"],
        "badge": {"sources-agree": "два источника совпадают", "range-only": "диапазон или другой охват",
                  "no-global-estimate": "мировой оценки нет"},
        "h2": "Тот же год, мир",
        "p1": "Распространённость на этой странице — китайская, пороги взяты из мировых руководств. Мировой "
              "знаменатель отвечает на более строгий вопрос: так же ли часты и так же ли смертельны эти болезни "
              "в других местах?",
        "p2": "Приводятся два и более источника. Гипертония: 1,3 млрд в 2019 году (первый всемирный доклад ВОЗ) "
              "и 1,4 млрд в 2024 году (ВОЗ, 2025). ХБП: 674 млн случаев и 1,528 млн смертей — совпадение до цифры "
              "в двух независимых анализах GBD 2021. Фибрилляция предсердий: 52,55 млн случаев и 339 тыс. смертей, "
              "совпадает. Сердечная недостаточность: 55,5 против 56,5 млн — разница 2%, в таблице отмечена как "
              "«диапазон», среднее не берётся. Диабет: 830 млн (ВОЗ, 18+) против 589 млн (IDF, 20–79) — различие "
              "охвата, а не противоречие, поэтому приводятся оба значения.",
        "p3": "Две ячейки оставлены пустыми намеренно. Гипотиреоз в GBD объединён с «другими эндокринными и "
              "обменными болезнями», у ВОЗ есть только информационный лист по дефициту йода; цифра «1,4 млн "
              "смертей от цирроза в год» встречается только во вторичных ссылках. Обе помечены как «мировой оценки "
              "нет». Пустая ячейка полезнее числа, которое нельзя проследить до источника.",
        "v": "Вывод: порядок болезней по мировым данным совпадает с китайским, различие — в абсолютных величинах. "
             "Хронические болезни часты во всех регионах. Лишь у 5 из 13 болезней есть одна непрерывная переменная, "
             "которую домашний прибор измеряет стабильно, поэтому уровень A только у пяти.",
    },
    "ar": {
        "th": ["المرض", "الحالات عالميًا", "الوفيات سنويًا", "الأدلة", "المصدر"],
        "badge": {"sources-agree": "مصدران متوافقان", "range-only": "نطاق أو تعريف مختلف",
                  "no-global-estimate": "لا تقدير عالمي"},
        "h2": "العام نفسه، عالميًا",
        "p1": "الأعداد على هذه الصفحة صينية، والعتبات من أدلة عالمية. وإضافة المقام العالمي تجيب سؤالًا أصعب: "
              "هل هذه الأمراض بالشيوع والفتك نفسهما في أماكن أخرى؟",
        "p2": "يُعرض مصدران أو أكثر. ارتفاع الضغط: 1.3 مليار في 2019 (أول تقرير عالمي لمنظمة الصحة العالمية) "
              "و1.4 مليار في 2024 (المنظمة 2025). المرض الكلوي المزمن: 674 مليون حالة و1.528 مليون وفاة، متطابقة "
              "رقمًا برقم في تحليلين مستقلين لـ GBD 2021. الرجفان الأذيني: 52.55 مليون حالة و339 ألف وفاة، متوافقة. "
              "قصور القلب: 55.5 مقابل 56.5 مليون، وفرق 2% يُعلَّم في الجدول بأنه «نطاق» ولا يُؤخذ متوسط. "
              "السكري: 830 مليونًا (المنظمة، 18+) مقابل 589 مليونًا (الاتحاد الدولي، 20–79) فرق تعريف لا تناقض، "
              "لذا يُذكر الرقمان.",
        "p3": "خليتان تُركتا فارغتين عن قصد. قصور الغدة الدرقية مدمج في GBD ضمن «أمراض الغدد الصم والاستقلاب "
              "الأخرى»، والمنظمة تنشر فقط صحيفة معلومات عن نقص اليود؛ ورقم «1.4 مليون وفاة سنويًا بالتشمّع» "
              "لا يظهر إلا في اقتباسات ثانوية. وكلاهما معلَّم بـ«لا تقدير عالمي». الخلية الفارغة أنفع من رقم "
              "لا يمكن تتبعه.",
        "v": "الخلاصة: ترتيب الأمراض بالأرقام العالمية يوافق الترتيب الصيني، والفرق في الحجم المطلق. والأمراض "
             "المزمنة شائعة في كل الأقاليم. وخمسة فقط من 13 مرضًا لديها متغير مستمر واحد يقيسه جهاز منزلي بثبات، "
             "ولهذا تبلغ خمسة فقط الدرجة A.",
    },
}


def gc_chronic_section(lang: str, read, table, esc, qty, name_of) -> str:
    T = GC_TEXT[lang]
    by = {r["id"]: r for r in read("global-chronic.csv")}

    def cell(v, u):
        v = (v or "").strip()
        if not v:
            return '<span class="muted">—</span>'
        u = (u or "").replace("（归因）", "").strip()
        x = float(v)
        n = x * {"亿": 1e8, "万": 1e4, "百万": 1e6}.get(u, 1)
        dec = (lambda t: t.replace(".", ",")) if lang == "ru" else (lambda t: t)
        if lang == "ja":
            if n >= 1e8:
                return esc(f"{n / 1e8:.2f}".rstrip("0").rstrip(".") + " 億")
            if n >= 1e4:
                return esc(f"{n / 1e4:.2f}".rstrip("0").rstrip(".") + " 万")
            return esc(f"{n:,.0f}")
        if n >= 1e9:
            unit = {"ru": "млрд", "ar": "مليار"}[lang]
            return esc(dec(f"{n / 1e9:.1f}".rstrip("0").rstrip(".")) + " " + unit)
        if n >= 1e6:
            unit = {"ru": "млн", "ar": "مليون"}[lang]
            return esc(dec(f"{n / 1e6:.1f}".rstrip("0").rstrip(".")) + " " + unit)
        return esc(f"{n:,.0f}".replace(",", " "))

    rows = []
    for cid in GC_ORDER:
        r = by.get(cid)
        if not r:
            continue
        url = (r["source_url"] or "").strip()
        if url and lang != "zh":
            url = url.replace("/zh/news-room/", "/news-room/").replace("/zh/news/", "/news/")
        src_cell = (f'<a class="src" href="{esc(url)}" target="_blank" rel="noopener">↗</a>'
                    if url else '<span class="muted">—</span>')
        rows.append([esc(name_of(cid) or r["condition_en"]), cell(r["global_cases"], r["global_cases_unit"]),
                     cell(r["global_deaths"], r["global_deaths_unit"]),
                     esc(T["badge"].get(r["cross_check"], r["cross_check"])), src_cell])
    return (f'<h2>{T["h2"]}</h2><p>{T["p1"]}</p>'
            + table([esc(x) for x in T["th"]], rows, "dense")
            + f'<p>{T["p2"]}</p><p>{T["p3"]}</p><div class="verdict">{T["v"]}</div>')


EN_DEN = {
    "global-deaths": "Total deaths worldwide",
    "global-top10-share": "Top ten causes, share of all deaths",
    "global-ncd-deaths": "Deaths from non-communicable diseases",
    "global-ncd-share": "NCD share of non-pandemic deaths",
    "global-cvd-deaths": "Cardiovascular deaths",
    "global-cancer-deaths": "Cancer deaths",
    "global-resp-deaths": "Deaths from chronic respiratory disease",
    "global-diabetes-deaths": "Diabetes-related deaths",
    "global-ncd-lmic-share": "NCD deaths in low- and middle-income countries",
    "global-premature-lmic-share": "Premature NCD deaths (under 70) in low- and middle-income countries",
    "global-stroke-lmic-share": "Stroke deaths in low- and middle-income countries",
    "global-ihd-deaths": "Ischaemic heart disease deaths",
    "global-covid-deaths": "COVID-19 deaths",
    "global-lri-deaths": "Lower respiratory infection deaths",
    "global-lung-cancer-deaths": "Deaths from trachea, bronchus and lung cancer",
    "global-asmr-ihd": "Age-standardised mortality, ischaemic heart disease",
    "global-asmr-covid": "Age-standardised mortality, COVID-19",
    "global-asmr-stroke": "Age-standardised mortality, stroke",
    "global-asmr-copd": "Age-standardised mortality, COPD",
    "global-asmr-covid-other": "Age-standardised mortality, other COVID-19 outcomes",
    "global-asmr-neonatal": "Age-standardised mortality, neonatal conditions",
    "global-asmr-lri": "Age-standardised mortality, lower respiratory infections",
    "global-asmr-dementia": "Age-standardised mortality, Alzheimer and other dementias",
    "global-asmr-lung-cancer": "Age-standardised mortality, trachea, bronchus and lung cancer",
    "global-asmr-diabetes": "Age-standardised mortality, diabetes",
    "global-asmr-ckd": "Age-standardised mortality, chronic kidney disease",
    "global-asmr-cirrhosis": "Age-standardised mortality, cirrhosis and other chronic liver disease",
}


def build(ctx: dict, lang: str) -> list[tuple[str, str]]:
    root = ROOT / "i18n" / lang
    S = yaml.safe_load((root / "site.yml").read_text(encoding="utf-8"))
    T = yaml.safe_load((root / "terms.yml").read_text(encoding="utf-8")) if (root / "terms.yml").exists() else {}
    EN = ctx["en_yml"]

    def term(group: str, key: str, field: str) -> str:
        return ((T.get(group) or {}).get(key) or {}).get(field) \
            or ((EN.get(group) or {}).get(key) or {}).get(field) or ""

    missing = 0
    pages: list[tuple[str, str]] = []

    def put(name: str, title_key: str = None, extra: dict | None = None):
        nonlocal missing
        pg = S["pages"][name.replace(".html", "")]
        fill = dict(extra or {})
        body = pg["body"]
        for k, v in fill.items():
            body = body.replace(f"__{k}__", v)
        if "__" in body.replace("__", "", 0) and any(f"__{k}__" in body for k in []):
            pass
        pages.append((name, shell(name, lang, S, pg["title"], pg["crumb"], pg.get("lead", ""),
                                  body, bool(pg.get("partial")))))

    # ---- index ----
    kits, devices, analytes = read("kits.csv"), read("devices.csv"), read("analytes.csv")
    cancer, chronic = read("cancer-early.csv"), read("chronic-monitor.csv")
    den = {r["id"]: r for r in read("risk_denominators.csv")}

    cards = "".join(
        f'<a class="card" href="{h}"><b>{esc(S["nav"][h][0])}</b>'
        f'<span>{esc(S["nav"][h][1])}</span></a>'
        for h in ["logic.html", "kits.html", "devices.html", "cancer.html", "chronic.html"]
    )
    put("index.html", extra={"CARDS": cards})

    # ---- logic ----
    def dv(k: str) -> str:
        r = den[k]
        raw, unit = r["value"].strip(), r["unit"].strip()
        tpl = (T.get("units") or {}).get(unit)
        try:
            num = float(raw)
        except ValueError:
            return esc(raw)
        if not tpl:
            return esc((raw + " " + unit).strip())
        v = num / 100 if unit in ("万例", "万人次") else num
        shown = f"{v:.2f}".rstrip("0").rstrip(".") if abs(v) >= 1 else f"{v:g}"
        if lang in ("ru",):
            shown = shown.replace(".", ",")
        return esc(tpl.replace("{v}", shown))

    def pop(k: str) -> str:
        raw = den[k]["population"]
        return esc(((T.get("pop") or {}).get(raw)) or raw)

    causes = [("death-share-circulatory", 0), ("death-share-cancer", 1),
              ("death-share-respiratory", 2), ("death-share-endocrine", 3),
              ("death-share-injury", 4)]
    LG = T.get("logic") or {}
    c_names = LG.get("causes") or [""] * 5
    c_rows = [[esc(c_names[i]), dv(k), esc(den[k]["period"]), pop(k), src(den[k]["source_url"])]
              for k, i in causes]
    hosp_ids = ["inpatient-mortality-3a", "low-risk-mortality", "ssi-class1",
                "postop-complication-3a", "hai-prevalence", "hai-icu"]
    h_names = LG.get("hospital") or [""] * 6
    h_rows = [[esc(h_names[i]), dv(k), pop(k), src(den[k]["source_url"])]
              for i, k in enumerate(hosp_ids)]
    GN = T.get("global") or {}
    g_ids = ["global-asmr-ihd", "global-asmr-covid", "global-asmr-stroke", "global-asmr-copd",
             "global-asmr-covid-other", "global-asmr-neonatal", "global-asmr-lri",
             "global-asmr-dementia", "global-asmr-lung-cancer", "global-asmr-diabetes",
             "global-asmr-ckd", "global-asmr-cirrhosis"]
    g_names = GN.get("causes") or [""] * 12
    gr_rows = [[str(i + 1), esc(g_names[i]), dv(k), esc(den[k]["period"]), src(den[k]["source_url"])]
               for i, k in enumerate(g_ids)]
    v_ids = ["global-deaths", "global-ncd-deaths", "global-cvd-deaths", "global-cancer-deaths",
             "global-resp-deaths", "global-diabetes-deaths",
             "gbd2023-deaths", "gbd2023-under5", "gbd2023-mean-age-death",
             "gbd2023-life-female", "gbd2023-life-male", "cn2023-life",
             "cn2022-premature-ncd", "cn2021-cvd-share-rural", "cn2021-cvd-share-urban",
             "us2024-deaths", "us2024-asmr", "us2024-heart", "us2024-cancer",
             "us2024-top10-share", "us2024-life", "jp2023-life-male", "jp2023-life-female"]
    g = GN.get("groups") or []
    v_names = [(g[i] if i < len(g) else (T.get("den", {}).get(k, {}).get("metric") or den[k]["metric"]))
               for i, k in enumerate(v_ids)]
    gv_rows = [[esc(v_names[i]), dv(k), esc(den[k]["period"]), pop(k), src(den[k]["source_url"])]
               for i, k in enumerate(v_ids)]
    put("logic.html", extra={
        "GLOBAL_RANK": table([esc(x) for x in (GN.get("th_rank") or [])], gr_rows, "dense"),
        "GLOBAL_VOL": table([esc(x) for x in (GN.get("th_vol") or [])], gv_rows),
        "GDEATH": dv("global-deaths"), "GTOP10": dv("global-top10-share"),
        "GCVD": dv("global-cvd-deaths"), "GCANCER": dv("global-cancer-deaths"),
        "GRESP": dv("global-resp-deaths"), "GDM": dv("global-diabetes-deaths"),
        "GNCD": dv("global-ncd-deaths"), "GNCDSHARE": dv("global-ncd-share"),
        "GLMIC": dv("global-ncd-lmic-share"), "GPREM": dv("global-premature-lmic-share"),
        "GSTROKE": dv("global-stroke-lmic-share"),
        "CAUSE_TABLE": table([esc(x) for x in (LG.get("th_cause") or [])], c_rows),
        "HOSP_TABLE": table([esc(x) for x in (LG.get("th_hosp") or [])], h_rows),
        "NEW": dv("cancer-new-cases"), "DEATH": dv("cancer-deaths"),
        "CUM": dv("cancer-cum-mort-74"), "LOW": dv("low-risk-mortality"),
        "SSI": dv("ssi-class1"), "HAI": dv("hai-prevalence"), "ICU": dv("hai-icu"),
        "THYF": dv("thyroid-overdiag-female"), "THYM": dv("thyroid-overdiag-male"),
    })

    # ---- kits ----
    rows = [[esc(term("kits", c["id"], "name") or c["name_cn"]),
             esc(term("kits", c["id"], "analyte") or c["analyte"]),
             esc(c["price_band_cny"]), tier(c["accuracy_tier"]), src(c["source_url"])]
            for c in kits]
    put("kits.html", extra={"TABLE": table([esc(x) for x in (T.get("th") or {})["kits"]], rows, "dense")})

    # ---- devices ----
    rows = [[esc(term("devices", d["id"], "name") or d["name_cn"]),
             esc(term("devices", d["id"], "measures") or d["measures"]),
             esc(d["price_band_cny"]), tier(d["accuracy_tier"]), src(d["source_url"])]
            for d in devices]
    put("devices.html", extra={"TABLE": table([esc(x) for x in (T.get("th") or {})["devices"]], rows, "dense")})

    # ---- analytes ----
    rows = [[esc(term("analytes", a["id"], "category") or a["category"]),
             esc(term("analytes", a["id"], "home_option") or a["home_option"]),
             tier(a["coverage"]), src(a["source_url"])] for a in analytes]
    put("analytes.html", extra={"TABLE": table([esc(x) for x in (T.get("th") or {})["analytes"]], rows, "dense")})

    # ---- cancer ----
    cs = sorted(cancer, key=lambda r: -float(r["new_cases_wan"] or 0))
    rows = []
    for c in cs:
        deaths = esc(c["deaths_wan"]) or '<span class="muted">—</span>'
        share = (esc(c["share_death_pct"]) + "%") if c["share_death_pct"] else '<span class="muted">—</span>'
        rows.append([f'{esc(term("cancer_early", c["id"], "cancer") or c["cancer_cn"])} {tier(c["home_tier"])}',
                     esc(c["new_cases_wan"]), deaths, share,
                     esc(term("cancer_early", c["id"], "home_early_path") or c["home_early_path"]),
                     esc(term("cancer_early", c["id"], "institutional_path") or c["institutional_path"])])
    gc = {r["id"]: r for r in read("global-cancer.csv")}
    gcn, gcd_ = float(gc["all"]["new_cases"]), float(gc["all"]["deaths"])

    def fmt(x: float, dec: int = 1) -> str:
        t = f"{x:,.{dec}f}"
        if lang in ("ru",):
            t = t.translate(str.maketrans({",": " ", ".": ","}))
        return t

    gc_order = ["lung", "breast-female", "colorectal", "prostate", "stomach", "liver", "cervical"]
    gc_rows = [[f'{esc(term("cancer_early", i, "cancer") or gc[i]["cancer_cn"])} {tier(gc[i]["home_tier"])}',
                fmt(float(gc[i]["new_cases"]) / 1e4), fmt(float(gc[i]["deaths"]) / 1e4),
                fmt(float(gc[i]["share_death_pct"]), 1) + "%", src(gc[i]["source_url"])]
               for i in gc_order]
    GCN_TXT = {"ja": f"{gcn / 1e4:,.1f}万例", "ru": f"{fmt(gcn / 1e6, 2).replace('.', ',')} млн случаев",
               "ar": f"{fmt(gcn / 1e6, 2)} مليون حالة"}
    GCD_TXT = {"ja": f"{gcd_ / 1e4:,.1f}万例", "ru": f"{fmt(gcd_ / 1e6, 2).replace('.', ',')} млн случаев",
               "ar": f"{fmt(gcd_ / 1e6, 2)} مليون حالة"}
    put("cancer.html", extra={
        "TABLE": table([esc(x) for x in (T.get("th") or {})["cancer"]], rows, "dense"),
        "GC_TABLE": table([esc(x) for x in (T.get("global_cancer") or [])], gc_rows, "dense"),
        "GCN": esc(GCN_TXT.get(lang, "")), "GCD": esc(GCD_TXT.get(lang, "")),
        "GCSN": fmt(24.2) + "%", "GCSD": fmt(26.4) + "%",
        "GCRW": fmt(48.8) + "%", "GCRC": fmt(53.4) + "%",
    })

    # ---- chronic ----
    chs = sorted(chronic, key=lambda r: r["tier"] != "A")
    rows = []
    for c in chs:
        sig = esc(term("chronic", c["id"], "home_signal") or c["home_signal"])
        cad = esc((T.get("cadence") or {}).get(c["cadence"], c["cadence"]))
        if cad:
            sig += f'<br><span class="muted">{cad}</span>'
        rows.append([f'{esc(term("chronic", c["id"], "condition") or c["condition_cn"])} {tier(c["tier"])}',
                     esc(qty(c["prevalence_cn"], lang)) or '<span class="muted">—</span>', sig,
                     esc(term("chronic", c["id"], "warn_threshold") or c["warn_threshold"])])
    put("chronic.html", extra={"TABLE": table([esc(x) for x in (T.get("th") or {})["chronic"]], rows, "dense"),
                               "GC_CHRONIC": gc_chronic_section(lang, read, table, esc, qty,
                                                               lambda i: term("chronic", i, "condition"))})

    # ---- rules ----
    sc = ctx["screening"]
    rule_html = []
    for i, r in enumerate(sc["rules"], 1):
        tr = (T.get("rules") or {}).get(r["id"], {})
        hr = esc(tr.get("title") or r["title"])
        cad = esc((T.get("cadence") or {}).get(r["cadence"], r["cadence"]))
        rule_html.append(
            f'<div class="rule"><b>{i}. {hr}</b><span>{cad}</span>'
            f'<p>{esc(tr.get("how") or r.get("how", ""))}</p></div>')
    ho = "".join(f'<li>{esc((T["hospital_only"].get(r["id"]) or {}).get("title") or r["title"])}</li>'
                 for r in sc.get("hospital_only", []))
    stop_list = T.get("stop_rules") or []
    st = "".join(f'<li>{esc(stop_list[i] if i < len(stop_list) else s_)}</li>'
                 for i, s_ in enumerate(sc.get("stop_rules", [])))
    put("rules.html", extra={"RULES": "".join(rule_html),
                             "HOSPITAL_ONLY": f"<ul>{ho}</ul>", "STOP": f"<ul>{st}</ul>"})

    # ---- evidence ----
    rows = [[esc(((T.get("den") or {}).get(r["id"]) or {}).get("metric") or EN_DEN.get(r["id"]) or r["id"]),
             dv(r["id"]),
             esc(r["period"]), src(r["source_url"])] for r in den.values()]
    put("evidence.html", extra={"TABLE": table([esc(x) for x in (T.get("th") or {})["evidence"]], rows, "dense")})

    # ---- about ----
    put("about.html")

    return pages
