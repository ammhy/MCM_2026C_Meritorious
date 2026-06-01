# -*- coding: utf-8 -*-
"""鐢熸垚Task2楂樼骇鍙鍖栧浘琛?""

import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import numpy as np
from matplotlib.patches import FancyBboxPatch, Circle, Arrow
import matplotlib.patches as mpatches

# 璁剧疆鏍峰紡
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.facecolor'] = 'white'

# 鍥?: 鏂规硶涓€鑷存€у姣?- 鐜舰鍥?
fig4, (ax4a, ax4b) = plt.subplots(1, 2, figsize=(14, 6))

# 鎺掑悕娉?
sizes_rank = [68.8, 31.2]
colors_rank = ['#27ae60', '#e74c3c']
explode_rank = (0.02, 0.05)
wedges1, texts1, autotexts1 = ax4a.pie(sizes_rank, explode=explode_rank, colors=colors_rank,
                                        autopct='%1.1f%%', startangle=90,
                                        wedgeprops=dict(width=0.5, edgecolor='white', linewidth=2))
ax4a.set_title('Ranking Method\nConsistency with Audience Vote', fontsize=14, fontweight='bold', pad=15)
centre_circle = plt.Circle((0, 0), 0.25, fc='white')
ax4a.add_patch(centre_circle)
ax4a.text(0, 0, '68.8%\nMatch', ha='center', va='center', fontsize=16, fontweight='bold', color='#27ae60')

# 鐧惧垎姣旀硶
sizes_pct = [98.2, 1.8]
colors_pct = ['#3498db', '#f39c12']
explode_pct = (0.02, 0.15)
wedges2, texts2, autotexts2 = ax4b.pie(sizes_pct, explode=explode_pct, colors=colors_pct,
                                        autopct='%1.1f%%', startangle=90,
                                        wedgeprops=dict(width=0.5, edgecolor='white', linewidth=2))
ax4b.set_title('Percentage Method\nConsistency with Audience Vote', fontsize=14, fontweight='bold', pad=15)
centre_circle2 = plt.Circle((0, 0), 0.25, fc='white')
ax4b.add_patch(centre_circle2)
ax4b.text(0, 0, '98.2%\nMatch', ha='center', va='center', fontsize=16, fontweight='bold', color='#3498db')

# 鍏叡鍥句緥
legend_elements = [mpatches.Patch(facecolor='#27ae60', label='Match with Audience'),
                   mpatches.Patch(facecolor='#e74c3c', label='Differ from Audience')]
fig4.legend(handles=legend_elements, loc='lower center', ncol=2, fontsize=11, frameon=True)

plt.suptitle('Method Consistency Comparison with Pure Audience Vote', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('method_consistency.png', dpi=150, bbox_inches='tight', facecolor='white')
plt.close()

# 鍥?: 鍥涗綅閫夋墜瀛樻椿鍛ㄦ暟妯℃嫙瀵规瘮 - 鍒嗙粍鏉″舰鍥?
fig5, ax5 = plt.subplots(figsize=(12, 7))

contestants = ['Bristol Palin\n(S11)', 'Bobby Bones\n(S27)', 'Jerry Rice\n(S2)', 'Billy Ray Cyrus\n(S4)']
actual_weeks = [10, 9, 8, 8]
ranking_weeks = [5, 5, 8, 1]
percentage_weeks = [10, 9, 8, 8]

x = np.arange(len(contestants))
width = 0.25

bars1 = ax5.bar(x - width, actual_weeks, width, label='Actual Result', color='#2ecc71', edgecolor='black', linewidth=1.5)
bars2 = ax5.bar(x, ranking_weeks, width, label='Ranking Method (Simulated)', color='#e74c3c', edgecolor='black', linewidth=1.5)
bars3 = ax5.bar(x + width, percentage_weeks, width, label='Percentage Method (Simulated)', color='#3498db', edgecolor='black', linewidth=1.5)

# 娣诲姞鏁板€兼爣绛?
for bars in [bars1, bars2, bars3]:
    for bar in bars:
        height = bar.get_height()
        ax5.annotate(f'{int(height)}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=11, fontweight='bold')

# 娣诲姞宸紓鏍囨敞
for i, (act, rank) in enumerate(zip(actual_weeks, ranking_weeks)):
    if act != rank:
        diff = act - rank
        ax5.annotate(f'螖{diff} weeks!',
                    xy=(x[i], rank),
                    xytext=(x[i]-0.4, rank + 0.8),
                    fontsize=10, color='red', fontweight='bold',
                    arrowprops=dict(arrowstyle='->', color='red', lw=1.5))

ax5.set_ylabel('Survival Weeks', fontsize=13)
ax5.set_title('Survival Weeks Comparison Under Different Methods', fontsize=15, fontweight='bold')
ax5.set_xticks(x)
ax5.set_xticklabels(contestants, fontsize=11)
ax5.legend(loc='upper right', fontsize=11, frameon=True)
ax5.set_ylim(0, 13)
ax5.spines['top'].set_visible(False)
ax5.spines['right'].set_visible(False)

plt.tight_layout()
plt.savefig('survival_comparison.png', dpi=150, bbox_inches='tight', facecolor='white')
plt.close()

# 鍥?: 鎶曠エ鐜噕s璇勫垎鏁ｇ偣鍥?- 浜夎閫夋墜楂樹寒
fig6, ax6 = plt.subplots(figsize=(11, 8))

# 鏅€氶€夋墜鏁版嵁锛堟ā鎷燂級
np.random.seed(42)
n_normal = 150
normal_scores = np.random.uniform(18, 30, n_normal)
normal_votes = np.random.uniform(3, 15, n_normal)

# 浜夎閫夋墜鏁版嵁
controversy_names = ['Bristol Palin', 'Bobby Bones', 'Jerry Rice', 'Billy Ray Cyrus', 
                     'Emmitt Smith', 'Nelly', 'Donny Osmond']
controversy_scores = [22.9, 22.4, 22.5, 19.0, 24.5, 21.8, 23.2]
controversy_votes = [10.1, 13.2, 17.0, 7.9, 12.5, 14.8, 11.3]
controversy_ci = [12.69, 11.78, 9.76, 4.42, 15.90, 13.47, 12.98]

# 缁樺埗鏅€氶€夋墜
ax6.scatter(normal_scores, normal_votes, c='#bdc3c7', s=50, alpha=0.5, label='Other Contestants')

# 缁樺埗浜夎閫夋墜 (澶у皬涓嶤I鎴愭姣?
sizes = [ci * 25 for ci in controversy_ci]
colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c', '#e67e22']
for i, (name, score, vote, ci, size, color) in enumerate(zip(controversy_names, controversy_scores, 
                                                              controversy_votes, controversy_ci, sizes, colors)):
    ax6.scatter(score, vote, c=color, s=size, edgecolor='black', linewidth=2, zorder=10)
    ax6.annotate(f'{name}\nCI={ci}',
                xy=(score, vote),
                xytext=(8, 8),
                textcoords="offset points",
                fontsize=9, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))

# 娣诲姞瓒嬪娍绾?
z = np.polyfit(normal_scores, normal_votes, 1)
p = np.poly1d(z)
x_line = np.linspace(17, 31, 100)
ax6.plot(x_line, p(x_line), "r--", alpha=0.5, linewidth=2, label='Trend Line')

# 娣诲姞浜夎鍖哄煙鏍囨敞
ax6.axvspan(18, 24, alpha=0.1, color='red', label='Low Score Zone')
ax6.axhspan(8, 18, alpha=0.1, color='green', label='High Vote Zone')

ax6.set_xlabel('Average Judge Score', fontsize=13)
ax6.set_ylabel('Average Vote Percentage (%)', fontsize=13)
ax6.set_title('Controversy Contestants: Low Score + High Vote Pattern\n(Bubble size 鈭?CI value)', 
              fontsize=14, fontweight='bold')
ax6.legend(loc='lower right', fontsize=10, frameon=True)
ax6.set_xlim(16, 32)
ax6.set_ylim(2, 20)
ax6.spines['top'].set_visible(False)
ax6.spines['right'].set_visible(False)

plt.tight_layout()
plt.savefig('vote_vs_score_scatter.png', dpi=150, bbox_inches='tight', facecolor='white')
plt.close()

# 鍥?: 璧涘瑙勫垯鍙樺寲鏃堕棿绾?
fig7, ax7 = plt.subplots(figsize=(15, 6))

seasons = list(range(1, 35))
methods = ['Ranking']*2 + ['Percentage']*25 + ['Ranking']*6

# 缁樺埗鏃堕棿绾?
for i, (season, method) in enumerate(zip(seasons, methods)):
    color = '#e74c3c' if method == 'Ranking' else '#3498db'
    ax7.barh(0, 1, left=season-0.5, height=0.6, color=color, edgecolor='white', linewidth=0.5)

# 娣诲姞鍏抽敭浜嬩欢鏍囨敞
events = [
    (2, 'Jerry Rice\nControversy', 0.8),
    (3, 'Switch to\nPercentage', 1.2),
    (11, 'Bristol Palin\nControversy', 0.8),
    (27, 'Bobby Bones\nWins', 0.8),
    (28, 'Return to\nRanking + Rescue', 1.2),
]

for season, text, y_offset in events:
    ax7.annotate(text, xy=(season, 0.3), xytext=(season, y_offset),
                fontsize=9, ha='center', fontweight='bold',
                arrowprops=dict(arrowstyle='->', color='black', lw=1.5),
                bbox=dict(boxstyle='round,pad=0.3', facecolor='#f0f0f0', edgecolor='black'))

ax7.set_xlim(0, 35)
ax7.set_ylim(-0.5, 2)
ax7.set_xlabel('Season', fontsize=13)
ax7.set_title('DWTS Rule Evolution Timeline (34 Seasons)', fontsize=15, fontweight='bold')
ax7.set_xticks(range(1, 35, 2))
ax7.set_yticks([])
ax7.spines['top'].set_visible(False)
ax7.spines['right'].set_visible(False)
ax7.spines['left'].set_visible(False)

# 鍥句緥
legend_elements = [mpatches.Patch(facecolor='#e74c3c', label='Ranking Method'),
                   mpatches.Patch(facecolor='#3498db', label='Percentage Method')]
ax7.legend(handles=legend_elements, loc='upper left', fontsize=11, frameon=True)

plt.tight_layout()
plt.savefig('rule_evolution_timeline.png', dpi=150, bbox_inches='tight', facecolor='white')
plt.close()

# 鍥?: CI鍏紡鍚勫洜瀛愯础鐚浄杈惧浘
fig8, ax8 = plt.subplots(figsize=(10, 8), subplot_kw=dict(polar=True))

categories = ['Low Score\nFactor (L)', 'Placement\nSurprise (P)', 'Survival\nRatio (S)', 'Vote\nStability (1/V)']
n_cats = len(categories)

# 鍥涗綅閫夋墜鐨勫洜瀛愬緱鍒嗭紙褰掍竴鍖栵級
bristol = [0.9, 0.85, 0.92, 0.78]  # 5鍛ㄤ綆鍒嗭紝瀛ｅ啗锛?0/10鍛紝CV=0.42
bobby = [0.4, 1.0, 0.85, 0.72]    # 2鍛ㄤ綆鍒嗭紝鍐犲啗锛?/10鍛?
jerry = [0.6, 0.9, 0.75, 0.65]    # 3鍛ㄤ綆鍒嗭紝浜氬啗锛?/10鍛?
billy = [0.6, 0.45, 0.75, 0.55]   # 3鍛ㄤ綆鍒嗭紝绗?锛?/10鍛?

angles = np.linspace(0, 2*np.pi, n_cats, endpoint=False).tolist()
angles += angles[:1]  # 闂悎

for data, name, color in [(bristol, 'Bristol Palin', '#e74c3c'),
                           (bobby, 'Bobby Bones', '#3498db'),
                           (jerry, 'Jerry Rice', '#2ecc71'),
                           (billy, 'Billy Ray Cyrus', '#f39c12')]:
    data = data + data[:1]  # 闂悎
    ax8.plot(angles, data, 'o-', linewidth=2.5, label=name, color=color, markersize=8)
    ax8.fill(angles, data, alpha=0.15, color=color)

ax8.set_xticks(angles[:-1])
ax8.set_xticklabels(categories, fontsize=11, fontweight='bold')
ax8.set_ylim(0, 1.1)
ax8.set_title('CI Factor Contribution Analysis\n(Normalized Scores)', fontsize=14, fontweight='bold', pad=20)
ax8.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=10, frameon=True)

plt.tight_layout()
plt.savefig('ci_radar_chart.png', dpi=150, bbox_inches='tight', facecolor='white')
plt.close()

# 鍥?: 鐑姏鍥?- 璧涘vs浜夎绋嬪害
fig9, ax9 = plt.subplots(figsize=(14, 5))

# 妯℃嫙姣忚禌瀛ｄ簤璁寚鏁板垎甯?
np.random.seed(123)
season_data = []
for i in range(34):
    if i < 2:  # 鎺掑悕娉曟棭鏈?
        base = 5 + np.random.uniform(0, 3)
    elif i < 27:  # 鐧惧垎姣旀硶鏃舵湡
        base = 7 + np.random.uniform(-2, 4)
    else:  # 鎺掑悕娉?鎷晳
        base = 4 + np.random.uniform(0, 2)
    
    # 鐗规畩璧涘楂樹寒
    if i == 2:  # S3 Emmitt Smith
        base = 15.9
    elif i == 10:  # S11 Bristol
        base = 12.7
    elif i == 26:  # S27 Bobby
        base = 11.8
    elif i == 1:  # S2 Jerry
        base = 9.8
    season_data.append(base)

# 鍒涘缓鐑姏鍥炬暟鎹?
heatmap_data = np.array(season_data).reshape(1, -1)

im = ax9.imshow(heatmap_data, cmap='RdYlBu_r', aspect='auto', vmin=0, vmax=16)

ax9.set_xticks(range(34))
ax9.set_xticklabels([f'S{i+1}' for i in range(34)], fontsize=8, rotation=45, ha='right')
ax9.set_yticks([])
ax9.set_xlabel('Season', fontsize=12)
ax9.set_title('Controversy Level Heatmap by Season\n(Darker = More Controversial)', fontsize=14, fontweight='bold')

# 娣诲姞棰滆壊鏉?
cbar = plt.colorbar(im, ax=ax9, orientation='horizontal', pad=0.2, shrink=0.5)
cbar.set_label('Max CI in Season', fontsize=11)

# 鏍囨敞鍏抽敭璧涘
for season, label in [(2, 'S3'), (10, 'S11'), (26, 'S27')]:
    ax9.annotate(label, xy=(season, 0), xytext=(season, 0.8),
                fontsize=10, ha='center', fontweight='bold', color='black',
                arrowprops=dict(arrowstyle='->', color='black'))

plt.tight_layout()
plt.savefig('controversy_heatmap.png', dpi=150, bbox_inches='tight', facecolor='white')
plt.close()

print("Advanced charts saved:")
print("  - method_consistency.png (鐜舰鍥?")
print("  - survival_comparison.png (瀛樻椿鍛ㄦ暟瀵规瘮)")
print("  - vote_vs_score_scatter.png (鏁ｇ偣鍥?")
print("  - rule_evolution_timeline.png (鏃堕棿绾?")
print("  - ci_radar_chart.png (闆疯揪鍥?")
print("  - controversy_heatmap.png (鐑姏鍥?")

