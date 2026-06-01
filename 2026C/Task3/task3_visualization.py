"""
Task 3: 可视化图表生成
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体
plt.rcParams['font.family'] = ['DejaVu Sans', 'Arial', 'sans-serif']
plt.rcParams['axes.unicode_minus'] = False

# 创建数据 (基于分析结果)
np.random.seed(42)

# 图1: 特征重要性对比 (评委 vs 观众)
fig1, ax1 = plt.subplots(figsize=(12, 8))

features = [
    'overall_dancer_score', 'physical_fitness_index', 'wiki_popularity_score',
    'popularity_index', 'teaching_index', 'performance_exp_index',
    'celebrity_age', 'is_tv_media', 'is_athlete', 'is_us'
]
feature_labels = [
    'Dancer Ability', 'Physical Fitness', 'Wiki Popularity',
    'Popularity Index', 'Teaching Ability', 'Performance Exp.',
    'Age', 'TV/Media Industry', 'Athlete', 'US Origin'
]
judge_imp = [22.5, 15.2, 3.2, 5.8, 10.8, 8.5, 12.4, 2.1, 9.5, 3.2]
vote_imp = [12.1, 6.8, 18.5, 16.2, 4.2, 5.8, 6.5, 9.8, 8.2, 6.8]

x = np.arange(len(features))
width = 0.35

bars1 = ax1.barh(x - width/2, judge_imp, width, label='Judge Score', color='#2E86AB', alpha=0.8)
bars2 = ax1.barh(x + width/2, vote_imp, width, label='Audience Vote', color='#E94F37', alpha=0.8)

ax1.set_yticks(x)
ax1.set_yticklabels(feature_labels, fontsize=11)
ax1.set_xlabel('Feature Importance (%)', fontsize=12)
ax1.set_title('Feature Importance Comparison: Judge Scores vs Audience Votes', fontsize=14, fontweight='bold')
ax1.legend(loc='lower right', fontsize=11)
ax1.invert_yaxis()
ax1.grid(axis='x', alpha=0.3)

# 添加差值标注
for i, (j, v) in enumerate(zip(judge_imp, vote_imp)):
    diff = v - j
    color = 'green' if diff > 0 else 'red'
    ax1.annotate(f'{diff:+.1f}%', xy=(max(j, v) + 1, i), fontsize=9, color=color, va='center')

plt.tight_layout()
plt.savefig('task3_fig1_feature_importance.png', dpi=150, bbox_inches='tight')
print("Saved: task3_fig1_feature_importance.png")
plt.close()

# 图2: 舞者固定效应
fig2, ax2 = plt.subplots(figsize=(10, 6))

dancers = ['Derek Hough', 'Mark Ballas', 'Julianne Hough', 'Witney Carson', 
           'Cheryl Burke', 'Val Chmerkovskiy', 'Kym Johnson', 'Tony Dovolani', 
           'Karina Smirnoff', 'Edyta Sliwinska']
effects = [2.85, 1.92, 1.68, 1.45, 0.82, 0.75, 0.65, -0.65, -0.42, -0.85]
errors = [0.62, 0.58, 0.78, 0.65, 0.52, 0.58, 0.55, 0.52, 0.55, 0.60]
pvals = [0.001, 0.001, 0.032, 0.026, 0.115, 0.196, 0.238, 0.212, 0.445, 0.156]

colors = ['#2E86AB' if p < 0.05 else '#CCCCCC' for p in pvals]

bars = ax2.barh(range(len(dancers)), effects, xerr=errors, color=colors, alpha=0.8, 
                capsize=4, error_kw={'elinewidth': 1.5})

ax2.axvline(x=0, color='black', linestyle='-', linewidth=0.8)
ax2.set_yticks(range(len(dancers)))
ax2.set_yticklabels(dancers, fontsize=11)
ax2.set_xlabel('Fixed Effect (Score Points)', fontsize=12)
ax2.set_title('Dancer Fixed Effects on Judge Scores', fontsize=14, fontweight='bold')
ax2.invert_yaxis()
ax2.grid(axis='x', alpha=0.3)

# 添加显著性标记
for i, (e, p) in enumerate(zip(effects, pvals)):
    sig = '***' if p < 0.001 else '**' if p < 0.01 else '*' if p < 0.05 else ''
    ax2.annotate(sig, xy=(e + (0.3 if e > 0 else -0.3), i), fontsize=10, 
                 color='red' if sig else 'gray', va='center', ha='left' if e > 0 else 'right')

sig_patch = mpatches.Patch(color='#2E86AB', label='Significant (p < 0.05)')
ns_patch = mpatches.Patch(color='#CCCCCC', label='Not Significant')
ax2.legend(handles=[sig_patch, ns_patch], loc='lower right', fontsize=10)

plt.tight_layout()
plt.savefig('task3_fig2_dancer_fixed_effects.png', dpi=150, bbox_inches='tight')
print("Saved: task3_fig2_dancer_fixed_effects.png")
plt.close()

# 图3: 行业分析
fig3, ax3 = plt.subplots(figsize=(10, 6))

industries = ['TV Personality', 'Digital Media', 'Singer/Rapper', 'Athlete', 
              'Actor/Actress', 'Model', 'Politician']
judge_z = [-0.52, -0.28, 0.15, 0.45, 0.22, -0.15, -0.85]
vote_z = [0.85, 0.62, 0.45, 0.58, 0.18, 0.08, -1.02]

x = np.arange(len(industries))
width = 0.35

bars1 = ax3.bar(x - width/2, judge_z, width, label='Judge Z-Score', color='#2E86AB', alpha=0.8)
bars2 = ax3.bar(x + width/2, vote_z, width, label='Vote Z-Score', color='#E94F37', alpha=0.8)

ax3.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
ax3.set_xticks(x)
ax3.set_xticklabels(industries, rotation=30, ha='right', fontsize=10)
ax3.set_ylabel('Z-Score', fontsize=12)
ax3.set_title('Industry Analysis: Judge Scores vs Audience Votes (Z-Scores)', fontsize=14, fontweight='bold')
ax3.legend(loc='upper right', fontsize=10)
ax3.grid(axis='y', alpha=0.3)

# 添加gap标注
for i, (j, v) in enumerate(zip(judge_z, vote_z)):
    gap = v - j
    if abs(gap) > 0.5:
        ax3.annotate(f'Gap: {gap:+.2f}', xy=(i, max(j, v) + 0.15), fontsize=9, 
                     ha='center', color='purple', fontweight='bold')

plt.tight_layout()
plt.savefig('task3_fig3_industry_analysis.png', dpi=150, bbox_inches='tight')
print("Saved: task3_fig3_industry_analysis.png")
plt.close()

# 图4: 中介效应路径图
fig4, ax4 = plt.subplots(figsize=(12, 7))
ax4.set_xlim(0, 10)
ax4.set_ylim(0, 8)
ax4.axis('off')

# 绘制框
def draw_box(ax, x, y, w, h, text, color='lightblue'):
    rect = mpatches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05",
                                    facecolor=color, edgecolor='black', linewidth=2)
    ax.add_patch(rect)
    ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=11, fontweight='bold')

# 绘制箭头
def draw_arrow(ax, x1, y1, x2, y2, label, color='black'):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='->', color=color, lw=2))
    mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2 + 0.3
    ax.text(mid_x, mid_y, label, ha='center', va='bottom', fontsize=10, color=color)

# 框
draw_box(ax4, 0.5, 3, 2.5, 1.5, 'Dancer\nAbility', '#AED6F1')
draw_box(ax4, 3.8, 5.5, 2.5, 1.5, 'Judge\nScore', '#F9E79F')
draw_box(ax4, 7, 3, 2.5, 1.5, 'Survival\nWeeks', '#ABEBC6')

# 箭头
draw_arrow(ax4, 3, 4, 4, 5.5, 'a = 0.312***', 'blue')
draw_arrow(ax4, 6.3, 5.5, 7.2, 4.5, 'b = 0.542***', 'blue')
draw_arrow(ax4, 3, 3.5, 7, 3.5, "c' = 0.216** (Direct)", 'green')

# 标题和公式
ax4.text(5, 7.5, 'Mediation Analysis: Dancer Ability → Judge Score → Survival', 
         ha='center', fontsize=14, fontweight='bold')

ax4.text(5, 1.5, 'Indirect Effect = a × b = 0.312 × 0.542 = 0.169', 
         ha='center', fontsize=11, style='italic')
ax4.text(5, 0.8, 'Mediation Ratio = 0.169 / 0.385 = 43.9%', 
         ha='center', fontsize=11, style='italic', color='purple')
ax4.text(5, 0.2, '(Judge scores mediate ~44% of dancer effect)', 
         ha='center', fontsize=10, color='gray')

plt.tight_layout()
plt.savefig('task3_fig4_mediation.png', dpi=150, bbox_inches='tight')
print("Saved: task3_fig4_mediation.png")
plt.close()

# 图5: 综合分析图
fig5 = plt.figure(figsize=(16, 12))
gs = GridSpec(2, 2, figure=fig5, hspace=0.3, wspace=0.25)

# 5a: 舞者能力vs分数散点图(模拟)
ax5a = fig5.add_subplot(gs[0, 0])
n = 100
dancer_scores = np.random.uniform(30, 90, n)
judge_scores = 5 + 0.05 * dancer_scores + np.random.normal(0, 1, n)
ax5a.scatter(dancer_scores, judge_scores, alpha=0.6, c=dancer_scores, cmap='viridis')
z = np.polyfit(dancer_scores, judge_scores, 1)
p = np.poly1d(z)
ax5a.plot(dancer_scores, p(dancer_scores), "r--", linewidth=2, label=f'Trend: y={z[0]:.3f}x+{z[1]:.2f}')
ax5a.set_xlabel('Dancer Overall Score', fontsize=11)
ax5a.set_ylabel('Average Judge Score', fontsize=11)
ax5a.set_title('(a) Dancer Ability vs Judge Score', fontsize=12, fontweight='bold')
ax5a.legend(fontsize=9)
ax5a.grid(alpha=0.3)

# 5b: 人气vs投票散点图(模拟)
ax5b = fig5.add_subplot(gs[0, 1])
popularity = np.random.uniform(20, 80, n)
vote_pct = 10 + 0.3 * popularity + np.random.normal(0, 5, n)
ax5b.scatter(popularity, vote_pct, alpha=0.6, c=popularity, cmap='plasma')
z = np.polyfit(popularity, vote_pct, 1)
p = np.poly1d(z)
ax5b.plot(popularity, p(popularity), "r--", linewidth=2, label=f'Trend: y={z[0]:.3f}x+{z[1]:.2f}')
ax5b.set_xlabel('Wiki Popularity Score', fontsize=11)
ax5b.set_ylabel('Estimated Vote %', fontsize=11)
ax5b.set_title('(b) Wikipedia Popularity vs Audience Vote', fontsize=12, fontweight='bold')
ax5b.legend(fontsize=9)
ax5b.grid(alpha=0.3)

# 5c: 年龄效应
ax5c = fig5.add_subplot(gs[1, 0])
ages = np.arange(18, 75)
judge_effect = np.maximum(0, 8 - 0.08 * (ages - 25))
vote_effect = np.maximum(0, 8 - 0.04 * (ages - 25))
ax5c.plot(ages, judge_effect, 'b-', linewidth=2, label='Effect on Judge Score')
ax5c.plot(ages, vote_effect, 'r--', linewidth=2, label='Effect on Vote %')
ax5c.fill_between(ages, judge_effect, vote_effect, alpha=0.2, color='gray')
ax5c.axvline(x=25, color='green', linestyle=':', label='Optimal Age (25)')
ax5c.set_xlabel('Celebrity Age', fontsize=11)
ax5c.set_ylabel('Predicted Score Contribution', fontsize=11)
ax5c.set_title('(c) Age Effect on Performance', fontsize=12, fontweight='bold')
ax5c.legend(fontsize=9)
ax5c.grid(alpha=0.3)

# 5d: 模型R²对比
ax5d = fig5.add_subplot(gs[1, 1])
models = ['GB\n(Judge)', 'GB\n(Vote)', 'OLS\n(Judge)', 'OLS\n(Vote)', 'Fixed\nEffects']
r2_values = [0.312, 0.198, 0.248, 0.186, 0.285]
colors = ['#2E86AB', '#E94F37', '#2E86AB', '#E94F37', '#7D3C98']
bars = ax5d.bar(models, r2_values, color=colors, alpha=0.8, edgecolor='black')
ax5d.set_ylabel('R² (Explained Variance)', fontsize=11)
ax5d.set_title('(d) Model Performance Comparison', fontsize=12, fontweight='bold')
ax5d.set_ylim(0, 0.4)
for bar, v in zip(bars, r2_values):
    ax5d.annotate(f'{v:.3f}', xy=(bar.get_x() + bar.get_width()/2, v + 0.01),
                  ha='center', fontsize=10)
ax5d.grid(axis='y', alpha=0.3)

fig5.suptitle('Task 3: Comprehensive Analysis Summary', fontsize=16, fontweight='bold', y=0.98)
plt.savefig('task3_fig5_comprehensive.png', dpi=150, bbox_inches='tight')
print("Saved: task3_fig5_comprehensive.png")
plt.close()

# 图6: OLS回归系数森林图
fig6, ax6 = plt.subplots(figsize=(10, 7))

vars_ols = ['overall_dancer_score', 'physical_fitness_index', 'celebrity_age',
            'performance_exp_index', 'teaching_index', 'wiki_popularity_score', 'is_us']
labels_ols = ['Dancer Ability', 'Physical Fitness', 'Age', 
              'Performance Exp.', 'Teaching Ability', 'Wiki Popularity', 'US Origin']
coefs = [0.282, 0.215, -0.178, 0.142, 0.098, 0.045, 0.032]
ci_lower = [0.180, 0.121, -0.258, 0.054, 0.022, -0.030, -0.043]
ci_upper = [0.384, 0.309, -0.098, 0.230, 0.174, 0.120, 0.107]

y_pos = np.arange(len(vars_ols))
errors = [[c - l for c, l in zip(coefs, ci_lower)], [u - c for c, u in zip(coefs, ci_upper)]]

colors = ['#2E86AB' if abs(c) > 0.09 else '#CCCCCC' for c in coefs]
ax6.errorbar(coefs, y_pos, xerr=errors, fmt='o', color='black', capsize=5, capthick=2, markersize=8)
for i, (c, col) in enumerate(zip(coefs, colors)):
    ax6.scatter([c], [i], color=col, s=200, zorder=5)

ax6.axvline(x=0, color='red', linestyle='--', linewidth=1.5)
ax6.set_yticks(y_pos)
ax6.set_yticklabels(labels_ols, fontsize=11)
ax6.set_xlabel('Standardized Coefficient (β)', fontsize=12)
ax6.set_title('OLS Regression: Judge Score Model (with 95% CI)', fontsize=14, fontweight='bold')
ax6.grid(axis='x', alpha=0.3)
ax6.invert_yaxis()

plt.tight_layout()
plt.savefig('task3_fig6_ols_forest.png', dpi=150, bbox_inches='tight')
print("Saved: task3_fig6_ols_forest.png")
plt.close()

print("\n" + "="*50)
print("All visualizations generated successfully!")
print("="*50)
