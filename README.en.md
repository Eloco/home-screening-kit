# home-screening-kit

[中文](README.md) | English | [日本語](README.ja.md) | [العربية](README.ar.md) | [Русский](README.ru.md)

An index for deciding **which markers can be measured with self-purchased strips and reusable devices, at what measured accuracy, which cancers this can detect early, and which items require a hospital**.

The repository holds three kinds of content: kit-and-analyte mapping tables, cancer early-detection coverage tables, and interpretation thresholds with escalation criteria. It is not a check-up package and not a diagnostic tool.

## Coverage (composition of China's 2022 cancer deaths)

Home-purchasable methods cover about **11.5%** of cancer deaths: colorectal 9.3% (FIT) plus cervical 2.2% (HPV self-sampling). The 10.1% for stomach cancer covers only the H. pylori infection step and does not replace endoscopy. The remaining ~78% of cancer deaths have no home method.

By site: FIT covers colorectal; HPV self-sampling covers cervical; lung, liver, oesophageal and pancreatic cancer currently have no home early-detection method (AFP and PSA require venous blood; imaging and endoscopy require equipment).

## Cancer early-detection coverage

| Site | Share of cancer deaths | Home method | Tier |
| --- | --- | --- | --- |
| Lung | 28.5% | none | C |
| Liver | 12.3% | none (AFP needs venous blood) | C |
| Stomach | 10.1% | H. pylori stool antigen (aetiological step only) | B |
| Colorectal | 9.3% | FIT, once a year | **A** |
| Oesophagus | 7.3% | none | C |
| Pancreas | 4.1% | none | C |
| Breast (female) | 2.9% | none (self-exam does not reduce mortality) | C |
| Brain | 2.2% | none | C |
| Cervix | 2.2% | vaginal HPV self-sampling (PCR) | **A** |
| Prostate | 1.9% | none (PSA needs venous blood) | C |
| Bladder | 1.6% | urine dipstick blood (non-specific, a prompt only) | C |
| Thyroid | very low mortality | screening not advised (83% overdiagnosis in urban women) | C |

Per-site case counts and primary sources: `data/cancer-early.csv`.

Two screenings with outcome data: the Shanghai colorectal screening programme served 7.6 million person-times and raised 5-year survival from 56% to 85%; HPV self-sampling has a relative sensitivity of 0.96-0.99 versus clinician sampling, and a negative result allows a 3-year interval.

## What of a check-up can be separated out

Blood draws make up the largest share of a routine check-up and can be consolidated into one fingerprick card or one home visit. Imaging and endoscopy cannot move home, but their frequency can be set to once every several years. The middle layer - strips, portable meters, watches - varies widely in accuracy: some reach substitutable accuracy, others fall below the manufacturer's figure. The tables mark each case.

## Chronic disease: home-measurable markers and thresholds

For irreversible disease, home monitoring measures the precursor of deterioration rather than the disease; most of these conditions have one marker a home device quantifies stably before deterioration.

| Condition | Patients (China) | Home precursor | Warning threshold | Tier |
| --- | --- | --- | --- | --- |
| Heart failure | 8.9 M | daily weight | +2 kg in 3 days, or +2.5 kg in a week | **A** |
| Hypertension | 245 M | home blood pressure | 7-day mean >=135/85 | **A** |
| Type 2 diabetes | 129.8 M | HbA1c, fasting glucose | HbA1c >=7.0%; fasting >=7.0 or <3.9 | **A** |
| Gout / hyperuricaemia | - | serum urate | >540 umol/L | **A** |
| Depression / anxiety | - | PHQ-9 / GAD-7 | PHQ-9 >=10, or item 9 non-zero | **A** |
| Chronic kidney disease | - | urine protein + BP + weight | proteinuria positive twice in a row | B |
| COPD | - | PEF, SpO2 | 20% below baseline, or SpO2 <90% | B |
| Atrial fibrillation | 4.87 M | watch rhythm notification | notification received, or HR persistently >110 | B |
| Coronary heart disease | 11.39 M | BP, resting heart rate | systolic <90, or HR >100 / <50 | B |
| Hypothyroidism | - | resting heart rate, weight | HR persistently <50 | B |
| Cirrhosis | - | weight, abdominal girth | +2 kg in 3 days, or +3 cm girth in a week | B |
| Sleep apnoea | - | overnight SpO2 | repeated <90%, or >=3 awakenings a week | B |
| Inflammatory bowel disease | - | stool frequency, blood | frequency +50% over baseline | B |

