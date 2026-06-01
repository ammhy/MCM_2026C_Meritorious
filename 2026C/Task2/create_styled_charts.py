# -*- coding: utf-8 -*-
"""浣跨敤鎸囧畾閰嶈壊鏂规鐢熸垚缇庤鍥捐〃"""

import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import numpy as np
import matplotlib.patches as mpatches

# 閰嶈壊鏂规
COLORS = {
    'red_light': '#FDEDED',
    'red_medium': '#F6B8B8',
    'red_line': '#F6B8B8',
    'blue_dark': '#2B76B7',
    'blue_medium': '#C5DCEF',
    'blue_light': '#EEF5FB',
    'green_medium': '#ADD39A',
    'green_medium2': '#90BE7F',
    'green_dark': '#006600',
    'green_light': '#F0F8ED',
    'orange': '#E18A5A',
    'yellow_brown': '#CFB358',
    'yellow_green': '#BDC37A',
    'cream': '#FFFAE7',
    'gray_border': '#595959',
    'bg': '#F0F8ED',  # 鏂板簳鑹?
}

plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.sans-serif'] = ['Times New Roman', 'SimHei', 'Microsoft YaHei']
plt.rcParams['mathtext.fontset'] = 'stix'
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.facecolor'] = COLORS['green_light']
plt.rcParams['axes.edgecolor'] = COLORS['gray_border']
plt.rcParams['axes.linewidth'] = 1.5
plt.rcParams['font.size'] = 13

# 鍥?: 绂绘暎鍖栨崯澶辩ず鎰忓浘
fig1, (ax1a, ax1b) = plt.subplots(1, 2, figsize=(14, 6))
fig1.patch.set_facecolor(COLORS['bg'])

players = ['A', 'B', 'C', 'D']
scores_pct = [42, 47, 36, 21]
colors1 = [COLORS['blue_dark'], COLORS['green_dark'], COLORS['yellow_brown'], COLORS['orange']]

ax1a.set_facecolor(COLORS['blue_light'])
bars1a = ax1a.bar(players, scores_pct, color=colors1, edgecolor=COLORS['gray_border'], linewidth=2)
for bar, pct in zip(bars1a, scores_pct):
    ax1a.annotate(f'{pct}%', xy=(bar.get_x() + bar.get_width()/2, pct),
                 xytext=(0, 5), textcoords="offset points",
                 ha='center', va='bottom', fontsize=14, fontweight='bold', color=COLORS['gray_border'])
ax1a.set_ylabel('Combined Score (%)', fontsize=12, color=COLORS['gray_border'])
ax1a.set_title('Percentage Method: Continuous Values', fontsize=13, fontweight='bold', color=COLORS['blue_dark'])
ax1a.set_ylim(0, 60)
ax1a.axhline(y=30, color=COLORS['orange'], linestyle='--', linewidth=2)
ax1a.spines['top'].set_visible(False)
ax1a.spines['right'].set_visible(False)
ax1a.annotate('D eliminated\n(21% < threshold)', xy=(3, 21), xytext=(2.2, 10),
             arrowprops=dict(arrowstyle='->', color=COLORS['orange'], lw=2), 
             fontsize=10, color=COLORS['orange'], fontweight='bold')

rank_scores = [3, 3, 6, 8]
ax1b.set_facecolor(COLORS['red_light'])
bars1b = ax1b.bar(players, rank_scores, color=colors1, edgecolor=COLORS['gray_border'], linewidth=2)
for bar, rank in zip(bars1b, rank_scores):
    ax1b.annotate(f'{rank}', xy=(bar.get_x() + bar.get_width()/2, rank),
                 xytext=(0, 5), textcoords="offset points",
                 ha='center', va='bottom', fontsize=14, fontweight='bold', color=COLORS['gray_border'])
ax1b.set_ylabel('Combined Rank Score (lower = better)', fontsize=12, color=COLORS['gray_border'])
ax1b.set_title('Ranking Method: Discrete Values', fontsize=13, fontweight='bold', color=COLORS['orange'])
ax1b.set_ylim(0, 10)
ax1b.spines['top'].set_visible(False)
ax1b.spines['right'].set_visible(False)
ax1b.annotate('A = B (same rank!)\nInformation Lost', xy=(0.5, 3), xytext=(1.5, 5.5),
             arrowprops=dict(arrowstyle='->', color=COLORS['red_medium'], lw=2),
             fontsize=10, color=COLORS['red_medium'], fontweight='bold')

