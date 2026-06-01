# -*- coding: utf-8 -*-
"""鐢熸垚CI鍙傛暟鏁忔劅鎬у垎鏋愬浘"""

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
PURPLE = '#7B1FA2'

plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 14
plt.rcParams['axes.unicode_minus'] = False

# 鍩哄噯鍙傛暟 (鏈€浼樺寲缁撴灉)
alpha_base, beta_base, gamma_base, delta_base = 0.3, 0.3, 0.3, 0.05

# 鍥涗綅閫夋墜鐨勫熀纭€鏁版嵁
contestants = {
    'Bristol Palin': {'wl': 5, 's': 10, 'N': 12, 'p': 3, 'T': 10, 'V': 0.42},
    'Bobby Bones': {'wl': 2, 's': 9, 'N': 12, 'p': 1, 'T': 9, 'V': 0.35},
    'Jerry Rice': {'wl': 3, 's': 8, 'N': 10, 'p': 2, 'T': 8, 'V': 0.28},
    'Billy Ray Cyrus': {'wl': 3, 's': 8, 'N': 12, 'p': 5, 'T': 10, 'V': 0.45}
}

def calc_ci(wl, s, N, p, T, V, alpha, beta, gamma, delta):
    L = wl * (1 + wl / s)
    P = (N - p + 1) / p
    S = s / T
    ci = (L ** alpha) * (P ** beta) * np.exp(gamma * S) / (1 + delta * V)
    return ci

# 鍙傛暟鑼冨洿
param_range = np.linspace(0.1, 1.5, 15)
colors = [ORANGE, BLUE, GREEN, PURPLE]

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.patch.set_facecolor(BG)

params = [
    (r'$\alpha$ (Low Score Exponent)', 'alpha'),
    (r'$\beta$ (Placement Exponent)', 'beta'),
    (r'$\gamma$ (Survival Coefficient)', 'gamma'),
    (r'$\delta$ (Variance Penalty)', 'delta')
]

for idx, (param_name, param_key) in enumerate(params):
    ax = axes[idx // 2, idx % 2]
    ax.set_facecolor(BG)
    
    for i, (name, data) in enumerate(contestants.items()):
        ci_values = []
        for val in param_range:
            if param_key == 'alpha':
                ci = calc_ci(data['wl'], data['s'], data['N'], data['p'], 
                            data['T'], data['V'], val, beta_base, gamma_base, delta_base)
            elif param_key == 'beta':
                ci = calc_ci(data['wl'], data['s'], data['N'], data['p'],
                            data['T'], data['V'], alpha_base, val, gamma_base, delta_base)
            elif param_key == 'gamma':
                ci = calc_ci(data['wl'], data['s'], data['N'], data['p'],
                            data['T'], data['V'], alpha_base, beta_base, val, delta_base)
            else:  # delta
                ci = calc_ci(data['wl'], data['s'], data['N'], data['p'],
                            data['T'], data['V'], alpha_base, beta_base, gamma_base, val)
            ci_values.append(ci)
        
        ax.plot(param_range, ci_values, color=colors[i], linewidth=2.5, 
                label=name.split()[0], marker='o', markersize=4)
    
    # 鏍囪鍩哄噯鍊?
    if param_key == 'alpha':
        base_val = alpha_base
    elif param_key == 'beta':
        base_val = beta_base
    elif param_key == 'gamma':
        base_val = gamma_base
    else:
        base_val = delta_base
    
    ax.axvline(x=base_val, color='red', linestyle='--', linewidth=2, alpha=0.7)
    ax.text(base_val + 0.05, ax.get_ylim()[1] * 0.9, f'Base={base_val}', 
            color='red', fontsize=12, fontweight='bold')
    
    ax.set_xlabel(param_name, fontsize=14, fontweight='bold', color=BLACK)
    ax.set_ylabel('CI Value', fontsize=14, fontweight='bold', color=BLACK)
    ax.tick_params(colors=BLACK)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(True, linestyle='--', alpha=0.3)
    ax.legend(loc='best', fontsize=11, frameon=True)

plt.tight_layout()
plt.savefig('sensitivity_analysis.png', dpi=200, bbox_inches='tight', facecolor=BG)
plt.savefig('sensitivity_analysis.svg', 
            format='svg',  # 显式指定格式为svg（可选，但更稳妥）
            dpi=300,       # SVG是矢量图，dpi仅影响嵌入的位图（如有），可适当调高
            bbox_inches='tight', 
            facecolor=BG,
            transparent=False)  # 如需透明背景可设为True
plt.close()

print("Sensitivity analysis chart generated: sensitivity_analysis.png")

