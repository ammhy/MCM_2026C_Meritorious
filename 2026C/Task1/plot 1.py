import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import numpy as np

# 1. 读取数据
filename = 'Task1_Fixed_Results.csv'
target_season = 11

try:
    df = pd.read_csv(filename)
except FileNotFoundError:
    print(f"❌ 找不到文件: {filename}")
    # (此处省略 fallback 代码，假设文件存在)

# 2. 筛选 S11 并计算百分比
season_df = df[df['Season'] == target_season].copy()

def calculate_percentages(week_group):
    total_j = week_group['Judge_Score'].sum()
    week_group['J_Pct'] = (week_group['Judge_Score'] / total_j * 100) if total_j > 0 else 0
    week_group['F_Pct'] = week_group['Est_Mean']
    week_group['Total_Pct'] = week_group['J_Pct'] + week_group['F_Pct']
    return week_group

season_df = season_df.groupby('Week', group_keys=False).apply(calculate_percentages)

# 3. 核心排序逻辑 (The Sorting Logic)
# 规则 1: 存活周数 (Weeks_Survived) 越多越靠前
# 规则 2: 平均综合得分 (Avg_Score) 越高越靠前 (用于处理同周淘汰或决赛排名)
contestant_stats = season_df.groupby('Name').agg(
    Weeks_Survived=('Week', 'max'),
    Avg_Score=('Total_Pct', 'mean')
).reset_index()

contestant_stats = contestant_stats.sort_values(
    by=['Weeks_Survived', 'Avg_Score'], 
    ascending=[False, False]
)
sorted_names = contestant_stats['Name'].tolist()

# 4. 构建绘图矩阵
# 颜色矩阵
color_matrix = season_df.pivot(index='Name', columns='Week', values='Total_Pct')
color_matrix = color_matrix.reindex(sorted_names)

# 文本矩阵
def create_annot(row):
    return f"J:{row['J_Pct']:.1f}%\nF:{row['F_Pct']:.1f}%\nT:{row['Total_Pct']:.1f}%"

season_df['annot'] = season_df.apply(create_annot, axis=1)
annot_matrix = season_df.pivot(index='Name', columns='Week', values='annot')
annot_matrix = annot_matrix.reindex(sorted_names)

# 淘汰掩码 (Elimination Mask)
elim_mask = season_df.pivot(index='Name', columns='Week', values='Status') == 'Eliminated'
elim_mask = elim_mask.reindex(sorted_names)

# 5. 绘图 (美化版)
sns.set_theme(style="white")
fig, ax = plt.subplots(figsize=(14, 10)) # 调整尺寸以适应文本

# 颜色映射: 红(低) -> 黄(中) -> 绿(高)
cmap = sns.diverging_palette(10, 145, as_cmap=True)

# 绘制主热图
sns.heatmap(
    color_matrix,
    annot=annot_matrix,
    fmt="",
    cmap=cmap,
    center=color_matrix.mean().mean(), # 动态中心值
    cbar_kws={'label': 'Total Vote Share (Judge + Fan) %', 'shrink': 0.8},
    linewidths=1,
    linecolor='white',
    ax=ax,
    annot_kws={"size": 9}
)

# 绘制淘汰遮罩 (红色高亮)
sns.heatmap(
    color_matrix,
    mask=~elim_mask, # 只显示被淘汰的格子
    cmap=mcolors.ListedColormap(['#ff6b6b']), # 鲜艳的淘汰红
    cbar=False,
    alpha=0.7, # 半透明，能隐约看到底下的数据
    annot=False,
    ax=ax
)

# 标签与标题
ax.set_title(f"DWTS Season {target_season}: Performance & Voting Breakdown (Sorted by Rank)", fontsize=16, weight='bold', pad=20)
ax.set_ylabel("")
ax.set_xlabel("Week", fontsize=12, weight='bold')

# 将 X 轴标签移到顶部，更像表格
ax.xaxis.tick_top()
ax.xaxis.set_label_position('top')
plt.yticks(rotation=0, fontsize=11)

# 添加图例说明
plt.figtext(0.5, 0.02, 
            "Cell Legend: J = Judge % | F = Fan Vote % | T = Total % \nRed Overlay = Contestant Eliminated", 
            ha="center", fontsize=10, bbox=dict(facecolor='white', alpha=0.8, edgecolor='gray'))

plt.tight_layout()
plt.savefig('Season11_Heatmap.png', dpi=300, bbox_inches='tight')
print("Saved: Season11_Heatmap.png")
plt.close()