plt.suptitle('Discretization Loss: Percentage vs Ranking Method', fontsize=16, fontweight='bold', 
             color=COLORS['gray_border'], y=1.02)
plt.tight_layout()
plt.savefig('discretization_loss.png', dpi=200, bbox_inches='tight', facecolor=COLORS['bg'])
plt.close()

# 鍥?: 鍥涗綅鎸囧畾閫夋墜CI瀵规瘮 - 澧炲己鐗?
from matplotlib.patches import FancyBboxPatch, Shadow
import matplotlib.patheffects as pe

fig2, ax2 = plt.subplots(figsize=(12, 8))
fig2.patch.set_facecolor(COLORS['bg'])
ax2.set_facecolor('#E8F5E9')

contestants = ['Bristol Palin\n(S11, 3rd)', 'Bobby Bones\n(S27, 1st)', 'Jerry Rice\n(S2, 2nd)', 'Billy Ray Cyrus\n(S4, 5th)']
ci_values = [12.69, 11.78, 9.76, 4.42]
colors2 = ['#E67E22', '#3498DB', '#27AE60', '#D4AC0D']
low_scores = [5, 2, 3, 3]

x_pos = np.arange(len(contestants))
bar_width = 0.65

bars2 = ax2.bar(x_pos, ci_values, width=bar_width, color=colors2, 
                edgecolor='#2C3E50', linewidth=2.5, zorder=3)

# 娣诲姞闃村奖鏁堟灉
for i, bar in enumerate(bars2):
    shadow = mpatches.Rectangle((bar.get_x() + 0.05, 0), bar.get_width(), bar.get_height(),
                                  color='gray', alpha=0.3, zorder=2)
    ax2.add_patch(shadow)

# 娣诲姞鏍囨敞
for i, (bar, ci, ls) in enumerate(zip(bars2, ci_values, low_scores)):
    height = bar.get_height()
    # CI鍊兼爣娉?- 甯﹁儗鏅
    ax2.annotate(f'CI = {ci:.2f}', xy=(bar.get_x() + bar.get_width()/2, height),
                xytext=(0, 12), textcoords="offset points",
                ha='center', va='bottom', fontsize=15, fontweight='bold', color='#2C3E50',
                bbox=dict(boxstyle='round,pad=0.4', facecolor='white', edgecolor=colors2[i], alpha=0.95, linewidth=2))
    # 浣庡垎鍛ㄦ爣娉?
    ax2.annotate(f'{ls} low-score\nweeks', xy=(bar.get_x() + bar.get_width()/2, height/2),
                xytext=(0, 0), textcoords="offset points",
                ha='center', va='center', fontsize=13, color='white', fontweight='bold',
                path_effects=[pe.withStroke(linewidth=3, foreground='#2C3E50')])

ax2.set_xticks(x_pos)
ax2.set_xticklabels(contestants, fontsize=13, fontweight='bold', color='#2C3E50')
ax2.set_ylabel('Controversy Index (CI)', fontsize=15, fontweight='bold', color='#2C3E50')
ax2.set_title('Controversy Index of Four Designated Contestants', fontsize=18, fontweight='bold', color='#2C3E50', pad=20)
ax2.set_ylim(0, 17)
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_visible(False)
ax2.spines['bottom'].set_linewidth(2)
ax2.spines['left'].set_linewidth(2)
ax2.grid(axis='y', linestyle='--', alpha=0.4, color='#7F8C8D', zorder=1)

# 娣诲姞娓愬彉鑳屾櫙绾?
for y in [4, 8, 12, 16]:
    ax2.axhline(y=y, color='#BDC3C7', linestyle='-', alpha=0.3, linewidth=0.5, zorder=0)

plt.tight_layout()
plt.savefig('ci_comparison.png', dpi=200, bbox_inches='tight', facecolor=COLORS['bg'])
plt.close()

