# -*- coding: utf-8 -*-
"""
创建各类人物争议值随赛季变化的折线图
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')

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
print("生成各类人物争议趋势图")
print("=" * 70)

# 定义选手身份类型
def categorize_contestant(name, season):
    """根据选手名字和赛季推断身份类型"""
    political = ['Bristol Palin', 'Tom DeLay', 'Rick Perry', 'Sean Spicer', 'Palin']
    
    sports_keywords = ['Rice', 'Smith', 'Apolo', 'Kristi', 'Jason', 'Laila', 
                      'Floyd', 'Warren', 'Michael', 'Helio', 'Cody', 'David Ross',
                      'Calvin', 'Shawn Johnson', 'Misty', 'Nastia', 'Evan Lysacek',
                      'Hines Ward', 'Donald Driver', 'J.R. Martinez', 'Jacoby Jones',
                      'Charlie White', 'Meryl Davis', 'Antonio Brown', 'Von Miller',
                      'Kareem', 'Iman', 'Rashad Jennings', 'Simone Biles']
    
    music_keywords = ['Bobby Bones', 'Billy Ray', 'Marie Osmond', 'Donny Osmond',
                     'Joey Fatone', 'Drew Lachey', 'Lance Bass', 'Mel B', 'Mya',
                     'Willa Ford', 'Master P', 'Lil Kim', 'Nelly', 'Chaka Khan',
                     'Gladys Knight', 'Brandy', 'Roshon Fegan', 'Zendaya',
                     'Amber Riley', 'Tamar Braxton', 'Nick Carter', 'Normani']
    
    actors_keywords = ['Candace', 'Alyson', 'Melissa', 'Jennie', 'Shannon',
                      'Marissa', 'Bill Engvall', 'Andy Richter', 'Joe Amabile',
                      'Kate Gosselin', 'Vinny', 'Kirstie Alley', 'Wendy Williams',
                      'Leah Remini', 'Alfonso Ribeiro', 'Suzanne Somers',
                      'Valerie Harper', 'Pamela Anderson', 'Vivica', 'Kim Fields',
                      'Marla Maples', 'Erika Jayne', 'Vanessa Lachey', 'Frankie Muniz',
                      'Milo Manheim', 'Skai Jackson', 'Justina Machado', 'Nev Schulman',
                      'Anne Heche', 'Selma Blair', 'Teresa Giudice', 'Shangela',
                      'Jordin Sparks', 'Gabby Windey', 'Charli D Amelio']
    
    influencer_keywords = ['Heather Morris', 'Kim Zolciak', 'NeNe Leakes',
                          'Olivia Jade', 'Chrishell Stause', 'Kaitlyn Bristowe',
                          'Hannah Brown', 'Jojo Siwa', 'Kenya Moore', 'Lisa Vanderpump']
    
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
        return 'Entertainment'

# 添加身份类型列
ci_df['Category'] = ci_df.apply(lambda row: categorize_contestant(row['Name'], row['Season']), axis=1)

# 计算每个赛季每个类别的平均CI
season_category_avg = ci_df.groupby(['Season', 'Category'])['CI'].mean().reset_index()

# 创建图表
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 7))
fig.patch.set_facecolor(BG)

# ========== 图1: 赛季演变散点图（只保留这个）==========
ax1.set_facecolor(BG)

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
    cat_data = ci_df[ci_df['Category'] == category]
    ax1.scatter(cat_data['Season'], cat_data['CI'], 
               c=color, s=80, alpha=0.5, edgecolors=BLACK, linewidth=1,
               label=f'{category} (n={len(cat_data)})', zorder=3)

# 标注四位指定选手
designated = ci_df[ci_df['Is_Designated'] == True]
for _, row in designated.iterrows():
    ax1.scatter(row['Season'], row['CI'], 
               marker='*', s=600, c='gold', edgecolors=BLACK, linewidth=2.5,
               zorder=5)
    ax1.annotate(row['Name'].split()[0], 
                xy=(row['Season'], row['CI']),
                xytext=(row['Season'], row['CI'] + 1.5),
                ha='center', fontsize=11, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.4', facecolor='yellow', 
                         edgecolor=BLACK, linewidth=2))

# 添加规则变更线
ax1.axvline(x=2.5, color='darkred', linestyle='--', linewidth=2.5, alpha=0.8, label='Rule Change', zorder=2)
ax1.axvline(x=27.5, color='darkred', linestyle='--', linewidth=2.5, alpha=0.8, zorder=2)

# 添加背景区域
ax1.axvspan(0.5, 2.5, alpha=0.08, color=ORANGE, zorder=1)
ax1.axvspan(2.5, 27.5, alpha=0.06, color=BLUE, zorder=1)
ax1.axvspan(27.5, 34.5, alpha=0.08, color=ORANGE, zorder=1)

ax1.set_xlabel('Season', fontsize=15, fontweight='bold', color=BLACK)
ax1.set_ylabel('Controversy Index (CI)', fontsize=15, fontweight='bold', color=BLACK)
ax1.set_title('(a) All Contestants: Controversy Evolution by Category', 
             fontsize=16, fontweight='bold', color=BLACK, pad=15)
ax1.legend(loc='upper left', fontsize=9, frameon=True, 
          facecolor='white', edgecolor=BLACK, ncol=2)
ax1.grid(True, alpha=0.25, linestyle=':', color=BLACK)
ax1.set_xlim(0, 35)
ax1.set_ylim(0, max(ci_df['CI']) * 1.1)
ax1.spines['top'].set_visible(False)
ax1.spines['right'].set_visible(False)

# ========== 图2: 各类人物平均争议值趋势折线图 ==========
ax2.set_facecolor(BG)

# 只绘制主要类别（排除人数太少的）
main_categories = ['Sports', 'Music', 'Actor/TV', 'Political']

for category in main_categories:
    cat_trend = season_category_avg[season_category_avg['Category'] == category]
    if len(cat_trend) > 0:
        ax2.plot(cat_trend['Season'], cat_trend['CI'], 
                marker='o', linewidth=3, markersize=8,
                color=category_colors[category], 
                label=category, alpha=0.8)

# 添加规则变更线
ax2.axvline(x=2.5, color='darkred', linestyle='--', linewidth=2.5, alpha=0.8, label='Rule Change')
ax2.axvline(x=27.5, color='darkred', linestyle='--', linewidth=2.5, alpha=0.8)

# 添加背景区域
ax2.axvspan(0.5, 2.5, alpha=0.08, color=ORANGE)
ax2.axvspan(2.5, 27.5, alpha=0.06, color=BLUE)
ax2.axvspan(27.5, 34.5, alpha=0.08, color=ORANGE)

# 添加文字标注
ax2.text(1.5, ax2.get_ylim()[1] * 0.95, 'Ranking\nMethod', 
        ha='center', fontsize=10, style='italic', color=BLACK,
        bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.7))
ax2.text(15, ax2.get_ylim()[1] * 0.95, 'Percentage Method', 
        ha='center', fontsize=10, style='italic', color=BLACK,
        bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.7))
ax2.text(31, ax2.get_ylim()[1] * 0.95, 'Ranking\nMethod', 
        ha='center', fontsize=10, style='italic', color=BLACK,
        bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.7))

ax2.set_xlabel('Season', fontsize=15, fontweight='bold', color=BLACK)
ax2.set_ylabel('Average Controversy Index', fontsize=15, fontweight='bold', color=BLACK)
ax2.set_title('(b) Average CI Trend by Category Across Seasons', 
             fontsize=16, fontweight='bold', color=BLACK, pad=15)
ax2.legend(loc='upper left', fontsize=11, frameon=True, 
          facecolor='white', edgecolor=BLACK)
ax2.grid(True, alpha=0.25, linestyle=':', color=BLACK)
ax2.set_xlim(0, 35)
ax2.set_ylim(0, max(season_category_avg['CI']) * 1.15)
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_visible(False)

plt.tight_layout()
plt.savefig('controversy_evolution_complete.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.close()
print("\n已保存: controversy_evolution_complete.png")

# 输出统计信息
print("\n" + "=" * 70)
print("各类人物争议趋势统计")
print("=" * 70)

for category in main_categories:
    cat_data = ci_df[ci_df['Category'] == category]
    cat_trend = season_category_avg[season_category_avg['Category'] == category]
    print(f"\n{category}:")
    print(f"  总人数: {len(cat_data)}")
    print(f"  平均CI: {cat_data['CI'].mean():.2f}")
    print(f"  最高CI: {cat_data['CI'].max():.2f}")
    print(f"  出现赛季数: {len(cat_trend)}")

print("\n图表生成完成！")
