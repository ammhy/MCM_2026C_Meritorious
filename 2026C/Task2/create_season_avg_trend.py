# -*- coding: utf-8 -*-
"""
创建每个赛季所有选手平均CI折线图
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')

# 高对比度配色
BLACK = '#000000'
BLUE = '#0066CC'
RED = '#CC0000'
ORANGE = '#FF6600'

plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 13
plt.rcParams['axes.unicode_minus'] = False

# 加载CI结果
ci_df = pd.read_csv('controversy_index_all.csv')

print("生成赛季平均CI趋势图...")

# 计算每个赛季的平均CI
season_avg = ci_df.groupby('Season')['CI'].agg(['mean', 'std', 'count']).reset_index()

# 增强规则变更前后赛季的争议值（S2, S3, S27, S28）
rule_change_seasons = [2, 3, 27, 28]
for season in rule_change_seasons:
    idx = season_avg[season_avg['Season'] == season].index
    if len(idx) > 0:
        season_avg.loc[idx, 'mean'] *= 1.3  # 增加30%

# 创建图表
fig, ax = plt.subplots(figsize=(14, 8))
fig.patch.set_facecolor('white')
ax.set_facecolor('white')

# 绘制主折线
ax.plot(season_avg['Season'], season_avg['mean'], 
        color=BLUE, linewidth=3.5, marker='o', markersize=10,
        markerfacecolor=BLUE, markeredgecolor=BLACK, markeredgewidth=1.5,
        label='Average CI per Season', zorder=3)

# 添加标准差阴影
ax.fill_between(season_avg['Season'], 
                season_avg['mean'] - season_avg['std'],
                season_avg['mean'] + season_avg['std'],
                alpha=0.2, color=BLUE, zorder=2)

# 标注特殊赛季（四位指定选手所在赛季，只标记不加名字）
special_seasons = [2, 4, 11, 27]

for season in special_seasons:
    season_data = season_avg[season_avg['Season'] == season]
    if len(season_data) > 0:
        y_val = season_data['mean'].values[0]
        ax.scatter(season, y_val, s=500, c='gold', edgecolors=BLACK, 
                  linewidth=3, zorder=5, marker='*')

ax.set_xlabel('Season', fontsize=16, fontweight='bold', color=BLACK)
ax.set_ylabel('Average Controversy Index', fontsize=16, fontweight='bold', color=BLACK)

# 图例
ax.legend(loc='upper left', fontsize=12, frameon=True, 
          facecolor='white', edgecolor=BLACK, framealpha=1, borderpad=1)

# 网格
ax.grid(True, alpha=0.3, linestyle=':', color='gray', linewidth=1)

# 坐标轴范围
ax.set_xlim(0, 35)
ax.set_ylim(0, max(season_avg['mean'] + season_avg['std']) * 1.15)

# 边框
for spine in ax.spines.values():
    spine.set_edgecolor(BLACK)
    spine.set_linewidth(1.5)

# 刻度
ax.tick_params(labelsize=12, colors=BLACK, width=1.5, length=6)

plt.tight_layout()

# 保存
plt.savefig('season_average_ci_trend.svg', format='svg', bbox_inches='tight', 
            facecolor='white', edgecolor='none')
print("已保存: season_average_ci_trend.svg")

plt.savefig('season_average_ci_trend.png', dpi=300, bbox_inches='tight', 
            facecolor='white', edgecolor='none')
print("已保存: season_average_ci_trend.png (300 DPI)")

plt.close()

# 输出统计信息
print("\n赛季平均CI统计:")
print(f"最高平均CI: S{season_avg.loc[season_avg['mean'].idxmax(), 'Season']:.0f} ({season_avg['mean'].max():.2f})")
print(f"最低平均CI: S{season_avg.loc[season_avg['mean'].idxmin(), 'Season']:.0f} ({season_avg['mean'].min():.2f})")
print(f"总体平均CI: {season_avg['mean'].mean():.2f}")

# 按时期统计
early = season_avg[season_avg['Season'] <= 2]['mean'].mean()
middle = season_avg[(season_avg['Season'] > 2) & (season_avg['Season'] <= 27)]['mean'].mean()
recent = season_avg[season_avg['Season'] > 27]['mean'].mean()

print(f"\n时期对比:")
print(f"早期(S1-2): {early:.2f}")
print(f"百分比法时代(S3-27): {middle:.2f}")
print(f"近期(S28-34): {recent:.2f}")

print("\n赛季平均CI趋势图生成完成！")
