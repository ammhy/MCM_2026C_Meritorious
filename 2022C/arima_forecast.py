"""
ARIMA价格预测模型
2022 MCM Problem C - 黄金与比特币价格预测

功能：
1. 数据预处理与探索性分析
2. 平稳性检验 (ADF)
3. ACF/PACF分析
4. ARIMA模型拟合与诊断
5. 价格预测与可视化
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体和绘图参数
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 150
plt.rcParams['savefig.dpi'] = 150

from statsmodels.tsa.stattools import adfuller, acf, pacf
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
from statsmodels.stats.diagnostic import acorr_ljungbox
from scipy import stats


# ============================================================
# 1. 数据加载
# ============================================================
def load_data(gold_path, bitcoin_path):
    """加载并预处理数据"""
    # 黄金
    gold = pd.read_csv(gold_path)
    gold.columns = ['Date', 'Price']
    gold['Date'] = pd.to_datetime(gold['Date'], format='mixed')
    gold = gold.sort_values('Date').drop_duplicates('Date')
    gold = gold[gold['Price'] > 0].set_index('Date').ffill().bfill()
    
    # 比特币
    btc = pd.read_csv(bitcoin_path)
    btc.columns = ['Date', 'Price']
    btc['Date'] = pd.to_datetime(btc['Date'], format='mixed')
    btc = btc.sort_values('Date').drop_duplicates('Date')
    btc = btc[btc['Price'] > 0].set_index('Date').ffill().bfill()
    
    return gold, btc


# ============================================================
# 2. 可视化函数
# ============================================================
def plot_01_price_trend(gold, btc):
    """图1: 价格趋势总览"""
    fig, axes = plt.subplots(2, 2, figsize=(16, 10))
    
    # 黄金价格
    ax = axes[0, 0]
    ax.plot(gold.index, gold['Price'], color='#FFD700', lw=1.5)
    ax.fill_between(gold.index, gold['Price'], alpha=0.3, color='#FFD700')
    ax.axhline(gold['Price'].mean(), color='red', ls='--', lw=1, label=f'Mean: ${gold["Price"].mean():.2f}')
    ax.set_title('Gold Price Trend (USD/oz)', fontsize=14, fontweight='bold')
    ax.set_xlabel('Date')
    ax.set_ylabel('Price')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # 比特币价格
    ax = axes[0, 1]
    ax.plot(btc.index, btc['Price'], color='#F7931A', lw=1.5)
    ax.fill_between(btc.index, btc['Price'], alpha=0.3, color='#F7931A')
    ax.axhline(btc['Price'].mean(), color='red', ls='--', lw=1, label=f'Mean: ${btc["Price"].mean():.2f}')
    ax.set_title('Bitcoin Price Trend (USD)', fontsize=14, fontweight='bold')
    ax.set_xlabel('Date')
    ax.set_ylabel('Price')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # 黄金收益率
    ax = axes[1, 0]
    gold_ret = gold['Price'].pct_change().dropna()
    ax.hist(gold_ret, bins=50, density=True, alpha=0.7, color='#FFD700', edgecolor='black')
    x = np.linspace(gold_ret.min(), gold_ret.max(), 100)
    ax.plot(x, stats.norm.pdf(x, gold_ret.mean(), gold_ret.std()), 'r-', lw=2, label='Normal')
    ax.axvline(0, color='black', ls='--', alpha=0.5)
    ax.set_title('Gold Daily Returns Distribution', fontsize=14, fontweight='bold')
    ax.set_xlabel('Return')
    ax.set_ylabel('Density')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # 比特币收益率
    ax = axes[1, 1]
    btc_ret = btc['Price'].pct_change().dropna()
    ax.hist(btc_ret, bins=50, density=True, alpha=0.7, color='#F7931A', edgecolor='black')
    x = np.linspace(btc_ret.min(), btc_ret.max(), 100)
    ax.plot(x, stats.norm.pdf(x, btc_ret.mean(), btc_ret.std()), 'r-', lw=2, label='Normal')
    ax.axvline(0, color='black', ls='--', alpha=0.5)
    ax.set_title('Bitcoin Daily Returns Distribution', fontsize=14, fontweight='bold')
    ax.set_xlabel('Return')
    ax.set_ylabel('Density')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('ARIMA_01_price_trend.png', bbox_inches='tight', facecolor='white')
    plt.close()
    print("Saved: ARIMA_01_price_trend.png")


def plot_02_statistics(gold, btc):
    """图2: 统计特征分析"""
    fig = plt.figure(figsize=(18, 12))
    gs = GridSpec(3, 2, figure=fig, hspace=0.35, wspace=0.25)
    
    # 黄金统计量
    ax = fig.add_subplot(gs[0, 0])
    stats_gold = {
        'Mean': gold['Price'].mean(),
        'Std': gold['Price'].std(),
        'Min': gold['Price'].min(),
        'Max': gold['Price'].max(),
        'Skew': gold['Price'].skew(),
        'Kurt': gold['Price'].kurtosis()
    }
    bars = ax.bar(stats_gold.keys(), stats_gold.values(), color='#FFD700', edgecolor='black', alpha=0.8)
    ax.set_title('Gold Price Statistics', fontsize=12, fontweight='bold')
    for b, v in zip(bars, stats_gold.values()):
        ax.text(b.get_x() + b.get_width()/2, b.get_height(), f'{v:.2f}', ha='center', va='bottom', fontsize=9)
    ax.grid(True, alpha=0.3, axis='y')
    
    # 比特币统计量
    ax = fig.add_subplot(gs[0, 1])
    stats_btc = {
        'Mean': btc['Price'].mean(),
        'Std': btc['Price'].std(),
        'Min': btc['Price'].min(),
        'Max': btc['Price'].max(),
        'Skew': btc['Price'].skew(),
        'Kurt': btc['Price'].kurtosis()
    }
    bars = ax.bar(stats_btc.keys(), stats_btc.values(), color='#F7931A', edgecolor='black', alpha=0.8)
    ax.set_title('Bitcoin Price Statistics', fontsize=12, fontweight='bold')
    for b, v in zip(bars, stats_btc.values()):
        ax.text(b.get_x() + b.get_width()/2, b.get_height(), f'{v:.2f}', ha='center', va='bottom', fontsize=9)
    ax.grid(True, alpha=0.3, axis='y')
    
    # 黄金移动平均
    ax = fig.add_subplot(gs[1, 0])
    ax.plot(gold.index, gold['Price'], label='Price', alpha=0.6, color='#FFD700')
    ax.plot(gold.index, gold['Price'].rolling(20).mean(), label='MA20', color='blue', lw=1.5)
    ax.plot(gold.index, gold['Price'].rolling(50).mean(), label='MA50', color='red', lw=1.5)
    ax.set_title('Gold with Moving Averages', fontsize=12, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # 比特币移动平均
    ax = fig.add_subplot(gs[1, 1])
    ax.plot(btc.index, btc['Price'], label='Price', alpha=0.6, color='#F7931A')
    ax.plot(btc.index, btc['Price'].rolling(20).mean(), label='MA20', color='blue', lw=1.5)
    ax.plot(btc.index, btc['Price'].rolling(50).mean(), label='MA50', color='red', lw=1.5)
    ax.set_title('Bitcoin with Moving Averages', fontsize=12, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # 波动率对比
    ax = fig.add_subplot(gs[2, :])
    gold_vol = gold['Price'].pct_change().rolling(30).std() * np.sqrt(252) * 100
    btc_vol = btc['Price'].pct_change().rolling(30).std() * np.sqrt(252) * 100
    ax.plot(gold.index, gold_vol, label='Gold', color='#FFD700', lw=1.5)
    ax.plot(btc.index, btc_vol, label='Bitcoin', color='#F7931A', lw=1.5)
    ax.set_title('30-Day Rolling Volatility (Annualized %)', fontsize=12, fontweight='bold')
    ax.set_xlabel('Date')
    ax.set_ylabel('Volatility (%)')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.savefig('ARIMA_02_statistics.png', bbox_inches='tight', facecolor='white')
    plt.close()
    print("Saved: ARIMA_02_statistics.png")


def plot_03_adf_test(series, name, color):
    """图3: ADF平稳性检验"""
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # 原始序列
    ax = axes[0, 0]
    ax.plot(series.index, series.values, color=color, lw=1)
    ax.set_title(f'{name} - Original Series', fontsize=12, fontweight='bold')
    ax.set_xlabel('Date')
    ax.set_ylabel('Price')
    ax.grid(True, alpha=0.3)
    
    # ADF检验结果
    adf = adfuller(series.dropna())
    text = f"ADF Statistic: {adf[0]:.4f}\n"
    text += f"p-value: {adf[1]:.4f}\n"
    text += f"Critical Values:\n"
    for k, v in adf[4].items():
        text += f"  {k}: {v:.4f}\n"
    text += f"\nResult: {'Stationary' if adf[1] < 0.05 else 'Non-Stationary'}"
    ax.text(0.02, 0.98, text, transform=ax.transAxes, va='top', fontsize=9,
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    # 一阶差分
    diff = series.diff().dropna()
    ax = axes[0, 1]
    ax.plot(diff.index, diff.values, color='green', lw=1)
    ax.set_title(f'{name} - First Difference (d=1)', fontsize=12, fontweight='bold')
    ax.set_xlabel('Date')
    ax.set_ylabel('Price Change')
    ax.grid(True, alpha=0.3)
    
    # 差分后ADF检验
    adf_diff = adfuller(diff.dropna())
    text = f"ADF Statistic: {adf_diff[0]:.4f}\n"
    text += f"p-value: {adf_diff[1]:.6f}\n"
    text += f"Critical Values:\n"
    for k, v in adf_diff[4].items():
        text += f"  {k}: {v:.4f}\n"
    text += f"\nResult: {'Stationary' if adf_diff[1] < 0.05 else 'Non-Stationary'}"
    ax.text(0.02, 0.98, text, transform=ax.transAxes, va='top', fontsize=9,
            bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.8))
    
    # ACF
    ax = axes[1, 0]
    plot_acf(diff.dropna(), ax=ax, lags=40, alpha=0.05)
    ax.set_title(f'{name} - ACF (First Difference)', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    
    # PACF
    ax = axes[1, 1]
    plot_pacf(diff.dropna(), ax=ax, lags=40, alpha=0.05, method='ywm')
    ax.set_title(f'{name} - PACF (First Difference)', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(f'ARIMA_03_{name.lower()}_adf.png', bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"Saved: ARIMA_03_{name.lower()}_adf.png")
    
    return adf, adf_diff


def plot_04_acf_pacf_detail(series, name, color):
    """图4: 详细ACF/PACF分析"""
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    diff = series.diff().dropna()
    
    # 原始ACF
    ax = axes[0, 0]
    acf_vals = acf(series.dropna(), nlags=40)
    ax.bar(range(len(acf_vals)), acf_vals, color=color, alpha=0.7)
    ax.axhline(0, color='black', lw=0.5)
    ax.axhline(1.96/np.sqrt(len(series)), color='red', ls='--', alpha=0.7)
    ax.axhline(-1.96/np.sqrt(len(series)), color='red', ls='--', alpha=0.7)
    ax.set_title(f'{name} - ACF (Original)', fontsize=12, fontweight='bold')
    ax.set_xlabel('Lag')
    ax.grid(True, alpha=0.3)
    
    # 差分ACF
    ax = axes[0, 1]
    acf_diff = acf(diff.dropna(), nlags=40)
    ax.bar(range(len(acf_diff)), acf_diff, color='green', alpha=0.7)
    ax.axhline(0, color='black', lw=0.5)
    ax.axhline(1.96/np.sqrt(len(diff)), color='red', ls='--', alpha=0.7)
    ax.axhline(-1.96/np.sqrt(len(diff)), color='red', ls='--', alpha=0.7)
    ax.set_title(f'{name} - ACF (Differenced)', fontsize=12, fontweight='bold')
    ax.set_xlabel('Lag')
    ax.grid(True, alpha=0.3)
    
    # 差分PACF
    ax = axes[0, 2]
    pacf_diff = pacf(diff.dropna(), nlags=40, method='ywm')
    ax.bar(range(len(pacf_diff)), pacf_diff, color='purple', alpha=0.7)
    ax.axhline(0, color='black', lw=0.5)
    ax.axhline(1.96/np.sqrt(len(diff)), color='red', ls='--', alpha=0.7)
    ax.axhline(-1.96/np.sqrt(len(diff)), color='red', ls='--', alpha=0.7)
    ax.set_title(f'{name} - PACF (Differenced)', fontsize=12, fontweight='bold')
    ax.set_xlabel('Lag')
    ax.grid(True, alpha=0.3)
    
    # 滞后散点图
    ax = axes[1, 0]
    ax.scatter(series.values[:-1], series.values[1:], alpha=0.4, s=10, color=color)
    ax.set_title(f'{name} - Lag Plot (lag=1)', fontsize=12, fontweight='bold')
    ax.set_xlabel('P(t)')
    ax.set_ylabel('P(t+1)')
    ax.grid(True, alpha=0.3)
    
    # Q-Q图
    ax = axes[1, 1]
    stats.probplot(diff.dropna(), dist="norm", plot=ax)
    ax.set_title(f'{name} - Q-Q Plot (Differenced)', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    
    # 差分分布
    ax = axes[1, 2]
    ax.hist(diff.dropna(), bins=50, density=True, alpha=0.7, color='green', edgecolor='black')
    x = np.linspace(diff.min(), diff.max(), 100)
    ax.plot(x, stats.norm.pdf(x, diff.mean(), diff.std()), 'r-', lw=2, label='Normal')
    ax.set_title(f'{name} - Distribution (Differenced)', fontsize=12, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(f'ARIMA_04_{name.lower()}_acf_pacf.png', bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"Saved: ARIMA_04_{name.lower()}_acf_pacf.png")


def find_best_order(series, max_p=5, max_q=5):
    """寻找最优ARIMA阶数"""
    best_aic = np.inf
    best_order = None
    results = []
    
    for p in range(max_p + 1):
        for q in range(max_q + 1):
            try:
                model = ARIMA(series, order=(p, 1, q))
                fitted = model.fit()
                results.append({'p': p, 'q': q, 'AIC': fitted.aic, 'BIC': fitted.bic})
                if fitted.aic < best_aic:
                    best_aic = fitted.aic
                    best_order = (p, 1, q)
            except:
                continue
    
    return best_order, pd.DataFrame(results)


def plot_05_model_selection(series, name, color):
    """图5: 模型选择 - AIC/BIC比较"""
    best_order, results = find_best_order(series)
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # AIC热力图
    ax = axes[0, 0]
    pivot = results.pivot(index='p', columns='q', values='AIC')
    im = ax.imshow(pivot.values, cmap='RdYlGn_r', aspect='auto')
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels(pivot.columns)
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index)
    ax.set_xlabel('q (MA order)')
    ax.set_ylabel('p (AR order)')
    ax.set_title(f'{name} - AIC Heatmap (d=1)', fontsize=12, fontweight='bold')
    plt.colorbar(im, ax=ax, label='AIC')
    
    # 标注最小值
    min_idx = np.unravel_index(np.nanargmin(pivot.values), pivot.values.shape)
    ax.scatter(min_idx[1], min_idx[0], color='blue', s=200, marker='*', zorder=5)
    
    # BIC热力图
    ax = axes[0, 1]
    pivot_bic = results.pivot(index='p', columns='q', values='BIC')
    im = ax.imshow(pivot_bic.values, cmap='RdYlGn_r', aspect='auto')
    ax.set_xticks(range(len(pivot_bic.columns)))
    ax.set_xticklabels(pivot_bic.columns)
    ax.set_yticks(range(len(pivot_bic.index)))
    ax.set_yticklabels(pivot_bic.index)
    ax.set_xlabel('q (MA order)')
    ax.set_ylabel('p (AR order)')
    ax.set_title(f'{name} - BIC Heatmap (d=1)', fontsize=12, fontweight='bold')
    plt.colorbar(im, ax=ax, label='BIC')
    
    # AIC条形图 (Top 10)
    ax = axes[1, 0]
    top10 = results.nsmallest(10, 'AIC')
    labels = [f'({r["p"]},1,{r["q"]})' for _, r in top10.iterrows()]
    bars = ax.barh(labels[::-1], top10['AIC'].values[::-1], color=color, alpha=0.8)
    ax.set_xlabel('AIC')
    ax.set_title(f'{name} - Top 10 Models by AIC', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='x')
    
    # 模型信息
    ax = axes[1, 1]
    ax.axis('off')
    text = f"Best Model Selection for {name}\n"
    text += "=" * 40 + "\n\n"
    text += f"Best Order (by AIC): ARIMA{best_order}\n\n"
    text += "Top 5 Models:\n"
    for i, (_, r) in enumerate(results.nsmallest(5, 'AIC').iterrows()):
        text += f"  {i+1}. ARIMA({r['p']},1,{r['q']}): AIC={r['AIC']:.2f}\n"
    text += f"\nTotal models tested: {len(results)}"
    ax.text(0.1, 0.9, text, transform=ax.transAxes, va='top', fontsize=12,
            family='monospace', bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))
    
    plt.tight_layout()
    plt.savefig(f'ARIMA_05_{name.lower()}_model_selection.png', bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"Saved: ARIMA_05_{name.lower()}_model_selection.png")
    
    return best_order


def plot_06_arima_fit(series, order, name, color):
    """图6: ARIMA模型拟合结果"""
    model = ARIMA(series, order=order)
    fitted = model.fit()
    
    fig = plt.figure(figsize=(16, 14))
    gs = GridSpec(3, 2, figure=fig, hspace=0.3, wspace=0.25)
    
    # 拟合 vs 实际
    ax = fig.add_subplot(gs[0, :])
    ax.plot(series.index, series.values, label='Actual', color=color, alpha=0.7)
    ax.plot(series.index, fitted.fittedvalues, label='Fitted', color='red', alpha=0.7)
    ax.set_title(f'{name} - ARIMA{order} Fitted vs Actual', fontsize=14, fontweight='bold')
    ax.set_xlabel('Date')
    ax.set_ylabel('Price')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # 残差时序图
    resid = fitted.resid
    ax = fig.add_subplot(gs[1, 0])
    ax.plot(series.index, resid, color='green', alpha=0.7, lw=0.8)
    ax.axhline(0, color='red', ls='--', lw=1)
    ax.fill_between(series.index, resid, 0, alpha=0.3, color='green')
    ax.set_title('Residuals Over Time', fontsize=12, fontweight='bold')
    ax.set_xlabel('Date')
    ax.set_ylabel('Residual')
    ax.grid(True, alpha=0.3)
    
    # 残差分布
    ax = fig.add_subplot(gs[1, 1])
    ax.hist(resid, bins=50, density=True, alpha=0.7, color='green', edgecolor='black')
    x = np.linspace(resid.min(), resid.max(), 100)
    ax.plot(x, stats.norm.pdf(x, resid.mean(), resid.std()), 'r-', lw=2, label='Normal')
    ax.set_title('Residuals Distribution', fontsize=12, fontweight='bold')
    ax.set_xlabel('Residual')
    ax.set_ylabel('Density')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # 残差ACF
    ax = fig.add_subplot(gs[2, 0])
    plot_acf(resid.dropna(), ax=ax, lags=30, alpha=0.05)
    ax.set_title('Residuals ACF', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    
    # Q-Q图
    ax = fig.add_subplot(gs[2, 1])
    stats.probplot(resid.dropna(), dist="norm", plot=ax)
    ax.set_title('Residuals Q-Q Plot', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    
    # 模型摘要
    lb = acorr_ljungbox(resid.dropna(), lags=[10, 20], return_df=True)
    text = f"Model: ARIMA{order}\n"
    text += f"AIC: {fitted.aic:.2f}\n"
    text += f"BIC: {fitted.bic:.2f}\n"
    text += f"Log-Likelihood: {fitted.llf:.2f}\n"
    text += f"\nLjung-Box Test:\n"
    text += f"  Lag 10: stat={lb['lb_stat'].iloc[0]:.2f}, p={lb['lb_pvalue'].iloc[0]:.4f}\n"
    text += f"  Lag 20: stat={lb['lb_stat'].iloc[1]:.2f}, p={lb['lb_pvalue'].iloc[1]:.4f}"
    fig.text(0.02, 0.02, text, fontsize=10, family='monospace',
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    plt.savefig(f'ARIMA_06_{name.lower()}_fit.png', bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"Saved: ARIMA_06_{name.lower()}_fit.png")
    
    return fitted


def plot_07_forecast(series, fitted, name, color, steps=30):
    """图7: 预测结果"""
    forecast = fitted.get_forecast(steps=steps)
    fc_mean = forecast.predicted_mean
    fc_ci = forecast.conf_int()
    
    last_date = series.index[-1]
    fc_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=steps)
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # 全局预测
    ax = axes[0, 0]
    ax.plot(series.index, series.values, label='Historical', color=color, alpha=0.7)
    ax.plot(fc_dates, fc_mean.values, label='Forecast', color='red', lw=2)
    ax.fill_between(fc_dates, fc_ci.iloc[:, 0], fc_ci.iloc[:, 1], alpha=0.2, color='red', label='95% CI')
    ax.axvline(last_date, color='green', ls='--', alpha=0.7, label='Forecast Start')
    ax.set_title(f'{name} - ARIMA Forecast ({steps} days)', fontsize=14, fontweight='bold')
    ax.set_xlabel('Date')
    ax.set_ylabel('Price')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # 局部预测 (最近100天)
    ax = axes[0, 1]
    recent = series.iloc[-100:]
    ax.plot(recent.index, recent.values, label='Recent', color=color, lw=2)
    ax.plot(fc_dates, fc_mean.values, label='Forecast', color='red', lw=2)
    ax.fill_between(fc_dates, fc_ci.iloc[:, 0], fc_ci.iloc[:, 1], alpha=0.2, color='red')
    ax.axvline(last_date, color='green', ls='--', lw=2)
    ax.set_title(f'{name} - Recent 100 Days + Forecast', fontsize=14, fontweight='bold')
    ax.set_xlabel('Date')
    ax.set_ylabel('Price')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # 预测值详情
    ax = axes[1, 0]
    ax.plot(fc_dates, fc_mean.values, 'ro-', label='Forecast', markersize=4)
    ax.fill_between(fc_dates, fc_ci.iloc[:, 0], fc_ci.iloc[:, 1], alpha=0.3, color='red')
    ax.set_title(f'{name} - Forecast Detail', fontsize=12, fontweight='bold')
    ax.set_xlabel('Date')
    ax.set_ylabel('Price')
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
    
    # 预测信息
    ax = axes[1, 1]
    ax.axis('off')
    text = f"Forecast Summary for {name}\n"
    text += "=" * 40 + "\n\n"
    text += f"Last Historical Date: {last_date.strftime('%Y-%m-%d')}\n"
    text += f"Last Historical Price: ${series.iloc[-1]:.2f}\n\n"
    text += f"Forecast Period: {steps} days\n"
    text += f"Forecast End Date: {fc_dates[-1].strftime('%Y-%m-%d')}\n\n"
    text += "Forecast Values:\n"
    text += f"  Day 1:  ${fc_mean.iloc[0]:.2f} [{fc_ci.iloc[0, 0]:.2f}, {fc_ci.iloc[0, 1]:.2f}]\n"
    text += f"  Day 7:  ${fc_mean.iloc[6]:.2f} [{fc_ci.iloc[6, 0]:.2f}, {fc_ci.iloc[6, 1]:.2f}]\n"
    text += f"  Day 14: ${fc_mean.iloc[13]:.2f} [{fc_ci.iloc[13, 0]:.2f}, {fc_ci.iloc[13, 1]:.2f}]\n"
    text += f"  Day 30: ${fc_mean.iloc[-1]:.2f} [{fc_ci.iloc[-1, 0]:.2f}, {fc_ci.iloc[-1, 1]:.2f}]\n"
    text += f"\nPredicted Change: {(fc_mean.iloc[-1]/series.iloc[-1]-1)*100:.2f}%"
    ax.text(0.1, 0.9, text, transform=ax.transAxes, va='top', fontsize=11,
            family='monospace', bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))
    
    plt.tight_layout()
    plt.savefig(f'ARIMA_07_{name.lower()}_forecast.png', bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"Saved: ARIMA_07_{name.lower()}_forecast.png")
    
    return fc_mean, fc_ci


def plot_08_comparison(gold, btc, gold_fitted, btc_fitted):
    """图8: 黄金与比特币对比"""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # 价格对比 (标准化)
    ax = axes[0, 0]
    gold_norm = gold['Price'] / gold['Price'].iloc[0] * 100
    btc_norm = btc['Price'] / btc['Price'].iloc[0] * 100
    ax.plot(gold.index, gold_norm, label='Gold', color='#FFD700', lw=1.5)
    ax.plot(btc.index, btc_norm, label='Bitcoin', color='#F7931A', lw=1.5)
    ax.axhline(100, color='gray', ls='--', alpha=0.5)
    ax.set_title('Normalized Price Comparison (Base=100)', fontsize=14, fontweight='bold')
    ax.set_xlabel('Date')
    ax.set_ylabel('Normalized Price')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # 收益率对比
    ax = axes[0, 1]
    gold_ret = gold['Price'].pct_change().dropna()
    btc_ret = btc['Price'].pct_change().dropna()
    ax.scatter(gold_ret, btc_ret.reindex(gold_ret.index), alpha=0.3, s=10)
    ax.axhline(0, color='gray', ls='--', alpha=0.5)
    ax.axvline(0, color='gray', ls='--', alpha=0.5)
    ax.set_title('Returns Scatter Plot', fontsize=14, fontweight='bold')
    ax.set_xlabel('Gold Return')
    ax.set_ylabel('Bitcoin Return')
    ax.grid(True, alpha=0.3)
    
    # 相关性
    corr = gold_ret.corr(btc_ret.reindex(gold_ret.index))
    ax.text(0.05, 0.95, f'Correlation: {corr:.4f}', transform=ax.transAxes, va='top',
            bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
    # 滚动相关性
    ax = axes[1, 0]
    combined = pd.DataFrame({'Gold': gold_ret, 'Bitcoin': btc_ret}).dropna()
    rolling_corr = combined['Gold'].rolling(60).corr(combined['Bitcoin'])
    ax.plot(rolling_corr.index, rolling_corr.values, color='purple', lw=1.5)
    ax.axhline(0, color='gray', ls='--', alpha=0.5)
    ax.fill_between(rolling_corr.index, rolling_corr.values, 0, alpha=0.3, color='purple')
    ax.set_title('60-Day Rolling Correlation', fontsize=14, fontweight='bold')
    ax.set_xlabel('Date')
    ax.set_ylabel('Correlation')
    ax.grid(True, alpha=0.3)
    
    # 模型对比
    ax = axes[1, 1]
    metrics = {
        'Gold': {'AIC': gold_fitted.aic, 'BIC': gold_fitted.bic, 
                 'RMSE': np.sqrt(np.mean(gold_fitted.resid**2))},
        'Bitcoin': {'AIC': btc_fitted.aic, 'BIC': btc_fitted.bic,
                    'RMSE': np.sqrt(np.mean(btc_fitted.resid**2))}
    }
    x = np.arange(3)
    width = 0.35
    ax.bar(x - width/2, [metrics['Gold']['AIC'], metrics['Gold']['BIC'], metrics['Gold']['RMSE']], 
           width, label='Gold', color='#FFD700', alpha=0.8)
    ax.bar(x + width/2, [metrics['Bitcoin']['AIC'], metrics['Bitcoin']['BIC'], metrics['Bitcoin']['RMSE']], 
           width, label='Bitcoin', color='#F7931A', alpha=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(['AIC', 'BIC', 'RMSE'])
    ax.set_title('Model Metrics Comparison', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig('ARIMA_08_comparison.png', bbox_inches='tight', facecolor='white')
    plt.close()
    print("Saved: ARIMA_08_comparison.png")


# ============================================================
# 主程序
# ============================================================
def main():
    print("=" * 60)
    print("ARIMA Price Forecasting Model")
    print("2022 MCM Problem C - Gold & Bitcoin")
    print("=" * 60)
    
    # 加载数据
    print("\n[1] Loading data...")
    gold, btc = load_data('LBMA-GOLD-fixed.csv', 'BCHAIN-MKPRU.csv')
    print(f"    Gold: {len(gold)} records ({gold.index[0].date()} to {gold.index[-1].date()})")
    print(f"    Bitcoin: {len(btc)} records ({btc.index[0].date()} to {btc.index[-1].date()})")
    
    # 图1: 价格趋势
    print("\n[2] Plotting price trends...")
    plot_01_price_trend(gold, btc)
    
    # 图2: 统计特征
    print("\n[3] Plotting statistics...")
    plot_02_statistics(gold, btc)
    
    # 图3: ADF检验
    print("\n[4] ADF stationarity tests...")
    plot_03_adf_test(gold['Price'], 'Gold', '#FFD700')
    plot_03_adf_test(btc['Price'], 'Bitcoin', '#F7931A')
    
    # 图4: ACF/PACF详细分析
    print("\n[5] ACF/PACF analysis...")
    plot_04_acf_pacf_detail(gold['Price'], 'Gold', '#FFD700')
    plot_04_acf_pacf_detail(btc['Price'], 'Bitcoin', '#F7931A')
    
    # 图5: 模型选择
    print("\n[6] Model selection (this may take a while)...")
    gold_order = plot_05_model_selection(gold['Price'], 'Gold', '#FFD700')
    btc_order = plot_05_model_selection(btc['Price'], 'Bitcoin', '#F7931A')
    print(f"    Gold best order: ARIMA{gold_order}")
    print(f"    Bitcoin best order: ARIMA{btc_order}")
    
    # 图6: 模型拟合
    print("\n[7] Fitting ARIMA models...")
    gold_fitted = plot_06_arima_fit(gold['Price'], gold_order, 'Gold', '#FFD700')
    btc_fitted = plot_06_arima_fit(btc['Price'], btc_order, 'Bitcoin', '#F7931A')
    
    # 图7: 预测
    print("\n[8] Generating forecasts...")
    plot_07_forecast(gold['Price'], gold_fitted, 'Gold', '#FFD700', steps=30)
    plot_07_forecast(btc['Price'], btc_fitted, 'Bitcoin', '#F7931A', steps=30)
    
    # 图8: 对比分析
    print("\n[9] Comparison analysis...")
    plot_08_comparison(gold, btc, gold_fitted, btc_fitted)
    
    print("\n" + "=" * 60)
    print("Analysis Complete! Generated 12 visualization files:")
    print("  - ARIMA_01_price_trend.png")
    print("  - ARIMA_02_statistics.png")
    print("  - ARIMA_03_gold_adf.png")
    print("  - ARIMA_03_bitcoin_adf.png")
    print("  - ARIMA_04_gold_acf_pacf.png")
    print("  - ARIMA_04_bitcoin_acf_pacf.png")
    print("  - ARIMA_05_gold_model_selection.png")
    print("  - ARIMA_05_bitcoin_model_selection.png")
    print("  - ARIMA_06_gold_fit.png")
    print("  - ARIMA_06_bitcoin_fit.png")
    print("  - ARIMA_07_gold_forecast.png")
    print("  - ARIMA_07_bitcoin_forecast.png")
    print("  - ARIMA_08_comparison.png")
    print("=" * 60)


if __name__ == "__main__":
    main()
