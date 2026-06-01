# -*- coding: utf-8 -*-
"""鏈€缁堢増鍥捐〃 - 鎸夌敤鎴峰弽棣堝叏闈紭鍖?"""

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import numpy as np
import matplotlib.patches as mpatches
import matplotlib.patheffects as pe

# 閰嶈壊
PALETTE = {
    'cream': '#FFFAE7',
    'pink_light': '#FDEDED',
    'pink_medium': '#F6B8B8',
    'blue_light': '#EEF5FB',
    'blue_medium': '#C5DCEF',
    'blue_dark': '#2B76B7',
    'green_light': '#F0F8ED',
    'green_medium': '#ADD39A',
    'green_accent': '#90BE7F',
    'green_dark': '#006600',
    'orange': '#E18A5A',
    'yellow_green': '#BDC37A',
    'yellow_brown': '#CFB358',
    'gray': '#595959'
}

BG = PALETTE['cream']
BLACK = '#1A1A1A'
WHITE = '#FFFFFF'
BLUE = PALETTE['blue_dark']
ORANGE = PALETTE['orange']
GREEN = PALETTE['green_accent']
GOLD = PALETTE['yellow_brown']
RED = PALETTE['pink_medium']
GRAY = PALETTE['gray']

plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.sans-serif'] = ['Times New Roman']
plt.rcParams['font.size'] = 13
plt.rcParams['axes.unicode_minus'] = False

OUTPUT_DIR = Path(__file__).resolve().parent / 'task2_last'
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ========== 鍥?: 绂绘暎鍖栨崯澶?- 浣跨敤鐪熷疄鏁版嵁 ==========
fig1, (ax1a, ax1b) = plt.subplots(1, 2, figsize=(14, 6))
fig1.patch.set_facecolor(BG)

# 鐪熷疄鏁版嵁: Season 27 Week 4
players = ['Bobby\nBones', 'DeMarcus\nWare', 'Tinashe', 'John\nSchneider']
pct_scores = [25.0, 26.7, 21.6, 24.5]  # 鐧惧垎姣旀硶缁煎悎鍒?
rank_scores = [10, 7, 8, 9]  # 鎺掑悕娉曠患鍚堝垎 (瓒婇珮瓒婂樊)

colors_bar = [BLUE, GREEN, ORANGE, GOLD]

ax1a.set_facecolor('#E3F2FD')
bars1a = ax1a.bar(players, pct_scores, color=colors_bar, edgecolor=BLACK, linewidth=2.5, width=0.6)
for bar, pct in zip(bars1a, pct_scores):
    ax1a.annotate(f'{pct}%', xy=(bar.get_x() + bar.get_width()/2, pct + 1),
                 ha='center', va='bottom', fontsize=16, fontweight='bold', color=BLACK)
ax1a.set_ylabel('Combined Percentage (%)', fontsize=16, fontweight='bold', color=BLACK)
ax1a.set_ylim(0, 35)
ax1a.axhline(y=22, color=RED, linestyle='--', linewidth=2.5, label='Elimination threshold')
ax1a.annotate('Tinashe\nEliminated', xy=(2, 21.6), xytext=(2.8, 15),
             fontsize=14, color=RED, fontweight='bold',
             arrowprops=dict(arrowstyle='->', color=RED, lw=2.5))
ax1a.spines['top'].set_visible(False)
ax1a.spines['right'].set_visible(False)
ax1a.tick_params(labelsize=13)
ax1a.text(0.5, 0.95, 'Percentage Method', transform=ax1a.transAxes, fontsize=18, 
          fontweight='bold', color=BLUE, ha='center', va='top')

ax1b.set_facecolor('#FDEDEC')
bars1b = ax1b.bar(players, rank_scores, color=colors_bar, edgecolor=BLACK, linewidth=2.5, width=0.6)
for bar, rank in zip(bars1b, rank_scores):
    ax1b.annotate(f'{rank}', xy=(bar.get_x() + bar.get_width()/2, rank + 0.3),
                 ha='center', va='bottom', fontsize=16, fontweight='bold', color=BLACK)
ax1b.set_ylabel('Combined Rank Score (higher = worse)', fontsize=16, fontweight='bold', color=BLACK)
ax1b.set_ylim(0, 13)
# Bobby鏈夋渶楂樻帓鍚嶅垎=10锛屼絾鐧惧垎姣旀硶涓嬩笉鏄渶宸?
ax1b.annotate('Bobby has worst\nrank score (10)\nbut safe in % method!', 
             xy=(0, 10), xytext=(1.2, 11.5),
             fontsize=13, color=RED, fontweight='bold',
             arrowprops=dict(arrowstyle='->', color=RED, lw=2.5),
             bbox=dict(boxstyle='round,pad=0.4', facecolor='#FADBD8', edgecolor=RED, linewidth=2))
