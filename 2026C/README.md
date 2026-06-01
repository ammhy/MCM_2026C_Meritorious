# 2026 MCM Problem C

本目录保存 2026 C 题完整建模过程。最终论文为 `2026C_Final.pdf`，题目和数据为 `2026_MCM_Problem_C.pdf` 与 `2026_MCM_Problem_C_Data.csv`。

## 目录说明

- `Task1/`：观众投票估计、晋级边界、评委分数关系和不确定性分析。
- `Task2/`：争议指数、投票方式对比、方法一致性和敏感性分析。
- `Task3/`：明星/舞伴影响、历史人气特征、固定效应和特征重要性分析。
- `Task4/`：改进投票系统、AVI/DMS 指标、公平性分析和敏感性检验。

## 主要文档

- `2026C_Final.pdf`：最终提交论文。
- `2026C.md`：题目理解和整体建模记录。
- `abstract.md`、`ai.md`、`ourwork.md`：论文写作素材。
- `sensitivity_analysis.md`：敏感性分析摘要。

## 清理说明

已删除 Python 缓存、压缩包副本、临时备份目录和旧版过程目录。保留了各 Task 的核心脚本、结果 CSV、最终图表和报告文档。

## 共享数据源

- `Task1_result.csv` 位于 `2026C/` 根目录，是 Task2、Task3、Task4 共用的观众投票估计结果。
- `Task3/task3_analysis_dataset.csv` 是 Task3 的合并分析数据集，`Task3/task3_last/` 中的最终脚本通过 `../task3_analysis_dataset.csv` 读取它。
