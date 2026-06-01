# MCM 练习项目整理说明

这个目录用于保存美赛/数模练习资料、代码、数据、图表和最终论文。整理后的原则是：保留可复现建模所需的题目、数据、核心代码、最终报告和重要结果；删除缓存、IDE 配置、压缩包副本、临时备份目录和已经被新版本替代的过程目录。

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

## 清理记录

本次清理删除了以下类型文件：

- Python 缓存目录：`__pycache__/`、`.pyc`。
- IDE/工具配置：`.idea/`、`.windsurfrules`。
- 已解压或可再生成的压缩包副本：`*.zip`。
- 临时备份和旧过程目录：`backup_temp/`、`task2_analysis_full/`、`task3new/`、`Task4/敏感性/`。
- 空文件和零散日志：空的 `建模.md`、`prediction_metrics.log`。

没有删除题目 PDF、官方数据、最终论文、主要 Markdown 文档、核心 Python 脚本和最终结果目录。

## 后续使用建议

1. 找最终成果时先看各年份根目录的论文或报告文件，例如 `2026C/2026C_Final.pdf`。
2. 复现实验时从对应 Task 目录里的主分析脚本入手，不需要依赖已删除的缓存或压缩包。
3. 新增过程文件时建议放在对应 Task 目录，并在完成后只保留最终图表、最终 CSV、主脚本和报告。
4. 临时输出可以统一命名为 `tmp_` 或放入 `temp/`，赛后统一删除。

## GitHub 上传建议

上传前请先查看 `GITHUB_PRIVACY_CHECK.md`。当前 `.gitignore` 已排除 Office 文档、外部参考资料、缓存、压缩包和临时文件；建议以代码、Markdown、公开 CSV 数据和必要结果图为主。
