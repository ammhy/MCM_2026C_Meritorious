import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import warnings
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.graphics.tsaplots import plot_acf
from tqdm import tqdm

# ==========================================
# 0. 全局配置
# ==========================================
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 150
warnings.filterwarnings('ignore')


# ==========================================
# 1. 数据加载
# ==========================================
def load_data(gold_path, bitcoin_path):
    """
    加载并预处理市场数据
    """
    print("正在加载数据...")
    start_date = '2016-09-11'
    end_date = '2021-09-10'
    try:
        gold_df = pd.read_csv(gold_path)
        gold_df.columns = ['Date', 'Price']
        gold_df['Date'] = pd.to_datetime(gold_df['Date'], format='mixed', errors='coerce')
        gold_df = gold_df.dropna(subset=['Date', 'Price']).set_index('Date').sort_index()
        gold_df = gold_df.loc[(gold_df.index >= start_date) & (gold_df.index <= end_date)]

        btc_df = pd.read_csv(bitcoin_path)
        btc_df.columns = ['Date', 'Price']
        btc_df['Date'] = pd.to_datetime(btc_df['Date'], format='mixed', errors='coerce')
        btc_df = btc_df.dropna(subset=['Date', 'Price']).set_index('Date').sort_index()
        btc_df = btc_df.loc[(btc_df.index >= start_date) & (btc_df.index <= end_date)]

        gold_df = gold_df[gold_df['Price'] > 0]
        btc_df = btc_df[btc_df['Price'] > 0]

        print(f"加载成功: 黄金 {len(gold_df)} 条, 比特币 {len(btc_df)} 条")
        return gold_df, btc_df
    except Exception as e:
        print(f"数据加载错误: {e}")
        return None, None


