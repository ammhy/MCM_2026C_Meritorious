# -*- coding: utf-8 -*-
"""
鍒涘缓涓夌鏂规硶涓€鑷存€х煩闃靛拰鐜舰瀵规瘮鍥?
浣跨敤../Task1_result.csv鏁版嵁闆?
"""

from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import matplotlib.patches as mpatches
from matplotlib.colors import LinearSegmentedColormap

# 閰嶈壊
PALETTE = {
    'cream': '#FFFAE7',
    'pink_light': '#FDEDED',
    'pink_medium': '#F6B8B8',
    'blue_light': '#EEF5FB',
    'blue_medium': '#C5DCEF',
    'blue_dark': '#2B76B7',
    'green_light': '#F0F8ED',  # 目标浅色背景
    'green_medium': '#ADD39A',
    'green_accent': '#90BE7F',
    'green_dark': '#006600',
    'orange': '#E18A5A',
    'yellow_green': '#BDC37A',
    'yellow_brown': '#CFB358',
    'gray': '#595959'
}

# 淇敼涓荤浉鑳�鑹叉涓烘棩鐧借壊
BG = '#FFFFFF'

BLACK = '#1A1A1A'

plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 16
plt.rcParams['axes.unicode_minus'] = False

HEATMAP_CMAP = LinearSegmentedColormap.from_list(
    'consistency_cmap',
    [PALETTE['blue_light'], PALETTE['blue_medium'], PALETTE['blue_dark']]
)

OUTPUT_DIR = Path(__file__).resolve().parent / 'task2_last'
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 鍔犺浇鏁版嵁
df = pd.read_csv('../Task1_result.csv')

print("=" * 70)
print("Three Methods Consistency Analysis")
print("=" * 70)

def get_method_for_season(season):
    """鑾峰彇璇ヨ禌瀛ｄ娇鐢ㄧ殑鏂规硶"""
    if season in [1, 2] or season >= 28:
        return 'ranking'
    else:
        return 'percentage'

# 璁＄畻姣忓懆鐨勬窐姹板喅绛?
ranking_match_vote = 0
percentage_match_vote = 0
ranking_match_percentage = 0
total_elimination_weeks = 0

# 閬嶅巻姣忎釜璧涘鐨勬瘡鍛紝鍙垎鏋愪粛鏈夊浜虹珵浜夌殑鍛ㄦ
for season in df['Season'].unique():
    season_df = df[df['Season'] == season]
    weeks = sorted(season_df['Week'].unique())
    
    for week in weeks:
        week_df = season_df[season_df['Week'] == week].copy()
        # 鍙垎鏋愪粛鍦ㄦ瘮璧涚殑閫夋墜锛圝udge_Score > 0琛ㄧず杩樺湪姣旇禌锛?
        active_df = week_df[week_df['Judge_Score'] > 0].copy()
        
        if len(active_df) < 2:
            continue
            
        # 妫€鏌ユ槸鍚︽湁娣樻卑
        if not any(week_df['Status'].str.contains('Eliminated', na=False)):
            continue
            
        total_elimination_weeks += 1
        
        # 1. 绾姇绁ㄦ硶锛氭姇绁ㄦ渶浣庤€呰娣樻卑
        pure_vote_elimination = active_df.loc[active_df['Est_Mean'].idxmin(), 'Name']
        
        # 2. 鎺掑悕缁撳悎娉曪細璇勫鎺掑悕+鎶曠エ鎺掑悕锛岀患鍚堟帓鍚嶅垎鏈€楂樿€呰娣樻卑
        # ascending=True: 鍒嗘暟/鎶曠エ瓒婁綆锛宺ank鍊艰秺灏忥紙鎺掑悕瓒婇潬鍚?瓒婂樊锛?
        active_df['Judge_Rank'] = active_df['Judge_Score'].rank(ascending=False)  # 鍒嗘暟楂?rank灏?濂?
        active_df['Vote_Rank'] = active_df['Est_Mean'].rank(ascending=False)  # 鎶曠エ楂?rank灏?濂?
        active_df['Combined_Rank'] = active_df['Judge_Rank'] + active_df['Vote_Rank']
        ranking_elimination = active_df.loc[active_df['Combined_Rank'].idxmax(), 'Name']  # 缁煎悎鎺掑悕鍒嗘渶楂?鏈€宸?鑰呰娣樻卑
        
        # 3. 鐧惧垎姣旂粨鍚堟硶锛氱患鍚堢櫨鍒嗘瘮鏈€浣庤€呰娣樻卑
        total_judge = active_df['Judge_Score'].sum()
        total_vote = active_df['Est_Mean'].sum()
        if total_judge > 0 and total_vote > 0:
            active_df['Judge_Pct'] = active_df['Judge_Score'] / total_judge * 100
            active_df['Vote_Pct'] = active_df['Est_Mean'] / total_vote * 100
            active_df['Combined_Pct'] = active_df['Judge_Pct'] + active_df['Vote_Pct']
            percentage_elimination = active_df.loc[active_df['Combined_Pct'].idxmin(), 'Name']
        else:
            percentage_elimination = pure_vote_elimination
        
        # 姣旇緝涓€鑷存€?
        if ranking_elimination == pure_vote_elimination:
            ranking_match_vote += 1
        if percentage_elimination == pure_vote_elimination:
            percentage_match_vote += 1
        if ranking_elimination == percentage_elimination:
            ranking_match_percentage += 1

