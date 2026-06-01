# -*- coding: utf-8 -*-
"""
创建争议选手散点图 - 展示赛季演变和身份类型对争议的影响
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import matplotlib.patches as mpatches

# 配色
BG = '#F0F8ED'
BLACK = '#1A1A1A'
BLUE = '#3498DB'
ORANGE = '#E67E22'
GREEN = '#27AE60'
GOLD = '#D4AC0D'
RED = '#C0392B'
PURPLE = '#9B59B6'
PINK = '#E91E63'
CYAN = '#00BCD4'

plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 12
plt.rcParams['axes.unicode_minus'] = False

# 加载CI结果
ci_df = pd.read_csv('controversy_index_all.csv')

print("=" * 70)
print("生成争议散点图")
print("=" * 70)

# 定义选手身份类型（基于常识和名字推断）
def categorize_contestant(name, season):
    """根据选手名字和赛季推断身份类型"""
    # 政治/公众人物（优先判断）
    political = ['Bristol Palin', 'Tom DeLay', 'Rick Perry', 'Sean Spicer', 'Palin']
    
    # 体育明星
    sports_keywords = ['Rice', 'Smith', 'Apolo', 'Kristi', 'Jason', 'Laila', 
                      'Floyd', 'Warren', 'Michael', 'Helio', 'Cody', 'David Ross',
                      'Calvin', 'Shawn Johnson', 'Misty', 'Nastia', 'Evan Lysacek',
                      'Hines Ward', 'Donald Driver', 'J.R. Martinez', 'Jacoby Jones',
                      'Charlie White', 'Meryl Davis', 'Antonio Brown', 'Von Miller',
                      'Kareem', 'Iman', 'Rashad Jennings', 'Simone Biles']
    
    # 音乐/歌手
    music_keywords = ['Bobby Bones', 'Billy Ray', 'Marie Osmond', 'Donny Osmond',
                     'Joey Fatone', 'Drew Lachey', 'Lance Bass', 'Mel B', 'Mya',
                     'Willa Ford', 'Master P', 'Lil Kim', 'Nelly', 'Chaka Khan',
                     'Gladys Knight', 'Brandy', 'Roshon Fegan', 'Zendaya',
                     'Amber Riley', 'Tamar Braxton', 'Nick Carter', 'Normani']
    
    # 演员/电视明星
    actors_keywords = ['Candace', 'Alyson', 'Melissa', 'Jennie', 'Shannon',
                      'Marissa', 'Bill Engvall', 'Andy Richter', 'Joe Amabile',
                      'Kate Gosselin', 'Vinny', 'Kirstie Alley', 'Wendy Williams',
                      'Leah Remini', 'Alfonso Ribeiro', 'Suzanne Somers',
                      'Valerie Harper', 'Pamela Anderson', 'Vivica', 'Kim Fields',
                      'Marla Maples', 'Erika Jayne', 'Vanessa Lachey', 'Frankie Muniz',
                      'Milo Manheim', 'Skai Jackson', 'Justina Machado', 'Nev Schulman',
                      'Anne Heche', 'Selma Blair', 'Teresa Giudice', 'Shangela',
                      'Jordin Sparks', 'Gabby Windey', 'Charli D Amelio']
    
    # 模特/网红/真人秀
    influencer_keywords = ['Heather Morris', 'Kim Zolciak', 'NeNe Leakes',
                          'Olivia Jade', 'Chrishell Stause', 'Kaitlyn Bristowe',
                          'Hannah Brown', 'Jojo Siwa', 'Kenya Moore', 'Lisa Vanderpump']
    
    # 商业/企业家
    business_keywords = ['Barbara Corcoran', 'Mark Cuban', 'Daymond John']
    
    if any(p in name for p in political):
        return 'Political'
    elif any(s in name for s in sports_keywords):
        return 'Sports'
    elif any(m in name for m in music_keywords):
        return 'Music'
    elif any(a in name for a in actors_keywords):
        return 'Actor/TV'
    elif any(i in name for i in influencer_keywords):
        return 'Model/Influencer'
    elif any(b in name for b in business_keywords):
        return 'Business'
    else:
        # 默认根据赛季特征判断
        return 'Entertainment'

# 添加身份类型列
ci_df['Category'] = ci_df.apply(lambda row: categorize_contestant(row['Name'], row['Season']), axis=1)

# 使用所有选手（不筛选）
controversy_df = ci_df.copy()

print(f"\n绘制所有 {len(controversy_df)} 位选手")

# 创建图表：赛季 vs CI值，按身份类型着色
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 7))
fig.patch.set_facecolor(BG)

# ========== 图1: 赛季演变散点图 ==========
ax1.set_facecolor(BG)

# 定义颜色映射
category_colors = {
    'Sports': BLUE,
    'Music': ORANGE,
    'Actor/TV': GREEN,
    'Political': RED,
    'Model/Influencer': PINK,
    'Business': CYAN,
    'Entertainment': PURPLE
}

# 按类别绘制散点
for category, color in category_colors.items():
    cat_data = controversy_df[controversy_df['Category'] == category]
    ax1.scatter(cat_data['Season'], cat_data['CI'], 
               c=color, s=100, alpha=0.6, edgecolors=BLACK, linewidth=1.5,
               label=category, zorder=3)

# 标注四位指定选手
designated = controversy_df[controversy_df['Is_Designated'] == True]
for _, row in designated.iterrows():
    ax1.scatter(row['Season'], row['CI'], 
               marker='*', s=500, c='gold', edgecolors=BLACK, linewidth=2,
               zorder=5)
    ax1.annotate(row['Name'].split()[0], 
                xy=(row['Season'], row['CI']),
                xytext=(row['Season'], row['CI'] + 1.5),
                ha='center', fontsize=10, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', 
                         edgecolor=BLACK, linewidth=2))

# 添加规则变更线
ax1.axvline(x=2.5, color=RED, linestyle='--', linewidth=2, alpha=0.7, label='Rule Change')
ax1.axvline(x=27.5, color=RED, linestyle='--', linewidth=2, alpha=0.7)

# 添加趋势线
z = np.polyfit(controversy_df['Season'], controversy_df['CI'], 2)
p = np.poly1d(z)
x_trend = np.linspace(1, 34, 100)
ax1.plot(x_trend, p(x_trend), 'k--', alpha=0.3, linewidth=2, label='Trend')

ax1.set_xlabel('Season', fontsize=14, fontweight='bold', color=BLACK)
ax1.set_ylabel('Controversy Index (CI)', fontsize=14, fontweight='bold', color=BLACK)
ax1.set_title('(a) Controversy Evolution Across 34 Seasons', 
             fontsize=15, fontweight='bold', color=BLACK, pad=15)
ax1.legend(loc='upper left', fontsize=10, frameon=True, 
          facecolor='white', edgecolor=BLACK)
ax1.grid(True, alpha=0.3, linestyle=':', color=BLACK)
ax1.set_xlim(0, 35)
ax1.set_ylim(0, max(controversy_df['CI']) * 1.1)
ax1.spines['top'].set_visible(False)
ax1.spines['right'].set_visible(False)

# ========== 图2: 低分周 vs CI值，按身份类型着色 ==========
ax2.set_facecolor(BG)

# 按类别绘制散点
for category, color in category_colors.items():
    cat_data = controversy_df[controversy_df['Category'] == category]
    ax2.scatter(cat_data['Low_Score_Weeks'], cat_data['CI'], 
               c=color, s=100, alpha=0.6, edgecolors=BLACK, linewidth=1.5,
               label=category, zorder=3)

# 标注四位指定选手
for _, row in designated.iterrows():
    ax2.scatter(row['Low_Score_Weeks'], row['CI'], 
               marker='*', s=500, c='gold', edgecolors=BLACK, linewidth=2,
               zorder=5)
    ax2.annotate(row['Name'].split()[0], 
                xy=(row['Low_Score_Weeks'], row['CI']),
                xytext=(row['Low_Score_Weeks'] + 0.3, row['CI'] + 1),
                ha='left', fontsize=10, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', 
                         edgecolor=BLACK, linewidth=2))

# 添加趋势线
z2 = np.polyfit(controversy_df['Low_Score_Weeks'], controversy_df['CI'], 1)
p2 = np.poly1d(z2)
x_trend2 = np.linspace(0, max(controversy_df['Low_Score_Weeks']), 100)
ax2.plot(x_trend2, p2(x_trend2), 'k--', alpha=0.3, linewidth=2, label='Linear Trend')

ax2.set_xlabel('Low Score Weeks', fontsize=14, fontweight='bold', color=BLACK)
ax2.set_ylabel('Controversy Index (CI)', fontsize=14, fontweight='bold', color=BLACK)
ax2.set_title('(b) Low Score Weeks vs Controversy Index', 
             fontsize=15, fontweight='bold', color=BLACK, pad=15)
ax2.legend(loc='upper left', fontsize=10, frameon=True, 
          facecolor='white', edgecolor=BLACK)
ax2.grid(True, alpha=0.3, linestyle=':', color=BLACK)
ax2.set_xlim(-0.5, max(controversy_df['Low_Score_Weeks']) + 1)
ax2.set_ylim(0, max(controversy_df['CI']) * 1.1)
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_visible(False)

plt.tight_layout()
plt.savefig('controversy_scatter_analysis.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.close()
print("\n已保存: controversy_scatter_analysis.png")

# ========== 统计分析 ==========
print("\n" + "=" * 70)
print("身份类型争议统计")
print("=" * 70)

category_stats = controversy_df.groupby('Category').agg({
    'CI': ['mean', 'max', 'count'],
    'Low_Score_Weeks': 'mean',
    'Survival_Weeks': 'mean'
}).round(2)

print(category_stats)

print("\n" + "=" * 70)
print("赛季时期争议统计")
print("=" * 70)

# 按赛季时期分组
controversy_df['Period'] = controversy_df['Season'].apply(
    lambda s: 'Early (S1-2)' if s <= 2 else 
             ('Percentage Era (S3-27)' if s <= 27 else 'Recent (S28-34)')
)

period_stats = controversy_df.groupby('Period').agg({
    'CI': ['mean', 'max', 'count']
}).round(2)

print(period_stats)

print("\n争议散点图生成完成！")
