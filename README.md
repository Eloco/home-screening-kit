# home-screening-kit

中文 | [English](README.en.md) | [日本語](README.ja.md) | [العربية](README.ar.md) | [Русский](README.ru.md)

一套索引，用于判断**哪些指标可以用个人购买的试纸和可复用设备自测、实测精度如何、哪些癌种能由此提前发现、哪些项目必须到医院做**。

仓库内容分三类：器材与指标的对照表、癌症早期覆盖对照表、判读阈值与升级条件。不是体检套餐，也不是诊断工具。

## 覆盖范围（2022 年中国癌症死亡构成）

居家可购买的手段覆盖约 **11.5%** 的癌症死亡：结直肠癌 9.3%（FIT）+ 宫颈癌 2.2%（HPV 自采样）。胃癌的 10.1% 只覆盖幽门螺杆菌感染环节，不能替代胃镜。其余约 78% 的癌症死亡没有对应的居家早筛手段。

具体到癌种：FIT 可查结直肠癌，HPV 自采样可查宫颈癌；肺癌、肝癌、食管癌、胰腺癌目前没有居家早筛手段（AFP、PSA 需要静脉血，影像与内镜需要设备）。

## 癌症早期覆盖

| 癌种 | 死亡占全部癌症死亡 | 居家手段 | 档位 |
| --- | --- | --- | --- |
| 肺癌 | 28.5% | 无 | C |
| 肝癌 | 12.3% | 无（AFP 需静脉血） | C |
| 胃癌 | 10.1% | 幽门螺杆菌粪便抗原（仅覆盖病因环节） | B |
| 结直肠癌 | 9.3% | FIT 每年 1 次 | **A** |
| 食管癌 | 7.3% | 无 | C |
| 胰腺癌 | 4.1% | 无 | C |
| 女性乳腺癌 | 2.9% | 无（自检不降低死亡率） | C |
| 脑肿瘤 | 2.2% | 无 | C |
| 宫颈癌 | 2.2% | 阴道自采样 HPV（PCR） | **A** |
| 前列腺癌 | 1.9% | 无（PSA 需静脉血） | C |
| 膀胱癌 | 1.6% | 尿隐血（不特异，仅提示） | C |
| 甲状腺癌 | 死亡极低 | 不建议筛查（城市女性 83% 属过度诊断） | C |

分癌种例数与原始来源见 `data/cancer-early.csv`。

两项有效果数据的筛查：上海大肠癌筛查累计服务 760 万人次，5 年生存率从 56% 升至 85%；宫颈癌自采样 HPV 与医生取样的相对敏感性 0.96–0.99，阴性可 3 年复查。

## 体检项目的可拆解部分

常规体检中占比最大的是抽血，这部分可以用一次指尖血或一次上门采血合并完成。影像与内镜无法居家，但检查频率本身可以安排到数年一次。中间层——试纸、便携仪、手表——各产品精度差异较大：一部分达到可替代的精度，另一部分低于厂商宣传值，表内分别标注。

## 慢性病：可居家测量的指标与阈值

不可逆疾病的居家监控，测的是恶化前兆而不是疾病本身；这类疾病在恶化前多数存在一个家用设备可稳定量化的指标。

| 病种 | 患病人数 | 居家可测的前兆 | 预警阈值 | 档位 |
| --- | --- | --- | --- | --- |
| 心力衰竭 | 890 万 | 每日体重 | 3 天 +2 kg，或一周 +2.5 kg | **A** |
| 高血压 | 2.45 亿 | 家庭血压 | 7 天均值 ≥135/85 | **A** |
| 2 型糖尿病 | 1.298 亿 | HbA1c、空腹血糖 | HbA1c ≥7.0%；空腹 ≥7.0 或 <3.9 | **A** |
| 痛风 / 高尿酸 | — | 血尿酸 | >540 μmol/L | **A** |
| 抑郁 / 焦虑 | — | PHQ-9 / GAD-7 | PHQ-9 ≥10，或第 9 题非零 | **A** |
| 慢性肾脏病 | — | 尿蛋白 + 血压 + 体重 | 蛋白尿连续 2 次阳性 | B |
| 慢阻肺 | — | PEF、SpO2 | 较基线降 20%，或 SpO2 <90% | B |
| 心房颤动 | 487 万 | 手表心律提示 | 收到提示，或心率持续 >110 | B |
| 冠心病 | 1139 万 | 血压、静息心率 | 收缩压 <90，或心率 >100/<50 | B |
| 甲状腺功能减退 | — | 静息心率、体重 | 心率持续 <50 | B |
| 肝硬化 | — | 体重、腹围 | 3 天 +2 kg，或 1 周腹围 +3 cm | B |
| 睡眠呼吸暂停 | — | 夜间 SpO2 | 反复 <90%，或每周 ≥3 次憋醒 | B |
| 炎症性肠病 | — | 排便次数、血便 | 次数较基线 +50% | B |