# ==========================================
# 2. 费率敏感型自适应策略 (Cost-Aware Strategy)
# ==========================================
class CostAwareStrategy:
    """
    根据费率自动调整 EMA 窗口大小并结合成本挂钩的动态阈值进行交易
    """

    def __init__(self, gold_df, btc_df, initial_cash=1000,
                 alpha_g=0.01, alpha_b=0.02):

        self.gold_df = gold_df
        self.btc_df = btc_df
        self.initial_cash = initial_cash
        self.alpha_g = alpha_g
        self.alpha_b = alpha_b

        # 计算平均费率以决定观察窗口的稳健性
        avg_fee = (alpha_g + alpha_b) / 2
        # 窗口自适应逻辑：基础窗口 3 天，费率每增加 1% 窗口增加约 10 天
        self.short_window = int(3 + 1000 * avg_fee)
        self.long_window = self.short_window * 4

        self.current_window_info = f"{self.short_window}/{self.long_window}"

        # 盈亏平衡安全边际系数
        self.safety_margin = 1.0
        self.vol_window = 20

    def calculate_indicators(self, series):
        """
        计算双指数移动平均线及动量指标
        """
        ema_s = series.ewm(span=self.short_window, adjust=False).mean()
        ema_l = series.ewm(span=self.long_window, adjust=False).mean()

        # 动量得分 (Momentum Score)
        raw_score = (ema_s - ema_l) / ema_l

        # 计算滚动波动率 (辅助数据，不直接用于信号生成)
        returns = series.pct_change()
        volatility = returns.rolling(window=self.vol_window).std().fillna(method='bfill')

        return raw_score, volatility

    def run_backtest(self, verbose=True):
        """
        执行历史回测
        """
        trend_g, vol_g = self.calculate_indicators(self.gold_df['Price'])
        trend_b, vol_b = self.calculate_indicators(self.btc_df['Price'])

        common_dates = self.gold_df.index.union(self.btc_df.index).sort_values()
        data = pd.DataFrame(index=common_dates)
        data['p_g'] = self.gold_df['Price']
        data['p_b'] = self.btc_df['Price']
        data['score_g'] = trend_g
        data['score_b'] = trend_b
        data['vol_g'] = vol_g
        data['vol_b'] = vol_b
        data = data.ffill().dropna()

        history = []
        cash = self.initial_cash
        pos_gold = 0.0
        pos_btc = 0.0
        state = 0  # 状态定义: 0=Cash, 1=Gold, 2=BTC
        trade_count = 0

        iterator = data.iterrows()
        if verbose:
            print(f"策略运行 (Fee={self.alpha_g * 100:.1f}%, Window={self.current_window_info})...")
            iterator = tqdm(data.iterrows(), total=len(data))

        for date, row in iterator:
            p_g, p_b = row['p_g'], row['p_b']
            s_g, s_b = row['score_g'], row['score_b']

            # 动态阈值计算：基于总切换成本
            switch_cost = self.alpha_g + self.alpha_b
            threshold = switch_cost * self.safety_margin
            threshold = max(threshold, 0.001)

            action = "HOLD"

            # 状态机逻辑

            # Case 0: 持有现金
            if state == 0:
                cost_g = self.alpha_g
                cost_b = self.alpha_b

                sig_g = s_g > cost_g * self.safety_margin
                sig_b = s_b > cost_b * self.safety_margin

                if sig_g and sig_b:
                    # 竞价机制：买入动量更强的资产
                    if s_b > s_g:
                        cost = cash
                        fee = cost * self.alpha_b / (1 + self.alpha_b)
                        pos_btc = (cost - fee) / p_b
                        cash = 0
                        state = 2
                        action = "BUY BTC"
                        trade_count += 1
                    else:
                        cost = cash
                        fee = cost * self.alpha_g / (1 + self.alpha_g)
                        pos_gold = (cost - fee) / p_g
                        cash = 0
                        state = 1
                        action = "BUY GOLD"
                        trade_count += 1
                elif sig_b:
                    cost = cash
                    fee = cost * self.alpha_b / (1 + self.alpha_b)
                    pos_btc = (cost - fee) / p_b
                    cash = 0
                    state = 2
                    action = "BUY BTC"
                    trade_count += 1
                elif sig_g:
                    cost = cash
                    fee = cost * self.alpha_g / (1 + self.alpha_g)
                    pos_gold = (cost - fee) / p_g
                    cash = 0
                    state = 1
                    action = "BUY GOLD"
                    trade_count += 1

            # Case 2: 持有比特币
            elif state == 2:
                # 止损逻辑：趋势跌破成本线
                if s_b < -self.alpha_b:
                    cash = pos_btc * p_b * (1 - self.alpha_b)
                    pos_btc = 0
                    state = 0
                    action = "SELL BTC"
                    trade_count += 1
                # 轮动逻辑：黄金显著强于比特币（覆盖双边成本）
                elif s_g > (s_b + threshold):
                    cash_temp = pos_btc * p_b * (1 - self.alpha_b)
                    pos_btc = 0
                    fee = cash_temp * self.alpha_g / (1 + self.alpha_g)
                    pos_gold = (cash_temp - fee) / p_g
                    cash = 0
                    state = 1
                    action = "SWITCH BTC->GOLD"
                    trade_count += 1

            # Case 1: 持有黄金
            elif state == 1:
                # 止损逻辑
                if s_g < -self.alpha_g:
                    cash = pos_gold * p_g * (1 - self.alpha_g)
                    pos_gold = 0
                    state = 0
                    action = "SELL GOLD"
                    trade_count += 1
                # 轮动逻辑
                elif s_b > (s_g + threshold):
                    cash_temp = pos_gold * p_g * (1 - self.alpha_g)
                    pos_gold = 0
                    fee = cash_temp * self.alpha_b / (1 + self.alpha_b)
                    pos_btc = (cash_temp - fee) / p_b
                    cash = 0
                    state = 2
                    action = "SWITCH GOLD->BTC"
                    trade_count += 1

            total_val = cash + pos_gold * p_g + pos_btc * p_b
            history.append({
                'Date': date, 'Portfolio_Value': total_val,
                'Cash': cash, 'Gold_Pos': pos_gold, 'Bitcoin_Pos': pos_btc,
                'Action': action, 'Vol_G': row['vol_g'], 'Vol_B': row['vol_b']
            })

        return pd.DataFrame(history).set_index('Date'), trade_count


