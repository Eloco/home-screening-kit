"""英文版页面构建。由 build_site.py 调用，输出到 site/en/。

英文版携带完整表格与精简叙述；长注释（note 列）按 i18n 政策不翻译。
"""
from __future__ import annotations

SAMPLE_EN = {
    "指尖血": "Fingerprick blood",
    "指尖血干片": "Dried fingerprick blood spot",
    "晨尿中段": "First-morning midstream urine",
    "粪便": "Stool",
    "阴道分泌物": "Vaginal self-sample",
    "鼻咽拭子": "Nasopharyngeal swab",
}

CHRONIC_CADENCE = {
    "每日晨起排尿后、早饭前固定称重": "Daily, after voiding, before breakfast, same scale",
    "连测 7 天，早晚各 1 次、每次 2 遍": "7 consecutive days, morning and evening, 2 readings each",
    "HbA1c 每 3–6 个月；空腹血糖每周 1–2 次": "HbA1c every 3–6 months; fasting glucose 1–2×/week",
    "每月 1 次": "Monthly",
    "每周 1 次，加重期每日": "Weekly, daily during flares",
    "持续被动监测": "Continuous passive monitoring",
    "每日": "Daily",
    "每 3–6 个月": "Every 3–6 months",
    "每月": "Monthly",
    "每 2–4 周": "Every 2–4 weeks",
    "每日夜间": "Nightly",
    "每周": "Weekly",
}

RULE_EN = {
    "r-bp-baseline": ("Home blood pressure baseline", "Yearly for healthy adults; every 3 months with a family history or known elevation.",
                      "Upper-arm cuff, 7 days, morning and evening, 2 readings per sitting, take the mean.",
                      "BP", "<135/85 mmHg", ">=135/85 mmHg"),
    "r-metabolic-panel": ("Annual minimal invasive panel", "Yearly, fixed to the same month for comparability.",
                          "One dried blood spot card or one venous draw: lipids, HbA1c, fasting glucose.",
                          "LDL-C / HbA1c / glucose", "<3.4 mmol/L / <5.7% / <6.1 mmol/L", "above those cut-offs"),
    "r-lipid-selfmeter": ("Lipid self-meter", "Only if you cannot get a venous draw.",
                          "Dry-chemistry meter; accuracy varies widely across devices, so trend over absolute values.",
                          "Total cholesterol", "device-dependent", "device-dependent"),
    "r-uric-acid": ("Blood uric acid", "Every 6 months; every 3 months with a gout history.",
                    "Uricase strip and meter, fasting fingerprick in the morning.",
                    "Uric acid", "male <420, female <360 umol/L", ">=420 / >=360 umol/L"),
    "r-fit": ("Faecal immunochemical test (FIT)", "Yearly from 45, or earlier with a family history.",
              "Self-collected kit, single sample, posted to a lab.",
              "Faecal haemoglobin", "negative", "positive (needs colonoscopy)"),
    "r-hp-screen": ("Helicobacter pylori stool antigen", "Once, then again only if treated.",
                    "Stool antigen self-test; stop PPIs 2 weeks before.",
                    "H. pylori antigen", "negative", "positive"),
    "r-hpv-self": ("HPV self-sampling", "Every 5 years from 30, together with or instead of cytology where validated.",
                   "Vaginal self-sample, PCR for high-risk HPV DNA.",
                   "High-risk HPV DNA", "negative", "positive (needs triage)"),
    "r-urine-dip": ("Urine dipstick, 10 parameters", "Quarterly; monthly with known kidney disease.",
                    "First-morning midstream urine, read at the stated time, not later.",
                    "Leukocytes / blood / protein", "all negative", "any positive on 2 consecutive tests"),
    "r-rhythm-watch": ("Rhythm watch alert", "Continuous; act only on an alert.",
                       "Consumer ECG/PPG watch; treat a notification as a reason for an ECG, not a diagnosis.",
                       "Rhythm", "no AFib notification", "AFib notification"),
    "r-body-trend": ("Weight and waist trend", "Weekly, same conditions.",
                     "Wi-Fi scale and tape; the trend matters, the single reading does not.",
                     "Weight", "<1 kg week-to-week drift", ">=2 kg in a month unexplained"),
}

CERT_EN = {
    "bp-arm": "Choose a model validated to ESH/AAMI/ISO 81060-2",
    "bp-watch": "Guangdong registration 20242071034 (Class II medical device)",
    "watch-ecg": "Manufacturer reports FDA clearance; not a Chinese device registration",
}

STOP_EN = [
    "Unexplained weight loss over 5%",
    "Fever or night sweats lasting more than two weeks",
    "Change in bowel habit, or blood in stool",
    "New lump, or a mole that changes",
    "Persistent hoarseness or a cough lasting over three weeks",
    "Abnormal bleeding",
    "Any positive FIT or HPV result",
    "Chest pain, or breathlessness at rest",
    "Neurological deficit of any kind",
]

EXCLUDED_EN = [
    "Tumour marker panels in asymptomatic people: high false-positive rate, each positive triggers invasive workup",
    "Thyroid ultrasound screening in asymptomatic adults: about 83% of urban female thyroid cancer cases are attributed to overdiagnosis",
    "Whole-body PET-CT screening: high radiation dose and high false-positive cost, no evidence in healthy people",
    "Consumer genetic susceptibility panels: most variants explain little individual risk",
]

HERO_EN = """
<div class="hero">
  <div class="num">11.5%</div>
  <p class="cap">Share of China's 2022 cancer deaths that home testing can genuinely reach:
  colorectal 9.3% + cervical 2.2%. Another 10.1% (stomach) is reachable only at the H. pylori stage.
  <strong>About 78% has no home pathway at all.</strong></p>
</div>
"""