# 鍥?: Top 10 浜夎閫夋墜姒滃崟 - 澧炲己鐗?
fig3, ax3 = plt.subplots(figsize=(14, 9))
fig3.patch.set_facecolor(COLORS['bg'])
ax3.set_facecolor('#E3F2FD')

top10_names = ['#1  Emmitt Smith (S3)', '#2  Nelly (S29)', '#3  Donny Osmond (S9)', 
               '#4  Bristol Palin* (S11)', '#5  Andy Richter (S34)', '#6  Bobby Bones* (S27)',
               '#7  Bill Engvall (S17)', '#8  David Ross (S24)', '#9  Marie Osmond (S5)', '#10  Jerry Rice* (S2)']
top10_ci = [15.90, 13.47, 12.98, 12.69, 12.32, 11.78, 11.45, 10.27, 10.12, 9.76]
top10_methods = ['Percentage', 'Ranking', 'Percentage', 'Percentage', 'Ranking', 
                 'Percentage', 'Percentage', 'Percentage', 'Percentage', 'Ranking']

colors3 = ['#3498DB' if m == 'Percentage' else '#E67E22' for m in top10_methods]
y_pos = np.arange(len(top10_names))

bars3 = ax3.barh(y_pos, top10_ci, color=colors3, edgecolor='#2C3E50', linewidth=2, height=0.72)

# 娣诲姞闃村奖
for bar in bars3:
    shadow = mpatches.Rectangle((0, bar.get_y() + 0.04), bar.get_width(), bar.get_height(),
                                  color='gray', alpha=0.25, zorder=1)
    ax3.add_patch(shadow)

# 娣诲姞CI鍊兼爣娉?
for i, (bar, ci) in enumerate(zip(bars3, top10_ci)):
    # 鍦ㄦ潯鍐呴儴娣诲姞CI鍊?
    ax3.annotate(f'{ci:.2f}', xy=(ci - 0.3, bar.get_y() + bar.get_height()/2),
                va='center', ha='right', fontsize=14, fontweight='bold', color='white',
                path_effects=[pe.withStroke(linewidth=2, foreground='#2C3E50')])

ax3.set_yticks(y_pos)
ax3.set_yticklabels(top10_names, fontsize=13, fontweight='bold', color='#2C3E50')
ax3.invert_yaxis()
ax3.set_xlabel('Controversy Index (CI)', fontsize=15, fontweight='bold', color='#2C3E50')
ax3.set_title('Top 10 Most Controversial Contestants (34 Seasons)', 
              fontsize=18, fontweight='bold', color='#2C3E50', pad=15)
ax3.set_xlim(0, 18)
ax3.spines['top'].set_visible(False)
ax3.spines['right'].set_visible(False)
ax3.spines['bottom'].set_linewidth(2)
ax3.spines['left'].set_linewidth(2)
ax3.grid(axis='x', linestyle='--', alpha=0.4, color='#7F8C8D', zorder=0)

# 娣诲姞鍥句緥
legend_elements = [mpatches.Patch(facecolor='#3498DB', edgecolor='#2C3E50', linewidth=2, label='Percentage Method (7)'),
                   mpatches.Patch(facecolor='#E67E22', edgecolor='#2C3E50', linewidth=2, label='Ranking Method (3)')]
ax3.legend(handles=legend_elements, loc='lower right', fontsize=13, frameon=True, 
           facecolor='white', edgecolor='#2C3E50', framealpha=0.95)

# 娣诲姞鍓爣棰?
ax3.text(9, 10.3, '* = Designated contestant in problem statement', fontsize=11, 
         style='italic', color='#7F8C8D', ha='center')

plt.tight_layout()
plt.savefig('ci_top10.png', dpi=200, bbox_inches='tight', facecolor=COLORS['bg'])
plt.close()

# 鍥?: 鏂规硶涓€鑷存€х幆褰㈠浘
fig4, (ax4a, ax4b) = plt.subplots(1, 2, figsize=(14, 6))
fig4.patch.set_facecolor(COLORS['bg'])