# ==========================================
# 3. 绘图与分析模块
# ==========================================

def plot_arima_diagnostics(series, name, filename, order):
    """
    生成 ARIMA 模型诊断图 (残差分析)
    用于证明市场序列中存在非白噪声成分 (即记忆性)
    """
    print(f"生成 ARIMA 诊断图: {name}...")
    train_data = series.iloc[-300:]  # 选取近期数据进行诊断
    try:
        model = ARIMA(train_data, order=order).fit()
    except:
        return None

    resid = model.resid
    fig = plt.figure(figsize=(10, 8))
    gs = GridSpec(2, 2)

    ax1 = fig.add_subplot(gs[0, :])
    ax1.plot(train_data.index, train_data, label='Actual Price')
    ax1.plot(train_data.index, model.fittedvalues, 'r--', alpha=0.7, label='Fitted Value')
    ax1.set_title(f'{name} - ARIMA{order} Model Fit (In-Sample)')
    ax1.legend()

    ax2 = fig.add_subplot(gs[1, 0])
    ax2.plot(resid)
    ax2.set_title('Residuals')

    ax3 = fig.add_subplot(gs[1, 1])
    plot_acf(resid, ax=ax3, title='Residuals ACF')

    plt.tight_layout()
    plt.savefig(filename)
    plt.close()
    return model


def analyze_model_fragility(series, name):
    """
    [关键分析] 高阶模型在非平稳市场中的脆弱性演示
    通过滚动预测展示：
    1. 预测值与实际值的偏差
    2. 参数估计的不稳定性 (Estimation Variance)
    """
    print(f"正在分析 {name} 高阶 ARIMA 模型的参数脆弱性 (计算耗时，请稍候)...")

    # 选取一段典型的高波动区间 (取最后 60 个交易日)
    test_len = 60
    train_window = 100  # 滚动训练窗口大小

    # 确保数据足够
    if len(series) < train_window + test_len:
        print("数据量不足，跳过脆弱性分析。")
        return

    subset = series.iloc[-(train_window + test_len):]
    actual_prices = subset.iloc[-test_len:]

    predictions = []
    ar_params_history = []  # 用于记录 AR(1) 参数的变化轨迹

    # 设定一个典型的高阶过拟合模型 ARIMA(5, 1, 5)
    high_order = (5, 1, 5)

    # 滚动预测循环
    for i in range(test_len):
        # 每次向前移动一步，重新拟合模型
        train = subset.iloc[i: i + train_window]

        try:
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore")
                # 拟合高阶模型
                model = ARIMA(train, order=high_order).fit()

                # 获取一步预测
                pred = model.forecast(steps=1).iloc[0]
                predictions.append(pred)

                # 记录第一个 AR 参数 (L1) 的值，观察其波动
                if len(model.arparams) > 0:
                    ar_params_history.append(model.arparams[0])
                else:
                    ar_params_history.append(0)

        except Exception:
            # 若模型不收敛，使用前值填充
            predictions.append(train.iloc[-1])
            if ar_params_history:
                ar_params_history.append(ar_params_history[-1])
            else:
                ar_params_history.append(0)

    # === 绘图：模型脆弱性证据 ===
    fig = plt.figure(figsize=(12, 10))
    gs = GridSpec(2, 1, height_ratios=[2, 1])

    # 子图 1: 预测值 vs 实际值 (展示滞后性和过拟合)
    ax1 = fig.add_subplot(gs[0])
    ax1.plot(actual_prices.index, actual_prices, 'k-', lw=2, label='Actual Price')
    ax1.plot(actual_prices.index, predictions, 'r--', label=f'ARIMA{high_order} Rolling Forecast')
    ax1.set_title(
        f'Fragility Demo: High-Order Model Overfitting ({name})\n(Model continually chases noise in non-stationary regime)',
        fontsize=12)
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # 子图 2: 参数估计方差 (关键证据)
    # 展示 AR(1) 系数随时间的变化。理论上若模型稳健，参数应收敛于常数。
    # 若参数剧烈跳动，证明“估计方差由于自由度过高而剧增”。
    ax2 = fig.add_subplot(gs[1], sharex=ax1)
    ax2.plot(actual_prices.index, ar_params_history, color='purple', marker='o', markersize=3, lw=1)
    ax2.set_title('Evidence of High Estimation Variance: Instability of AR(L1) Coefficient', fontsize=12)
    ax2.set_ylabel('AR(L1) Parameter Value')
    ax2.grid(True, alpha=0.3)

    # 添加注释说明
    mean_param = np.mean(ar_params_history)
    std_param = np.std(ar_params_history)
    ax2.axhline(mean_param, color='gray', linestyle='--', alpha=0.5)
    ax2.text(actual_prices.index[0], mean_param + std_param,
             f'Parameter Std Dev: {std_param:.4f}\n(High Variance = Low Robustness)',
             bbox=dict(facecolor='white', alpha=0.8))

    plt.tight_layout()
    plt.savefig('04_model_fragility_proof.png')
    plt.close()
    print("脆弱性分析图表已生成: 04_model_fragility_proof.png")


