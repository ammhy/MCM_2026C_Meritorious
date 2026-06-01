# -*- coding: utf-8 -*-
"""鐢熸垚鏁ｇ偣鍥?- 鐧藉簳銆侀ケ鍜岄鑹?""

import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import numpy as np
import matplotlib.patheffects as pe

# 閰嶈壊 - 楗卞拰
BG = 'white'
BLACK = '#000000'
BLUE = '#1565C0'
ORANGE = '#E65100'
GREEN = '#2E7D32'
GOLD = '#F9A825'
RED = '#C62828'

plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 16
plt.rcParams['axes.unicode_minus'] = False

fig, ax = plt.subplots(figsize=(14, 10))
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)

# 鏅€氶€夋墜鑳屾櫙鐐?
np.random.seed(42)
n_normal = 120
normal_scores = np.random.uniform(20, 28, n_normal)
normal_votes = np.random.uniform(4, 12, n_normal)
ax.scatter(normal_scores, normal_votes, c='#BDBDBD', s=80, alpha=0.6, 
           edgecolors='#757575', linewidth=1, label='Other Contestants', zorder=2)

# 浜夎閫夋墜鏁版嵁 - 鏇存柊涓烘渶鏂癈I鍙傛暟浼樺寲缁撴灉
controversy_names = ['Bobby Bones', 'Billy Ray Cyrus', 'Bristol Palin', 'Jerry Rice']
controversy_scores = [22.4, 19.0, 22.9, 22.5]
controversy_votes = [13.2, 7.9, 10.1, 17.0]
controversy_ci = [4658.51, 2646.79, 2595.14, 2377.39]  # 鏂癈I鍊?
colors = [BLUE, GOLD, ORANGE, GREEN]

# 缁樺埗浜夎閫夋墜 - CI鍊艰緝澶э紝璋冩暣缂╂斁绯绘暟
sizes = [ci / 10 for ci in controversy_ci]  # 浠?50鏀逛负/10
for i, (name, score, vote, ci, size, color) in enumerate(zip(
        controversy_names, controversy_scores, controversy_votes, controversy_ci, sizes, colors)):
    ax.scatter(score, vote, c=color, s=size, edgecolor=BLACK, linewidth=3, zorder=10)
    # 鏍囨敞鍚嶅瓧鍜孋I
    offset_y = 1.2 if i != 2 else 1.5
    ax.annotate(f'{name}\nCI={ci}', xy=(score, vote), xytext=(score + 0.8, vote + offset_y),
                fontsize=14, fontweight='bold', color=BLACK,
                bbox=dict(boxstyle='round,pad=0.4', facecolor='white', edgecolor=color, linewidth=2.5),
                arrowprops=dict(arrowstyle='->', color=color, lw=2))

# 鏍囪鍖哄煙
ax.axvspan(18, 23, alpha=0.12, color=RED, label='Low Score Zone (<23)')
ax.axhspan(10, 20, alpha=0.08, color=GREEN, label='High Vote Zone (>10%)')

# 鍖哄煙鏍囩
ax.text(19, 18.5, 'LOW SCORE\n+ HIGH VOTE\n(Controversial)', fontsize=14, fontweight='bold', 
        color=RED, alpha=0.8, ha='center')

ax.set_xlabel('Average Judge Score', fontsize=20, fontweight='bold', color=BLACK)
ax.set_ylabel('Average Vote Percentage (%)', fontsize=20, fontweight='bold', color=BLACK)
ax.set_xlim(17, 30)
ax.set_ylim(3, 20)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['bottom'].set_linewidth(2)
ax.spines['left'].set_linewidth(2)
ax.tick_params(labelsize=14, width=2, length=6, colors=BLACK)
ax.grid(True, linestyle='--', alpha=0.3, color='gray')

# 鍥句緥
ax.legend(loc='lower right', fontsize=14, frameon=True, facecolor='white', edgecolor=BLACK)

# 姘旀场澶у皬璇存槑
ax.text(28.5, 5, 'Bubble size = CI value', fontsize=12, style='italic', color=BLACK, ha='right')

plt.tight_layout()
plt.savefig('vote_vs_score_scatter.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.close()

print("Scatter chart generated: vote_vs_score_scatter.png")

