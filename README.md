# 说明
仅供参考，2026年美赛M奖


## 快速导航

| 目录 | 内容 | 主要入口 |
| --- | --- | --- |
| `2022C/` | 2022 MCM Problem C，黄金与比特币价格预测、交易策略与风险分析。 | `paper.md`、`solution.py`、`arima_trading_strategy.py`、`资料/` |
| `2024C/` | 2024 C 题网球数据建模准备，包含 Wimbledon 数据、数据字典和建模思路。 | `question.md`、`data_analysis_guide.md`、`modeling_approach.md` |
| `2026C/` | 2026 C 题完整建模过程，按 Task1-Task4 拆分，最终论文为 PDF。 | `2026C_Final.pdf`、`2026C.md`、`Task1/`-`Task4/` |
| `思路.docx` | 赛题思路和临时记录。 | 根目录文档 |

## 2022C 结构

- `2022_MCM_Problem_C.pdf`：正式题目。
- `LBMA-GOLD.csv`、`LBMA-GOLD-fixed.csv`、`BCHAIN-MKPRU.csv`：原始及处理后的价格数据。
- `plot_prices.py`、`arima_forecast.py`、`arima_trading_strategy.py`、`solution.py`：主要建模和作图脚本。
- `预测建模结果/`：ARIMA 预测阶段的图表和说明。
- `solution改结果/`：后续交易策略、模型脆弱性、敏感性分析等结果。
- `资料/`：参考论文、获奖论文和相关资料。
- `paper.md`：整理后的论文正文草稿。

## 2024C 结构

- `Wimbledon_featured_matches.csv`：题目数据。
- `data_dictionary.csv`：字段说明。
- `question.md`：题目摘录。
- `data_analysis_guide.md`、`modeling_approach.md`：数据分析和建模方案。

## 2026C 结构

- `2026C_Final.pdf`：最终论文。
- `2026_MCM_Problem_C.pdf`、`2026_MCM_Problem_C_Data.csv`：题目和官方数据。
- `2026C.md`、`abstract.md`、`ai.md`、`ourwork.md`：论文写作素材。
- `Task1/`：观众投票估计、晋级边界、评委分数与不确定性分析。
- `Task2/`：争议指数、投票方法对比、敏感性分析与可视化。
- `Task3/`：明星和舞伴影响、特征选择、固定效应和报告。
- `Task4/`：投票系统改进、AVI/DMS 指标、公平性和敏感性分析。