# ==========================================
# 3. 绘图与分析模块 (修改版：单图分离)
# ==========================================

def plot_arima_diagnostics(series, name, base_filename, order):
    """
    [修改版] 生成 ARIMA 模型诊断图 (拆分为3张独立图片)
    """
    print(f"生成 ARIMA 诊断图 (独立文件): {name}...")
    train_data = series.iloc[-300:]
    try:
        model = ARIMA(train_data, order=order).fit()
    except:
        return None

    resid = model.resid
    # 移除 .png 后缀以便添加自定义后缀
    base_name = base_filename.replace('.png', '')

    # 图 1: 拟合情况 (Actual vs Fitted)
    plt.figure(figsize=(10, 6))
    plt.plot(train_data.index, train_data, label='Actual Price')
    plt.plot(train_data.index, model.fittedvalues, 'r--', alpha=0.7, label='Fitted Value')
    plt.title(f'{name} - ARIMA{order} Model Fit (In-Sample)')
    plt.legend()
    plt.tight_layout()
    plt.savefig(f"{base_name}_1_fit.png")
    plt.close()

    # 图 2: 残差波动 (Residuals)
    plt.figure(figsize=(10, 4))
    plt.plot(resid)
    plt.title(f'{name} - Residuals')
    plt.tight_layout()
    plt.savefig(f"{base_name}_2_resid.png")
    plt.close()

    # 图 3: 残差自相关 (ACF)
    plt.figure(figsize=(10, 4))
    plot_acf(resid, title=f'{name} - Residuals ACF', ax=plt.gca())
    plt.tight_layout()
    plt.savefig(f"{base_name}_3_acf.png")
    plt.close()

    return model