print(f"\nAnalyzed {total_elimination_weeks} elimination weeks")

# 璁＄畻涓€鑷存€х櫨鍒嗘瘮
if total_elimination_weeks > 0:
    rank_vote_consistency = ranking_match_vote / total_elimination_weeks * 100
    pct_vote_consistency = percentage_match_vote / total_elimination_weeks * 100
    rank_pct_consistency = ranking_match_percentage / total_elimination_weeks * 100
else:
    rank_vote_consistency = pct_vote_consistency = rank_pct_consistency = 0

print(f"\n涓€鑷存€х煩闃?")
print(f"  鎺掑悕娉?vs 绾姇绁? {rank_vote_consistency:.1f}%")
print(f"  鐧惧垎姣旀硶 vs 绾姇绁? {pct_vote_consistency:.1f}%")
print(f"  鎺掑悕娉?vs 鐧惧垎姣旀硶: {rank_pct_consistency:.1f}%")

# ========== 鍥?: 涓夌鏂规硶涓€鑷存€х煩闃电儹鍔涘浘 ==========
fig1, ax1 = plt.subplots(figsize=(9, 8))
fig1.patch.set_facecolor(BG)  # 使用新的背景色
ax1.set_facecolor(BG)

methods = ['Ranking\nMethod', 'Pure Audience\nVote', 'Percentage\nMethod']
matrix = np.array([
    [100, rank_vote_consistency, rank_pct_consistency],
    [rank_vote_consistency, 100, pct_vote_consistency],
    [rank_pct_consistency, pct_vote_consistency, 100]
])

im = ax1.imshow(matrix, cmap=HEATMAP_CMAP, vmin=50, vmax=100)

# 娣诲姞鏁板€兼爣娉?
for i in range(3):
    for j in range(3):
        ax1.text(j, i, f'{matrix[i, j]:.1f}%', ha='center', va='center', 
                fontsize=20, fontweight='bold', color=BLACK)

ax1.set_xticks(np.arange(3))
ax1.set_yticks(np.arange(3))
ax1.set_xticklabels(methods, fontsize=15, fontweight='bold', color=BLACK)
ax1.set_yticklabels(methods, fontsize=15, fontweight='bold', color=BLACK)
ax1.tick_params(length=0)

cbar = plt.colorbar(im, ax=ax1, shrink=0.8)
cbar.set_label('Consistency (%)', fontsize=14, fontweight='bold', color=BLACK)
cbar.ax.tick_params(colors=BLACK)

plt.tight_layout()
matrix_png = OUTPUT_DIR / 'method_consistency_matrix.png'
matrix_svg = OUTPUT_DIR / 'method_consistency_matrix.svg'
plt.savefig(matrix_png, dpi=300, bbox_inches='tight', facecolor=BG)  # 保存时使用新背景色
plt.savefig(matrix_svg, dpi=300, bbox_inches='tight', facecolor=BG)  # 保存时使用新背景色
plt.close()
print("宸蹭繚瀛? method_consistency_matrix.png")

# ========== 鍥?: 涓夌鏂规硶涓€鑷存€х幆褰㈠姣斿浘 ==========
fig2, axes = plt.subplots(1, 3, figsize=(16, 6))
fig2.patch.set_facecolor(BG)  # 使用新的背景色
for ax in axes:
    ax.set_facecolor(BG)  # 将子图背景也改为 #F0F8ED

