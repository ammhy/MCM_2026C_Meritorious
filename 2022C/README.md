# 2022 MCM Problem C

本目录保存 2022 MCM C 题练习：黄金与比特币价格预测、交易策略构建和风险分析。

## 主要文件

- `2022_MCM_Problem_C.pdf`：正式题目。
- `LBMA-GOLD.csv`、`LBMA-GOLD-fixed.csv`：黄金价格数据。
- `BCHAIN-MKPRU.csv`：比特币价格数据。
- `plot_prices.py`：基础价格趋势可视化。
- `arima_forecast.py`：ARIMA 预测建模。
- `arima_trading_strategy.py`：交易策略回测。
- `solution.py`：综合方案脚本。
- `paper.md`：论文正文草稿。

## 结果目录

- `预测建模结果/`：ARIMA 建模阶段的图表、脚本副本和说明。
- `solution改结果/`：后续综合方案、策略比较、模型脆弱性和敏感性结果。
- `资料/`：参考论文、获奖论文和相关资料。

## 使用建议

先阅读 `paper.md` 和 `交易优化模型.md` 理解最终思路；需要复现图表时运行对应 Python 脚本。根目录保留了主要代码和数据，压缩包副本、IDE 配置和空白文件已经清理。