def analyze_model_fragility(series, name):
    """
    [修改版] 高阶模型脆弱性演示 (拆分为2张独立图片)
    """
    print(f"正在分析 {name} 高阶 ARIMA 模型的参数脆弱性 (计算耗时，请稍候)...")

    test_len = 60
    train_window = 100
    if len(series) < train_window + test_len:
        print("数据量不足，跳过脆弱性分析。")
        return

    subset = series.iloc[-(train_window + test_len):]
    actual_prices = subset.iloc[-test_len:]
    predictions = []
    ar_params_history = []
    high_order = (5, 1, 5)

    for i in range(test_len):
        train = subset.iloc[i: i + train_window]
        try:
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore")
                model = ARIMA(train, order=high_order).fit()
                pred = model.forecast(steps=1).iloc[0]
                predictions.append(pred)
                if len(model.arparams) > 0:
                    ar_params_history.append(model.arparams[0])
                else:
                    ar_params_history.append(0)
        except Exception:
            predictions.append(train.iloc[-1])
            if ar_params_history:
                ar_params_history.append(ar_params_history[-1])
            else:
                ar_params_history.append(0)

    # 图 1: 预测对比 (Overfitting Demo)
    plt.figure(figsize=(12, 6))
    plt.plot(actual_prices.index, actual_prices, 'k-', lw=2, label='Actual Price')
    plt.plot(actual_prices.index, predictions, 'r--', label=f'ARIMA{high_order} Rolling Forecast')
    plt.title(f'Fragility Demo: High-Order Model Overfitting ({name})', fontsize=12)
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('04_model_fragility_1_forecast.png')
    plt.close()

    # 图 2: 参数不稳定性 (Parameter Variance)
    plt.figure(figsize=(12, 4))
    plt.plot(actual_prices.index, ar_params_history, color='purple', marker='o', markersize=3, lw=1)
    plt.title('Evidence of High Estimation Variance: Instability of AR(L1) Coefficient', fontsize=12)
    plt.ylabel('AR(L1) Parameter Value')
    plt.grid(True, alpha=0.3)

    mean_param = np.mean(ar_params_history)
    std_param = np.std(ar_params_history)
    plt.axhline(mean_param, color='gray', linestyle='--', alpha=0.5)
    plt.text(actual_prices.index[0], mean_param + std_param,
             f'Param Std: {std_param:.4f}', bbox=dict(facecolor='white', alpha=0.8))

    plt.tight_layout()
    plt.savefig('04_model_fragility_2_param_variance.png')
    plt.close()
    print("脆弱性分析独立图表已生成。")