def make_donut(ax, value, title):
    sizes = [value, 100 - value]
    colors = [PALETTE['green_accent'], PALETTE['pink_medium']]
    wedges, _, autotexts = ax.pie(
        sizes,
        colors=colors,
        autopct='%1.1f%%',
        startangle=90,
        pctdistance=0.75,
        wedgeprops=dict(width=0.45, edgecolor=PALETTE['gray'], linewidth=1.8),
        textprops={'fontsize': 16, 'fontweight': 'bold', 'color': BLACK}
    )
    for autotext in autotexts:
        autotext.set_color(BLACK)
    # 修改圆环中心背景为新的浅色
    centre = plt.Circle((0, 0), 0.35, fc=BG, ec=PALETTE['gray'], linewidth=1.5)
    ax.add_patch(centre)
    ax.text(0, 0, title, ha='center', va='center', fontsize=18, fontweight='bold', color=BLACK)
    return wedges

ax2a = axes[0]
make_donut(ax2a, rank_vote_consistency, 'Ranking\nvs Vote')

# 鐧惧垎姣旀硶 vs 绾姇绁?
ax2b = axes[1]
make_donut(ax2b, pct_vote_consistency, 'Percentage\nvs Vote')

# 鎺掑悕娉?vs 鐧惧垎姣旀硶
ax2c = axes[2]
make_donut(ax2c, rank_pct_consistency, 'Percentage\nvs Ranking')

# 鍥句緥
legend_elements = [
    mpatches.Patch(facecolor=PALETTE['green_accent'], edgecolor=PALETTE['gray'], label='Same Elimination'),
    mpatches.Patch(facecolor=PALETTE['pink_medium'], edgecolor=PALETTE['gray'], label='Different Elimination')
]
fig2.legend(handles=legend_elements, loc='lower center', ncol=2, fontsize=16, frameon=True,
            facecolor='white', edgecolor=BLACK)

plt.tight_layout(rect=[0, 0.08, 1, 0.98])
comparison_png = OUTPUT_DIR / 'method_consistency.png'
comparison_svg = OUTPUT_DIR / 'method_consistency.svg'
plt.savefig(comparison_png, dpi=300, bbox_inches='tight', facecolor=BG)  # 保存时使用新背景色
plt.savefig(comparison_svg, dpi=300, bbox_inches='tight', facecolor=BG)  # 保存时使用新背景色
plt.close()
print("宸蹭繚瀛? method_consistency.png")

# ========== 杈撳嚭涓€鑷存€х煩闃垫暟鎹?==========
print("\n" + "=" * 70)
print("涓€鑷存€х煩闃电粨鏋?(鐢ㄤ簬鏇存柊鏂囨。)")
print("=" * 70)
print(f"""
|  | 鎺掑悕娉?| 绾姇绁?| 鐧惧垎姣旀硶 |
|--|--------|--------|----------|
| **鎺掑悕娉?* | 100% | {rank_vote_consistency:.1f}% | {rank_pct_consistency:.1f}% |
| **绾姇绁?* | {rank_vote_consistency:.1f}% | 100% | {pct_vote_consistency:.1f}% |
| **鐧惧垎姣旀硶** | {rank_pct_consistency:.1f}% | {pct_vote_consistency:.1f}% | 100% |

鍏抽敭鎸囨爣:
- 鎺掑悕娉曚笌绾姇绁ㄤ竴鑷寸巼: {rank_vote_consistency:.1f}%
- 鐧惧垎姣旀硶涓庣函鎶曠エ涓€鑷寸巼: {pct_vote_consistency:.1f}%
- 涓ょ鏂规硶涔嬮棿涓€鑷寸巼: {rank_pct_consistency:.1f}%
- 鏂规硶鍒嗘鍛ㄦ暟: {total_elimination_weeks - ranking_match_percentage}鍛?({(100-rank_pct_consistency):.1f}%)
""")

# 淇濆瓨涓€鑷存€ф暟鎹?
with open('consistency_data.txt', 'w', encoding='utf-8') as f:
    f.write("Method Consistency Analysis Results\n")
    f.write("=" * 50 + "\n\n")
    f.write(f"Total elimination weeks analyzed: {total_elimination_weeks}\n\n")
    f.write(f"Ranking vs Pure Vote: {rank_vote_consistency:.1f}%\n")
    f.write(f"Percentage vs Pure Vote: {pct_vote_consistency:.1f}%\n")
    f.write(f"Ranking vs Percentage: {rank_pct_consistency:.1f}%\n")
    f.write(f"\nDifference weeks: {total_elimination_weeks - ranking_match_percentage}\n")

print("\n涓€鑷存€у垎鏋愬畬鎴愶紒")
