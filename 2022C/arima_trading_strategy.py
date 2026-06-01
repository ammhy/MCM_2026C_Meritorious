"""
ARIMA预测模型与交易策略实现
2022 MCM Problem C - 黄金与比特币交易策略
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import warnings
warnings.filterwarnings('ignore')
from statsmodels.tools.sm_exceptions import ConvergenceWarning, ValueWarning
warnings.simplefilter('ignore', ConvergenceWarning)
warnings.simplefilter('ignore', ValueWarning)

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 150

from statsmodels.tsa.stattools import adfuller, acf, pacf
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
from statsmodels.stats.diagnostic import acorr_ljungbox
from scipy import stats


def load_data(gold_path, bitcoin_path):
    """加载数据"""
    gold_df = pd.read_csv(gold_path)
    gold_df.columns = ['Date', 'Price']
    gold_df['Date'] = pd.to_datetime(gold_df['Date'], format='mixed')
    gold_df = gold_df.sort_values('Date').drop_duplicates('Date')
    # 黄金数据保留原始日期，不进行 ffill，以便识别不可交易日
    gold_df = gold_df[gold_df['Price'] > 0].set_index('Date')
    
    btc_df = pd.read_csv(bitcoin_path)
    btc_df.columns = ['Date', 'Price']
    btc_df['Date'] = pd.to_datetime(btc_df['Date'], format='mixed')
    btc_df = btc_df.sort_values('Date').drop_duplicates('Date')
    btc_df = btc_df[btc_df['Price'] > 0].set_index('Date')
    btc_df = btc_df.asfreq('D').ffill().bfill()
    
    return gold_df, btc_df


def plot_overview(gold_df, btc_df):
    """价格概览"""
    fig, axes = plt.subplots(2, 2, figsize=(16, 10))
    
    axes[0,0].plot(gold_df.index, gold_df['Price'], color='gold', lw=1.5)
    axes[0,0].fill_between(gold_df.index, gold_df['Price'], alpha=0.3, color='gold')
    axes[0,0].axhline(gold_df['Price'].mean(), color='red', ls='--')
    axes[0,0].set_title('Gold Price Trend', fontweight='bold')
    axes[0,0].grid(True, alpha=0.3)
    
    axes[0,1].plot(btc_df.index, btc_df['Price'], color='orange', lw=1.5)
    axes[0,1].fill_between(btc_df.index, btc_df['Price'], alpha=0.3, color='orange')
    axes[0,1].set_title('Bitcoin Price Trend', fontweight='bold')
    axes[0,1].grid(True, alpha=0.3)
    
    gold_ret = gold_df['Price'].pct_change().dropna()
    axes[1,0].hist(gold_ret, bins=50, density=True, alpha=0.7, color='gold')
    axes[1,0].set_title('Gold Returns Distribution', fontweight='bold')
    
    btc_ret = btc_df['Price'].pct_change().dropna()
    axes[1,1].hist(btc_ret, bins=50, density=True, alpha=0.7, color='orange')
    axes[1,1].set_title('Bitcoin Returns Distribution', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('01_price_overview.png', bbox_inches='tight', facecolor='white')
    plt.close()
    print("Saved: 01_price_overview.png")


def plot_adf_test(series, name):
    """ADF检验可视化"""
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    axes[0,0].plot(series.index, series.values, color='blue')
    axes[0,0].set_title(f'{name} - Original Series', fontweight='bold')
    
    adf = adfuller(series.dropna())
    text = f"ADF: {adf[0]:.4f}\np-value: {adf[1]:.4f}\n{'Stationary' if adf[1]<0.05 else 'Non-Stationary'}"
    axes[0,0].text(0.02, 0.98, text, transform=axes[0,0].transAxes, va='top',
                   bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    diff = series.diff().dropna()
    axes[0,1].plot(diff.index, diff.values, color='green')
    axes[0,1].set_title(f'{name} - First Difference', fontweight='bold')
    
    adf_diff = adfuller(diff)
    text = f"ADF: {adf_diff[0]:.4f}\np-value: {adf_diff[1]:.6f}\n{'Stationary' if adf_diff[1]<0.05 else 'Non-Stationary'}"
    axes[0,1].text(0.02, 0.98, text, transform=axes[0,1].transAxes, va='top',
                   bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.5))
    
    plot_acf(diff, ax=axes[1,0], lags=40, alpha=0.05)
    axes[1,0].set_title(f'{name} - ACF', fontweight='bold')
    
    plot_pacf(diff, ax=axes[1,1], lags=40, alpha=0.05, method='ywm')
    axes[1,1].set_title(f'{name} - PACF', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(f'02_{name.lower()}_adf.png', bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"Saved: 02_{name.lower()}_adf.png")


def plot_arima_results(series, order, name):
    """ARIMA模型结果"""
    model = ARIMA(series, order=order)
    fitted = model.fit()
    
    fig = plt.figure(figsize=(16, 12))
    gs = GridSpec(3, 2, figure=fig, hspace=0.3)
    
    ax1 = fig.add_subplot(gs[0, :])
    ax1.plot(series.index, series.values, label='Actual', alpha=0.7)
    ax1.plot(series.index, fitted.fittedvalues, label='Fitted', alpha=0.7)
    ax1.set_title(f'{name} - ARIMA{order}', fontweight='bold')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    resid = fitted.resid
    ax2 = fig.add_subplot(gs[1, 0])
    ax2.plot(series.index, resid, color='green', alpha=0.7)
    ax2.axhline(0, color='red', ls='--')
    ax2.set_title('Residuals', fontweight='bold')
    
    ax3 = fig.add_subplot(gs[1, 1])
    ax3.hist(resid, bins=50, density=True, alpha=0.7, color='green')
    ax3.set_title('Residuals Distribution', fontweight='bold')
    
    ax4 = fig.add_subplot(gs[2, 0])
    plot_acf(resid.dropna(), ax=ax4, lags=30, alpha=0.05)
    ax4.set_title('Residuals ACF', fontweight='bold')
    
    ax5 = fig.add_subplot(gs[2, 1])
    stats.probplot(resid.dropna(), plot=ax5)
    ax5.set_title('Q-Q Plot', fontweight='bold')
    
    text = f"AIC: {fitted.aic:.2f}\nBIC: {fitted.bic:.2f}"
    fig.text(0.02, 0.02, text, fontsize=10, bbox=dict(facecolor='wheat', alpha=0.5))
    
    plt.savefig(f'03_{name.lower()}_arima.png', bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"Saved: 03_{name.lower()}_arima.png")
    
    return fitted


def plot_forecast(series, fitted, name, steps=0):
    """预测可视化"""
    fitted_values = fitted.fittedvalues.reindex(series.index)
    
    fig, ax = plt.subplots(1, 1, figsize=(14, 6))
    
    ax.plot(series.index, series.values, label='Actual', alpha=0.7)
    ax.plot(fitted_values.index, fitted_values.values, label='In-sample fit', alpha=0.8)
    
    # 仅当 steps > 0 时才画样本外预测
    if steps > 0:
        forecast = fitted.get_forecast(steps=steps)
        fc_mean = forecast.predicted_mean
        fc_ci = forecast.conf_int()
        
        last_date = series.index[-1]
        fc_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=steps)
        
        ax.plot(fc_dates, fc_mean.values, label='Forecast', color='red', lw=2)
        ax.fill_between(fc_dates, fc_ci.iloc[:,0], fc_ci.iloc[:,1], alpha=0.2, color='red')
        ax.axvline(last_date, color='green', ls='--', label='Forecast start')
        
    ax.set_title(f'{name} - Actual vs ARIMA Fit & Forecast', fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(f'04_{name.lower()}_forecast.png', bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"Saved: 04_{name.lower()}_forecast.png")


def calculate_prediction_metrics(actual, predicted, name):
    """计算预测误差指标"""
    y_true = np.array(actual)
    y_pred = np.array(predicted)
    
    # 去除 NaN
    mask = ~np.isnan(y_true) & ~np.isnan(y_pred)
    y_true = y_true[mask]
    y_pred = y_pred[mask]
    
    if len(y_true) == 0:
        print(f"\n{name} Prediction Metrics: No valid data.")
        return 0.0, 0.0, 0.0
    
    mse = np.mean((y_true - y_pred)**2)
    rmse = np.sqrt(mse)
    mae = np.mean(np.abs(y_true - y_pred))
    with np.errstate(divide='ignore', invalid='ignore'):
        mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100
    
    print(f"\n{name} Prediction Metrics:")
    print(f"  RMSE: {rmse:.4f}")
    print(f"  MAE:  {mae:.4f}")
    print(f"  MAPE: {mape:.2f}%")
    return rmse, mae, mape


def run_strategy(gold_df, btc_df, initial=1000.0, 
                alpha_G=0.01, alpha_B=0.02,
                theta_r=0.03, w_max=0.4, delta=0.01,
                window=60, order_gold=(4, 1, 5), order_btc=(5, 1, 5),
                rebalance_interval=5):
    """
    执行参数化交易策略（基于建模文档的多期优化模型）
    
    Parameters:
    -----------
    initial : float
        初始资金 C_0，默认 $1000
    alpha_G : float
        黄金交易佣金率 α_G，默认 0.01 (1%)
    alpha_B : float
        比特币交易佣金率 α_B，默认 0.02 (2%)
    theta_r : float
        收益率阈值 θ_r，用于过滤弱信号，默认 0.0
    w_max : float
        单一资产最大权重上限，默认 0.8 (80%)
    delta : float
        调仓带宽，避免频繁小额交易，默认 0.0
    window : int
        ARIMA 滚动窗口大小（天），默认 60
    order_gold : tuple
        黄金 ARIMA 模型阶数 (p, d, q)，默认 (4, 1, 5)
    order_btc : tuple
        比特币 ARIMA 模型阶数 (p, d, q)，默认 (5, 1, 5)
    
    Returns:
    --------
    pd.DataFrame
        包含每日交易记录的 DataFrame
    """
    
    # ========================================
    # 第一步：数据对齐与初始化
    # ========================================
    # 1. 对齐数据：以比特币(每日)为基准，左连接黄金数据
    combined = pd.DataFrame({'Bitcoin': btc_df['Price']})
    # 重命名黄金列以免混淆
    gold_joined = gold_df['Price'].rename('Gold_Raw')
    combined = combined.join(gold_joined, how='left')
    
    print(f"  Combined data: {len(combined)} rows, from {combined.index[0].date()} to {combined.index[-1].date()}")
    print(f"  Gold tradable days: {combined['Gold_Raw'].notna().sum()}")
    
    # 2. 生成估值用的填充价格 (ffill)
    # 注意：交易决策必须基于 Gold_Raw (是否为NaN)，估值可以使用 Gold_Filled
    combined['Gold_Filled'] = combined['Gold_Raw'].ffill().bfill()
    
    # 3. 初始化状态变量（对应建模文档中的符号）
    # c_t: 现金余额
    # x_t^G, x_t^B: 黄金和比特币持仓数量
    cash = float(initial)  # c_0 = C_0
    x_gold = 0.0           # x_0^G = 0
    x_btc = 0.0            # x_0^B = 0
    history = []
    
    # 用于记录预测值以便计算误差
    pred_records = {'Gold_Actual': [], 'Gold_Pred': [], 'BTC_Actual': [], 'BTC_Pred': []}

    # 确保窗口足够
    if len(combined) <= window:
        print("Error: Data length smaller than window size.")
        return pd.DataFrame()

    # 预先计算所有预测值（每周重新拟合一次，而不是每天）
    print(f"  Pre-computing ARIMA forecasts (refit every 5 days)...")
    gold_forecasts = {}
    btc_forecasts = {}
    
    refit_interval = 5  # 每5天重新拟合一次
    current_gf, current_bf = None, None
    
    for i in range(window, len(combined)):
        date = combined.index[i]
        gp_val = combined['Gold_Filled'].iloc[i]
        bp = combined['Bitcoin'].iloc[i]
        
        # 每 refit_interval 天重新拟合模型并预测一次
        if (i - window) % refit_interval == 0:
            train_gold = combined['Gold_Filled'].iloc[i - window:i]
            train_btc = combined['Bitcoin'].iloc[i - window:i]
            try:
                gm = ARIMA(train_gold, order=order_gold).fit()
                current_gf = float(gm.forecast(1).values[0])
            except:
                current_gf = gp_val
            try:
                bm = ARIMA(train_btc, order=order_btc).fit()
                current_bf = float(bm.forecast(1).values[0])
            except:
                current_bf = bp
            
            if (i - window) % 100 == 0:
                print(f"    Fitted models at day {i - window}/{len(combined) - window}")
        
        # 使用当前预测值（如果还没有，用当前价格）
        gold_forecasts[date] = current_gf if current_gf is not None else gp_val
        btc_forecasts[date] = current_bf if current_bf is not None else bp
    
    print(f"  Forecasts computed. Running trading simulation...")
    
    # ========================================
    # 第三步：逐日交易模拟（对应建模文档伪代码1）
    # ========================================
    for i in range(window, len(combined)):
        date = combined.index[i]
        
        # 今日价格 P_t^G, P_t^B (用于交易执行)
        bp = combined['Bitcoin'].iloc[i]           # P_t^B
        gp_raw = combined['Gold_Raw'].iloc[i]      # P_t^G (可能为 NaN)
        
        # 估值价格 (用于计算总资产)
        gp_val = combined['Gold_Filled'].iloc[i]   # 填充后的黄金价格
        
        # 判断黄金是否可交易
        can_trade_gold = not np.isnan(gp_raw) and gp_raw > 0
        
        # 当前组合市值 V_t = c_t + x_t^G * P_t^G + x_t^B * P_t^B
        value = cash + x_gold * gp_val + x_btc * bp
        if value <= 0:
            history.append({
                'Date': date, 'Gold_Price': gp_val, 'Bitcoin_Price': bp,
                'Portfolio_Value': value, 'Cash': cash
            })
            continue

        # 若未到调仓日，仅记录市值，不进行交易
        if rebalance_interval is not None and rebalance_interval > 1:
            if (i - window) % rebalance_interval != 0:
                gf = gold_forecasts.get(date, gp_val)
                bf = btc_forecasts.get(date, bp)
                history.append({
                    'Date': date,
                    'Gold_Price': gp_val,
                    'Bitcoin_Price': bp,
                    'Gold_Forecast': gf,
                    'Bitcoin_Forecast': bf,
                    'Gold_Position': x_gold,
                    'Bitcoin_Position': x_btc,
                    'Cash': cash,
                    'Portfolio_Value': value,
                    'Gold_Weight': (x_gold * gp_val) / value if value > 0 else 0,
                    'Bitcoin_Weight': (x_btc * bp) / value if value > 0 else 0,
                    'Gold_Buy': 0.0,
                    'Gold_Sell': 0.0,
                    'Bitcoin_Buy': 0.0,
                    'Bitcoin_Sell': 0.0,
                })
                continue

        # ========================================
        # 预测模块：计算预测收益率
        # ========================================
        # 获取 ARIMA 预测价格 \hat{P}_{t+1}^G, \hat{P}_{t+1}^B
        gf = gold_forecasts.get(date, gp_val)
        bf = btc_forecasts.get(date, bp)
        
        # 计算预测收益率 \hat{r}_{t+1}^G, \hat{r}_{t+1}^B
        # \hat{r}_{t+1}^G = (\hat{P}_{t+1}^G - P_t^G) / P_t^G
        r_hat_g = (gf - gp_val) / gp_val if gp_val > 0 else 0.0
        r_hat_b = (bf - bp) / bp if bp > 0 else 0.0
        
        # 记录误差指标
        if can_trade_gold:
            pred_records['Gold_Actual'].append(gp_val)
            pred_records['Gold_Pred'].append(gf)
        pred_records['BTC_Actual'].append(bp)
        pred_records['BTC_Pred'].append(bf)

        # ========================================
        # 决策模块：计算目标权重和持仓
        # ========================================
        
        # 步骤1：阈值截断（对应建模文档公式）
        # \tilde{r}_{t+1}^G = max(\hat{r}_{t+1}^G - θ_r, 0)
        tilde_g = max(r_hat_g - theta_r, 0.0)
        tilde_b = max(r_hat_b - theta_r, 0.0)
        
        # 步骤2：权重分配
        if tilde_g <= 0 and tilde_b <= 0:
            # 若两个资产的截断收益率均为0，则全部持有现金
            w_g, w_b = 0.0, 0.0
        else:
            # 按预测收益率比例分配权重
            # w_t^G = \tilde{r}_{t+1}^G / (\tilde{r}_{t+1}^G + \tilde{r}_{t+1}^B)
            s = tilde_g + tilde_b
            w_g = tilde_g / s if s > 0 else 0.0
            w_b = tilde_b / s if s > 0 else 0.0
            
            # 步骤3：权重上限约束
            # w_t^G ≤ w_max, w_t^B ≤ w_max
            w_g = min(w_g, w_max)
            w_b = min(w_b, w_max)
            
            # 步骤4：归一化（确保 w_t^G + w_t^B ≤ 1）
            if w_g + w_b > 1.0:
                scale = 1.0 / (w_g + w_b)
                w_g *= scale
                w_b *= scale

        # 步骤5：计算目标持仓数量
        # x_{t,target}^G = w_t^G * V_t / P_t^G
        target_val_g = w_g * value
        target_val_b = w_b * value
        
        x_target_g = target_val_g / gp_val if gp_val > 0 else 0.0
        x_target_b = target_val_b / bp if bp > 0 else 0.0

        # ========================================
        # 执行模块：根据目标持仓执行买卖操作
        # ========================================
        
        # 初始化本轮交易的状态变量
        new_x_gold = x_gold
        new_x_btc = x_btc
        new_cash = cash
        
        # 记录买卖数量（对应建模文档中的 b_t, s_t）
        b_gold, s_gold = 0.0, 0.0  # b_t^G, s_t^G
        b_btc, s_btc = 0.0, 0.0    # b_t^B, s_t^B
        
        # ----------------------------------------
        # 黄金交易 (仅当市场开启时)
        # ----------------------------------------
        if can_trade_gold:
            # 检查调仓带宽：|x_{t,target}^G - x_t^G| ≥ δ
            if abs(x_target_g - x_gold) >= delta:
                delta_g = x_target_g - x_gold
                
                if delta_g > 0:  # 需要买入
                    # 计算买入成本（含佣金）
                    # Cost = b_t^G * P_t^G * (1 + α_G)
                    cost_g = delta_g * gp_raw * (1.0 + alpha_G)
                    
                    if cost_g > new_cash:  # 现金约束
                        # 最大可买数量：b_t^G = c_t / [P_t^G * (1 + α_G)]
                        delta_g = new_cash / (gp_raw * (1.0 + alpha_G))
                        cost_g = new_cash
                    
                    b_gold = delta_g
                    new_x_gold += delta_g
                    new_cash -= cost_g
                    
                elif delta_g < 0:  # 需要卖出
                    # 不能做空约束：s_t^G ≤ x_t^G
                    sell_qty = min(-delta_g, new_x_gold)
                    # 卖出收入（扣除佣金）
                    # Income = s_t^G * P_t^G * (1 - α_G)
                    income = sell_qty * gp_raw * (1.0 - alpha_G)
                    
                    s_gold = sell_qty
                    new_x_gold -= sell_qty
                    new_cash += income
        else:
            # 市场关闭，保持持仓，不进行任何操作
            pass

        # ----------------------------------------
        # 比特币交易 (每日可交易)
        # ----------------------------------------
        # 检查调仓带宽：|x_{t,target}^B - x_t^B| ≥ δ
        if abs(x_target_b - x_btc) >= delta:
            delta_b = x_target_b - x_btc
            
            if delta_b > 0:  # 需要买入
                # 计算买入成本（含佣金）
                cost_b = delta_b * bp * (1.0 + alpha_B)
                
                if cost_b > new_cash:  # 现金约束
                    delta_b = new_cash / (bp * (1.0 + alpha_B))
                    cost_b = new_cash
                
                b_btc = delta_b
                new_x_btc += delta_b
                new_cash -= cost_b
                
            elif delta_b < 0:  # 需要卖出
                # 不能做空约束
                sell_qty = min(-delta_b, new_x_btc)
                # 卖出收入（扣除佣金）
                income = sell_qty * bp * (1.0 - alpha_B)
                
                s_btc = sell_qty
                new_x_btc -= sell_qty
                new_cash += income

        # ----------------------------------------
        # 更新状态变量（对应建模文档的演化方程）
        # ----------------------------------------
        # x_{t+1}^G = x_t^G + b_t^G - s_t^G
        # x_{t+1}^B = x_t^B + b_t^B - s_t^B
        # c_{t+1} = c_t - (买入成本) + (卖出收入)
        x_gold = new_x_gold
        x_btc = new_x_btc
        cash = new_cash
        
        # ----------------------------------------
        # 计算当日收盘后的组合市值 V_t
        # ----------------------------------------
        final_val = cash + x_gold * gp_val + x_btc * bp
        
        # 记录交易历史
        history.append({
            'Date': date,
            'Gold_Price': gp_val,
            'Bitcoin_Price': bp,
            'Gold_Forecast': gf,
            'Bitcoin_Forecast': bf,
            'Gold_Position': x_gold,
            'Bitcoin_Position': x_btc,
            'Cash': cash,
            'Portfolio_Value': final_val,
            'Gold_Weight': (x_gold * gp_val) / final_val if final_val > 0 else 0,
            'Bitcoin_Weight': (x_btc * bp) / final_val if final_val > 0 else 0,
            'Gold_Buy': b_gold,
            'Gold_Sell': s_gold,
            'Bitcoin_Buy': b_btc,
            'Bitcoin_Sell': s_btc
        })

    # 计算并打印误差指标
    calculate_prediction_metrics(pred_records['Gold_Actual'], pred_records['Gold_Pred'], 'Gold')
    calculate_prediction_metrics(pred_records['BTC_Actual'], pred_records['BTC_Pred'], 'Bitcoin')

    if not history:
        print("Warning: No trading history generated.")
        return pd.DataFrame()
    
    print(f"  Strategy completed: {len(history)} trading days")
    print(f"  Final portfolio value: ${history[-1]['Portfolio_Value']:.2f}")

    return pd.DataFrame(history).set_index('Date')


def evaluate_param_strategy(history, trading_days=252):
    """计算参数化策略的 Sharpe 比率和最大回撤等指标。"""

    if history is None or history.empty or 'Portfolio_Value' not in history:
        return {}

    v = history['Portfolio_Value'].astype(float)
    ret = v.pct_change().dropna()
    if ret.std() > 0:
        sharpe = ret.mean() / ret.std() * np.sqrt(trading_days)
    else:
        sharpe = np.nan

    cummax = v.cummax()
    maxdd = ((cummax - v) / cummax).max()

    return {
        'final_value': float(v.iloc[-1]),
        'sharpe': float(sharpe) if sharpe == sharpe else np.nan,
        'max_drawdown': float(maxdd) if maxdd == maxdd else np.nan,
    }


def plot_trading(history, initial=1000):
    """交易结果可视化"""
    if history is None or history.empty:
        print("Warning: No history to plot.")
        return

    fig = plt.figure(figsize=(18, 14))
    gs = GridSpec(3, 2, figure=fig, hspace=0.3)

    ax1 = fig.add_subplot(gs[0, :])
    ax1.plot(history.index, history['Portfolio_Value'], lw=2, label='Portfolio')
    ax1.axhline(initial, color='red', ls='--', label=f'Initial: ${initial}')
    final = history['Portfolio_Value'].iloc[-1]
    ax1.axhline(final, color='green', ls='--', label=f'Final: ${final:.2f}')
    ax1.fill_between(history.index, initial, history['Portfolio_Value'],
                     where=history['Portfolio_Value'] >= initial, alpha=0.3, color='green')
    ax1.fill_between(history.index, initial, history['Portfolio_Value'],
                     where=history['Portfolio_Value'] < initial, alpha=0.3, color='red')
    ax1.set_title(f'Portfolio Value (Return: {(final / initial - 1) * 100:.2f}%)', fontweight='bold')
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    ax2 = fig.add_subplot(gs[1, 0])
    ax2.plot(history.index, history['Gold_Price'], label='Actual', alpha=0.7)
    if 'Gold_Forecast' in history:
        ax2.plot(history.index, history['Gold_Forecast'], label='Forecast', alpha=0.7)
    ax2.set_title('Gold: Forecast vs Actual', fontweight='bold')
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    ax3 = fig.add_subplot(gs[1, 1])
    ax3.plot(history.index, history['Bitcoin_Price'], label='Actual', alpha=0.7)
    if 'Bitcoin_Forecast' in history:
        ax3.plot(history.index, history['Bitcoin_Forecast'], label='Forecast', alpha=0.7)
    ax3.set_title('Bitcoin: Forecast vs Actual', fontweight='bold')
    ax3.legend()
    ax3.grid(True, alpha=0.3)

    ax4 = fig.add_subplot(gs[2, 0])
    ret = history['Portfolio_Value'].pct_change().dropna()
    ax4.bar(ret.index, ret.values, color=['g' if r > 0 else 'r' for r in ret], alpha=0.7, width=1)
    ax4.set_title('Daily Returns', fontweight='bold')
    ax4.grid(True, alpha=0.3)

    ax5 = fig.add_subplot(gs[2, 1])
    cum = (history['Portfolio_Value'] / initial - 1) * 100
    ax5.plot(history.index, cum, lw=2)
    ax5.fill_between(history.index, 0, cum, where=cum >= 0, alpha=0.3, color='green')
    ax5.fill_between(history.index, 0, cum, where=cum < 0, alpha=0.3, color='red')
    ax5.axhline(0, color='black', ls='--')
    ax5.set_title('Cumulative Return (%)', fontweight='bold')
    ax5.grid(True, alpha=0.3)

    plt.savefig('05_trading_results.png', bbox_inches='tight', facecolor='white')
    plt.close()
    print("Saved: 05_trading_results.png")


def optimize_parameters(gold_df, btc_df, initial=1000, max_drawdown=0.5):
    """
    外层参数搜索优化（对应建模文档伪代码2）
    
    在参数空间 Θ 中搜索最优参数，目标是最大化 Sharpe 比率，
    同时满足最大回撤约束 MaxDD(θ) ≤ D_max
    """
    # 参数搜索空间 Θ
    param_grid = {
        'theta_r': [0.0, 0.005, 0.01, 0.02],      # 收益率阈值
        'w_max': [0.5, 0.6, 0.7, 0.8],            # 单资产最大权重
        'delta': [0.0, 0.02, 0.05, 0.1],          # 调仓带宽
        'rebalance_interval': [1, 5, 10, 20],     # 调仓间隔
    }
    
    print("\n" + "="*50)
    print("Parameter Optimization (Grid Search)")
    print(f"Max Drawdown Constraint: {max_drawdown:.0%}")
    print("="*50)
    
    best_sharpe = -np.inf
    best_params = None
    best_metrics = None
    results = []
    
    # 网格搜索
    total = len(param_grid['theta_r']) * len(param_grid['w_max']) * \
            len(param_grid['delta']) * len(param_grid['rebalance_interval'])
    count = 0
    
    for theta_r in param_grid['theta_r']:
        for w_max in param_grid['w_max']:
            for delta in param_grid['delta']:
                for rebal in param_grid['rebalance_interval']:
                    count += 1
                    
                    # 内层：运行策略
                    history = run_strategy(
                        gold_df, btc_df, initial,
                        alpha_G=0.01, alpha_B=0.02,
                        theta_r=theta_r, w_max=w_max,
                        delta=delta, rebalance_interval=rebal
                    )
                    
                    if history.empty:
                        continue
                    
                    # 计算性能指标
                    metrics = evaluate_param_strategy(history)
                    if not metrics:
                        continue
                    
                    sharpe = metrics.get('sharpe', np.nan)
                    maxdd = metrics.get('max_drawdown', 1.0)
                    final_val = metrics.get('final_value', 0)
                    
                    results.append({
                        'theta_r': theta_r,
                        'w_max': w_max,
                        'delta': delta,
                        'rebalance_interval': rebal,
                        'final_value': final_val,
                        'sharpe': sharpe,
                        'max_drawdown': maxdd
                    })
                    
                    # 检查是否满足约束且更优
                    if maxdd <= max_drawdown and sharpe > best_sharpe:
                        best_sharpe = sharpe
                        best_params = {
                            'theta_r': theta_r,
                            'w_max': w_max,
                            'delta': delta,
                            'rebalance_interval': rebal
                        }
                        best_metrics = metrics
                    
                    if count % 50 == 0:
                        print(f"  Progress: {count}/{total}")
    
    print(f"\nSearch completed: {len(results)} valid configurations")
    
    if best_params:
        print(f"\nOptimal Parameters (θ*):")
        print(f"  theta_r = {best_params['theta_r']}")
        print(f"  w_max = {best_params['w_max']}")
        print(f"  delta = {best_params['delta']}")
        print(f"  rebalance_interval = {best_params['rebalance_interval']}")
        print(f"\nPerformance:")
        print(f"  Final Value: ${best_metrics['final_value']:.2f}")
        print(f"  Sharpe Ratio: {best_metrics['sharpe']:.4f}")
        print(f"  Max Drawdown: {best_metrics['max_drawdown']:.2%}")
    else:
        print("\nNo valid parameters found within constraints.")
        # 返回默认参数
        best_params = {'theta_r': 0.0, 'w_max': 0.8, 'delta': 0.0, 'rebalance_interval': 1}
    
    return best_params, pd.DataFrame(results)


def cost_sensitivity(gold_df, btc_df, initial=1000):
    """交易成本敏感性分析 (倍率测试)"""
    # 测试不同的费率倍数，而不是单一费率
    multipliers = [0.0, 0.5, 1.0, 1.5, 2.0, 5.0]
    base_gold = 0.01
    base_btc = 0.02
    
    results = []
    
    print("\nRunning Cost Sensitivity Analysis...")
    for m in multipliers:
        g_cost = base_gold * m
        b_cost = base_btc * m
        print(f"  Testing multiplier x{m}: Gold={g_cost:.1%}, BTC={b_cost:.1%}")
        
        h = run_strategy(gold_df, btc_df, initial, alpha_G=g_cost, alpha_B=b_cost)
        if h.empty:
            continue
            
        fv = h['Portfolio_Value'].iloc[-1]
        results.append({
            'Multiplier': str(m)+'x',
            'Final': fv, 
            'Return': (fv/initial-1)*100
        })
    
    df = pd.DataFrame(results)
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    bars = axes[0].bar(df['Multiplier'], df['Final'], color='steelblue', alpha=0.8)
    axes[0].axhline(initial, color='red', ls='--')
    axes[0].set_title('Final Value vs Cost Multiplier', fontweight='bold')
    for b, v in zip(bars, df['Final']): 
        axes[0].text(b.get_x()+b.get_width()/2, b.get_height(), f'${v:.0f}', ha='center', va='bottom')
    
    colors = ['g' if r>0 else 'r' for r in df['Return']]
    bars = axes[1].bar(df['Multiplier'], df['Return'], color=colors, alpha=0.8)
    axes[1].axhline(0, color='black', lw=0.5)
    axes[1].set_title('Return vs Cost Multiplier', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('06_cost_sensitivity.png', bbox_inches='tight', facecolor='white')
    plt.close()
    print("Saved: 06_cost_sensitivity.png")
    return df


def benchmark_comparison(history, gold_df, btc_df, initial=1000):
    """基准对比"""
    if history is None or history.empty:
        print("Warning: No history for benchmark comparison.")
        return

    start, end = history.index[0], history.index[-1]
    gp = gold_df.loc[start:end, 'Price']
    bp = btc_df.loc[start:end, 'Price']
    
    gold_bh = initial * (gp / gp.iloc[0])
    btc_bh = initial * (bp / bp.iloc[0])
    balanced = initial * 0.5 * (gp/gp.iloc[0]) + initial * 0.5 * (bp/bp.iloc[0])
    arima = history['Portfolio_Value']
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    axes[0,0].plot(gold_bh.index, gold_bh, label='Gold B&H')
    axes[0,0].plot(btc_bh.index, btc_bh, label='Bitcoin B&H')
    axes[0,0].plot(balanced.index, balanced, label='50/50')
    axes[0,0].plot(arima.index, arima, label='ARIMA', lw=2, color='black')
    axes[0,0].axhline(initial, color='red', ls='--', alpha=0.5)
    axes[0,0].set_title('Strategy Comparison', fontweight='bold')
    axes[0,0].legend()
    axes[0,0].grid(True, alpha=0.3)
    
    axes[0,1].plot(gold_bh.index, (gold_bh/initial-1)*100, label='Gold')
    axes[0,1].plot(btc_bh.index, (btc_bh/initial-1)*100, label='Bitcoin')
    axes[0,1].plot(balanced.index, (balanced/initial-1)*100, label='50/50')
    axes[0,1].plot(arima.index, (arima/initial-1)*100, label='ARIMA', lw=2, color='black')
    axes[0,1].set_title('Cumulative Returns (%)', fontweight='bold')
    axes[0,1].legend()
    axes[0,1].grid(True, alpha=0.3)
    
    names = ['Gold B&H', 'Bitcoin B&H', '50/50', 'ARIMA']
    finals = [gold_bh.iloc[-1], btc_bh.iloc[-1], balanced.iloc[-1], arima.iloc[-1]]
    colors = ['gold', 'orange', 'blue', 'green']
    bars = axes[1,0].bar(names, finals, color=colors, alpha=0.8)
    axes[1,0].axhline(initial, color='red', ls='--')
    axes[1,0].set_title('Final Value Comparison', fontweight='bold')
    for b, v in zip(bars, finals):
        axes[1,0].text(b.get_x()+b.get_width()/2, b.get_height(), f'${v:.0f}', ha='center', va='bottom', fontweight='bold')
    
    def metrics(s):
        r = s.pct_change().dropna()
        return {'ret': (s.iloc[-1]/s.iloc[0]-1)*100, 'vol': r.std()*np.sqrt(252)*100}
    
    m = {n: metrics(s) for n, s in zip(names, [gold_bh, btc_bh, balanced, arima])}
    for n, v in m.items():
        axes[1,1].scatter(v['vol'], v['ret'], s=200, label=n)
        axes[1,1].annotate(n, (v['vol'], v['ret']), xytext=(5,5), textcoords='offset points')
    axes[1,1].set_title('Risk-Return Profile', fontweight='bold')
    axes[1,1].set_xlabel('Volatility (%)')
    axes[1,1].set_ylabel('Return (%)')
    axes[1,1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('07_benchmark_comparison.png', bbox_inches='tight', facecolor='white')
    plt.close()
    print("Saved: 07_benchmark_comparison.png")
    
    print("\n" + "="*50)
    print("Final Results:")
    for n, f in zip(names, finals):
        print(f"  {n}: ${f:.2f} ({(f/initial-1)*100:.2f}%)")


def main():
    # 初始化日志文件
    with open("prediction_metrics.log", "w", encoding="utf-8") as f:
        f.write("ARIMA Prediction Metrics Log\n")
        f.write("="*30 + "\n")

    print("="*50)
    print("ARIMA Trading Strategy")
    print("="*50)
    
    gold_df, btc_df = load_data('LBMA-GOLD-fixed.csv', 'BCHAIN-MKPRU.csv')
    print(f"Gold: {len(gold_df)} records")
    print(f"Bitcoin: {len(btc_df)} records")
    
    print("\n[1] Price Overview...")
    plot_overview(gold_df, btc_df)
    
    print("\n[2] ADF Tests...")
    plot_adf_test(gold_df['Price'], 'Gold')
    plot_adf_test(btc_df['Price'], 'Bitcoin')
    
    print("\n[3] ARIMA Models...")
    gold_fitted = plot_arima_results(gold_df['Price'], (4,1,5), 'Gold')
    btc_fitted = plot_arima_results(btc_df['Price'], (5,1,5), 'Bitcoin')
    
    print("\n[4] Forecasts...")
    plot_forecast(gold_df['Price'], gold_fitted, 'Gold', steps=0)
    plot_forecast(btc_df['Price'], btc_fitted, 'Bitcoin', steps=0)
    
    print("\n[5] Parameter Optimization...")
    # 外层参数搜索（对应建模文档伪代码2）
    best_params, param_results = optimize_parameters(
        gold_df, btc_df, 
        initial=1000, 
        max_drawdown=0.5  # 最大可接受回撤 D_max = 50%
    )
    
    print("\n[6] Running Optimal Strategy...")
    # 使用最优参数运行策略
    history = run_strategy(
        gold_df,
        btc_df,
        initial=1000,
        alpha_G=0.01,
        alpha_B=0.02,
        theta_r=best_params['theta_r'],
        w_max=best_params['w_max'],
        delta=best_params['delta'],
        rebalance_interval=best_params['rebalance_interval'],
    )
    plot_trading(history, 1000)
    
    print("\n[7] Cost Sensitivity...")
    cost_sensitivity(gold_df, btc_df, 1000)
    
    print("\n[8] Benchmark Comparison...")
    benchmark_comparison(history, gold_df, btc_df, 1000)
    
    print("\n" + "="*50)
    print("Analysis Complete!")
    print("="*50)


if __name__ == "__main__":
    main()