def generate_full_report_plots(gold_df, btc_df, history, initial_cash):
    """
    [修改版] 生成完整的分析报告图表 (所有子图拆分为独立文件)
    """
    print(">>> 开始生成独立图表报告...")

    # 1. 市场概览 (拆分为4张图)
    # 1.1 Gold Price
    plt.figure(figsize=(10, 5))
    plt.plot(gold_df['Price'], 'gold')
    plt.title('Gold Price')
    plt.tight_layout()
    plt.savefig('01_market_overview_1_gold_price.png')
    plt.close()

    # 1.2 BTC Price
    plt.figure(figsize=(10, 5))
    plt.plot(btc_df['Price'], 'orange')
    plt.yscale('log')
    plt.title('BTC Price (Log Scale)')
    plt.tight_layout()
    plt.savefig('01_market_overview_2_btc_price.png')
    plt.close()

    # 1.3 Gold Returns
    plt.figure(figsize=(10, 5))
    plt.hist(gold_df['Price'].pct_change().dropna(), 50, color='gold', density=True)
    plt.title('Gold Returns Distribution')
    plt.tight_layout()
    plt.savefig('01_market_overview_3_gold_returns.png')
    plt.close()

    # 1.4 BTC Returns
    plt.figure(figsize=(10, 5))
    plt.hist(btc_df['Price'].pct_change().dropna(), 50, color='orange', density=True)
    plt.title('BTC Returns Distribution')
    plt.tight_layout()
    plt.savefig('01_market_overview_4_btc_returns.png')
    plt.close()

    # 2. 差分平稳性 (拆分为2张图)
    # 2.1 Gold Diff
    plt.figure(figsize=(10, 4))
    plt.plot(gold_df['Price'].diff(), 'gold')
    plt.title('Gold 1st Difference')
    plt.tight_layout()
    plt.savefig('02_stationarity_1_gold.png')
    plt.close()

    # 2.2 BTC Diff
    plt.figure(figsize=(10, 4))
    plt.plot(btc_df['Price'].diff(), 'orange')
    plt.title('BTC 1st Difference')
    plt.tight_layout()
    plt.savefig('02_stationarity_2_btc.png')
    plt.close()

    # 3. ARIMA 结构诊断 (内部已拆分)
    plot_arima_diagnostics(gold_df['Price'], 'Gold', '03_gold_arima.png', (4, 1, 5))
    plot_arima_diagnostics(btc_df['Price'], 'Bitcoin', '03_bitcoin_arima.png', (5, 1, 5))

    # 4. 模型脆弱性证明 (内部已拆分)
    analyze_model_fragility(btc_df['Price'], 'Bitcoin')

    # 5. 策略结果核心图 (拆分为3张图)
    # 5.1 净值曲线
    plt.figure(figsize=(12, 6))
    plt.plot(history['Portfolio_Value'], '#d62728', lw=2)
    plt.yscale('log')
    plt.title('Total Portfolio Value (Log Scale)')
    plt.text(history.index[-1], history['Portfolio_Value'].iloc[-1],
             f" ${history['Portfolio_Value'].iloc[-1]:.0f}", fontweight='bold')
    plt.tight_layout()
    plt.savefig('05_strategy_results_1_value.png')
    plt.close()

    # 5.2 仓位堆积图
    plt.figure(figsize=(12, 4))
    h_g = gold_df['Price'].reindex(history.index).ffill()
    h_b = btc_df['Price'].reindex(history.index).ffill()
    plt.stackplot(history.index, history['Cash'], history['Gold_Pos'] * h_g, history['Bitcoin_Pos'] * h_b,
                  labels=['Cash', 'Gold', 'BTC'], colors=['#f0f0f0', 'gold', 'orange'])
    plt.legend(loc='upper left')
    plt.title('Asset Allocation (Stack)')
    plt.ylabel('Value')
    plt.tight_layout()
    plt.savefig('05_strategy_results_2_allocation.png')
    plt.close()

    # 5.3 波动率
    plt.figure(figsize=(12, 4))
    plt.plot(history['Vol_G'], 'gold', label='Gold Vol')
    plt.plot(history['Vol_B'], 'orange', label='BTC Vol')
    plt.title('Market Volatility Indicator')
    plt.legend()
    plt.tight_layout()
    plt.savefig('05_strategy_results_3_volatility.png')
    plt.close()

    # 6. 基准对比 (这是一张对比图，保持在一张图中最有意义)
    plt.figure(figsize=(12, 6))
    b_hold = (initial_cash / btc_df['Price'].iloc[0]) * btc_df['Price']
    g_hold = (initial_cash / gold_df['Price'].iloc[0]) * gold_df['Price']

    # (1) 单资产买入并持有（无交易）
    plt.plot(b_hold.reindex(history.index), 'gray', ls='--', alpha=0.5, label='BTC Hold')
    plt.plot(g_hold.reindex(history.index), '#daa520', ls='-.', alpha=0.5, label='Gold Hold')

    # (2) 简单 50/50 固定权重组合（不再平衡，仅作为被动多资产基准）
    aligned_gold = gold_df['Price'].reindex(history.index).ffill()
    aligned_btc = btc_df['Price'].reindex(history.index).ffill()
    w_gold = 0.5
    w_btc = 0.5
    units_gold = (initial_cash * w_gold) / aligned_gold.iloc[0]
    units_btc = (initial_cash * w_btc) / aligned_btc.iloc[0]
    value_5050 = units_gold * aligned_gold + units_btc * aligned_btc
    plt.plot(history.index, value_5050, color='#1f77b4', lw=1.8, label='50/50 Constant-Mix (No Rebal.)')

    # (3) BTC 简单均线趋势策略（价格在 60 日均线上方持有，否则持有现金）
    ma_window = 60
    btc_ma = aligned_btc.rolling(window=ma_window, min_periods=1).mean()
    btc_trend_value = []
    cash = initial_cash
    btc_pos = 0.0
    in_market = False
    for date, price in aligned_btc.items():
        ma_val = btc_ma.loc[date]
        if (price > ma_val) and (not in_market):
            btc_pos = cash / price
            cash = 0.0
            in_market = True
        elif (price < ma_val) and in_market:
            cash = btc_pos * price
            btc_pos = 0.0
            in_market = False
        btc_trend_value.append(cash + btc_pos * price)
    btc_trend_value = pd.Series(btc_trend_value, index=history.index)
    plt.plot(history.index, btc_trend_value, color='#ff7f0e', lw=1.8, label=f'BTC MA{ma_window} Trend (No Fees)')

    # (4) 简单动量轮动策略：比较过去 60 日收益，持有动量更强的资产（不计手续费）
    lookback = 60
    momentum_gold = aligned_gold.pct_change(periods=lookback)
    momentum_btc = aligned_btc.pct_change(periods=lookback)
    rot_cash = initial_cash
    rot_gold_pos = 0.0
    rot_btc_pos = 0.0
    rot_values = []
    for date in history.index:
        p_g = aligned_gold.loc[date]
        p_b = aligned_btc.loc[date]
        m_g = momentum_gold.loc[date]
        m_b = momentum_btc.loc[date]
        if np.isfinite(m_g) and np.isfinite(m_b):
            if m_g > m_b and (rot_gold_pos == 0.0):
                rot_cash = rot_cash + rot_btc_pos * p_b
                rot_btc_pos = 0.0
                if rot_cash > 0:
                    rot_gold_pos = rot_cash / p_g
                    rot_cash = 0.0
            elif m_b > m_g and (rot_btc_pos == 0.0):
                rot_cash = rot_cash + rot_gold_pos * p_g
                rot_gold_pos = 0.0
                if rot_cash > 0:
                    rot_btc_pos = rot_cash / p_b
                    rot_cash = 0.0
        rot_values.append(rot_cash + rot_gold_pos * p_g + rot_btc_pos * p_b)
    rot_values = pd.Series(rot_values, index=history.index)
    plt.plot(history.index, rot_values, color='#2ca02c', lw=1.8, label=f'Momentum Rotation ({lookback}D, No Fees)')

    # (5) 本文提出的成本敏感自适应策略
    strategy_equity = history['Portfolio_Value']
    plt.plot(strategy_equity, 'red', lw=2.2, label='Cost-Aware Strategy')

    # === 计算各策略绩效指标，并输出到 CSV ===
    def _calc_metrics(series, name):
        series = series.dropna()
        if len(series) == 0:
            return {
                'Strategy': name,
                'FinalValue': np.nan,
                'TotalReturnPct': np.nan,
                'MaxDrawdownPct': np.nan,
            }
        start_val = float(series.iloc[0])
        end_val = float(series.iloc[-1])
        total_ret = (end_val / start_val - 1.0) * 100.0
        running_max = series.cummax()
        drawdown = (series / running_max - 1.0) * 100.0
        max_dd = float(drawdown.min())
        return {
            'Strategy': name,
            'FinalValue': end_val,
            'TotalReturnPct': total_ret,
            'MaxDrawdownPct': max_dd,
        }

    metrics_list = []
    metrics_list.append(_calc_metrics(b_hold.reindex(history.index), 'BTC Hold'))
    metrics_list.append(_calc_metrics(g_hold.reindex(history.index), 'Gold Hold'))
    metrics_list.append(_calc_metrics(value_5050, '50/50 Constant-Mix (No Rebal.)'))
    metrics_list.append(_calc_metrics(btc_trend_value, f'BTC MA{ma_window} Trend (No Fees)'))
    metrics_list.append(_calc_metrics(rot_values, f'Momentum Rotation ({lookback}D, No Fees)'))
    metrics_list.append(_calc_metrics(strategy_equity, 'Cost-Aware Strategy'))

    metrics_df = pd.DataFrame(metrics_list)
    metrics_df.to_csv('08_strategy_metrics.csv', index=False)

    plt.yscale('log')
    plt.title('Strategy vs Common Benchmarks (Log Scale)')
    plt.legend()
    plt.tight_layout()
    plt.savefig('07_benchmark_comparison.png')
    plt.close()