def _m(v: str) -> str:
    """把 '890 万' / '2.45 亿' 转成英文数量级。"""
    v = (v or "").strip()
    if not v:
        return ""
    try:
        if "亿" in v:
            return f"{float(v.replace('亿', '').strip()) * 100:g}M"
        if "万" in v:
            return f"{float(v.replace('万', '').strip()) / 100:g}M"
    except ValueError:
        return v
    return v


GC_ORDER = ["htn", "t2dm", "hf", "chd", "ckd", "copd", "af",
            "gout", "depression", "osa", "ibd", "hypothyroid", "cirrhosis"]
GC_BADGE_EN = {"sources-agree": "two sources agree",
               "range-only": "range / scope differs",
               "no-global-estimate": "no global estimate"}


def _gc_num(v: str, unit: str) -> str:
    v = (v or "").strip()
    if not v:
        return '<span class="muted">-</span>'
    x = float(v)
    unit = (unit or "").strip()
    n = x * {"亿": 1e8, "万": 1e4, "百万": 1e6, "万人": 1e4}.get(unit, 1)
    if n >= 1e9:
        return f"{n / 1e9:.2f}".rstrip("0").rstrip(".") + " billion"
    if n >= 1e6:
        return f"{n / 1e6:.1f}".rstrip("0").rstrip(".") + " million"
    return f"{n:,.0f}"


def gc_chronic_section(ctx: dict) -> str:
    read, table, esc = ctx["read_csv"], ctx["table"], ctx["esc"]

    def a(url: str) -> str:
        url = (url or "").strip()
        if not url:
            return '<span class="muted">-</span>'
        return f'<a class="src" href="{esc(url)}" target="_blank" rel="noopener">source</a>'

    by = {r["id"]: r for r in read("global-chronic.csv")}
    rows = []
    for cid in GC_ORDER:
        r = by.get(cid)
        if not r:
            continue
        rows.append([esc(r["condition_en"]),
                     _gc_num(r["global_cases"], r["global_cases_unit"]),
                     _gc_num(r["global_deaths"], r["global_deaths_unit"].replace("（归因）", "")),
                     esc(GC_BADGE_EN.get(r["cross_check"], r["cross_check"])),
                     a(r["source_url"])])
    return """
<h2>The same year, worldwide</h2>
<p>The prevalence on this page is Chinese; the thresholds come from global guidelines. A global
denominator answers the harder question: are these conditions as common, and as lethal, elsewhere?</p>
""" + table(["Condition", "Global cases", "Deaths / year", "Evidence", "Source"], rows) + """
<p>Cross-checks are shown, not hidden. Hypertension: 1.3 billion in 2019 (WHO's first global report)
and 1.4 billion in 2024 (WHO 2025) - four years apart, same direction. CKD: 674 million cases and
1.528 million deaths, digit-for-digit identical in two independent GBD 2021 analyses (BMC Public
Health, Frontiers in Medicine). Atrial fibrillation: 52.5 million cases and 339,000 deaths, consistent
across Europace and Frontiers. Heart failure: 55.5 versus 56.5 million, a 2% spread - the table says
"range" rather than averaging or picking the flattering number. Diabetes: 830 million (WHO, 18+) versus
589 million (IDF, 20-79) is a difference in scope, not a contradiction, so both are listed.</p>
<p>Two cells stay empty on purpose. Hypothyroidism is folded into "other endocrine and metabolic
disorders" by GBD, and WHO publishes only an iodine-deficiency fact sheet; the widely repeated
"1.4 million cirrhosis deaths a year" appears only in secondary citations, with no primary table we
could verify. Both are marked <i>no global estimate</i>. An empty cell is more useful than a
good-looking number that cannot be traced.</p>
<div class="verdict">Conclusion: the global figures follow the same ranking as the Chinese ones;
the difference is absolute size. Chronic disease is common in every region. Five of thirteen
conditions have a single continuous variable a home device measures reliably, and that is why
five reach tier A.</div>
"""