13 个病种中 5 个为 A 级，共同点是存在一个家用设备可稳定量化的单一连续指标；其余测的是代理指标（体重、心率、血氧），分期与确诊仍需血检、影像或内镜。

心衰的体重阈值：3 天内增加 2 kg，比喘憋与水肿更早提示水钠潴留。该口径来自北京市卫健委 2026 年全国心衰日材料，加拿大患者手册为"2 天 2 kg 或 1 周 2.5 kg"。

急诊指征（出现即就医）：心衰体重骤增伴静息气促或不能平卧；高血压 ≥180/110 伴头痛、胸痛、视物模糊；血糖 <3.0 mmol/L 或意识改变；肝硬化呕血、黑便、意识障碍；PHQ-9 第 9 题任何非零答案。

全球口径（WHO、GBD 2021、IDF 等）见站点 chronic 页的"同一年的全球分母"一节与 `data/global-chronic.csv`；癌症全球口径见 `data/global-cancer.csv`。

## 能做什么

- 按指标查覆盖度：`data/analytes.csv` 列出 18 类指标，标注 A（可等效替代）/ B（只能筛查或看趋势）/ C（不可居家替代）及不可替代的原因。
- 按癌种查早期路径：`data/cancer-early.csv` 列出 12 个癌种的发病、死亡、居家手段、机构手段与早诊现状；`data/global-cancer.csv` 为 GLOBOCAN 2022 全球口径。
- 按品类查器材：`data/kits.csv`（一次性试纸与自采盒）与 `data/devices.csv`（可复用设备），每条带精度数据、证据类型、来源链接、抓取日期。
- 查慢性病阈值：`data/chronic-monitor.csv` 给出 13 个慢性病的居家前兆、预警阈值与急诊指征；`rules/chronic.yaml` 是供程序读取的同一套阈值；`scripts/plan.py` 按档案中的 `conditions` 展开为监控表。
- 查风险基数：`data/risk_denominators.csv` 给出癌症发病/死亡、死因构成、住院死亡率、院感率、过度诊断比例，以及 WHO/GBD 的全球分母。
- 生成年度计划：`scripts/plan.py` 读取个人档案与 `rules/screening.yaml`，输出按月排期，含阈值与升级条件。
- 结果复盘：`check.html` 录入家中测值，按页面内写死的阈值分级（未触发 / 警戒 / 尽快就医），本地保存历史、比较趋势、导出 CSV；判定不调用模型、不联网。
- 多语言：站点六语（zh/en/ja/es/de/vi）；数据字段英译由 `scripts/i18n_check.py` 在 CI 校验，必填缺失即失败。
- 机器校验：`scripts/validate.py` 检查结构、枚举、编号唯一性，以及"来源为空是否写明原因"；`data/links.csv` 为最近一次链接巡检结果。

## 不能做什么

- 不能替代诊断。A 级条目只表示"数值与医院检测可比"，不表示"结果可直接作为诊断"。
- 不覆盖肝功能、肾功能、血常规五分类、甲状腺功能、电解质、肿瘤标志物、影像与内镜；这些在 `analytes.csv` 中统一标 C，并写明原因。
- 不提供准确价格。除 `price_verified=true` 的条目（目前为腕式血压手表，页面价 ¥2988，注册证号粤械注准20242071034），其余价格带仅为量级区间，未逐项核价。
- 不含个人数据。`profiles/example-subject.yml` 为虚构档案。

## 结构

