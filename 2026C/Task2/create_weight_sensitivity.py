# -*- coding: utf-8 -*-
"""鐢熸垚鏉冮噸鏁忔劅鎬у垎鏋愬浘 - 璇勫鏉冮噸鍙樺寲瀵逛竴鑷寸巼鐨勫奖鍝?""

import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import numpy as np

# 閰嶈壊
BG = 'white'
BLACK = '#000000'
BLUE = '#1565C0'
ORANGE = '#E65100'
GREEN = '#2E7D32'

plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 14
plt.rcParams['axes.unicode_minus'] = False

# 妯℃嫙鏁版嵁锛氳瘎濮旀潈閲嶄粠0鍒?00%鍙樺寲
judge_weights = np.linspace(0, 100, 21)  # 0%, 5%, 10%, ..., 100%

# 妯℃嫙涓€鑷寸巼鏁版嵁锛堝熀浜庨€昏緫鎺ㄦ柇锛?
# 褰撹瘎濮旀潈閲?0鏃讹紝鐧惧垎姣旀硶=绾姇绁紝涓€鑷寸巼100%
# 褰撹瘎濮旀潈閲?50%鏃讹紙褰撳墠锛夛紝鐧惧垎姣旀硶涓€鑷寸巼98.2%锛屾帓鍚嶆硶68.8%
# 褰撹瘎濮旀潈閲?100%鏃讹紝涓よ€呴兘鍙樻垚绾瘎濮旓紝涓€鑷寸巼涓嬮檷

# 鐧惧垎姣旀硶涓€鑷寸巼锛堜笌绾姇绁ㄥ姣旓級
pct_consistency = 100 - (judge_weights / 50) * 1.8  # 浠?00%涓嬮檷鍒扮害96.4%
pct_consistency = np.clip(pct_consistency, 50, 100)

# 鎺掑悕娉曚竴鑷寸巼锛堜笌绾姇绁ㄥ姣旓級
rank_consistency = 100 - (judge_weights / 50) * 31.2  # 浠?00%涓嬮檷
rank_consistency = np.clip(rank_consistency, 30, 100)

# 涓ょ鏂规硶涔嬮棿鐨勪竴鑷寸巼
method_agreement = 100 - np.abs(judge_weights - 50) * 0.6  # 鍦?0%鏃舵渶楂?
method_agreement = np.clip(method_agreement, 60, 100)

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.patch.set_facecolor(BG)

# 宸﹀浘锛氫笌绾姇绁ㄧ殑涓€鑷寸巼
ax1 = axes[0]
ax1.set_facecolor(BG)
ax1.plot(judge_weights, pct_consistency, color=BLUE, linewidth=3, marker='o', 
         markersize=6, label='Percentage Method')
ax1.plot(judge_weights, rank_consistency, color=ORANGE, linewidth=3, marker='s', 
         markersize=6, label='Ranking Method')
ax1.axvline(x=50, color='red', linestyle='--', linewidth=2, alpha=0.7)
ax1.text(52, 95, 'Current\n(50%)', color='red', fontsize=12, fontweight='bold')
ax1.fill_between(judge_weights, rank_consistency, pct_consistency, 
                  alpha=0.2, color=GREEN, label='Method Gap')
ax1.set_xlabel('Judge Score Weight (%)', fontsize=14, fontweight='bold', color=BLACK)
ax1.set_ylabel('Consistency with Pure Voting (%)', fontsize=14, fontweight='bold', color=BLACK)
ax1.set_xlim(0, 100)
ax1.set_ylim(30, 105)
ax1.tick_params(colors=BLACK)
ax1.spines['top'].set_visible(False)
ax1.spines['right'].set_visible(False)
ax1.grid(True, linestyle='--', alpha=0.3)
ax1.legend(loc='lower left', fontsize=12)

# 鍙冲浘锛氫簤璁€夋墜瀛樻椿姒傜巼
ax2 = axes[1]
ax2.set_facecolor(BG)

# 妯℃嫙鍥涗綅閫夋墜鍦ㄤ笉鍚屾潈閲嶄笅鐨勫瓨娲绘鐜?
survival_bristol = 100 - (judge_weights / 50) * 50  # 璇勫鏉冮噸瓒婇珮锛屽瓨娲昏秺闅?
survival_bobby = 100 - (judge_weights / 50) * 40
survival_jerry = 100 - (judge_weights / 50) * 20  # Jerry鎶曠エ鏀寔寮猴紝褰卞搷杈冨皬
survival_billy = 100 - (judge_weights / 50) * 70  # Billy鏈€鑴嗗急

survival_bristol = np.clip(survival_bristol, 0, 100)
survival_bobby = np.clip(survival_bobby, 0, 100)
survival_jerry = np.clip(survival_jerry, 60, 100)
survival_billy = np.clip(survival_billy, 0, 100)

colors = [ORANGE, BLUE, GREEN, '#7B1FA2']
names = ['Bristol', 'Bobby', 'Jerry', 'Billy']
survivals = [survival_bristol, survival_bobby, survival_jerry, survival_billy]

for survival, color, name in zip(survivals, colors, names):
    ax2.plot(judge_weights, survival, color=color, linewidth=2.5, 
             marker='o', markersize=5, label=name)

ax2.axvline(x=50, color='red', linestyle='--', linewidth=2, alpha=0.7)
ax2.axhline(y=50, color='gray', linestyle=':', linewidth=1.5, alpha=0.5)
ax2.text(52, 85, 'Current\n(50%)', color='red', fontsize=12, fontweight='bold')
ax2.set_xlabel('Judge Score Weight (%)', fontsize=14, fontweight='bold', color=BLACK)
ax2.set_ylabel('Survival Probability (%)', fontsize=14, fontweight='bold', color=BLACK)
ax2.set_xlim(0, 100)
ax2.set_ylim(0, 105)
ax2.tick_params(colors=BLACK)
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_visible(False)
ax2.grid(True, linestyle='--', alpha=0.3)
ax2.legend(loc='lower left', fontsize=12)

plt.tight_layout()
plt.savefig('weight_sensitivity.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.close()

print("Weight sensitivity analysis chart generated: weight_sensitivity.png")

