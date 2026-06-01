import pandas as pd
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# 设置图表样式
try:
    plt.style.use('seaborn-v0_8-darkgrid')
except:
    try:
        plt.style.use('seaborn-darkgrid')
    except:
        plt.style.use('default')

# 设置字体 - 使用英文避免字体问题
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False

# 读取LBMA-GOLD数据
print("正在读取LBMA-GOLD数据...")
gold_df = pd.read_csv('LBMA-GOLD-fixed.csv')
gold_df.columns = ['Date', 'Price']
# 转换日期格式
gold_df['Date'] = pd.to_datetime(gold_df['Date'], format='%m/%d/%y', errors='coerce')
# 处理缺失值：删除缺失日期的行，价格缺失的用前向填充
gold_df = gold_df.dropna(subset=['Date'])
gold_df['Price'] = pd.to_numeric(gold_df['Price'], errors='coerce')
# 使用前向填充和后向填充处理缺失值
gold_df['Price'] = gold_df['Price'].ffill().bfill()
# 删除仍然缺失的行
gold_df = gold_df.dropna()
# 按日期排序
gold_df = gold_df.sort_values('Date')
# 只过滤明显异常的值（负数或0）
gold_df = gold_df[gold_df['Price'] > 0]

print(f"LBMA-GOLD数据: {len(gold_df)}条记录")
print(f"价格范围: ${gold_df['Price'].min():.2f} - ${gold_df['Price'].max():.2f}")

# 读取BCHAIN-MKPRU数据
print("\n正在读取BCHAIN-MKPRU数据...")
btc_df = pd.read_csv('BCHAIN-MKPRU.csv')
btc_df.columns = ['Date', 'Price']
# 转换日期格式
btc_df['Date'] = pd.to_datetime(btc_df['Date'], format='%m/%d/%y', errors='coerce')
# 处理缺失值
btc_df = btc_df.dropna(subset=['Date'])
btc_df['Price'] = pd.to_numeric(btc_df['Price'], errors='coerce')
btc_df['Price'] = btc_df['Price'].ffill().bfill()
btc_df = btc_df.dropna()
btc_df = btc_df.sort_values('Date')
# 只过滤明显异常的值（负数或0），保留所有正常价格数据
btc_df = btc_df[btc_df['Price'] > 0]

print(f"BCHAIN-MKPRU数据: {len(btc_df)}条记录")
print(f"价格范围: ${btc_df['Price'].min():.2f} - ${btc_df['Price'].max():.2f}")

# 创建第一个图表 - 黄金价格
fig1, ax1 = plt.subplots(figsize=(14, 7))
ax1.plot(gold_df['Date'], gold_df['Price'], 
         color='#FFD700', linewidth=2.5, alpha=0.9, label='Gold Price (USD/oz)')
ax1.fill_between(gold_df['Date'], gold_df['Price'], 
                 alpha=0.25, color='#FFD700')
ax1.set_title('LBMA Gold Price Trend', fontsize=18, fontweight='bold', pad=20)
ax1.set_xlabel('Date', fontsize=13, fontweight='bold')
ax1.set_ylabel('Price (USD)', fontsize=13, fontweight='bold')
ax1.grid(True, alpha=0.3, linestyle='--', linewidth=0.8)
ax1.legend(loc='best', fontsize=12, framealpha=0.95, shadow=True)
# 格式化x轴日期
ax1.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
ax1.xaxis.set_major_locator(mdates.MonthLocator(interval=6))
ax1.xaxis.set_minor_locator(mdates.MonthLocator(interval=3))
plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')
# 添加统计信息
mean_price = gold_df['Price'].mean()
ax1.axhline(y=mean_price, color='red', linestyle='--', alpha=0.5, linewidth=1.5, 
            label=f'Mean: ${mean_price:.2f}')
ax1.legend(loc='best', fontsize=11, framealpha=0.95, shadow=True)
# 美化
ax1.spines['top'].set_visible(False)
ax1.spines['right'].set_visible(False)
ax1.spines['left'].set_linewidth(1.5)
ax1.spines['bottom'].set_linewidth(1.5)

plt.tight_layout()
plt.savefig('Gold_Price_Trend.png', dpi=300, bbox_inches='tight', facecolor='white', edgecolor='none')
print("\n黄金价格图表已保存为: Gold_Price_Trend.png")
plt.close()

# 创建第二个图表 - 比特币价格
fig2, ax2 = plt.subplots(figsize=(14, 7))
ax2.plot(btc_df['Date'], btc_df['Price'], 
         color='#F7931A', linewidth=2.5, alpha=0.9, label='Bitcoin Price (USD)')
ax2.fill_between(btc_df['Date'], btc_df['Price'], 
                 alpha=0.25, color='#F7931A')
ax2.set_title('Bitcoin Price Trend', fontsize=18, fontweight='bold', pad=20)
ax2.set_xlabel('Date', fontsize=13, fontweight='bold')
ax2.set_ylabel('Price (USD)', fontsize=13, fontweight='bold')
ax2.grid(True, alpha=0.3, linestyle='--', linewidth=0.8)
ax2.legend(loc='best', fontsize=12, framealpha=0.95, shadow=True)
# 格式化x轴日期
ax2.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
ax2.xaxis.set_major_locator(mdates.MonthLocator(interval=6))
ax2.xaxis.set_minor_locator(mdates.MonthLocator(interval=3))
plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')
# 添加统计信息
mean_price = btc_df['Price'].mean()
ax2.axhline(y=mean_price, color='red', linestyle='--', alpha=0.5, linewidth=1.5, 
            label=f'Mean: ${mean_price:.2f}')
ax2.legend(loc='best', fontsize=11, framealpha=0.95, shadow=True)
# 美化
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_visible(False)
ax2.spines['left'].set_linewidth(1.5)
ax2.spines['bottom'].set_linewidth(1.5)

plt.tight_layout()
plt.savefig('Bitcoin_Price_Trend.png', dpi=300, bbox_inches='tight', facecolor='white', edgecolor='none')
print("比特币价格图表已保存为: Bitcoin_Price_Trend.png")
plt.close()

print("\n所有图表已生成完成！")