```
data/
  kits.csv               一次性耗材：试纸、自采盒、寄检服务
  devices.csv            可复用设备：血压计、手表、血氧仪、体脂秤、峰流速仪
  analytes.csv           指标 → 医院方法 → 居家选项 → 覆盖度 → 缺口原因
  cancer-early.csv       12 个癌种 → 居家早期路径 → 机构路径 → 早诊现状
  global-cancer.csv      GLOBOCAN 2022 全球口径（8 行）
  global-chronic.csv     慢病全球口径（13 行，含两行留空说明）
  risk_denominators.csv  发病/死亡/死因/院内风险/全球分母
  chronic-monitor.csv    13 个慢性病 → 居家前兆 → 预警阈值 → 急诊指征
  links.csv              链接巡检结果（由脚本生成，勿手改）
i18n/
  en.yml                 英文译文层（键 = 表.记录.字段）
  ja|es|de|vi/{site,terms}.yml  站点文案与术语
rules/
  screening.yaml         判读规则：条件 → 动作 → 阈值 → 升级条件
  chronic.yaml           慢性病阈值与急诊指征
scripts/
  validate.py            CSV 结构与枚举校验（CI 硬失败）
  i18n_check.py          多语言覆盖率校验（必填缺失即失败）
  check_links.py         链接巡检，ok/warn/fail/unknown 四档，8 线程并发
  plan.py                个人档案 → 年度计划
  build_site.py          六语静态站生成（含 check.html）
profiles/
  example-subject.yml    个人档案样例
  repo-profile.yml       本仓库档案（可见性、可公开内容、风险）
docs/
  methods.md             数据口径与证据分级定义
  i18n.md                如何新增语言
  open-source-prior-art.md  同类开源项目盘点
```

## 怎么开始

```bash
pip install pyyaml
python3 scripts/validate.py
python3 scripts/i18n_check.py
cp profiles/example-subject.yml profiles/me.yml   # 改年龄、性别、flags
python3 scripts/plan.py profiles/me.yml -o plan.md
python3 scripts/build_site.py
```

`plan.md` 输出：月份排期、每个居家项目的操作方式与阈值、必须去医院的项、主动剔除项、停止自测直接就医的信号。

## 数据与限制

- 统计口径来自国家癌症中心 2022 年登记数据、国家卫健委统计公报与绩效考核通报、地方卫健委死因统计、全国院感横断面调查；全球口径来自 WHO 报告与事实清单、GBD 2021 系列论文、IDF 图集、GLOBOCAN 2022（Bray 2024）。逐条列在 CSV 的 `source_url`，多数条目另有 `source_url2` 供交叉核对。
- 每条有 `evidence_level`：`official-guideline` / `official-statistics` / `consensus` / `primary-study` / `meta-analysis` / `manufacturer-ifu` / `manufacturer-page` / `unverified`。`unverified` 表示品类存在但未找到可引用来源：条目保留、来源留空、`note` 写明原因，不编链接。
- 全球表中的 `cross_check` 为离散值：`sources-agree`（两源数值一致）、`range-only`（区间或口径不同，两条并列）、`no-global-estimate`（无权威全球估计，留空）。留空的两项为甲减与肝硬化。
- 引用的验证研究多为单中心或小样本，厂商数据与独立 meta 分析常有差距（例：手表房颤检测，厂商报敏感 98.5%、特异 99.3%，独立 pooled 0.79 / 0.91），表内两者并列。
- 价格与在架状态会变，`captured_at` 记录抓取日期。

## 站点

`scripts/build_site.py` 将 `data/*.csv` 与 `rules/*.yaml` 渲染为静态 wiki（每语 10 页 + `check.html` + 404），样式单文件。`site/` 为生成物，不入库。

语言路径：中文根路径、英文 `/en/`、日语 `/ja/`、阿拉伯语 `/ar/`（从右向左排版）、俄语 `/ru/`，顶栏可互切。非中文版为独立撰写，不做逐句对译；长 `note` 字段不翻译，回退英文并在页面标注（见 `docs/i18n.md`）。

线上：<https://eloco.github.io/home-screening-kit/>（GitHub Pages，`.github/workflows/pages.yml` 构建后发布 `site/`）。同一份产物也曾部署到 Cloudflare Workers（`wrangler.jsonc`），域名不在此公开。

```
python3 scripts/build_site.py        # 生成 site/（含 check.html 六语）
python3 -m http.server -d site 8765  # 本地预览
```

## 状态

原型。9 张表 152 行；居家规则 10 条、必须就医 3 条、停止规则 9 条、慢性病监控 13 条；站点六语各 11 页已上线。i18n：en 必填 140/140、建议 27/27。CI：`validate`（结构 + 多语言）、`link-check`（每周一巡检并回写 `data/links.csv`）、`pages`（推送即构建）。最近一次验证：2026-12-18，`validate.py` 0 错误、28 警告。未接 OCR。

## 许可

- 代码（`scripts/`、`.github/`）：**MIT**，见 `LICENSE`。
- 数据表、规则、译文、文档与生成的站点：**CC BY-NC-SA 4.0**，见 `LICENSE-CONTENT`。可用于个人、教学、研究、公益科普；转载须署名、非商业、相同方式共享，并原样保留免责声明。

## 免责

见 [DISCLAIMER.md](DISCLAIMER.md)。本仓库不构成医疗建议；自测结果异常应交给临床判断。