Five of thirteen conditions reach tier A; the shared property is a single continuous marker that a home device quantifies stably. The rest are tracked through proxies (weight, heart rate, SpO2); staging and diagnosis still require blood tests, imaging or endoscopy.

Heart-failure weight threshold: a 2 kg gain in 3 days signals fluid retention earlier than breathlessness or oedema. The wording follows Beijing Municipal Health Commission material for National Heart Failure Day 2026; Canadian patient handbooks use "2 kg in 2 days or 2.5 kg in a week".

Emergency criteria (go on occurrence): heart failure with rapid weight gain plus resting breathlessness or orthopnoea; hypertension >=180/110 with headache, chest pain or visual change; glucose <3.0 mmol/L or altered consciousness; cirrhosis with haematemesis, melaena or confusion; any non-zero answer to PHQ-9 item 9.

Global denominators (WHO, GBD 2021, IDF) are on the chronic page under "The same year, worldwide" and in `data/global-chronic.csv`; global cancer figures in `data/global-cancer.csv`.

## What it does

- Coverage by marker: `data/analytes.csv` lists 18 markers with tier A (substitutable), B (screening or trend only), C (not substitutable at home) and the reason for each gap.
- Early-detection path by cancer: `data/cancer-early.csv` covers 12 sites with incidence, mortality, home method, institutional method and current status; `data/global-cancer.csv` adds the GLOBOCAN 2022 global figures.
- Kits by category: `data/kits.csv` (single-use strips and self-collection) and `data/devices.csv` (reusable devices), each with accuracy data, evidence type, source link and capture date.
- Chronic thresholds: `data/chronic-monitor.csv` gives precursors, warning thresholds and emergency criteria for 13 conditions; `rules/chronic.yaml` is the machine-readable version; `scripts/plan.py` expands a profile's `conditions` into a monitoring table.
- Risk denominators: `data/risk_denominators.csv` gives cancer incidence and mortality, cause-of-death shares, inpatient mortality, healthcare-associated infection rates, overdiagnosis shares, and WHO/GBD global denominators.
- Annual plan: `scripts/plan.py` reads a personal profile and `rules/screening.yaml` and outputs a month-by-month schedule with thresholds and escalation.
- Result review: `check.html` takes home readings, grades them against thresholds hard-coded in the page (not triggered / watch / see a doctor soon), stores history locally, compares trends and exports CSV; grading calls no model and makes no network request.
- Languages: the site ships in zh/en/ja/es/de/vi; English coverage of data fields is checked by `scripts/i18n_check.py` in CI.
- Machine checks: `scripts/validate.py` verifies schema, enumerations, id uniqueness, and that an empty `source_url` carries a stated reason; `data/links.csv` holds the latest link-check result.

## What it does not do

- It does not replace diagnosis. Tier A means the number is comparable to a hospital assay, not that the result is a diagnosis.
- It does not cover liver or kidney panels, five-part blood counts, thyroid function, electrolytes, tumour markers, imaging or endoscopy; these are tier C in `analytes.csv` with the reason stated.
- It does not give exact prices. Apart from entries with `price_verified=true` (currently a wrist blood-pressure watch, page price CNY 2988, registration 粤械注准20242071034), price bands are order-of-magnitude ranges, not individually verified.
- It contains no personal data. `profiles/example-subject.yml` is fictional.

## Layout

