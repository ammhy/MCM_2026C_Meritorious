# -*- coding: utf-8 -*-
"""鐢熸垚浜夎鎸囨暟鍙鍖栧浘琛?""

import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import numpy as np

# 璁剧疆涓枃瀛椾綋
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

# 鍥?: 鍥涗綅鎸囧畾閫夋墜CI瀵规瘮
fig1, ax1 = plt.subplots(figsize=(10, 6))

contestants = ['Bobby Bones\n(S27, 1st)', 'Billy Ray Cyrus\n(S4, 5th)', 'Bristol Palin\n(S11, 3rd)', 'Jerry Rice\n(S2, 2nd)']
ci_values = [4658.51, 2646.79, 2595.14, 2377.39]
colors = ['#3498db', '#f39c12', '#e74c3c', '#2ecc71']
low_scores = [2, 3, 5, 3]

bars = ax1.bar(contestants, ci_values, color=colors, edgecolor='black', linewidth=1.5)

# 娣诲姞鏁板€兼爣绛?
for bar, ci, ls in zip(bars, ci_values, low_scores):
    height = bar.get_height()
    ax1.annotate(f'CI = {ci}',
                xy=(bar.get_x() + bar.get_width() / 2, height),
                xytext=(0, 8),
                textcoords="offset points",
                ha='center', va='bottom', fontsize=12, fontweight='bold')
    ax1.annotate(f'{ls} low-score weeks',
                xy=(bar.get_x() + bar.get_width() / 2, height/2),
                xytext=(0, 0),
                textcoords="offset points",
                ha='center', va='center', fontsize=10, color='white', fontweight='bold')

ax1.set_ylabel('Controversy Index (CI)', fontsize=12)
ax1.set_title('Controversy Index of Four Designated Contestants', fontsize=14, fontweight='bold')
ax1.set_ylim(0, 5500)
ax1.spines['top'].set_visible(False)
ax1.spines['right'].set_visible(False)
ax1.grid(axis='y', linestyle='--', alpha=0.7)

plt.tight_layout()
plt.savefig('ci_comparison.png', dpi=150, bbox_inches='tight', facecolor='white')
plt.close()

# 鍥?: Top 10 浜夎閫夋墜姒滃崟
fig2, ax2 = plt.subplots(figsize=(12, 7))

top10_names = ['Bobby Bones* (S27)', 'Bill Engvall (S17)', 'Nelly (S29)',
               'Billy Ray Cyrus* (S4)', 'Bristol Palin* (S11)', 'Jerry Rice* (S2)',
               'Alyson Hannigan (S32)', 'Calvin Johnson Jr. (S23)', 'Alek Skarlatos (S21)', 'Melissa Rycroft (S8)']
top10_ci = [4658.51, 2710.75, 2675.60, 2646.79, 2595.14, 2377.39, 2175.94, 1841.31, 1838.88, 1833.48]
top10_methods = ['Ranking', 'Percentage', 'Ranking', 'Percentage', 'Percentage',
                 'Ranking', 'Ranking', 'Percentage', 'Percentage', 'Percentage']

colors2 = ['#3498db' if m == 'Percentage' else '#e74c3c' for m in top10_methods]
y_pos = np.arange(len(top10_names))

bars2 = ax2.barh(y_pos, top10_ci, color=colors2, edgecolor='black', linewidth=1)

# 娣诲姞鏁板€兼爣绛?
for i, (bar, ci) in enumerate(zip(bars2, top10_ci)):
    ax2.annotate(f'{ci:.0f}',
                xy=(ci + 50, bar.get_y() + bar.get_height()/2),
                va='center', fontsize=10, fontweight='bold')

ax2.set_yticks(y_pos)
ax2.set_yticklabels(top10_names, fontsize=10)
ax2.invert_yaxis()
ax2.set_xlabel('Controversy Index (CI)', fontsize=12)
ax2.set_title('Top 10 Most Controversial Contestants (34 Seasons)\n* = Designated contestant', fontsize=14, fontweight='bold')
ax2.set_xlim(0, 5500)
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_visible(False)
ax2.grid(axis='x', linestyle='--', alpha=0.7)

# 鍥句緥
from matplotlib.patches import Patch
legend_elements = [Patch(facecolor='#3498db', edgecolor='black', label='Percentage Method'),
                   Patch(facecolor='#e74c3c', edgecolor='black', label='Ranking Method')]
ax2.legend(handles=legend_elements, loc='lower right', fontsize=10)

plt.tight_layout()
plt.savefig('ci_top10.png', dpi=150, bbox_inches='tight', facecolor='white')
plt.close()

# 鍥?: 绂绘暎鍖栨崯澶辩ず鎰忓浘
fig3, (ax3a, ax3b) = plt.subplots(1, 2, figsize=(14, 6))

# 宸﹀浘: 鐧惧垎姣旀硶 - 杩炵画鍒嗗竷
players = ['A', 'B', 'C', 'D']
scores_pct = [42, 47, 36, 21]  # 鐧惧垎姣旀硶缁煎悎鍒?
colors3 = ['#3498db', '#2ecc71', '#f39c12', '#e74c3c']

bars3a = ax3a.bar(players, scores_pct, color=colors3, edgecolor='black', linewidth=1.5)
for bar, pct in zip(bars3a, scores_pct):
    ax3a.annotate(f'{pct}%',
                xy=(bar.get_x() + bar.get_width() / 2, pct),
                xytext=(0, 5),
                textcoords="offset points",
                ha='center', va='bottom', fontsize=14, fontweight='bold')

ax3a.set_ylabel('Combined Score (%)', fontsize=12)
ax3a.set_title('Percentage Method: Continuous Values', fontsize=13, fontweight='bold')
ax3a.set_ylim(0, 60)
ax3a.axhline(y=30, color='red', linestyle='--', label='Elimination threshold')
ax3a.spines['top'].set_visible(False)
ax3a.spines['right'].set_visible(False)
ax3a.annotate('D eliminated (21%)', xy=(3, 21), xytext=(2.5, 10),
             arrowprops=dict(arrowstyle='->', color='red'), fontsize=10, color='red')

# 鍙冲浘: 鎺掑悕娉?- 绂绘暎鍒嗗竷
rank_scores = [3, 3, 6, 8]  # 鎺掑悕娉曠患鍚堝垎

bars3b = ax3b.bar(players, rank_scores, color=colors3, edgecolor='black', linewidth=1.5)
for bar, rank in zip(bars3b, rank_scores):
    ax3b.annotate(f'{rank}',
                xy=(bar.get_x() + bar.get_width() / 2, rank),
                xytext=(0, 5),
                textcoords="offset points",
                ha='center', va='bottom', fontsize=14, fontweight='bold')

ax3b.set_ylabel('Combined Rank Score (lower = better)', fontsize=12)
ax3b.set_title('Ranking Method: Discrete Values', fontsize=13, fontweight='bold')
ax3b.set_ylim(0, 10)
ax3b.spines['top'].set_visible(False)
ax3b.spines['right'].set_visible(False)
ax3b.annotate('A = B (same rank!)\nInfo lost', xy=(0.5, 3), xytext=(1.2, 5),
             arrowprops=dict(arrowstyle='->', color='purple'), fontsize=10, color='purple')
ax3b.annotate('D eliminated', xy=(3, 8), xytext=(2.5, 9),
             arrowprops=dict(arrowstyle='->', color='red'), fontsize=10, color='red')

plt.suptitle('Discretization Loss: Percentage vs Ranking Method', fontsize=15, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('discretization_loss.png', dpi=150, bbox_inches='tight', facecolor='white')
plt.close()

print("Charts saved:")
print("  - ci_comparison.png")
print("  - ci_top10.png")
print("  - discretization_loss.png")

