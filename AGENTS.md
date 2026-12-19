# Agent 规则（本仓库）

本仓库遵循 `Eloco/repo-agent-playbook` 的通用规则。以下是本仓库的补充约束。

## 1. 数据写入

- 任何一条记录必须能回答"这句话来自哪里"。`source_url` 指向原始文件或原始论文，不指向二手转述；确实只能用二手报道定位时，`source_kind` 写 `secondary-report`，并在 `note` 说明原始出处。
- **不编 URL。** 找不到来源就留空，`note` 里写清"未找到可引用来源"，`evidence_level` 写 `unverified`。`validate.py` 会检查留空是否说明了原因。
- 分级列（`accuracy_tier`、`coverage`）只允许 `A`/`B`/`C`，不允许 `A-`、`B+`、`高/中/低` 等自造刻度。
- 价格：`price_band_cny` 只允许六个量级档；写作 `price_verified=true` 的条目，必须在 `price_note` 写出处与抓取日期。
- 新增列时同步更新 `scripts/check_links.py` 的覆盖率（它按 `url` 与 `*_url` 匹配，命名要遵守这个约定）与 `scripts/validate.py` 的 `REQUIRED`。
- `data/links.csv` 是生成物，不手改。

## 2. 医疗口径

- 不写"确诊""排除""安全""准确率保证"这类表述；写清敏感度/特异度/阴性预测值，并给出研究人群与样本量。
- 厂商数据与独立验证冲突时，两个都写，并标明来源类型（例：手表房颤检测，厂商 98.5%/99.3%，独立 pooled 0.79/0.91）。
- 阈值必须带出处；指南未更新的阈值不得自行调整。
- 新增条目若涉及影像、内镜、病理，默认归 `C`，除非有明确的居家替代研究。

## 3. 隐私

- 仓库内不放个人档案。`profiles/example-subject.yml` 只作为格式样例。
- 转为公开仓库前，先删除 `profiles/` 下一切真实档案、检查 git 历史、确认 `data/` 中没有个人数据。

## 4. 修改与发布

- 改规则或阈值时，同一次提交内更新 `rules/screening.yaml`、受影响的 `data/` 行、以及 README 中的相关表述。
- 提交前本地跑：`python3 scripts/validate.py` 与 `python3 scripts/plan.py profiles/example-subject.yml -o /tmp/plan.md`。
- 报告状态时区分：本地已改 / 已提交 / 已推送 / CI 通过。

## 5. 回写手册

处理完一个批次后，若学到可复用的口径（新品类证据等级判定、平台反爬对巡检的影响、价格可信度判断），把要点补进 `Eloco/repo-agent-playbook` 的 `policy/data-index.md` 或对应 `profiles/`。