```
data/           kits, devices, analytes, cancer-early, global-cancer, global-chronic,
                risk_denominators, chronic-monitor, links
i18n/           en.yml plus ja|es|de|vi/{site,terms}.yml
rules/          screening.yaml (rules), chronic.yaml (thresholds and emergencies)
scripts/        validate.py, i18n_check.py, check_links.py, plan.py, build_site.py, build_check.py
profiles/       example-subject.yml, repo-profile.yml
docs/           methods.md, i18n.md, open-source-prior-art.md
```

## Getting started

```bash
pip install pyyaml
python3 scripts/validate.py
python3 scripts/i18n_check.py
cp profiles/example-subject.yml profiles/me.yml   # edit age, sex, flags
python3 scripts/plan.py profiles/me.yml -o plan.md
python3 scripts/build_site.py
```

`plan.md` contains: monthly schedule, operating method and threshold per home item, items that must go to hospital, items deliberately excluded, and the signals to stop self-testing and seek care.

## Data and limitations

- Chinese statistics come from the National Cancer Center 2022 registry, National Health Commission statistical bulletins and performance reports, provincial cause-of-death statistics, and national cross-sectional surveys of healthcare-associated infection. Global figures come from WHO reports and fact sheets, the GBD 2021 paper series, the IDF Atlas and GLOBOCAN 2022 (Bray 2024). Each row carries `source_url`, and most carry a second `source_url2` for cross-checking.
- Every row has an `evidence_level`: `official-guideline`, `official-statistics`, `consensus`, `primary-study`, `meta-analysis`, `manufacturer-ifu`, `manufacturer-page`, `unverified`. `unverified` means the category exists but no citable source was found: the row stays, the source is left empty, and `note` states why. No links are invented.
- In the global tables, `cross_check` is discrete: `sources-agree` (two sources give the same number), `range-only` (a range or differing scope, both listed), `no-global-estimate` (no authoritative global figure, left empty). The two empty rows are hypothyroidism and cirrhosis.
- Validation studies cited are mostly single-centre or small; manufacturer figures and independent meta-analyses often differ (e.g. watch-based AF detection: manufacturer 98.5% sensitivity / 99.3% specificity, independent pooled 0.79 / 0.91). Both are listed.
- Prices and availability change; `captured_at` records the capture date.

## Site

`scripts/build_site.py` renders `data/*.csv` and `rules/*.yaml` into a static wiki (10 pages per language plus `check.html` and 404), single stylesheet. `site/` is generated and not committed.

Paths: Chinese at the root, English at `/en/`, Japanese `/ja/`, Arabic `/ar/` (right-to-left), Russian `/ru/`, switchable from the header. Non-Chinese versions are written independently, not sentence-by-sentence translations; long `note` fields are not translated and fall back to English with a notice on the page (see `docs/i18n.md`).

Live: <https://eloco.github.io/home-screening-kit/> (GitHub Pages, built by `.github/workflows/pages.yml`). The same output was also deployed to Cloudflare Workers (`wrangler.jsonc`); its domain is not published here.

```
python3 scripts/build_site.py        # build site/ including check.html in six languages
python3 -m http.server -d site 8765  # local preview
```

## Status

Prototype. 9 tables, 152 rows; 10 home rules, 3 hospital-only items, 9 stop rules, 13 chronic conditions monitored; the six-language site (11 pages each) is live. i18n: en required 140/140, recommended 27/27. CI: `validate` (schema + i18n), `link-check` (weekly, writes `data/links.csv`), `pages` (build on push). Last verified 2026-12-18: `validate.py` 0 errors, 28 warnings. No OCR integration.

## Licence

- Code (`scripts/`, `.github/`): **MIT**, see `LICENSE`.
- Data tables, rules, translations, docs and the generated site: **CC BY-NC-SA 4.0**, see `LICENSE-CONTENT`. Personal, teaching, research and non-profit use permitted; redistribution requires attribution, non-commercial use, share-alike, and the disclaimer kept verbatim.

## Disclaimer

See [DISCLAIMER.md](DISCLAIMER.md). This repository is not medical advice; an abnormal home reading belongs with a clinician.