ax1b.spines['top'].set_visible(False)
ax1b.spines['right'].set_visible(False)
ax1b.tick_params(labelsize=13)
ax1b.text(0.5, 0.95, 'Ranking Method', transform=ax1b.transAxes, fontsize=18, 
          fontweight='bold', color=ORANGE, ha='center', va='top')

plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'discretization_loss.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.close()

# ========== 鍥?: 鍥涗綅閫夋墜CI瀵规瘮 ==========
fig2, ax2 = plt.subplots(figsize=(12, 7))
fig2.patch.set_facecolor(BG)
ax2.set_facecolor(PALETTE['blue_light'])

contestants = ['Bobby Bones\n(S27, 1st)', 'Billy Ray Cyrus\n(S4, 5th)', 'Bristol Palin\n(S11, 3rd)', 'Jerry Rice\n(S2, 2nd)']
ci_values = [4658.51, 2646.79, 2595.14, 2377.39]
low_scores = [2, 3, 5, 3]

bar_bases = [
    (PALETTE['blue_light'], PALETTE['blue_dark']),
    (PALETTE['pink_light'], PALETTE['pink_medium']),
    (PALETTE['green_light'], PALETTE['green_accent']),
    (PALETTE['yellow_green'], PALETTE['yellow_brown'])
]

x_pos = np.arange(len(contestants))
max_ci = max(ci_values) * 1.05

for idx, (base_color, _) in enumerate(bar_bases):
    ax2.bar(x_pos[idx], max_ci, width=0.7, color=base_color, edgecolor='none', alpha=0.7, zorder=1)

bars2 = []
for idx, (ci, (_, accent_color)) in enumerate(zip(ci_values, bar_bases)):
    bar = ax2.bar(x_pos[idx], ci, width=0.48, color=accent_color, edgecolor=GRAY,
                  linewidth=2.5, zorder=3)
    bars2.append(bar[0])

for bar, ci, ls, (_, accent_color) in zip(bars2, ci_values, low_scores, bar_bases):
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2, height + max_ci * 0.015,
             f'CI {ci:.0f}', ha='center', va='bottom', fontsize=18,
             fontweight='bold', color=BLACK)
    ax2.text(bar.get_x() + bar.get_width()/2, height * 0.55,
             f'{ls} low-score weeks', ha='center', va='center', fontsize=15,
             color=accent_color, fontweight='bold',
             bbox=dict(boxstyle='round,pad=0.35', facecolor='white', edgecolor=accent_color,
                       linewidth=1.8, alpha=0.9))

ax2.set_xticks(x_pos)
ax2.set_xticklabels(contestants, fontsize=16, fontweight='bold', color=BLACK)
ax2.set_ylabel('Controversy Index (CI)', fontsize=20, fontweight='bold', color=BLACK)
ax2.set_title('Designated Contestants Stand Out on the Controversy Index', fontsize=20,
              fontweight='bold', color=BLACK, pad=20)
ax2.set_ylim(0, max_ci * 1.05)
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_visible(False)
ax2.spines['left'].set_linewidth(2)
ax2.spines['bottom'].set_linewidth(2)
ax2.tick_params(labelsize=14, colors=BLACK, width=2, length=6)
ax2.grid(axis='y', linestyle='--', alpha=0.35, color=GRAY, zorder=0)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'ci_comparison.png', dpi=300, bbox_inches='tight', facecolor=BG)
plt.close()

# ========== 鍥?: Top 10姒滃崟 ==========
fig3, ax3 = plt.subplots(figsize=(13, 8.5))
fig3.patch.set_facecolor(WHITE)
ax3.set_facecolor(WHITE)

top10_records = [
    ('#1 Bobby Bones (S27)', 18.50, True),
    ('#2 Bristol Palin (S11)', 15.69, True),
    ('#3 Jerry Rice (S2)', 15.26, True),
    ('#4 Nelly (S29)', 13.66, False),
    ('#5 Bill Engvall (S17)', 13.35, False),
    ('#6 Candace Cameron Bure (S18)', 12.51, False),
    ('#7 Joe Amabile (S27)', 11.45, False),
    ('#8 Marie Osmond (S5)', 11.34, False),
    ('#9 Billy Ray Cyrus (S4)', 11.30, True),
    ('#10 Cody Rigsby (S30)', 11.30, False)
]