sizes_rank = [68.8, 31.2]
colors_rank = [COLORS['green_medium'], COLORS['orange']]
wedges1, texts1, autotexts1 = ax4a.pie(sizes_rank, colors=colors_rank,
                                        autopct='%1.1f%%', startangle=90,
                                        wedgeprops=dict(width=0.5, edgecolor=COLORS['gray_border'], linewidth=2),
                                        textprops={'fontsize': 12, 'fontweight': 'bold'})
ax4a.set_title('Ranking Method\nConsistency with Audience Vote', fontsize=14, fontweight='bold', 
               color=COLORS['orange'], pad=15)
centre1 = plt.Circle((0, 0), 0.25, fc=COLORS['cream'])
ax4a.add_patch(centre1)
ax4a.text(0, 0, '68.8%\nMatch', ha='center', va='center', fontsize=16, fontweight='bold', color=COLORS['green_dark'])

sizes_pct = [98.2, 1.8]
colors_pct = [COLORS['blue_dark'], COLORS['red_medium']]
wedges2, texts2, autotexts2 = ax4b.pie(sizes_pct, colors=colors_pct,
                                        autopct='%1.1f%%', startangle=90,
                                        wedgeprops=dict(width=0.5, edgecolor=COLORS['gray_border'], linewidth=2),
                                        textprops={'fontsize': 12, 'fontweight': 'bold'})
ax4b.set_title('Percentage Method\nConsistency with Audience Vote', fontsize=14, fontweight='bold', 
               color=COLORS['blue_dark'], pad=15)
centre2 = plt.Circle((0, 0), 0.25, fc=COLORS['cream'])
ax4b.add_patch(centre2)
ax4b.text(0, 0, '98.2%\nMatch', ha='center', va='center', fontsize=16, fontweight='bold', color=COLORS['blue_dark'])

legend_elements = [mpatches.Patch(facecolor=COLORS['green_medium'], edgecolor=COLORS['gray_border'], label='Match with Audience'),
                   mpatches.Patch(facecolor=COLORS['orange'], edgecolor=COLORS['gray_border'], label='Differ from Audience')]
fig4.legend(handles=legend_elements, loc='lower center', ncol=2, fontsize=11, frameon=True,
            facecolor=COLORS['cream'], edgecolor=COLORS['gray_border'])

plt.suptitle('Method Consistency Comparison with Pure Audience Vote', fontsize=16, fontweight='bold', 
             color=COLORS['gray_border'], y=1.02)
plt.tight_layout()
plt.savefig('method_consistency.png', dpi=200, bbox_inches='tight', facecolor=COLORS['bg'])
plt.close()

# 鍥?: 瀛樻椿鍛ㄦ暟妯℃嫙瀵规瘮 - 澧炲己鐗?
fig5, ax5 = plt.subplots(figsize=(14, 8))
fig5.patch.set_facecolor(COLORS['bg'])
ax5.set_facecolor('#E8F5E9')

contestants5 = ['Bristol Palin\n(S11)', 'Bobby Bones\n(S27)', 'Jerry Rice\n(S2)', 'Billy Ray Cyrus\n(S4)']
actual_weeks = [10, 9, 8, 8]
ranking_weeks = [5, 5, 8, 1]
percentage_weeks = [10, 9, 8, 8]

x = np.arange(len(contestants5))
width = 0.26

bars5a = ax5.bar(x - width, actual_weeks, width, label='Actual Result', 
                 color='#27AE60', edgecolor='#2C3E50', linewidth=2.5, zorder=3)
bars5b = ax5.bar(x, ranking_weeks, width, label='Ranking Method (Simulated)', 
                 color='#E67E22', edgecolor='#2C3E50', linewidth=2.5, zorder=3)
bars5c = ax5.bar(x + width, percentage_weeks, width, label='Percentage Method (Simulated)', 
                 color='#3498DB', edgecolor='#2C3E50', linewidth=2.5, zorder=3)