def build(ctx: dict) -> list[tuple[str, str]]:
    page, table, read, tier, link, esc = (ctx["page"], ctx["table"], ctx["read_csv"],
                                          ctx["tier_badge"], ctx["link"], ctx["esc"])
    pages: list[tuple[str, str]] = []

    # ---------- overview ----------
    kits, cancer, chronic = read("kits.csv"), read("cancer-early.csv"), read("chronic-monitor.csv")
    tier_a = [c for c in chronic if c["tier"].strip().upper() == "A"]
    body = HERO_EN + f"""
<p>Scope is limited to check-up items <b>that can be done at home, where a wrong result costs
little</b>; items that need a machine are listed separately as hospital-only.</p>

<p>Three rules decide what is in scope:</p>
<ul>
<li><b>Only tests whose result changes what you do next.</b> If the number cannot change the next step, it is not here.</li>
<li><b>Prefer tests with known sensitivity and cheap false positives.</b> Tumour markers and whole-body PET-CT are excluded because the workup a positive triggers costs far more than the information is worth.</li>
<li><b>For irreversible disease, monitor the precursor of deterioration, not the disease.</b> Daily weight in heart failure and abdominal girth in cirrhosis buy days that "how am I doing" never does.</li>
</ul>

<h2>Where to start</h2>
<div class="cards">
  <a class="card" href="kits.html"><b>Test strips and self-collection kits</b><span>{len(kits)} categories, single use, tens to a few hundred yuan.</span></a>
  <a class="card" href="devices.html"><b>Reusable devices</b><span>Buy once. A cuff and a scale cover more decisions than any strip.</span></a>
  <a class="card" href="cancer.html"><b>Cancer early detection</b><span>{len(cancer)} sites, each with what home can and cannot do.</span></a>
  <a class="card" href="chronic.html"><b>Chronic disease</b><span>{len(chronic)} conditions, of which {len(tier_a)} close the loop at home.</span></a>
</div>

<h2>Minimum viable kit</h2>
<p>If you buy three things: <b>an upper-arm blood pressure cuff</b>, <b>a body-weight scale</b>,
and <b>10-parameter urine dipsticks</b>. That covers blood pressure, weight trend, and a coarse
screen of kidney and metabolic function, usually under 500 yuan, and all three have mild
consequences when falsely positive.</p>
<p>The next step up adds <b>a FIT kit</b> (colorectal cancer is the only cancer with solid
home-screening evidence) and <b>H. pylori stool antigen</b> (which reaches the infection stage of stomach cancer).</p>

<div class="note"><b>Read this block first:</b> of China's 2.5742 million cancer deaths in 2022, home testing can change
the outcome in about 11.5% (colorectal 9.3% + cervical 2.2%); stomach cancer's 10.1% covers only the H. pylori
infection step and cannot replace endoscopy. The remaining 78.4% (about 2.018 million deaths) has no home pathway:
lung 28.5%, liver 12.3%, oesophagus 7.3%, pancreas 4.1%, breast 2.9%, brain 2.2%, prostate 1.9%, bladder 1.6%,
together 60.8%; the other ~17.6% sits in cancers this table does not itemise (leukaemia, lymphoma, kidney, biliary
tract, ovary, corpus uteri) plus thyroid cancer, whose death share the registry table does not list. For these sites
home testing has nothing usable; low-dose CT, endoscopy, ultrasound and pathology are required, and most have no
effective population screening at all. Per-cancer list and sources: <a href="cancer.html">cancer coverage</a>.</div>
"""
    pages.append(("index.html", page("index.html", "How far can you get without a hospital",
                                     "Overview", body, lang="en")))

    # ---------- kits ----------
    en_ki = ctx["en_yml"].get("kits", {})
    rows = [[esc(en_ki.get(c["id"], {}).get("name", c["name_cn"])),
             esc(en_ki.get(c["id"], {}).get("analyte", c["analyte"])),
             esc(SAMPLE_EN.get(c["sample"], c["sample"])),
             esc(c["price_band_cny"]) + ("" if c["price_verified"].lower() == "true"
                                         else ' <span class="muted">(band)</span>'),
             tier(c["accuracy_tier"]), link(c["source_url"])] for c in kits]
    body = """
<p>Single-use consumables. Tier <b>A</b> means an independent validation study or a defined
international standard; <b>B</b> means manufacturer documentation with limited validation;
<b>C</b> means category-level evidence only. Long Chinese notes on timing and pitfalls are kept
on the <a href="../kits.html">Chinese page</a>, per the repository's translation policy.</p>
""" + table(["Item", "Analyte", "Sample", "Price band ¥", "Tier", "Source"], rows) + """
<h2>How to choose</h2>
<ul>
<li><b>Look at the cost of a false positive, not only accuracy.</b> Urine dipsticks run about 88% specificity, but a positive is rechecked with another dipstick. Tumour markers carry the same false-positive rate and a positive is rechecked with a CT and a needle.</li>
<li><b>FIT is the only cancer screen with hard evidence behind it at home.</b> Sensitivity 74–81%, specificity 93–94%. Under 50, positive predictive value is only 2.2%, so its value there is mainly exclusion.</li>
<li><b>HPV self-sampling</b> has a relative sensitivity of 0.96–0.99 against clinician-collected samples, the smallest gap of any self-test here.</li>
<li><b>Lipid self-meters are the weakest category.</b> Only Accutrend Plus reaches 92/89; CardioChek's total-cholesterol sensitivity is 57.1%. A venous panel is better value.</li>
</ul>
"""
    pages.append(("kits.html", page("kits.html", "Test strips and self-collection kits",
                                    "What to buy / single use", body,
                                    lead="Nine categories of single-use tests a person can buy, with price band, tier and known error.",
                                    lang="en")))

    # ---------- devices ----------
    dev = read("devices.csv")
    en_dv = ctx["en_yml"].get("devices", {})
    rows = [[esc(en_dv.get(d["id"], {}).get("name", d["name_cn"])),
             esc(en_dv.get(d["id"], {}).get("measures", d["measures"])),
             esc(d["price_band_cny"]) + ("" if d["price_verified"].lower() == "true"
                                         else ' <span class="muted">(band)</span>'),
             esc(CERT_EN.get(d["id"], d["certification_cn"].strip())) or '<span class="muted">—</span>',
             tier(d["accuracy_tier"]), link(d["source_url"])] for d in dev]
    body = """
<p>Bought once, used for years. Their real value is turning a single measurement into a trend:
one reading of 142 means nothing, a seven-day mean of 142 does.</p>
""" + table(["Device", "Measures", "Price band ¥", "Registration", "Tier", "Source"], rows) + """
<h2>Two lessons</h2>
<ul>
<li><b>Choose upper-arm cuffs, not wrist cuffs.</b> Wrist devices are posture-sensitive and repeat poorly. The exception is a wrist watch with a medical device registration where the cuff is built into the strap.</li>
<li><b>A watch's AFib notification is a notification.</b> Vendor figures of 98.5/99.3 come from vendor studies; an independent meta-analysis puts sensitivity and specificity near 0.79/0.91. An alert is a reason to get an ECG, not a reason to relax.</li>
</ul>
"""
    pages.append(("devices.html", page("devices.html", "Reusable devices",
                                       "What to buy / long term", body,
                                       lead="Six device categories worth the one-time spend, chosen by whether they convert a reading into a trend.",
                                       lang="en")))

    # ---------- analytes ----------
    an = read("analytes.csv")
    en_an = ctx["en_yml"].get("analytes", {})
    rows = [[esc(en_an.get(a["id"], {}).get("category", a["category"])),
             esc(en_an.get(a["id"], {}).get("home_option", a["home_option"])),
             tier(a["coverage"]), link(a["source_url"])] for a in an]
    body = """
<p>A routine check-up split into 18 analyte categories, each answering one question:
<b>how far can home get.</b> Coverage <b>A</b> means the home result can drive a decision,
<b>B</b> means screening only, <b>C</b> means no home pathway exists. The hospital method for each
category is listed on the <a href="../analytes.html">Chinese page</a>.</p>
""" + table(["Category", "Home option", "Coverage", "Source"], rows) + """
<h2>The structural gap</h2>
<p>Six of eighteen categories — imaging, endoscopy, histopathology, cardiac function, bone density,
and most tumour markers — have no home pathway at all. Not because the hardware is expensive, but
because they require either penetrating the body or taking a sample invasively. This is the part
that the "home alternative" narrative must not blur.</p>
"""
    pages.append(("analytes.html", page("analytes.html", "Coverage of routine check-up analytes",
                                        "What to measure", body,
                                        lead="18 analyte categories, graded A/B/C by what a person can actually reach at home.",
                                        lang="en")))

    # ---------- cancer ----------
    cancer_sorted = sorted(cancer, key=lambda r: -float(r["new_cases_wan"] or 0))
    en_ca = ctx["en_yml"].get("cancer_early", {})
    rows = []
    for c in cancer_sorted:
        tr = en_ca.get(c["id"], {})
        deaths = esc(c["deaths_wan"]) or '<span class="muted">—</span>'
        share = (esc(c["share_death_pct"]) + "%") if c["share_death_pct"] else '<span class="muted">—</span>'
        name_cell = f'{esc(tr.get("cancer", c["cancer_cn"]))} {tier(c["home_tier"])}'
        rows.append([name_cell, esc(c["new_cases_wan"]), deaths, share,
                     esc(tr.get("home_early_path", c["home_early_path"])) or '<span class="muted">none</span>',
                     esc(tr.get("institutional_path", c["institutional_path"]))])
    gcw = {r["id"]: r for r in ctx["read_csv"]("global-cancer.csv")}
    gn_en = float(gcw["all"]["new_cases"]) / 1e4
    gd_en = float(gcw["all"]["deaths"]) / 1e4
    g_order = ["lung", "breast-female", "colorectal", "prostate", "stomach", "liver", "cervical"]
    g_rows = []
    for i in g_order:
        r = gcw[i]
        tr = en_ca.get(i, {})
        g_rows.append([f'{esc(tr.get("cancer", r["cancer_en"]))} {tier(r["home_tier"])}',
                       f'{float(r["new_cases"]) / 1e4:.1f}', f'{float(r["deaths"]) / 1e4:.1f}',
                       esc(r["share_death_pct"]) + "%", link(r["source_url"], "source")])
    body = """
<p>Sorted by 2022 new cases in China. Home tier <b>A</b> means a home pathway with real evidence;
<b>B</b> means only one link in the chain (usually the infection); <b>C</b> means none.</p>
""" + table(["Cancer", "New (10k)", "Deaths (10k)", "Share", "Home path", "Hospital path"], rows, cls="dense") + f"""
<h2>The same year, worldwide</h2>
<p>In 2022 there were <b>{gn_en / 100:.2f} million</b> new cancer cases and <b>{gd_en / 100:.2f} million</b>
cancer deaths worldwide (GLOBOCAN 2022, including non-melanoma skin cancer). China accounted for
<b>24.2%</b> of cases and <b>26.4%</b> of deaths. The ratio that matters is deaths per case:
<b>48.8%</b> worldwide, <b>53.4%</b> in China. Four deaths more per hundred diagnoses is the gap
that timing makes.</p>
""" + table(["Cancer", "New (10k)", "Deaths (10k)", "% of cancer deaths", "Source"], g_rows, cls="dense") + """
<p>The ranking both matches and contradicts the Chinese picture: lung cancer is first worldwide
(<b>1.82M</b> deaths, 18.7%) with no home pathway at all; colorectal 9.3% + cervical 3.6% add up to
<b>12.8%</b> with real home-screening evidence; stomach 6.8% is covered only at the H. pylori link.</p>
<div class="verdict"><b>Changing the denominator does not change the answer.</b> Home testing reaches
11.5% of cancer deaths on Chinese data and 12.8% on global data — both around one eighth. That is not
a data-selection problem but a ceiling of the method: the remaining seven eighths need low-dose CT,
colonoscopy, ultrasound and pathology.</div>

<h2>What this page is really saying</h2>
<p>Only two of twelve sites — colorectal and cervical — have respectable home-screening evidence.
Lung cancer kills the most (733k deaths, 28.5% of all cancer deaths), and its only early-detection
tool is low-dose CT: not doable at home, only decidable at home.</p>
<p>The more common harm than under-testing is <b>overdiagnosis</b>: about 83% of urban Chinese
female thyroid cancer cases are attributed to it. So the purpose of this page is not to make you
test more, but to show which tests do something and which only have side effects.</p>
"""
    pages.append(("cancer.html", page("cancer.html", "Cancer: what early detection can reach",
                                      "What to measure / cancer", body,
                                      lead="Twelve sites, each with incidence, mortality, the home path, the institutional path, and the gap.",
                                      lang="en")))

    # ---------- chronic ----------
    chronic_sorted = sorted(chronic, key=lambda r: r["tier"] != "A")
    en_ch = ctx["en_yml"].get("chronic", {})
    rows = []
    for c in chronic_sorted:
        tr = en_ch.get(c["id"], {})
        cad = CHRONIC_CADENCE.get(c["cadence"], "")
        signal = esc(tr.get("home_signal", c["home_signal"]))
        if cad:
            signal += f'<br><span class="muted">{esc(cad)}</span>'
        cond_cell = f'{esc(tr.get("condition", c["condition_cn"]))} {tier(c["tier"])}'
        rows.append([cond_cell,
                     esc(_m(c["prevalence_cn"])) or '<span class="muted">—</span>',
                     signal,
                     esc(tr.get("warn_threshold", c["warn_threshold"]))])
    body = """
<p>For an irreversible condition the point is not early detection but <b>catching deterioration
before it becomes an admission</b> — and almost every deterioration is preceded by one number a
consumer device measures reliably.</p>
""" + table(["Condition", "Patients", "Home precursor and cadence", "Warning"], rows) + gc_chronic_section(ctx) + """
<h2>Only five actually close the loop</h2>
<p>The five tier-A conditions (heart failure, hypertension, type 2 diabetes, gout, depression and
anxiety) share one property: <b>a single continuous variable that a home device quantifies reliably</b>.
The rest are tracked through proxies — weight, heart rate, SpO2 — which flag decompensation three
to seven days early but cannot stage the disease.</p>

<div class="note"><b>The one line worth memorising:</b> in heart failure, <b>a 2 kg gain over three
days</b> signals fluid retention earlier than breathlessness or oedema. A scale and a notebook are
the entire cost.</div>

<h2>Red zone — go now, do not observe</h2>
<ul>
<li>Heart failure: weight surge with resting breathlessness, orthopnoea, or worsening oedema</li>
<li>Hypertension: &gt;=180/110 with headache, chest pain, or visual change</li>
<li>Diabetes: glucose &lt;3.0 mmol/L, or altered consciousness</li>
<li>Cirrhosis: haematemesis, melaena, confusion or personality change</li>
<li>Depression: any non-zero answer to PHQ-9 item 9</li>
</ul>
<p>Full emergency criteria per condition live in <code>rules/chronic.yaml</code>, or run
<code>python3 scripts/plan.py profiles/&lt;profile&gt;.yml</code>.</p>
"""
    pages.append(("chronic.html", page("chronic.html", "Chronic disease monitoring",
                                       "What to measure / chronic", body,
                                       lead="Thirteen hard-to-treat conditions: what to watch, how often, what number counts as a warning, when to go to emergency.",
                                       lang="en")))

    # ---------- rules ----------
    body = "<p>Rules are the core. <b>A test without a threshold is not a test.</b></p><h2>Home rules</h2>"
    for rid, (title, cadence, do, metric, normal, abnormal) in RULE_EN.items():
        tier_v = next((r.get("tier", "") for r in ctx["screening"]["rules"] if r["id"] == rid), "")
        body += f"""<div class="rule"><h4>{esc(title)} {tier(tier_v)}</h4>
<div class="meta">{esc(cadence)}</div><p>{esc(do)}</p>
<p class="meta">Normal: {esc(normal)} ｜ Warn: {esc(abnormal)}</p></div>"""
    body += """<h2>Hospital-only</h2>
<p>These cannot be done at home. They are listed explicitly rather than buried inside "consider a check-up".</p>
<ul>
<li><b>Low-dose chest CT</b>: the only early-detection tool for the leading cause of cancer death</li>
<li><b>Endoscopy</b>: the only way to see the stomach and oesophagus lining</li>
<li><b>Colonoscopy</b>: required after any positive FIT, and the reference standard</li>
</ul>
<h2>Stop self-testing and seek care</h2><ul>"""
    body += "".join(f"<li>{esc(s)}</li>" for s in STOP_EN) + "</ul>"
    body += "<h2>Deliberately excluded</h2><p>Benefit is outweighed by harm in asymptomatic people.</p><ul>"
    body += "".join(f"<li>{esc(s)}</li>" for s in EXCLUDED_EN) + "</ul>"
    pages.append(("rules.html", page("rules.html", "Reading rules", "How to judge", body,
                                     lead="Thresholds, stop signals, emergency criteria. Read this page first.",
                                     lang="en")))

    # ---------- evidence ----------
    body = """
<p>Deciding whether a test is worth doing needs a denominator. And <b>in-hospital mortality is not
a risk metric</b> — a high inpatient mortality reflects who was admitted, not harm caused by the hospital.</p>
<div class="tw"><table><thead><tr><th>Metric</th><th>Value</th><th>Reading</th></tr></thead><tbody>
<tr><td>Inpatient mortality, one tertiary hospital</td><td>0.16%</td><td>886 deaths in 546k discharges; reflects case mix</td></tr>
<tr><td>Healthcare-associated infection, point prevalence</td><td>1.27%</td><td>5,736 facilities; ICU 10.02%</td></tr>
<tr><td>Mortality in the low-risk group</td><td>0.002%</td><td>The closest thing to a safety signal</td></tr>
<tr><td>Surgical site infection, class I wounds</td><td>0.02%</td><td>Tertiary public hospitals</td></tr>
<tr><td>Thyroid cancer overdiagnosis, urban women</td><td>83.1%</td><td>The clearest counter-example to "more testing is better"</td></tr>
<tr><td>Five-year cancer survival</td><td>43.7%</td><td>2022; 30.9% in 2005, 40.5% in 2015</td></tr>
<tr><td>Age-standardised cancer incidence</td><td>201.6/100k</td><td>2022, China</td></tr>
<tr><td>Age-standardised cancer mortality</td><td>96.5/100k</td><td>2022, China</td></tr>
<tr><td>All deaths, worldwide</td><td>60.1M</td><td>2023, GBD 2023 (published 12 Oct 2025); 95% UI 59.0–61.1M</td></tr>
<tr><td>Mean age at death, all causes, worldwide</td><td>63.4 years</td><td>2023; 46.8 years in 1990</td></tr>
<tr><td>Life expectancy at birth, worldwide</td><td>76.3 / 71.5 years</td><td>2023, female / male; COVID-19 fell to rank 20</td></tr>
<tr><td>All deaths, United States</td><td>3.07M</td><td>2024, CDC final; heart disease 683k, cancer 620k, top 10 causes 70.9%</td></tr>
<tr><td>Life expectancy at birth, United States</td><td>79.0 years</td><td>2024, CDC final; 78.4 in 2023</td></tr>
<tr><td>Life expectancy at birth, China</td><td>78.6 years</td><td>2023, National Bureau of Statistics</td></tr>
<tr><td>Life expectancy, Japan</td><td>81.09 / 87.14 years</td><td>2023, male / female, MHLW life table</td></tr>
</tbody></table></div>
<p>All 71 denominators with source links are in <code>data/risk_denominators.csv</code>;
the zh, ja, ar and ru pages render the full table. Methods are in <code>docs/methods.md</code>.</p>
"""
    pages.append(("evidence.html", page("evidence.html", "Denominators", "Evidence", body,
                                        lead="Incidence, mortality, cause composition, infection rates, overdiagnosis — what tells you whether a test is worth it.",
                                        lang="en")))

    # ---------- logic chain ----------
    den = {r["id"]: r for r in ctx["read_csv"]("risk_denominators.csv")}

    def dv(k: str) -> str:
        r = den[k]
        raw, unit = r["value"].strip(), r["unit"].strip()
        try:
            num = float(raw)
        except ValueError:
            return esc(raw)
        if unit == "万例":
            return f"{num / 100:.2f}".rstrip("0").rstrip(".") + "M"
        if unit == "%":
            return f"{num}%"
        if unit == "/10万":
            return f"{num}/100k"
        if unit == "岁":
            return f"{num:g} years"
        return esc((raw + " " + unit).strip())

    def ds(k: str) -> str:
        return link(den[k]["source_url"], "source")

    EN_P = {
        "上海": "Shanghai", "中国": "China", "全球": "Worldwide",
        "中国农村": "Rural China", "中国城市": "Urban China", "美国": "United States",
        "全球·低收入与中等收入国家": "Worldwide, low- and middle-income countries",
        "中国21个城市登记处": "21 urban cancer registries, China",
        "苏州某三甲（54.6万例）": "one tertiary hospital in Suzhou (546,000 discharges)",
        "全国三级公立医院": "national tertiary public hospitals",
        "全国5736所机构、275万例": "5,736 institutions nationwide (2.75M cases)",
        "同上": "as above",
    }
    EN_N = {
        "地方口径，仅作量级参考": "local denominator, order of magnitude only",
        "居家平替效率最高的一类": "the category where home substitutes work best",
        "单中心样本，不代表全部医院": "single-centre sample, not representative",
        "衡量“本不该死却死了”的指标": "flags deaths that should not have happened",
        "国家绩效考核监测": "national performance-assessment indicator",
        "横断面调查，例次感染率1.38%": "cross-sectional survey; case rate 1.38%",
        "风险集中在ICU/神经外科/血液科": "risk concentrated in ICU, neurosurgery, haematology",
    }

    def ep(raw: str) -> str:
        return esc(EN_P.get(raw, raw))

    def en_note(raw: str) -> str:
        return esc(EN_N.get(raw, raw))

    causes = [("death-share-circulatory", "Circulatory disease"),
              ("death-share-cancer", "Cancer"),
              ("death-share-respiratory", "Respiratory disease"),
              ("death-share-endocrine", "Endocrine, nutritional and metabolic"),
              ("death-share-injury", "Injury and poisoning")]
    c_rows = [[esc(n), dv(k), esc(den[k]["period"]), ep(den[k]["population"]),
               en_note(den[k]["note"]), ds(k)] for k, n in causes]

    hosp = [("inpatient-mortality-3a", "Inpatient mortality"),
            ("low-risk-mortality", "Low-risk group mortality"),
            ("ssi-class1", "Surgical site infection, class I wound"),
            ("postop-complication-3a", "Post-operative complication rate"),
            ("hai-prevalence", "Healthcare-associated infection prevalence"),
            ("hai-icu", "Same, in general ICUs")]
    h_rows = [[esc(n), dv(k), ep(den[k]["population"]), en_note(den[k]["note"]), ds(k)]
              for k, n in hosp]

    GRANK = [("global-asmr-ihd", "Ischaemic heart disease"),
             ("global-asmr-covid", "COVID-19"),
             ("global-asmr-stroke", "Stroke"),
             ("global-asmr-copd", "Chronic obstructive pulmonary disease"),
             ("global-asmr-covid-other", "Other COVID-19 outcomes"),
             ("global-asmr-neonatal", "Neonatal disorders"),
             ("global-asmr-lri", "Lower respiratory infections"),
             ("global-asmr-dementia", "Alzheimer disease and other dementias"),
             ("global-asmr-lung-cancer", "Tracheal, bronchus and lung cancer"),
             ("global-asmr-diabetes", "Diabetes mellitus"),
             ("global-asmr-ckd", "Chronic kidney disease"),
             ("global-asmr-cirrhosis", "Cirrhosis and other chronic liver disease")]
    gr_rows = [[str(i + 1), esc(n), esc(den[k]["value"] + "/100k"), esc(den[k]["period"]), ds(k)]
               for i, (k, n) in enumerate(GRANK)]

    GVOL = [("global-deaths", "All deaths"), ("global-ncd-deaths", "Non-communicable diseases, total"),
            ("global-cvd-deaths", "Cardiovascular disease"), ("global-cancer-deaths", "Cancer"),
            ("global-resp-deaths", "Chronic respiratory disease"),
            ("global-diabetes-deaths", "Diabetes-related"),
            ("gbd2023-deaths", "All deaths, GBD 2023"), ("gbd2023-under5", "Deaths under age 5, GBD 2023"),
            ("gbd2023-mean-age-death", "Mean age at death, all causes"),
            ("gbd2023-life-female", "Life expectancy at birth, female"),
            ("gbd2023-life-male", "Life expectancy at birth, male"),
            ("cn2023-life", "Life expectancy at birth, China"),
            ("cn2022-premature-ncd", "Premature NCD mortality, China"),
            ("cn2021-cvd-share-rural", "Cardiovascular share of deaths, rural China"),
            ("cn2021-cvd-share-urban", "Cardiovascular share of deaths, urban China"),
            ("us2024-deaths", "All deaths, United States"), ("us2024-asmr", "Age-adjusted death rate, United States"),
            ("us2024-heart", "Heart disease deaths, United States"),
            ("us2024-cancer", "Cancer deaths, United States"),
            ("us2024-top10-share", "Top 10 causes share, United States"),
            ("us2024-life", "Life expectancy at birth, United States"),
            ("jp2023-life-male", "Life expectancy, male, Japan"),
            ("jp2023-life-female", "Life expectancy, female, Japan")]
    gv_rows = [[esc(n), dv(k), esc(den[k]["period"]), ep(den[k]["population"]), ds(k)]
               for k, n in GVOL]

    body = ("""
<p class="lead">Three steps, one chain: what people die of → which measurement changes the outcome →
how far a test strip actually reaches. Every step is checked against public data, and every step
can break; where it breaks is exactly what this kit cannot do.</p>

<div class="chain">
  <div class="step"><b>01</b><span>The denominator of death risk<br>who dies, and of what</span></div>
  <div class="arrow">→</div>
  <div class="step"><b>02</b><span>Priority of measurements<br>actionable × quantifiable × threshold</span></div>
  <div class="arrow">→</div>
  <div class="step"><b>03</b><span>Actual coverage of strips<br>which link it covers, what it misses</span></div>
</div>

<p class="stepnum">STEP 1 / the denominator of death risk</p>
<h2>Start from causes of death, not from what a check-up can order</h2>
<p>Check-up menus are usually ordered by what a machine can measure. The order should come from what
actually kills people: circulatory disease, cancer and respiratory disease together account for close
to four fifths of deaths.</p>
""" + ctx["table"](["Cause", "Share", "Year", "Population", "Note", "Source"], c_rows) + """
<p>Cancer alone: in 2022 China recorded <b>{new}</b> new cases and <b>{death}</b> deaths; the cumulative
risk of dying of cancer between 0 and 74 is <b>{cum}</b>. About one in ten people will die of cancer —
a normal-looking check-up report is not the same thing as absence of risk.</p>
<p><b>A denominator error worth correcting:</b> a high inpatient mortality rate does not make hospitals
dangerous. Low-risk group mortality in tertiary public hospitals is <b>{low}</b>, class I surgical site
infection <b>{ssi}</b>, overall healthcare-associated infection prevalence <b>{hai}</b> (<b>{icu}</b> in
ICUs, which take the sickest patients). These numbers look implausibly small because the denominator is
people who are already ill; reading "many people die in hospitals" as "hospitals kill" turns selection
bias into causation.</p>
""" + ctx["table"](["In-hospital metric", "Value", "Population", "Note", "Source"], h_rows) + """
<div class="verdict"><b>Step 1 conclusion:</b> the risk is not whether to go to hospital. It sits in two
windows — the weeks in which a chronic disease deteriorates before admission, and the few cancers where
early detection changes the outcome. Home testing exists to cover the part of those windows you can
handle yourself.</div>

<p class="stepnum">STEP 1b / the same year, worldwide</p>
<h2>China alone leaves out half the picture</h2>
<p>The Shanghai table is a local denominator, the China 2022 figures are a national one; neither answers
"what is the world dying of". In 2021 there were <b>{gdeath}</b> deaths worldwide and the top ten causes
took <b>{gtop10}</b>. Ranked by age-standardised death rate the first four are ischaemic heart disease,
COVID-19, stroke and COPD — not the same order as China, where stroke and ischaemic heart disease lead;
in 2021 COVID-19 pushed stroke into third place.</p>
""" + ctx["table"](["Rank", "Cause", "Age-standardised rate", "Year", "Source"], gr_rows, "dense") + """
<p>By volume it is blunter still: cardiovascular disease <b>{gcvd}</b> a year, cancer <b>{gcancer}</b>,
chronic respiratory disease <b>{gresp}</b>, diabetes-related <b>{gdm}</b>. Non-communicable diseases
together account for <b>{gncd}</b>, or <b>{gncdshare}</b> of all non-pandemic deaths — worldwide the
denominator is chronic disease, with infections behind it in a year without a pandemic.</p>
""" + ctx["table"](["Group", "Deaths", "Year", "Population", "Source"], gv_rows) + """
<p class="note">This table mixes three statistical systems, with year and population stated per row:
GBD 2023 (published in <i>The Lancet</i> on 12 October 2025, data through 2023), CDC final mortality
data for 2024 (published 29 January 2026), and China's National Bureau of Statistics 2023 bulletin plus the 2024 China Cardiovascular
Health and Disease Report. Figures from different years and systems are not added together. Life-expectancy values come from each
country's own life table or a model estimate (Japan: MHLW life table; China: NBS; United States: CDC
period life expectancy; world: GBD model), so this table is not a cross-country ranking and no difference
in causes of death or care is inferred from a difference in life expectancy.</p>
<p><b>Distribution says more than the total:</b> <b>{glmic}</b> of non-communicable disease deaths happen
in low- and middle-income countries, <b>{gprem}</b> of deaths before age 70 as well, and <b>{gstroke}</b>
of stroke deaths. The same cause of death is far more preventable in some countries than others, which is
why "what you can do at home" cannot be copied across borders.</p>
<div class="verdict"><b>Conclusion from the global denominator:</b> the ranking of causes is stable across
countries (circulatory → cancer → respiratory); the difference is how early people die. Home testing
changes the "how early" part: blood pressure, glucose, weight and uric acid can be measured anywhere, and
they are exactly the slice of the world's top four causes a household device can intercept.</div>

<p class="stepnum">STEP 2 / priority of measurements</p>
<h2>Filter with three conditions, not with "test more"</h2>
<ol>
<li><b>One continuous variable that a consumer device can quantify reliably</b> — weight, blood pressure, glucose, uric acid, a scale score.</li>
<li><b>An authoritative threshold</b>, taken from a guideline or consensus, not from a product page.</li>
<li><b>The result changes the next action</b> — adjust medication, book a visit, go to emergency, or do nothing.</li>
</ol>
<p>Of thirteen hard-to-treat chronic conditions, five close the loop at home: heart failure (daily weight),
hypertension (home blood pressure), type 2 diabetes (HbA1c plus fasting glucose), gout (uric acid),
depression and anxiety (standardised scales). The other eight can only be watched through proxies.</p>
<p><b>The counter-example matters more:</b> measurable is not the same as worth measuring. In 20,114
thyroid cancer cases from 21 Chinese city registries, <b>{thyf}</b> of cases in urban women and
<b>{thym}</b> in men were attributed to overdiagnosis. Better detection bought diagnoses, not years —
which is why imaging, endoscopy and pathology default to tier C here.</p>
<div class="verdict"><b>Step 2 conclusion:</b> priority is actionability × quantifiability, not the number
of tests. One blood-pressure reading that changes a prescription beats ten tumour markers that only create
anxiety.</div>

<p class="stepnum">STEP 3 / actual coverage of strips</p>
<h2>This is where most of the chain breaks</h2>
<ul>
<li>Colorectal cancer (<b>9.3%</b> of cancer deaths): annual FIT, colonoscopy if positive — <b>covered</b>.</li>
<li>Cervical cancer (<b>2.2%</b>): self-collected HPV PCR — <b>covered</b>.</li>
<li>Stomach cancer (<b>10.1%</b>): H. pylori stool antigen covers the infection link only, not the
 malignant transformation — <b>half covered</b>.</li>
<li>The remaining <b>~78%</b> — lung, liver, pancreatic and others: no validated home pathway.</li>
</ul>
<p>So home testing reaches about <b>11.5%</b> of cancer deaths. That is not a number effort can raise;
it is the ceiling of current evidence. The rest needs low-dose CT, ultrasound or endoscopy, which means
a hospital.</p>
<div class="verdict"><b>Step 3 conclusion:</b> the value of this kit is not coverage. It is separating
"do this yourself" from "this needs a hospital" — do the first properly, do not delay the second.</div>

<h2>The chain, end to end</h2>
<ol>
<li>Death risk comes mostly from chronic disease and a few cancers, not from skipping a full check-up.</li>
<li>A measurement enters the home list only if it is quantifiable, has a threshold, and changes an action.</li>
<li>Strips genuinely cover about 11.5% of cancer deaths; the rest must be handed to a hospital.</li>
</ol>
<p class="muted">Every figure above is read from the same data file behind
<a href="evidence.html">Denominators</a>, each row carrying a <code>source_url</code> and a note on its
population. Local and single-centre figures are labelled, never extrapolated.</p>
""").format(new=dv("cancer-new-cases"), death=dv("cancer-deaths"), cum=dv("cancer-cum-mort-74"),
            low=dv("low-risk-mortality"), ssi=dv("ssi-class1"), hai=dv("hai-prevalence"),
            icu=dv("hai-icu"), thyf=dv("thyroid-overdiag-female"), thym=dv("thyroid-overdiag-male"),
            gdeath=dv("global-deaths"), gtop10=dv("global-top10-share"),
            gcvd=dv("global-cvd-deaths"), gcancer=dv("global-cancer-deaths"),
            gresp=dv("global-resp-deaths"), gdm=dv("global-diabetes-deaths"),
            gncd=dv("global-ncd-deaths"), gncdshare=dv("global-ncd-share"),
            glmic=dv("global-ncd-lmic-share"), gprem=dv("global-premature-lmic-share"),
            gstroke=dv("global-stroke-lmic-share"))

    pages.append(("logic.html", page("logic.html", "Logic chain: from death risk to test strip",
                                     "Argument / logic chain", body,
                                     lead="Three steps, each sourced, each with the point where it breaks stated out loud.",
                                     lang="en")))

    # ---------- about ----------
    body = """
<h2>What this is</h2>
<p>An index repository: it separates tests that can be done at home from tests that cannot, and
attaches to each home test <b>a price band, an accuracy tier, an evidence level, a threshold, and a source link</b>.</p>

<h2>Where the numbers come from</h2>
<ul>
<li>Statistics: China's 2022 cancer registry data, the national cardiovascular disease report, IDF diabetes estimates.</li>
<li>Device accuracy: published validation studies, systematic reviews, manufacturer instructions for use.</li>
<li>Thresholds: domestic and international guidelines, each cited.</li>
</ul>
<p>Where no citable source existed, the field is left empty and the reason is written in the
<code>note</code> column. For example, national prevalence for chronic kidney disease and gout is
left blank in this repository.</p>

<h2>What it deliberately does not do</h2>
<ul>
<li>No diagnosis, no medication advice, no substitution for a clinician.</li>
<li>No "whole-body screening package" recommendations.</li>
<li>No OCR ingestion of lab reports, no hosting of personal health records.</li>
</ul>

<h2>Known limits</h2>
<ul>
<li>Prices are order-of-magnitude bands; only a few entries carry a verified on-shelf price.</li>
<li>Evidence is often single-centre or small-sample, and is noted per record.</li>
<li>Only categories a person in mainland China can buy are included.</li>
<li>Link checking is affected by anti-scraping; 403/429 are recorded as warnings, not failures.</li>
</ul>

<h2>Language</h2>
<p>This English edition carries the full tables and a condensed narrative. Long per-record notes,
written in Chinese, are kept on the Chinese pages — the repository's translation policy does not
translate them, because a mistranslated caveat is worse than an untranslated one.</p>

<div class="note"><b>If you have 30 seconds:</b> home testing reaches 11.5% of cancer deaths; the
other 78% either cannot be done at home or needs a hospital. The point of this kit is to stop you
wasting money, not to keep you out of hospital.</div>
"""
    pages.append(("about.html", page("about.html", "About and methods", "About", body, lang="en")))

    return pages