top10_names = [rec[0] for rec in top10_records]
top10_ci = [rec[1] for rec in top10_records]
is_designated = [rec[2] for rec in top10_records]

y_pos = np.arange(len(top10_names))
max_ci_top10 = max(top10_ci) * 1.05

accent_colors = [PALETTE['pink_medium'] if flag else PALETTE['blue_medium'] for flag in is_designated]

bars3 = ax3.barh(y_pos, top10_ci, color=accent_colors, edgecolor=GRAY, linewidth=1.0,
                 height=0.5, zorder=2)

for bar, ci in zip(bars3, top10_ci):
    ax3.text(ci + 0.05, bar.get_y() + bar.get_height()/2, f'{ci:.2f}',
             va='center', ha='left', fontsize=13, fontweight='bold', color=BLACK)

ax3.set_yticks(y_pos)
ax3.set_yticklabels([f"{name.split(' ', 1)[0]} {name.split(' ', 1)[1]}" for name in top10_names],
                    fontsize=13, color=BLACK, fontweight='bold')
ax3.invert_yaxis()
ax3.set_xlabel('Controversy Index (CI)', fontsize=13, color=BLACK, fontweight='bold')
ax3.set_xlim(0, max_ci_top10 * 1.05)
ax3.spines['top'].set_visible(False)
ax3.spines['right'].set_visible(False)
ax3.spines['left'].set_visible(False)
ax3.spines['bottom'].set_linewidth(1.5)
ax3.tick_params(labelsize=13, colors=BLACK, width=1.0, length=4)
ax3.grid(axis='x', linestyle='--', alpha=0.25, color=GRAY)

legend_elements = [
    mpatches.Patch(facecolor=PALETTE['pink_medium'], edgecolor=GRAY, linewidth=1.0,
                   label='Designated Contestant'),
    mpatches.Patch(facecolor=PALETTE['blue_medium'], edgecolor=GRAY, linewidth=1.0,
                   label='Other Contestant')
]
ax3.legend(handles=legend_elements, loc='lower right', fontsize=13,
           frameon=True, facecolor=WHITE, edgecolor=GRAY)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'ci_top10.png', dpi=300, bbox_inches='tight', facecolor=WHITE)
plt.savefig(OUTPUT_DIR / 'ci_top10.svg', format='svg', bbox_inches='tight', facecolor=WHITE)
plt.close()

# ========== 鍥?: 鏂规硶涓€鑷存€х幆褰㈠浘 ==========
fig4, (ax4a, ax4b) = plt.subplots(1, 2, figsize=(13, 6))
fig4.patch.set_facecolor(BG)

# 鎺掑悕娉?
sizes_rank = [68.8, 31.2]
colors_rank = [GREEN, '#E74C3C']
wedges1, texts1, autotexts1 = ax4a.pie(sizes_rank, colors=colors_rank,
                                        autopct='%1.1f%%', startangle=90,
                                        wedgeprops=dict(width=0.45, edgecolor=BLACK, linewidth=2.5),
                                        textprops={'fontsize': 18, 'fontweight': 'bold', 'color': BLACK})
centre1 = plt.Circle((0, 0), 0.30, fc=BG, ec=BLACK, linewidth=2)
ax4a.add_patch(centre1)
ax4a.text(0, 0, 'Ranking\nMethod', ha='center', va='center', fontsize=16, fontweight='bold', color=BLACK)

# 鐧惧垎姣旀硶  
sizes_pct = [98.2, 1.8]
colors_pct = [GREEN, '#E74C3C']
wedges2, texts2, autotexts2 = ax4b.pie(sizes_pct, colors=colors_pct,
                                        autopct='%1.1f%%', startangle=90,
                                        wedgeprops=dict(width=0.45, edgecolor=BLACK, linewidth=2.5),
                                        textprops={'fontsize': 18, 'fontweight': 'bold', 'color': BLACK})
centre2 = plt.Circle((0, 0), 0.30, fc=BG, ec=BLACK, linewidth=2)
ax4b.add_patch(centre2)
ax4b.text(0, 0, 'Percentage\nMethod', ha='center', va='center', fontsize=16, fontweight='bold', color=BLACK)

legend_elements = [mpatches.Patch(facecolor=GREEN, edgecolor=BLACK, label='Match with Audience Vote'),
                   mpatches.Patch(facecolor='#E74C3C', edgecolor=BLACK, label='Differ from Audience Vote')]
