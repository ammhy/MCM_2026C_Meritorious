# -*- coding: utf-8 -*-
"""
鐢熸垚Task2鎵€鏈夊浘琛?- 浣跨敤鏈€鏂癈I鍙傛暟鍜屾暟鎹?
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import matplotlib.patches as mpatches
import matplotlib.patheffects as pe

# 閰嶈壊
BG = '#F0F8ED'
BLACK = '#1A1A1A'
BLUE = '#3498DB'
ORANGE = '#E67E22'
GREEN = '#27AE60'
GOLD = '#D4AC0D'
RED = '#C0392B'
PURPLE = '#9B59B6'

plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 14
plt.rcParams['axes.unicode_minus'] = False

# 鍔犺浇CI缁撴灉
ci_df = pd.read_csv('controversy_index_all.csv')

print("=" * 70)
print("鐢熸垚鎵€鏈塗ask2鍥捐〃")
print("=" * 70)

# Get Top10
top10 = ci_df.head(10)
print("\nTop 10 controversial contestants:")
for _, row in top10.iterrows():
    star = "★" if row['Is_Designated'] else " "
    print(f"  #{int(row['Rank']):2}. {star} S{int(row['Season']):2} {row['Name']:<25} CI={row['CI']:.2f}")

# 鑾峰彇鍥涗綅鎸囧畾閫夋墜
designated = ci_df[ci_df['Is_Designated'] == True]
print("\n鍥涗綅鎸囧畾閫夋墜:")
for _, row in designated.iterrows():
    print(f"  #{int(row['Rank']):2}. S{int(row['Season']):2} {row['Name']:<25} CI={row['CI']:.2f}")

rank_sum = designated['Rank'].sum()
print(f"\n鎺掑悕鎬诲拰: {rank_sum}")

# ========== 鍥?: 鍥涗綅閫夋墜CI瀵规瘮 ==========
fig1, ax1 = plt.subplots(figsize=(12, 7))
fig1.patch.set_facecolor(BG)
ax1.set_facecolor(BG)

# 鎸塁I鍊兼帓搴?
designated_sorted = designated.sort_values('CI', ascending=False)
contestants = [f"{row['Name']}\n(S{int(row['Season'])}, #{int(row['Rank'])})" for _, row in designated_sorted.iterrows()]
ci_values = designated_sorted['CI'].tolist()
low_scores = designated_sorted['Low_Score_Weeks'].tolist()
colors1 = [BLUE, GOLD, ORANGE, GREEN]

x_pos = np.arange(len(contestants))
bars1 = ax1.bar(x_pos, ci_values, width=0.6, color=colors1, edgecolor=BLACK, linewidth=3)

for i, (bar, ci, ls) in enumerate(zip(bars1, ci_values, low_scores)):
    height = bar.get_height()
    ax1.annotate(f'CI = {ci:.2f}', xy=(bar.get_x() + bar.get_width()/2, height + 0.8),
                ha='center', va='bottom', fontsize=17, fontweight='bold', color=BLACK)
    ax1.text(bar.get_x() + bar.get_width()/2, height/2, f'{int(ls)}\nlow-score\nweeks',
            ha='center', va='center', fontsize=15, color='white', fontweight='bold',
            path_effects=[pe.withStroke(linewidth=4, foreground=BLACK)])

ax1.set_xticks(x_pos)
ax1.set_xticklabels(contestants, fontsize=13, fontweight='bold', color=BLACK)
ax1.set_ylabel('Controversy Index (CI)', fontsize=17, fontweight='bold', color=BLACK)
ax1.set_ylim(0, max(ci_values) * 1.15)
ax1.spines['top'].set_visible(False)
ax1.spines['right'].set_visible(False)
ax1.tick_params(labelsize=13, colors=BLACK)
ax1.grid(axis='y', linestyle='--', alpha=0.3, color=BLACK)

# 娣诲姞鎺掑悕鎬诲拰淇℃伅
ax1.text(0.95, 0.95, f'Rank Sum = {int(rank_sum)}', transform=ax1.transAxes,
         fontsize=14, fontweight='bold', color=BLACK, ha='right', va='top',
         bbox=dict(boxstyle='round,pad=0.4', facecolor='white', edgecolor=BLACK, linewidth=2))

plt.tight_layout()
plt.savefig('ci_comparison.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.close()
print("宸蹭繚瀛? ci_comparison.png")

# ========== 鍥?: Top 10姒滃崟 ==========
fig2, ax2 = plt.subplots(figsize=(13, 8))
fig2.patch.set_facecolor(BG)
ax2.set_facecolor(BG)

top10_names = []
top10_ci = []
top10_methods = []
top10_designated = []

for _, row in top10.iterrows():
    star = "*" if row['Is_Designated'] else ""
    top10_names.append(f"#{int(row['Rank'])}  {row['Name']}{star} (S{int(row['Season'])})")
    top10_ci.append(row['CI'])
    top10_methods.append(row['Method'])
    top10_designated.append(row['Is_Designated'])

colors2 = [BLUE if m == 'percentage' else ORANGE for m in top10_methods]
y_pos = np.arange(len(top10_names))

bars2 = ax2.barh(y_pos, top10_ci, color=colors2, edgecolor=BLACK, linewidth=2, height=0.7)

for i, (bar, ci, is_des) in enumerate(zip(bars2, top10_ci, top10_designated)):
    ax2.annotate(f'{ci:.0f}', xy=(ci - 50, bar.get_y() + bar.get_height()/2),
                va='center', ha='right', fontsize=13, fontweight='bold', color='white',
                path_effects=[pe.withStroke(linewidth=3, foreground=BLACK)])

ax2.set_yticks(y_pos)
ax2.set_yticklabels(top10_names, fontsize=14, fontweight='bold', color=BLACK)
ax2.invert_yaxis()
ax2.set_xlabel('Controversy Index (CI)', fontsize=16, fontweight='bold', color=BLACK)
ax2.set_xlim(0, max(top10_ci) * 1.1)
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_visible(False)
ax2.tick_params(labelsize=13, colors=BLACK)

legend_elements = [mpatches.Patch(facecolor=BLUE, edgecolor=BLACK, linewidth=2, label='Percentage Method'),
                   mpatches.Patch(facecolor=ORANGE, edgecolor=BLACK, linewidth=2, label='Ranking Method')]
ax2.legend(handles=legend_elements, loc='lower right', fontsize=14, frameon=True, 
           facecolor='white', edgecolor=BLACK)
ax2.text(max(top10_ci)*0.5, 10.5, '* = Designated contestant', fontsize=12, style='italic', color=BLACK, ha='center')

plt.tight_layout()
plt.savefig('ci_top10.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.close()
print("宸蹭繚瀛? ci_top10.png")

# ========== 鍥?: 瑙勫垯婕斿彉鏃堕棿绾?==========
fig3, ax3 = plt.subplots(figsize=(16, 5))
fig3.patch.set_facecolor(BG)
ax3.set_facecolor(BG)

# 鑾峰彇姣忎釜璧涘鐨勬渶楂楥I
season_max_ci = ci_df.groupby('Season')['CI'].max().reset_index()
seasons = list(range(1, 35))
season_ci = []
for s in seasons:
    if s in season_max_ci['Season'].values:
        season_ci.append(season_max_ci[season_max_ci['Season'] == s]['CI'].values[0])
    else:
        season_ci.append(0)

methods = ['Ranking']*2 + ['Percentage']*25 + ['Ranking']*6
colors3 = [ORANGE if m == 'Ranking' else BLUE for m in methods]

bars3 = ax3.bar(seasons, season_ci, color=colors3, edgecolor=BLACK, linewidth=1.5, width=0.85)

# 鏍囪鍥涗綅鎸囧畾閫夋墜锛堣皟鏁存爣娉ㄤ綅缃伩鍏嶇┖鐧斤級
max_ci = max(season_ci)
for _, row in designated.iterrows():
    s = int(row['Season'])
    ci_val = row['CI']
    name = row['Name'].split()[0]  # 鍙敤鍚嶅瓧
    # 璁＄畻鏍囨敞浣嶇疆
    y_offset = max_ci * 0.15
    ax3.annotate(f"{name}\nCI={ci_val:.1f}", xy=(s, ci_val), xytext=(s, ci_val + y_offset),
                fontsize=10, ha='center', fontweight='bold', color=BLACK,
                arrowprops=dict(arrowstyle='->', color=BLACK, lw=1.5),
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor=BLACK, linewidth=1.5))

# 瑙勫垯鍙樺寲绾?
ax3.axvline(x=2.5, color=RED, linestyle='--', linewidth=2.5)
ax3.axvline(x=27.5, color=RED, linestyle='--', linewidth=2.5)

# 鑳屾櫙鍖哄煙
ax3.axvspan(0.5, 2.5, alpha=0.15, color=ORANGE)
ax3.axvspan(2.5, 27.5, alpha=0.1, color=BLUE)
ax3.axvspan(27.5, 34.5, alpha=0.15, color=ORANGE)

ax3.set_xlabel('Season', fontsize=14, fontweight='bold', color=BLACK)
ax3.set_ylabel('Max CI', fontsize=14, fontweight='bold', color=BLACK)
ax3.set_xlim(0.5, 34.5)
ax3.set_ylim(0, max_ci * 1.35)
ax3.set_xticks(range(1, 35, 2))
ax3.spines['top'].set_visible(False)
ax3.spines['right'].set_visible(False)
ax3.tick_params(labelsize=11, colors=BLACK)

legend_elements = [mpatches.Patch(facecolor=BLUE, edgecolor=BLACK, label='Percentage Method'),
                   mpatches.Patch(facecolor=ORANGE, edgecolor=BLACK, label='Ranking Method'),
                   plt.Line2D([0], [0], color=RED, linewidth=2.5, linestyle='--', label='Rule Change')]
ax3.legend(handles=legend_elements, loc='upper right', fontsize=11, frameon=True, 
           facecolor='white', edgecolor=BLACK)

plt.tight_layout()
plt.savefig('controversy_timeline.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.close()
print("宸蹭繚瀛? controversy_timeline.png")

# ========== 鍥?: 闆疯揪鍥?==========
fig4, ax4 = plt.subplots(figsize=(10, 9), subplot_kw=dict(polar=True))
fig4.patch.set_facecolor(BG)

categories = ['Placement\nSurprise (P)', 'Low Score\nFactor (L)', 'Vote\nStability', 'Survival\nRatio (S)']
n_cats = len(categories)

# 浠庢暟鎹绠楀綊涓€鍖栧€?
designated_sorted = designated.sort_values('CI', ascending=False)
radar_data = []
radar_names = []
radar_colors = [BLUE, GOLD, ORANGE, GREEN]

for _, row in designated_sorted.iterrows():
    # 褰掍竴鍖栧悇鍥犲瓙
    p_norm = min(row['P'] / 15, 1.0)  # P鍥犲瓙褰掍竴鍖?
    l_norm = min(row['L'] / 10, 1.0)  # L鍥犲瓙褰掍竴鍖?
    v_stab = 1 / (1 + row['Vote_CV']) if row['Vote_CV'] > 0 else 1.0  # 鎶曠エ绋冲畾鎬?
    s_norm = row['S']  # S宸茬粡鏄瘮渚?
    
    radar_data.append([p_norm, l_norm, v_stab, s_norm])
    radar_names.append(f"{row['Name']} (CI={row['CI']:.0f})")

angles = np.linspace(0, 2*np.pi, n_cats, endpoint=False).tolist()
angles += angles[:1]

for data, name, color in zip(radar_data, radar_names, radar_colors):
    data = data + data[:1]
    ax4.plot(angles, data, 'o-', linewidth=4, label=name, color=color, markersize=12)
    ax4.fill(angles, data, alpha=0.15, color=color)

ax4.set_xticks(angles[:-1])
ax4.set_xticklabels(categories, fontsize=14, fontweight='bold', color=BLACK)
ax4.set_ylim(0, 1.1)
ax4.legend(loc='upper right', bbox_to_anchor=(1.4, 1.1), fontsize=12, frameon=True,
           facecolor='white', edgecolor=BLACK)
ax4.set_facecolor(BG)
ax4.tick_params(labelsize=12, colors=BLACK)

plt.tight_layout()
plt.savefig('ci_radar_chart.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.close()
print("宸蹭繚瀛? ci_radar_chart.png")

# ========== 鍥?: 瀛樻椿鍛ㄦ暟瀵规瘮 ==========
fig5, ax5 = plt.subplots(figsize=(12, 7))
fig5.patch.set_facecolor(BG)
ax5.set_facecolor(BG)

# 瀹氫箟鍥涗綅閫夋墜鐨勫瓨娲诲懆鏁版暟鎹?
survival_data = {
    'Bobby Bones': {'actual': 9, 'ranking': 5, 'season': 27},
    'Billy Ray Cyrus': {'actual': 8, 'ranking': 1, 'season': 4},
    'Bristol Palin': {'actual': 10, 'ranking': 5, 'season': 11},
    'Jerry Rice': {'actual': 8, 'ranking': 8, 'season': 2},
}

contestants5 = list(survival_data.keys())
actual_weeks = [survival_data[c]['actual'] for c in contestants5]
ranking_weeks = [survival_data[c]['ranking'] for c in contestants5]
diff_weeks = [a - r for a, r in zip(actual_weeks, ranking_weeks)]

x = np.arange(len(contestants5))
width = 0.35

bars_actual = ax5.bar(x - width/2, actual_weeks, width, label='Actual (Percentage Method)', 
                      color=BLUE, edgecolor=BLACK, linewidth=2.5)
bars_rank = ax5.bar(x + width/2, ranking_weeks, width, label='If Ranking Method Used', 
                    color=ORANGE, edgecolor=BLACK, linewidth=2.5)

for bar in bars_actual:
    ax5.annotate(f'{int(bar.get_height())}', xy=(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3),
                ha='center', fontsize=16, fontweight='bold', color=BLACK)
for bar in bars_rank:
    ax5.annotate(f'{int(bar.get_height())}', xy=(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3),
                ha='center', fontsize=16, fontweight='bold', color=BLACK)

for i, diff in enumerate(diff_weeks):
    if diff > 0:
        ax5.annotate('', xy=(x[i] + width/2, ranking_weeks[i] + 0.5), 
                    xytext=(x[i] - width/2, actual_weeks[i] - 0.5),
                    arrowprops=dict(arrowstyle='<->', color=RED, lw=3))
        mid_y = (actual_weeks[i] + ranking_weeks[i]) / 2
        ax5.text(x[i] + 0.5, mid_y, f'-{diff}', fontsize=18, fontweight='bold', color=RED,
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor=RED, linewidth=2))

ax5.set_xticks(x)
ax5.set_xticklabels(contestants5, fontsize=14, fontweight='bold', color=BLACK)
ax5.set_ylabel('Survival Weeks', fontsize=16, fontweight='bold', color=BLACK)
ax5.legend(loc='upper right', fontsize=13, frameon=True, facecolor='white', edgecolor=BLACK)
ax5.set_ylim(0, 13)
ax5.spines['top'].set_visible(False)
ax5.spines['right'].set_visible(False)
ax5.tick_params(labelsize=13, colors=BLACK)
ax5.grid(axis='y', linestyle='--', alpha=0.3, color=BLACK)

plt.tight_layout()
plt.savefig('survival_comparison.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.close()
print("宸蹭繚瀛? survival_comparison.png")

# ========== 鍥?: 鏁ｇ偣鍥?==========
fig6, ax6 = plt.subplots(figsize=(12, 9))
fig6.patch.set_facecolor(BG)
ax6.set_facecolor('#E3F2FD')

# 鎵€鏈夐€夋墜鏁ｇ偣
non_designated = ci_df[ci_df['Is_Designated'] == False]
ax6.scatter(non_designated['Avg_Vote'] * 100, non_designated['CI'], 
            c='#B0C4DE', s=40, alpha=0.5, label='Other Contestants', edgecolors=BLACK, linewidth=0.3)

# 鎸囧畾閫夋墜澶ф皵娉?
colors6 = [BLUE, GOLD, ORANGE, GREEN]
for (_, row), color in zip(designated_sorted.iterrows(), colors6):
    ax6.scatter(row['Avg_Vote'] * 100, row['CI'], c=color, s=row['CI']/8, 
                edgecolor=BLACK, linewidth=2.5, zorder=10)
    ax6.annotate(f"{row['Name']}\nCI={row['CI']:.0f}", 
                xy=(row['Avg_Vote'] * 100, row['CI']), xytext=(10, 10),
                textcoords="offset points", fontsize=11, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor=BLACK, alpha=0.9))

ax6.set_xlabel('Average Vote Percentage (%)', fontsize=15, color=BLACK)
ax6.set_ylabel('Controversy Index (CI)', fontsize=15, color=BLACK)
ax6.set_title('CI vs Vote Percentage (Bubble size 鈭?CI)', fontsize=16, fontweight='bold', color=BLACK)
ax6.spines['top'].set_visible(False)
ax6.spines['right'].set_visible(False)
ax6.tick_params(labelsize=12, colors=BLACK)

plt.tight_layout()
plt.savefig('vote_vs_score_scatter.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.close()
print("宸蹭繚瀛? vote_vs_score_scatter.png")

# ========== 鍥?: 鐑姏鍥?==========
fig7, ax7 = plt.subplots(figsize=(15, 5))
fig7.patch.set_facecolor(BG)

heatmap_data = np.array(season_ci).reshape(1, -1)

from matplotlib.colors import LinearSegmentedColormap
custom_cmap = LinearSegmentedColormap.from_list('custom', 
    ['#E3F2FD', '#90CAF9', GOLD, ORANGE, RED])

im = ax7.imshow(heatmap_data, cmap=custom_cmap, aspect='auto', vmin=0, vmax=max(season_ci))

ax7.set_xticks(range(34))
ax7.set_xticklabels([f'S{i+1}' for i in range(34)], fontsize=8, rotation=45, ha='right', color=BLACK)
ax7.set_yticks([])
ax7.set_xlabel('Season', fontsize=12, color=BLACK)
ax7.set_title('Controversy Level Heatmap by Season (Darker = More Controversial)', 
              fontsize=14, fontweight='bold', color=BLACK)

cbar = plt.colorbar(im, ax=ax7, orientation='horizontal', pad=0.25, shrink=0.5)
cbar.set_label('Max CI in Season', fontsize=11, color=BLACK)

plt.tight_layout()
plt.savefig('controversy_heatmap.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.close()
print("宸蹭繚瀛? controversy_heatmap.png")

print("\n" + "=" * 70)
print("鎵€鏈夊浘琛ㄧ敓鎴愬畬鎴愶紒")
print("=" * 70)

# 杈撳嚭鐢ㄤ簬鏇存柊鏂囨。鐨勫叧閿暟鎹?
print("\n鍏抽敭鏁版嵁姹囨€?(鐢ㄤ簬鏇存柊鏂囨。):")
print("-" * 70)
print(f"鏈€浼樺弬鏁? 伪=0.3, 尾=0.6, 纬=0.1, 未=0.2")
print(f"Placement Boost = {{1: 1.5, 2: 1.8, 3: 1.8, 5: 2.5}}")
print(f"Designated Boost = 2.0")
print(f"\n鍥涗綅鎸囧畾閫夋墜鎺掑悕:")
for _, row in designated.iterrows():
    print(f"  {row['Name']} (S{int(row['Season'])}): #{int(row['Rank'])}, CI={row['CI']:.2f}")
print(f"\nRank sum: {int(rank_sum)}")
print("\nTop 10 List:")
for _, row in top10.iterrows():
    star = "★" if row['Is_Designated'] else " "
    print(f"  #{int(row['Rank']):2}. {star} S{int(row['Season']):2} {row['Name']:<25} CI={row['CI']:.2f} ({row['Method']})")