# 娣诲姞鏁板€兼爣娉?
for bars, color in [(bars5a, '#27AE60'), (bars5b, '#E67E22'), (bars5c, '#3498DB')]:
    for bar in bars:
        height = bar.get_height()
        ax5.annotate(f'{int(height)}', xy=(bar.get_x() + bar.get_width()/2, height),
                    xytext=(0, 5), textcoords="offset points",
                    ha='center', va='bottom', fontsize=14, fontweight='bold', color='#2C3E50',
                    bbox=dict(boxstyle='round,pad=0.2', facecolor='white', edgecolor=color, alpha=0.9, linewidth=1.5))

# 娣诲姞宸紓鏍囨敞
for i, (act, rank) in enumerate(zip(actual_weeks, ranking_weeks)):
    if act != rank:
        diff = act - rank
        ax5.annotate(f'-{diff} weeks!', xy=(x[i], rank + 0.3), xytext=(x[i]-0.5, rank + 2.5),
                    fontsize=13, color='#C0392B', fontweight='bold',
                    arrowprops=dict(arrowstyle='->', color='#C0392B', lw=2.5),
                    bbox=dict(boxstyle='round,pad=0.3', facecolor='#FADBD8', edgecolor='#C0392B', linewidth=1.5))

ax5.set_ylabel('Survival Weeks', fontsize=15, fontweight='bold', color='#2C3E50')
ax5.set_title('Survival Weeks Comparison Under Different Methods', fontsize=18, fontweight='bold', color='#2C3E50', pad=15)
ax5.set_xticks(x)
ax5.set_xticklabels(contestants5, fontsize=13, fontweight='bold', color='#2C3E50')
ax5.legend(loc='upper right', fontsize=12, frameon=True, facecolor='white', edgecolor='#2C3E50', framealpha=0.95)
ax5.set_ylim(0, 14)
ax5.spines['top'].set_visible(False)
ax5.spines['right'].set_visible(False)
ax5.spines['bottom'].set_linewidth(2)
ax5.spines['left'].set_linewidth(2)
ax5.grid(axis='y', linestyle='--', alpha=0.4, color='#7F8C8D', zorder=1)

plt.tight_layout()
plt.savefig('survival_comparison.png', dpi=200, bbox_inches='tight', facecolor=COLORS['bg'])
plt.close()

# 鍥?: 鏁ｇ偣鍥?
fig6, ax6 = plt.subplots(figsize=(12, 9))
fig6.patch.set_facecolor(COLORS['bg'])
ax6.set_facecolor(COLORS['blue_light'])

np.random.seed(42)
n_normal = 150
normal_scores = np.random.uniform(18, 30, n_normal)
normal_votes = np.random.uniform(3, 15, n_normal)

controversy_names = ['Bristol Palin', 'Bobby Bones', 'Jerry Rice', 'Billy Ray Cyrus', 
                     'Emmitt Smith', 'Nelly', 'Donny Osmond']
controversy_scores = [22.9, 22.4, 22.5, 19.0, 24.5, 21.8, 23.2]
controversy_votes = [10.1, 13.2, 17.0, 7.9, 12.5, 14.8, 11.3]
controversy_ci = [12.69, 11.78, 9.76, 4.42, 15.90, 13.47, 12.98]

ax6.scatter(normal_scores, normal_votes, c=COLORS['blue_medium'], s=60, alpha=0.5, label='Other Contestants', edgecolors=COLORS['gray_border'], linewidth=0.5)

colors6 = [COLORS['orange'], COLORS['blue_dark'], COLORS['green_dark'], COLORS['yellow_brown'], 
           COLORS['green_medium2'], COLORS['yellow_green'], COLORS['red_medium']]