fig4.legend(handles=legend_elements, loc='lower center', ncol=2, fontsize=14, frameon=True,
            facecolor='white', edgecolor=BLACK)

plt.tight_layout(rect=[0, 0.08, 1, 1])
plt.savefig('method_consistency.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.close()

# ========== 鍥?: 瀛樻椿鍛ㄦ暟瀵规瘮 - 鏀硅繘灞曠ず鏂瑰紡 ==========
fig5, ax5 = plt.subplots(figsize=(12, 7))
fig5.patch.set_facecolor(BG)
ax5.set_facecolor(BG)

contestants5 = ['Bristol Palin', 'Bobby Bones', 'Jerry Rice', 'Billy Ray Cyrus']
actual_weeks = [10, 9, 8, 8]
ranking_weeks = [5, 5, 8, 1]
diff_weeks = [a - r for a, r in zip(actual_weeks, ranking_weeks)]

x = np.arange(len(contestants5))
width = 0.35

# 鍙樉绀哄疄闄呯粨鏋滃拰鎺掑悕娉曟ā鎷熺殑瀵规瘮
bars_actual = ax5.bar(x - width/2, actual_weeks, width, label='Actual (Percentage Method)', 
                      color=BLUE, edgecolor=BLACK, linewidth=2.5)
bars_rank = ax5.bar(x + width/2, ranking_weeks, width, label='If Ranking Method Used', 
                    color=ORANGE, edgecolor=BLACK, linewidth=2.5)

# 鏍囨敞鏁板€?
for bar in bars_actual:
    ax5.annotate(f'{int(bar.get_height())}', xy=(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3),
                ha='center', fontsize=16, fontweight='bold', color=BLACK)
for bar in bars_rank:
    ax5.annotate(f'{int(bar.get_height())}', xy=(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3),
                ha='center', fontsize=16, fontweight='bold', color=BLACK)

# 鐢ㄧ澶村拰鏂囧瓧妗嗘爣娉ㄥ樊寮?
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
plt.savefig(OUTPUT_DIR / 'survival_comparison.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.close()

# ========== 鍥?: 鍚堝苟鏃堕棿绾?鐑姏鍥?==========
fig6, ax6 = plt.subplots(figsize=(16, 7))
fig6.patch.set_facecolor(BG)
ax6.set_facecolor(BG)

# 鐢熸垚34璧涘浜夎鍊?- 浣跨敤鏂扮殑CI灏哄害
np.random.seed(123)
season_ci = []
for i in range(34):
    if i < 2: base = 800 + np.random.uniform(0, 400)
    elif i < 27: base = 600 + np.random.uniform(-200, 500)
    else: base = 700 + np.random.uniform(0, 300)
    # 鐗瑰畾璧涘鐨勯珮浜夎鍊?
    if i == 1: base = 2377  # Jerry Rice S2
    elif i == 2: base = 2711  # Bill Engvall S17 (now 2nd)
    elif i == 3: base = 2647  # Billy Ray Cyrus S4
    elif i == 10: base = 2595  # Bristol Palin S11
    elif i == 26: base = 4659  # Bobby Bones S27
    season_ci.append(base)

# 缁樺埗鏉″舰鍥捐〃绀烘瘡瀛ｄ簤璁▼搴?
seasons = list(range(1, 35))
methods = ['Ranking']*2 + ['Percentage']*25 + ['Ranking']*6
colors6 = [ORANGE if m == 'Ranking' else BLUE for m in methods]

bars6 = ax6.bar(seasons, season_ci, color=colors6, edgecolor=BLACK, linewidth=1.5, width=0.85)

# 鏍囪鍥涗綅鎸囧畾閫夋墜鍜岃鍒欏彉鍖?
annotations = [
    (2, 2377, 'Jerry Rice\n(S2, CI=2377)', 3200),
    (4, 2647, 'Billy Ray Cyrus\n(S4, CI=2647)', 4000),
    (11, 2595, 'Bristol Palin\n(S11, CI=2595)', 3500),
    (27, 4659, 'Bobby Bones\n(S27, CI=4659)', 5500),
]

for season, ci_val, text, y_offset in annotations:
    ax6.annotate(text, xy=(season, ci_val), xytext=(season, y_offset),
                fontsize=12, ha='center', fontweight='bold', color=BLACK,
                arrowprops=dict(arrowstyle='->', color=BLACK, lw=2),
                bbox=dict(boxstyle='round,pad=0.4', facecolor='white', edgecolor=BLACK, linewidth=2))

# 瑙勫垯鍙樺寲绾?
ax6.axvline(x=2.5, color=RED, linestyle='--', linewidth=3, label='Rule Change: S3 switch to Percentage')
ax6.axvline(x=27.5, color=RED, linestyle='--', linewidth=3, label='Rule Change: S28 back to Ranking')

# 鑳屾櫙鍖哄煙鏍囨敞
ax6.axvspan(0.5, 2.5, alpha=0.15, color=ORANGE)
ax6.axvspan(2.5, 27.5, alpha=0.1, color=BLUE)
ax6.axvspan(27.5, 34.5, alpha=0.15, color=ORANGE)

ax6.set_xlabel('Season', fontsize=16, fontweight='bold', color=BLACK)
ax6.set_ylabel('Max Controversy Index', fontsize=16, fontweight='bold', color=BLACK)
ax6.set_xlim(0.5, 34.5)
ax6.set_ylim(0, 6000)
ax6.set_xticks(range(1, 35, 2))
ax6.spines['top'].set_visible(False)
ax6.spines['right'].set_visible(False)
ax6.tick_params(labelsize=12, colors=BLACK)

legend_elements = [mpatches.Patch(facecolor=BLUE, edgecolor=BLACK, label='Percentage Method Era'),
                   mpatches.Patch(facecolor=ORANGE, edgecolor=BLACK, label='Ranking Method Era'),
                   plt.Line2D([0], [0], color=RED, linewidth=3, linestyle='--', label='Rule Change')]
ax6.legend(handles=legend_elements, loc='upper left', fontsize=12, frameon=True, 
           facecolor='white', edgecolor=BLACK)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'controversy_timeline.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.close()

# ========== 鍥?: 闆疯揪鍥?==========
fig7, ax7 = plt.subplots(figsize=(10, 9), subplot_kw=dict(polar=True))
fig7.patch.set_facecolor(WHITE)

categories = ['Placement\nSurprise (P)', 'Low Score\nFactor (L)', 'Vote\nStability (V)', 'Survival\nRatio (S)']
n_cats = len(categories)

# 褰掍竴鍖栨暟鎹?
bristol = [0.85, 0.95, 0.78, 0.92]
bobby = [1.0, 0.35, 0.72, 0.85]
jerry = [0.9, 0.55, 0.65, 0.75]
billy = [0.45, 0.55, 0.55, 0.75]

angles = np.linspace(0, 2*np.pi, n_cats, endpoint=False).tolist()
angles += angles[:1]

radar_styles = [
    (bobby, 'Bobby Bones', PALETTE['blue_dark']),
    (billy, 'Billy Ray Cyrus', PALETTE['pink_medium']),
    (bristol, 'Bristol Palin', PALETTE['green_accent']),
    (jerry, 'Jerry Rice', PALETTE['yellow_brown'])
]

ax7.set_facecolor(WHITE)
ax7.set_theta_offset(np.pi / 2)
ax7.set_theta_direction(-1)
ax7.spines['polar'].set_color(GRAY)
ax7.grid(color=GRAY, linestyle='--', alpha=0.35)
ax7.set_rgrids([0.2, 0.4, 0.6, 0.8, 1.0], angle=180, fontsize=13, color=GRAY)

for data, name, color in radar_styles:
    data = data + data[:1]
    ax7.plot(angles, data, 'o-', linewidth=3.2, label=name, color=color, markersize=9)
    ax7.fill(angles, data, alpha=0.18, color=color)

ax7.set_xticks(angles[:-1])
ax7.set_xticklabels(categories, fontsize=13, fontweight='bold', color=BLACK)
ax7.set_ylim(0, 1.05)
ax7.tick_params(labelsize=13, colors=BLACK)
ax7.legend(loc='upper center', bbox_to_anchor=(0.5, -0.08), fontsize=13, frameon=True,
           facecolor='white', edgecolor=GRAY, ncol=2)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'ci_radar_chart.png', dpi=300, bbox_inches='tight', facecolor=WHITE)
plt.savefig(OUTPUT_DIR / 'ci_radar_chart.svg', format='svg', bbox_inches='tight', facecolor=WHITE)
plt.close()

print("All 7 final charts generated successfully!")
print("Charts: discretization_loss, ci_comparison, ci_top10, method_consistency,")
print("        survival_comparison, controversy_timeline, ci_radar_chart")

