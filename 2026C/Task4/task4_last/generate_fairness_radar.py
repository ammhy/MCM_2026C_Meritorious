import numpy as np
import matplotlib.pyplot as plt

# 设置全局字体
plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.weight'] = 'bold'
plt.rcParams['font.size'] = 13

# 颜色配置
PALETTE = {
    'cream': '#FFFFFF',
    'blue_light': '#FFFFFF',
    'blue_mid': '#C5DCEF',
    'blue_dark': '#2B76B7',
    'orange': '#E18A5A',
    'yellow_brown': '#CFB358',
    'green_dark': '#006600',
}

METHOD_COLORS = {
    'DWPIS': PALETTE['blue_dark'],
    'Percentage': PALETTE['orange'],
    'Ranking': PALETTE['yellow_brown'],
    'Pure Audience': PALETTE['green_dark']
}

# 公平性得分数据
scores = {
    'DWPIS': {
        'Audience Voice': 73.2,
        'Technical Balance': 73.2,
        'Controversy Reduction': 66.7,
        'Stage Fairness': 90,
        'Final Balance': 100
    },
    'Percentage': {
        'Audience Voice': 68.4,
        'Technical Balance': 77.2,
        'Controversy Reduction': 0,
        'Stage Fairness': 60,
        'Final Balance': 100
    },
    'Ranking': {
        'Audience Voice': 65.0,
        'Technical Balance': 70.0,
        'Controversy Reduction': 0,
        'Stage Fairness': 55,
        'Final Balance': 100
    },
    'Pure Audience': {
        'Audience Voice': 100,
        'Technical Balance': 50.0,
        'Controversy Reduction': 0,
        'Stage Fairness': 40,
        'Final Balance': 50
    }
}

# 创建雷达图
categories = list(scores['DWPIS'].keys())
n = len(categories)

angles = [i / float(n) * 2 * np.pi for i in range(n)]
angles += angles[:1]

fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
fig.patch.set_facecolor(PALETTE['cream'])
ax.set_facecolor(PALETTE['blue_light'])

# 绘制四种方法的雷达图
# DWPIS
values_dwpis = list(scores['DWPIS'].values())
values_dwpis += values_dwpis[:1]
ax.plot(angles, values_dwpis, 'o-', linewidth=2.5, color=METHOD_COLORS['DWPIS'], 
        label='DWPIS', markersize=6)
ax.fill(angles, values_dwpis, alpha=0.15, color=PALETTE['blue_mid'])

# Percentage
values_pct = list(scores['Percentage'].values())
values_pct += values_pct[:1]
ax.plot(angles, values_pct, 's--', linewidth=2, color=METHOD_COLORS['Percentage'], 
        label='Percentage', markersize=6)
ax.fill(angles, values_pct, alpha=0.15, color=PALETTE['orange'])

# Ranking
values_rank = list(scores['Ranking'].values())
values_rank += values_rank[:1]
ax.plot(angles, values_rank, '^-.', linewidth=2, color=METHOD_COLORS['Ranking'], 
        label='Ranking', markersize=6)
ax.fill(angles, values_rank, alpha=0.15, color=PALETTE['yellow_brown'])

# Pure Audience
values_pure = list(scores['Pure Audience'].values())
values_pure += values_pure[:1]
ax.plot(angles, values_pure, 'd:', linewidth=2, color=METHOD_COLORS['Pure Audience'], 
        label='Pure Audience', markersize=6)
ax.fill(angles, values_pure, alpha=0.15, color=PALETTE['green_dark'])

# ========== 修复后的样式调整 ==========
# 1. 设置X轴（指标）标签 - 兼容所有matplotlib版本的方法
ax.set_xticks(angles[:-1])
ax.set_xticklabels(categories, fontsize=13, fontweight='bold')

# 通过调整tick_params的pad参数来移动标签（兼容所有版本）
ax.tick_params(axis='x', pad=32)  # pad值越大，标签越靠外

# 2. 设置Y轴（数值）刻度样式
ax.set_ylim(0, 100)
# 设置Y轴刻度标签字体大小为10，不加粗
ax.tick_params(axis='y', labelsize=10, width=1)
# 单独设置Y轴刻度标签的字体权重为正常（不加粗）
for label in ax.get_yticklabels():
    label.set_fontweight('normal')

# 图例设置
ax.legend(loc='upper right', bbox_to_anchor=(1.15, 1.15), frameon=False, 
          fontsize=13, prop={'weight': 'bold'})

plt.tight_layout()
plt.savefig('fig07_fairness_radar.svg', format='svg', bbox_inches='tight')
plt.close()

print("✓ fig07_fairness_radar.svg 已生成")
print("  - 包含4种方法: DWPIS, Percentage, Ranking, Pure Audience")
print("  - 字体: Times New Roman, 13号, 加粗")
print("  - 格式: SVG")
print("  - 无标题")
print("  - 已调整：径向刻度字体变小且不加粗，指标标签向外移动")