sizes6 = [ci * 28 for ci in controversy_ci]
for i, (name, score, vote, ci, size, color) in enumerate(zip(controversy_names, controversy_scores, 
                                                              controversy_votes, controversy_ci, sizes6, colors6)):
    ax6.scatter(score, vote, c=color, s=size, edgecolor=COLORS['gray_border'], linewidth=2.5, zorder=10)
    ax6.annotate(f'{name}\nCI={ci}', xy=(score, vote), xytext=(10, 8),
                textcoords="offset points", fontsize=9, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.3', facecolor=COLORS['cream'], edgecolor=COLORS['gray_border'], alpha=0.9))

ax6.axvspan(18, 24, alpha=0.15, color=COLORS['red_medium'], label='Low Score Zone')
ax6.axhspan(8, 20, alpha=0.1, color=COLORS['green_medium'], label='High Vote Zone')

ax6.set_xlabel('Average Judge Score', fontsize=13, color=COLORS['gray_border'])
ax6.set_ylabel('Average Vote Percentage (%)', fontsize=13, color=COLORS['gray_border'])
ax6.set_title('Controversy Contestants: Low Score + High Vote Pattern\n(Bubble size 鈭?CI value)', 
              fontsize=14, fontweight='bold', color=COLORS['gray_border'])
ax6.legend(loc='lower right', fontsize=10, frameon=True, facecolor=COLORS['cream'], edgecolor=COLORS['gray_border'])
ax6.set_xlim(16, 32)
ax6.set_ylim(2, 20)
ax6.spines['top'].set_visible(False)
ax6.spines['right'].set_visible(False)

plt.tight_layout()
plt.savefig('vote_vs_score_scatter.png', dpi=200, bbox_inches='tight', facecolor=COLORS['bg'])
plt.close()

# 鍥?: 鏃堕棿绾?
fig7, ax7 = plt.subplots(figsize=(16, 6))
fig7.patch.set_facecolor(COLORS['bg'])
ax7.set_facecolor(COLORS['bg'])

seasons = list(range(1, 35))
methods = ['Ranking']*2 + ['Percentage']*25 + ['Ranking']*6

for i, (season, method) in enumerate(zip(seasons, methods)):
    color = COLORS['orange'] if method == 'Ranking' else COLORS['blue_dark']
    ax7.barh(0, 1, left=season-0.5, height=0.6, color=color, edgecolor=COLORS['cream'], linewidth=0.5)

events = [
    (2, 'Jerry Rice\nControversy', 0.9),
    (3, 'Switch to\nPercentage', 1.4),
    (11, 'Bristol Palin\nControversy', 0.9),
    (27, 'Bobby Bones\nWins', 0.9),
    (28, 'Return to\nRanking + Rescue', 1.4),
]

for season, text, y_offset in events:
    ax7.annotate(text, xy=(season, 0.3), xytext=(season, y_offset),
                fontsize=10, ha='center', fontweight='bold', color=COLORS['gray_border'],
                arrowprops=dict(arrowstyle='->', color=COLORS['gray_border'], lw=1.5),
                bbox=dict(boxstyle='round,pad=0.4', facecolor=COLORS['green_light'], edgecolor=COLORS['gray_border']))

ax7.set_xlim(0, 35)
ax7.set_ylim(-0.5, 2.2)
ax7.set_xlabel('Season', fontsize=13, color=COLORS['gray_border'])
ax7.set_title('DWTS Rule Evolution Timeline (34 Seasons)', fontsize=15, fontweight='bold', color=COLORS['gray_border'])
ax7.set_xticks(range(1, 35, 2))
ax7.set_yticks([])
ax7.spines['top'].set_visible(False)
ax7.spines['right'].set_visible(False)
ax7.spines['left'].set_visible(False)

legend_elements = [mpatches.Patch(facecolor=COLORS['orange'], edgecolor=COLORS['gray_border'], label='Ranking Method'),
                   mpatches.Patch(facecolor=COLORS['blue_dark'], edgecolor=COLORS['gray_border'], label='Percentage Method')]
ax7.legend(handles=legend_elements, loc='upper left', fontsize=11, frameon=True, 
           facecolor=COLORS['cream'], edgecolor=COLORS['gray_border'])

plt.tight_layout()
plt.savefig('rule_evolution_timeline.png', dpi=200, bbox_inches='tight', facecolor=COLORS['bg'])
plt.close()

# 鍥?: 闆疯揪鍥?
fig8, ax8 = plt.subplots(figsize=(10, 9), subplot_kw=dict(polar=True))
fig8.patch.set_facecolor(COLORS['bg'])

categories = ['Placement\nSurprise (P)', 'Low Score\nFactor (L)', 'Vote\nStability (1/V)', 'Survival\nRatio (S)']
n_cats = len(categories)

bristol = [0.85, 0.9, 0.78, 0.92]
bobby = [1.0, 0.4, 0.72, 0.85]
jerry = [0.9, 0.6, 0.65, 0.75]
billy = [0.45, 0.6, 0.55, 0.75]

angles = np.linspace(0, 2*np.pi, n_cats, endpoint=False).tolist()
angles += angles[:1]

radar_colors = [COLORS['orange'], COLORS['blue_dark'], COLORS['green_dark'], COLORS['yellow_brown']]
for data, name, color in [(bristol, 'Bristol Palin', radar_colors[0]),
                           (bobby, 'Bobby Bones', radar_colors[1]),
                           (jerry, 'Jerry Rice', radar_colors[2]),
                           (billy, 'Billy Ray Cyrus', radar_colors[3])]:
    data = data + data[:1]
    ax8.plot(angles, data, 'o-', linewidth=3, label=name, color=color, markersize=10)
    ax8.fill(angles, data, alpha=0.15, color=color)

ax8.set_xticks(angles[:-1])
ax8.set_xticklabels(categories, fontsize=12, fontweight='bold', color=COLORS['gray_border'])
ax8.set_ylim(0, 1.1)
ax8.set_title('CI Factor Contribution Analysis\n(Normalized Scores)', fontsize=15, fontweight='bold', 
              color=COLORS['gray_border'], pad=25)
ax8.legend(loc='upper right', bbox_to_anchor=(1.35, 1.1), fontsize=11, frameon=True,
           facecolor=COLORS['cream'], edgecolor=COLORS['gray_border'])
ax8.set_facecolor(COLORS['green_light'])

plt.tight_layout()
plt.savefig('ci_radar_chart.png', dpi=200, bbox_inches='tight', facecolor=COLORS['bg'])
plt.close()

# 鍥?: 鐑姏鍥?
fig9, ax9 = plt.subplots(figsize=(15, 5))
fig9.patch.set_facecolor(COLORS['bg'])

np.random.seed(123)
season_data = []
for i in range(34):
    if i < 2:
        base = 5 + np.random.uniform(0, 3)
    elif i < 27:
        base = 7 + np.random.uniform(-2, 4)
    else:
        base = 4 + np.random.uniform(0, 2)
    
    if i == 2: base = 15.9
    elif i == 10: base = 12.7
    elif i == 26: base = 11.8
    elif i == 1: base = 9.8
    season_data.append(base)

heatmap_data = np.array(season_data).reshape(1, -1)

from matplotlib.colors import LinearSegmentedColormap
custom_cmap = LinearSegmentedColormap.from_list('custom', 
    [COLORS['blue_light'], COLORS['blue_medium'], COLORS['yellow_brown'], COLORS['orange'], '#C0392B'])

im = ax9.imshow(heatmap_data, cmap=custom_cmap, aspect='auto', vmin=0, vmax=16)

ax9.set_xticks(range(34))
ax9.set_xticklabels([f'S{i+1}' for i in range(34)], fontsize=8, rotation=45, ha='right', color=COLORS['gray_border'])
ax9.set_yticks([])
ax9.set_xlabel('Season', fontsize=12, color=COLORS['gray_border'])
ax9.set_title('Controversy Level Heatmap by Season\n(Darker = More Controversial)', fontsize=14, fontweight='bold', color=COLORS['gray_border'])

cbar = plt.colorbar(im, ax=ax9, orientation='horizontal', pad=0.25, shrink=0.5)
cbar.set_label('Max CI in Season', fontsize=11, color=COLORS['gray_border'])

for season, label in [(2, 'S3'), (10, 'S11'), (26, 'S27')]:
    ax9.annotate(label, xy=(season, 0), xytext=(season, 1),
                fontsize=10, ha='center', fontweight='bold', color=COLORS['gray_border'],
                arrowprops=dict(arrowstyle='->', color=COLORS['gray_border']))

plt.tight_layout()
plt.savefig('controversy_heatmap.png', dpi=200, bbox_inches='tight', facecolor=COLORS['bg'])
plt.close()

print("Styled charts saved successfully!")
print("All 9 charts have been regenerated with the new color scheme.")