def plot_sensitivity_trajectories(gold_df, btc_df, initial_cash):
    """绘制 2016-2021 年费率敏感性的净值曲线对比。"""
    print("\n>>> 正在生成费率敏感性净值曲线对比图 (Gold 1%/2% vs BTC 1-3%)...")

    # 定义要对比的组合
    scenarios = [
        # (Gold费率, BTC费率, 颜色, 标签组名)
        # 组 1: Gold = 1% (冷色调)
        (0.01, 0.01, '#1f77b4', 'Gold=1%, BTC=1%'),  # 蓝色
        (0.01, 0.02, '#00CED1', 'Gold=1%, BTC=2%'),  # 深绿松石色
        (0.01, 0.03, '#2ca02c', 'Gold=1%, BTC=3%'),  # 绿色

        # 组 2: Gold = 2% (暖色调)
        (0.02, 0.01, '#d62728', 'Gold=2%, BTC=1%'),  # 红色
        (0.02, 0.02, '#ff7f0e', 'Gold=2%, BTC=2%'),  # 橙色
        (0.02, 0.03, '#9467bd', 'Gold=2%, BTC=3%'),  # 紫色
    ]

    plt.figure(figsize=(14, 8))

    for g_rate, b_rate, color, label_text in scenarios:
        # 1. 初始化策略
        strat = CostAwareStrategy(gold_df, btc_df, initial_cash,
                                  alpha_g=g_rate,
                                  alpha_b=b_rate)

        # 2. 运行回测
        hist, trades = strat.run_backtest(verbose=False)
        final_val = hist['Portfolio_Value'].iloc[-1]

        # 3. 绘图 (强制实线)
        # 在标签中加入最终净值，方便图例直接读数
        full_label = f"{label_text} (End: ${final_val:,.0f})"

        plt.plot(hist.index, hist['Portfolio_Value'],
                 color=color,
                 linestyle='-',  # 强制实线
                 linewidth=2,
                 alpha=0.85,
                 label=full_label)

        print(f"  -> 完成: {full_label}")

    # 图表装饰
    plt.title(
        'Sensitivity Analysis: Impact of Transaction Fees (2016-2021)\nComparison: Varying Gold Fees vs Varying BTC Fees',
        fontsize=14, fontweight='bold')
    plt.ylabel('Portfolio Value ($) - Log Scale', fontsize=12)
    plt.xlabel('Date', fontsize=12)

    # 使用对数坐标，否则前期差异看不清
    plt.yscale('log')

    plt.grid(True, which="both", ls="--", alpha=0.3)

    # 图例放在左上角，或者找个空旷的地方
    plt.legend(loc='upper left', frameon=True, fontsize=10)

    plt.tight_layout()
    plt.savefig('09_sensitivity_trajectories_16_21.png')
    plt.close()
    print(">>> 曲线对比图已保存至 09_sensitivity_trajectories_16_21.png")


# ==========================================
# 5. 主程序入口
# ==========================================
if __name__ == "__main__":
    gold_df, btc_df = load_data('LBMA-GOLD-fixed.csv', 'BCHAIN-MKPRU.csv')

    if gold_df is not None and btc_df is not None:
        # 1. 运行标准回测
        strategy = CostAwareStrategy(gold_df, btc_df, initial_cash=1000)
        history, trades = strategy.run_backtest()

        final_val = history['Portfolio_Value'].iloc[-1]
        print(f"\n==========================================")
        print(f"2021-09-10 最终资产价值: ${final_val:.2f}")
        print(f"交易次数: {trades}")
        print(f"回报率: {(final_val - 1000) / 1000 * 100:.2f}%")
        print(f"==========================================\n")

        # 2. 生成标准图表 (含新增的脆弱性分析)
        generate_full_report_plots(gold_df, btc_df, history, 1000)

        # 3. 运行补充的鲁棒性分析
        plot_sensitivity_trajectories(gold_df, btc_df, 1000)

        print("\n所有程序执行完毕。")