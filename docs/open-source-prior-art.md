# 同类开源项目盘点

核对时间：2026-12-18。星级、许可证、归档状态、最后推送时间均通过 GitHub API 拉取，非二手转述。

| 项目 | 许可 | 活跃度 | 它解决什么 | 缺什么 |
| --- | --- | --- | --- | --- |
| [fastenhealth/fasten-onprem](https://github.com/fastenhealth/fasten-onprem) | GPL-3.0 | 2793★，**已归档**，最后 push 2026-02-13 | 个人/家庭病历聚合，走 FHIR + Smart-on-FHIR，把保险公司、医院、实验室的记录拉到一个自托管实例 | 依赖美国 FHIR 生态，国内医院接不上；自托管版本已停止开发 |
| [mbombeck/HealthLog](https://github.com/mbombeck/HealthLog) | 未标注标准许可（NOASSERTION） | 419★，活跃（2026-12-18 仍有提交） | 自托管 PWA，记体重/血压/血糖/SpO₂/睡眠/情绪，同步 Apple Health、Withings、WHOOP、Oura、Polar、Garmin，导出就医报告 PDF | 只做记录与可视化；项目自己声明"不是医疗器械、不诊断" |
| [thetahealth/mirobody](https://github.com/thetahealth/mirobody) | 见仓库 | 2006★，另有 [mirobod-eval](https://github.com/thetahealth/mirobody-eval) 477★ | 用标准检验编码把中英文指标名、单位统一，再做趋势，每个数字可溯源到报告页 | 解决的是"指标名对不齐"，不管"该不该测" |
| [maxnau89/openclaw-biohub](https://github.com/maxnau89/openclaw-biohub) | MIT | 1★，活跃（2026-12-15） | Python + Next.js，把穿戴设备数据、血检 PDF、补剂日志汇进 SQLite，做滞后偏相关与置信区间 | 单人项目，样本量=1；分析是相关性不是因果 |
| [intsig-textin/xparse-sample-projects](https://github.com/intsig-textin/xparse-sample-projects) | 未标注 | 32★ | 医疗报告结构化（体检、检验、影像、出院小结），输出 JSON，带坐标溯源 | 商业公司样例，偏 B 端 |
| [openemr/openemr](https://github.com/openemr/openemr) | GPL-3.0 | 约 5.7k★（awesome-selfhosted 页面口径） | 完整的诊所级电子病历与运营系统 | 面向机构，不是给个人做筛查决策 |
| [wger-project/wger](https://github.com/wger-project/wger) | AGPL-3.0 | 约 7.4k★（同上） | 训练与体重记录，带 REST API | 只覆盖运动与体重 |

## 结论

现有的开源项目全部停在**数据层**：把散在体检报告、穿戴设备、医院系统里的数字收进来，对齐命名，画出趋势。没有一个在做**检测层**（哪些指标可以在家测得准）和**决策层**（该测什么、测到什么程度停手、什么信号必须升级）。

这正是本仓库要补的那一段。区别在于：

- 它们回答"我的数据长什么样"，本仓回答"这些数据值不值得采、采了算不算数"。
- 它们以个人历史记录为中心，本仓以**指标 × 方法 × 证据等级**的对照表为中心，不含个人数据。
- 它们的正确用法是"把医院给你的结果管起来"，本仓的正确用法是"决定还需不需要去医院"。

两者可以叠加：用 HealthLog 或 mirobody 管数据，用本仓的 `rules/screening.yaml` 管判断。
