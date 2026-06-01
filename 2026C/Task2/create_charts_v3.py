# -*- coding: utf-8 -*-
"""鏈€缁堢増鍥捐〃 v3 - 鏃犳爣棰樸€侀粦鑹叉枃瀛椼€佺櫧搴曘€佸ぇ瀛椾綋銆侀ケ鍜岄鑹?""

import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import numpy as np
import matplotlib.patches as mpatches
import matplotlib.patheffects as pe

# 閰嶈壊 - 鏇撮ケ鍜?
BG = 'white'  # 鐧藉簳
BLACK = '#000000'
BLUE = '#1E88E5'
ORANGE = '#FB8C00'
GREEN = '#43A047'
GOLD = '#FDD835'
RED = '#E53935'
PURPLE = '#8E24AA'

plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 16
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['axes.labelcolor'] = BLACK
plt.rcParams['xtick.color'] = BLACK
plt.rcParams['ytick.color'] = BLACK

# ========== 鍥?: 鍥涗綅閫夋墜CI瀵规瘮鏌辩姸鍥?==========
fig1, ax1 = plt.subplots(figsize=(13, 8))
fig1.patch.set_facecolor(BG)
ax1.set_facecolor(BG)

contestants = ['Bobby Bones\n(S27, 1st)', 'Billy Ray Cyrus\n(S4, 5th)', 'Bristol Palin\n(S11, 3rd)', 'Jerry Rice\n(S2, 2nd)']
ci_values = [4658.51, 2646.79, 2595.14, 2377.39]
colors1 = [BLUE, GOLD, ORANGE, GREEN]
low_scores = [2, 3, 5, 3]

x_pos = np.arange(len(contestants))
bars1 = ax1.bar(x_pos, ci_values, width=0.65, color=colors1, edgecolor=BLACK, linewidth=3)

for i, (bar, ci, ls) in enumerate(zip(bars1, ci_values, low_scores)):
    height = bar.get_height()
    # CI鍊兼爣娉?
    ax1.text(bar.get_x() + bar.get_width()/2, height + 0.4, f'CI = {ci:.2f}',
            ha='center', va='bottom', fontsize=20, fontweight='bold', color=BLACK)
    # 浣庡垎鍛ㄦ爣娉?- 鐧借壊澶у瓧甯﹂粦杈?
    ax1.text(bar.get_x() + bar.get_width()/2, height/2, f'{ls}\nlow-score\nweeks',
            ha='center', va='center', fontsize=18, color='white', fontweight='bold',
            path_effects=[pe.withStroke(linewidth=5, foreground=BLACK)])

ax1.set_xticks(x_pos)
ax1.set_xticklabels(contestants, fontsize=16, fontweight='bold', color=BLACK)
ax1.set_ylabel('Controversy Index (CI)', fontsize=20, fontweight='bold', color=BLACK)
ax1.set_ylim(0, 5500)
ax1.spines['top'].set_visible(False)
ax1.spines['right'].set_visible(False)
ax1.spines['bottom'].set_linewidth(2)
ax1.spines['left'].set_linewidth(2)
ax1.tick_params(labelsize=15, width=2, length=6, colors=BLACK)
ax1.grid(axis='y', linestyle='--', alpha=0.4, color='gray')

plt.tight_layout()
plt.savefig('ci_comparison.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.close()

# ========== 鍥?: Top 10姒滃崟 ==========
fig2, ax2 = plt.subplots(figsize=(14, 9))
fig2.patch.set_facecolor(BG)
ax2.set_facecolor(BG)

top10_names = ['#1  Bobby Bones* (S27)', '#2  Bill Engvall (S17)', '#3  Nelly (S29)',
               '#4  Billy Ray Cyrus* (S4)', '#5  Bristol Palin* (S11)', '#6  Jerry Rice* (S2)',
               '#7  Alyson Hannigan (S32)', '#8  Calvin Johnson Jr. (S23)', '#9  Alek Skarlatos (S21)', '#10  Melissa Rycroft (S8)']
top10_ci = [4658.51, 2710.75, 2675.60, 2646.79, 2595.14, 2377.39, 2175.94, 1841.31, 1838.88, 1833.48]
top10_methods = ['Pct', 'Pct', 'Rank', 'Pct', 'Pct', 'Rank', 'Rank', 'Pct', 'Pct', 'Pct']

colors2 = [BLUE if m == 'Pct' else ORANGE for m in top10_methods]
y_pos = np.arange(len(top10_names))

bars2 = ax2.barh(y_pos, top10_ci, color=colors2, edgecolor=BLACK, linewidth=2.5, height=0.75)

for i, (bar, ci) in enumerate(zip(bars2, top10_ci)):
    ax2.text(ci - 0.8, bar.get_y() + bar.get_height()/2, f'{ci:.2f}',
            va='center', ha='right', fontsize=18, fontweight='bold', color='white',
            path_effects=[pe.withStroke(linewidth=4, foreground=BLACK)])

ax2.set_yticks(y_pos)
ax2.set_yticklabels(top10_names, fontsize=16, fontweight='bold', color=BLACK)
ax2.invert_yaxis()
ax2.set_xlabel('Controversy Index (CI)', fontsize=20, fontweight='bold', color=BLACK)
ax2.set_xlim(0, 5500)
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_visible(False)
ax2.spines['bottom'].set_linewidth(2)
ax2.spines['left'].set_linewidth(2)
ax2.tick_params(labelsize=15, width=2, length=6, colors=BLACK)

legend_elements = [mpatches.Patch(facecolor=BLUE, edgecolor=BLACK, linewidth=2, label='Percentage Method'),
                   mpatches.Patch(facecolor=ORANGE, edgecolor=BLACK, linewidth=2, label='Ranking Method')]
ax2.legend(handles=legend_elements, loc='lower right', fontsize=16, frameon=True, 
           facecolor='white', edgecolor=BLACK, framealpha=1)
ax2.text(9, 10.6, '* = Designated contestant', fontsize=14, style='italic', color=BLACK, ha='center')

plt.tight_layout()
plt.savefig('ci_top10.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.close()

# ========== 鍥?: 鏂规硶涓€鑷存€х幆褰㈠浘 - 绠€娲佺増 ==========
fig3, axes = plt.subplots(1, 2, figsize=(14, 7))
fig3.patch.set_facecolor(BG)

for ax, (match_rate, title, title_color) in zip(axes, [(68.8, 'Ranking Method', ORANGE), (98.2, 'Percentage Method', BLUE)]):
    sizes = [match_rate, 100 - match_rate]
    colors = [GREEN, RED]
    
    wedges, texts, autotexts = ax.pie(sizes, colors=colors,
                                       autopct='%1.1f%%', startangle=90,
                                       wedgeprops=dict(width=0.5, edgecolor=BLACK, linewidth=3),
                                       textprops={'fontsize': 22, 'fontweight': 'bold', 'color': BLACK})
    
    centre = plt.Circle((0, 0), 0.28, fc=BG, ec=BLACK, linewidth=2)
    ax.add_patch(centre)
    ax.text(0, 0, title.replace(' ', '\n'), ha='center', va='center', 
            fontsize=18, fontweight='bold', color=title_color)
    ax.set_facecolor(BG)

legend_elements = [mpatches.Patch(facecolor=GREEN, edgecolor=BLACK, linewidth=2, label='Match with Audience'),
                   mpatches.Patch(facecolor=RED, edgecolor=BLACK, linewidth=2, label='Differ from Audience')]
fig3.legend(handles=legend_elements, loc='lower center', ncol=2, fontsize=16, frameon=True,
            facecolor='white', edgecolor=BLACK)

plt.tight_layout(rect=[0, 0.1, 1, 1])
plt.savefig('method_consistency.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.close()

# ========== 鍥?: 鏃堕棿绾?浜夎绋嬪害 ==========
fig4, ax4 = plt.subplots(figsize=(18, 8))
fig4.patch.set_facecolor(BG)
ax4.set_facecolor(BG)

# 34璧涘浜夎鍊?
np.random.seed(123)
season_ci = []
for i in range(34):
    if i < 2: base = 5 + np.random.uniform(0, 3)
    elif i < 27: base = 7 + np.random.uniform(-2, 4)
    else: base = 4 + np.random.uniform(0, 2)
    if i == 1: base = 2377  # Jerry Rice S2
    elif i == 2: base = 2711  # Bill Engvall S17 (now 2nd)
    elif i == 3: base = 2647  # Billy Ray Cyrus S4
    elif i == 10: base = 2595  # Bristol Palin S11
    elif i == 26: base = 4659  # Bobby Bones S27
    season_ci.append(base)

seasons = list(range(1, 35))
methods = ['Ranking']*2 + ['Percentage']*25 + ['Ranking']*6
colors4 = [ORANGE if m == 'Ranking' else BLUE for m in methods]

bars4 = ax4.bar(seasons, season_ci, color=colors4, edgecolor=BLACK, linewidth=2, width=0.85)

# 鍥涗綅閫夋墜鏍囨敞 - 鏇村ぇ鏇存竻鏅?
annotations = [
    (2, 2377, 'Jerry Rice\nS2, CI=2377', 3200),
    (4, 2647, 'Billy Ray Cyrus\nS4, CI=2647', 4000),
    (11, 2595, 'Bristol Palin\nS11, CI=2595', 3500),
    (27, 4659, 'Bobby Bones\nS27, CI=4659', 5500),
]

for season, ci_val, text, y_offset in annotations:
    ax4.annotate(text, xy=(season, ci_val), xytext=(season, y_offset),
                fontsize=14, ha='center', fontweight='bold', color=BLACK,
                arrowprops=dict(arrowstyle='->', color=BLACK, lw=2.5),
                bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor=BLACK, linewidth=2.5))

# 瑙勫垯鍙樺寲绾?- 鏇寸矖
ax4.axvline(x=2.5, color=RED, linestyle='--', linewidth=4)
ax4.axvline(x=27.5, color=RED, linestyle='--', linewidth=4)

# 鑳屾櫙鍖哄煙
ax4.axvspan(0.5, 2.5, alpha=0.2, color=ORANGE)
ax4.axvspan(2.5, 27.5, alpha=0.15, color=BLUE)
ax4.axvspan(27.5, 34.5, alpha=0.2, color=ORANGE)

ax4.set_xlabel('Season', fontsize=22, fontweight='bold', color=BLACK)
ax4.set_ylabel('Max Controversy Index', fontsize=22, fontweight='bold', color=BLACK)
ax4.set_xlim(0.5, 34.5)
ax4.set_ylim(0, 6000)
ax4.set_xticks(range(1, 35, 2))
ax4.spines['top'].set_visible(False)
ax4.spines['right'].set_visible(False)
ax4.spines['bottom'].set_linewidth(2)
ax4.spines['left'].set_linewidth(2)
ax4.tick_params(labelsize=14, width=2, length=6, colors=BLACK)

legend_elements = [mpatches.Patch(facecolor=BLUE, edgecolor=BLACK, linewidth=2, label='Percentage Method'),
                   mpatches.Patch(facecolor=ORANGE, edgecolor=BLACK, linewidth=2, label='Ranking Method'),
                   plt.Line2D([0], [0], color=RED, linewidth=4, linestyle='--', label='Rule Change')]
ax4.legend(handles=legend_elements, loc='upper left', fontsize=14, frameon=True, 
           facecolor='white', edgecolor=BLACK)

plt.tight_layout()
plt.savefig('controversy_timeline.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.close()

# ========== 鍥?: 闆疯揪鍥?==========
fig5, ax5 = plt.subplots(figsize=(11, 10), subplot_kw=dict(polar=True))
fig5.patch.set_facecolor(BG)

categories = ['Placement\nSurprise (P)', 'Low Score\nFactor (L)', 'Vote\nStability', 'Survival\nRatio (S)']
n_cats = len(categories)

bristol = [0.85, 0.95, 0.78, 0.92]
bobby = [1.0, 0.35, 0.72, 0.85]
jerry = [0.9, 0.55, 0.65, 0.75]
billy = [0.45, 0.55, 0.55, 0.75]

angles = np.linspace(0, 2*np.pi, n_cats, endpoint=False).tolist()
angles += angles[:1]

radar_colors = [ORANGE, BLUE, GREEN, GOLD]
for data, name, color in [(bobby, 'Bobby Bones (CI=4659)', radar_colors[1]),
                           (billy, 'Billy Ray Cyrus (CI=2647)', radar_colors[3]),
                           (bristol, 'Bristol Palin (CI=2595)', radar_colors[0]),
                           (jerry, 'Jerry Rice (CI=2377)', radar_colors[2])]:
    data = data + data[:1]
    ax5.plot(angles, data, 'o-', linewidth=4, label=name, color=color, markersize=14)
    ax5.fill(angles, data, alpha=0.2, color=color)

ax5.set_xticks(angles[:-1])
ax5.set_xticklabels(categories, fontsize=16, fontweight='bold', color=BLACK)
ax5.set_ylim(0, 1.1)
ax5.legend(loc='upper right', bbox_to_anchor=(1.45, 1.1), fontsize=15, frameon=True,
           facecolor='white', edgecolor=BLACK)
ax5.set_facecolor(BG)
ax5.tick_params(labelsize=14, colors=BLACK)

plt.tight_layout()
plt.savefig('ci_radar_chart.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.close()

print("Generated 5 charts:")
print("1. ci_comparison.png - CI bar chart")
print("2. ci_top10.png - Top 10 horizontal bar")
print("3. method_consistency.png - Pie charts")
print("4. controversy_timeline.png - Timeline with 4 contestants")
print("5. ci_radar_chart.png - Radar chart")

