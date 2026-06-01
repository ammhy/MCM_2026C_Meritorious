# ARIMA预测模型可视化说明

## 运行方法

```bash
conda activate newgpu
python arima_forecast.py
```

---

## 图表详解

### 图1: ARIMA_01_price_trend.png - 价格趋势与收益率分布

| 位置 | 子图名称 | 说明 |
|------|----------|------|
| 左上 | Gold Price Trend | 黄金价格时间序列，黄色填充区域显示价格走势，红色虚线为均值 |
| 右上 | Bitcoin Price Trend | 比特币价格时间序列，橙色填充区域显示价格走势，红色虚线为均值 |
| 左下 | Gold Daily Returns Distribution | 黄金日收益率直方图，红线为正态分布拟合曲线，用于判断收益率是否服从正态分布 |
| 右下 | Bitcoin Daily Returns Distribution | 比特币日收益率直方图，红线为正态分布拟合曲线 |

---

### 图2: ARIMA_02_statistics.png - 统计特征分析

| 位置 | 子图名称 | 说明 |
|------|----------|------|
| 左上 | Gold Price Statistics | 黄金价格统计量条形图：Mean(均值)、Std(标准差)、Min(最小值)、Max(最大值)、Skew(偏度)、Kurt(峰度) |
| 右上 | Bitcoin Price Statistics | 比特币价格统计量条形图 |
| 左中 | Gold with Moving Averages | 黄金价格与移动平均线：蓝线MA20(20日均线)、红线MA50(50日均线)，用于识别趋势 |
| 右中 | Bitcoin with Moving Averages | 比特币价格与移动平均线 |
| 底部 | 30-Day Rolling Volatility | 30日滚动波动率(年化%)对比，黄色为黄金、橙色为比特币，用于比较两种资产的风险水平 |

---

### 图3: ARIMA_03_gold_adf.png / ARIMA_03_bitcoin_adf.png - ADF平稳性检验

| 位置 | 子图名称 | 说明 |
|------|----------|------|
| 左上 | Original Series | 原始价格序列，附带ADF检验结果：ADF统计量、p值、临界值、结论(Stationary/Non-Stationary) |
| 右上 | First Difference (d=1) | 一阶差分后的序列，附带差分后的ADF检验结果，用于确定差分阶数d |
| 左下 | ACF (First Difference) | 差分序列的自相关函数图，蓝色柱状为各滞后阶的ACF值，红色虚线为95%置信区间 |
| 右下 | PACF (First Difference) | 差分序列的偏自相关函数图，用于确定AR阶数p |

**解读要点**：
- 原始序列通常非平稳(p值>0.05)
- 一阶差分后应变为平稳(p值<0.05)
- ACF拖尾、PACF截尾 → AR模型
- ACF截尾、PACF拖尾 → MA模型

---

### 图4: ARIMA_04_gold_acf_pacf.png / ARIMA_04_bitcoin_acf_pacf.png - ACF/PACF详细分析

| 位置 | 子图名称 | 说明 |
|------|----------|------|
| 左上 | ACF (Original) | 原始序列的ACF，通常呈缓慢衰减，表明非平稳 |
| 中上 | ACF (Differenced) | 差分后的ACF，用于确定MA阶数q（在第q阶后截尾） |
| 右上 | PACF (Differenced) | 差分后的PACF，用于确定AR阶数p（在第p阶后截尾） |
| 左下 | Lag Plot (lag=1) | 滞后散点图，P(t)与P(t+1)的关系，点越集中在对角线说明自相关性越强 |
| 中下 | Q-Q Plot (Differenced) | 差分序列的Q-Q图，点越接近红线说明越接近正态分布 |
| 右下 | Distribution (Differenced) | 差分序列的分布直方图，红线为正态分布拟合 |

---

### 图5: ARIMA_05_gold_model_selection.png / ARIMA_05_bitcoin_model_selection.png - 模型选择

| 位置 | 子图名称 | 说明 |
|------|----------|------|
| 左上 | AIC Heatmap (d=1) | AIC热力图，横轴为q(MA阶数)，纵轴为p(AR阶数)，颜色越绿AIC越小(模型越好)，蓝色星号标记最优点 |
| 右上 | BIC Heatmap (d=1) | BIC热力图，与AIC类似但对参数数量惩罚更重 |
| 左下 | Top 10 Models by AIC | AIC最小的前10个模型排名，条形图显示各模型的AIC值 |
| 右下 | Best Model Selection | 文字总结：最优模型阶数、前5名模型列表、测试的模型总数 |

**解读要点**：
- AIC/BIC越小，模型越好
- 热力图帮助直观看出最优(p,q)组合
- 通常选择AIC最小的模型

---

### 图6: ARIMA_06_gold_fit.png / ARIMA_06_bitcoin_fit.png - 模型拟合与诊断

| 位置 | 子图名称 | 说明 |
|------|----------|------|
| 顶部 | Fitted vs Actual | 实际价格(彩色)与模型拟合值(红色)对比，两线越接近说明拟合越好 |
| 左中 | Residuals Over Time | 残差时序图，残差应围绕0随机波动，无明显模式 |
| 右中 | Residuals Distribution | 残差分布直方图，应接近正态分布(红线) |
| 左下 | Residuals ACF | 残差的ACF图，所有滞后阶的ACF应在置信区间内(表明残差为白噪声) |
| 右下 | Residuals Q-Q Plot | 残差的Q-Q图，点应落在红线上(表明残差服从正态分布) |

**左下角信息框**：
- AIC/BIC值
- Log-Likelihood(对数似然)
- Ljung-Box检验结果(p值>0.05表明残差为白噪声，模型充分)

---

### 图7: ARIMA_07_gold_forecast.png / ARIMA_07_bitcoin_forecast.png - 价格预测

| 位置 | 子图名称 | 说明 |
|------|----------|------|
| 左上 | ARIMA Forecast (30 days) | 全局视图：历史价格(彩色)+预测值(红线)+95%置信区间(红色阴影)，绿色虚线为预测起点 |
| 右上 | Recent 100 Days + Forecast | 局部视图：最近100天+预测，更清晰地展示预测趋势 |
| 左下 | Forecast Detail | 预测值详细图，红点为每日预测值，阴影为置信区间 |
| 右下 | Forecast Summary | 文字总结：最后历史日期、最后价格、预测期、第1/7/14/30天的预测值及置信区间、预测变化率 |

---

### 图8: ARIMA_08_comparison.png - 黄金与比特币对比

| 位置 | 子图名称 | 说明 |
|------|----------|------|
| 左上 | Normalized Price Comparison | 标准化价格对比(基期=100)，便于比较两种资产的相对涨跌幅 |
| 右上 | Returns Scatter Plot | 收益率散点图，横轴黄金收益率、纵轴比特币收益率，附带相关系数 |
| 左下 | 60-Day Rolling Correlation | 60日滚动相关系数，显示两种资产相关性随时间的变化 |
| 右下 | Model Metrics Comparison | 模型指标对比：AIC、BIC、RMSE，用于比较两个ARIMA模型的表现 |

---

