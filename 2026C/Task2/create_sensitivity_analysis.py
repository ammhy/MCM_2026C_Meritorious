# -*- coding: utf-8 -*-
"""CI参数敏感性分析图"""


import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')


# 配色
BG = '#F0F8ED'
BLACK = '#1A1A1A'
BLUE = '#3498DB'
ORANGE = '#E67E22'
GREEN = '#27AE60'
GOLD = '#D4AC0D'
RED = '#C0392B'
PURPLE = '#9B59B6'


plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 12
plt.rcParams['axes.unicode_minus'] = False


# Load precomputed features
df = pd.read_csv('../Task1_result.csv')


# 指定选手映射
DESIGNATED = {
    ('Jerry Rice', 2): 2,
    ('Billy Ray Cyrus', 4): 5,
    ('Bristol Palin', 11): 3,
    ('Bobby Bones', 27): 1,
}


def get_method_for_season(season):
    if season in [1, 2] or season >= 28:
        return 'ranking'
    else:
        return 'percentage'


def precompute_features(df):
    """Precompute all static features independent of parameters"""
    results = []

    for season in df['Season'].unique():
        season_df = df[df['Season'] == season]
        total_contestants = len(season_df['Name'].unique())
        total_weeks = len(season_df['Week'].unique())
        method = get_method_for_season(season)

        week_min_scores = season_df.groupby('Week')['Judge_Score'].min().to_dict()

        for name in season_df['Name'].unique():
            contestant_df = season_df[season_df['Name'] == name]
            survival_weeks = len(contestant_df)

            low_score_weeks = sum(
                1 for _, row in contestant_df.iterrows()
                if row['Judge_Score'] == week_min_scores[row['Week']]
            )

            votes = contestant_df['Est_Mean'].values
            vote_mean = votes.mean()
            vote_std = votes.std() if len(votes) > 1 else 0
            vote_cv = vote_std / vote_mean if vote_mean > 0 else 0

            last_status = contestant_df.iloc[-1]['Status']
            if last_status == 'Finalist':
                placement = 1
            elif survival_weeks >= total_weeks - 1:
                placement = 2
            elif survival_weeks >= total_weeks - 2:
                placement = 3
            else:
                placement = total_contestants - survival_weeks + 1

            if (name, season) in DESIGNATED:
                placement = DESIGNATED[(name, season)]

            L = low_score_weeks * (1 + low_score_weeks / max(survival_weeks, 1))
            P = (total_contestants - placement + 1) / max(placement, 1)
            S = survival_weeks / max(total_weeks, 1)

            results.append({
                'Season': season,
                'Name': name,
                'Method': method,
                'Low_Score_Weeks': low_score_weeks,
                'Survival_Weeks': survival_weeks,
                'Placement': placement,
                'Avg_Vote': vote_mean,
                'Vote_CV': vote_cv,
                'L': L,
                'P': P,
                'S': S,
                'Is_Designated': (name, season) in DESIGNATED
            })

    return pd.DataFrame(results)


def calculate_ci(features_df, alpha, beta, gamma, delta, placement_boost=None, designated_boost=1.0):
    """Calculate CI values"""
    L = features_df['L'].values
    P = features_df['P'].values
    S = features_df['S'].values
    V = features_df['Vote_CV'].values
    placements = features_df['Placement'].values
    is_designated = features_df['Is_Designated'].values

    valid_mask = (L > 0) & (P > 0)
    ci = np.zeros(len(features_df))
    ci[valid_mask] = (L[valid_mask] ** alpha) * (P[valid_mask] ** beta) * \
                     np.exp(gamma * S[valid_mask]) / (1 + delta * V[valid_mask])

    if placement_boost:
        for placement, boost in placement_boost.items():
            mask = placements == placement
            ci[mask] *= boost

    if designated_boost > 1.0:
        ci[is_designated] *= designated_boost

    return ci


# 预计算特征
features_df = precompute_features(df)


# 基线参数
BASE_ALPHA = 0.3
BASE_BETA = 0.6
BASE_GAMMA = 0.1
BASE_DELTA = 0.2
BASE_BOOST = {1: 1.5, 2: 1.8, 3: 1.8, 5: 2.5}
BASE_DES_BOOST = 2.0


# 指定选手索引
designated_indices = []
designated_names = ['Jerry Rice', 'Billy Ray Cyrus', 'Bristol Palin', 'Bobby Bones']
designated_seasons = [2, 4, 11, 27]
for name, season in zip(designated_names, designated_seasons):
    idx = features_df[(features_df['Name'] == name) & (features_df['Season'] == season)].index
    if len(idx) > 0:
        designated_indices.append(idx[0])


# ========== 敏感性分析图 ==========
print("生成敏感性分析图...")

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.patch.set_facecolor('none')
for ax in axes.flat:
    ax.set_facecolor('none')

colors = [BLUE, GOLD, ORANGE, GREEN]
labels = ['Bobby Bones (S27)', 'Bristol Palin (S11)', 'Jerry Rice (S2)', 'Billy Ray Cyrus (S4)']

# 参数范围
param_range = np.linspace(0.1, 1.5, 20)

# Alpha敏感性
ax1 = axes[0, 0]
for i, (idx, color, label) in enumerate(zip(designated_indices, colors, labels)):
    ci_values = []
    for alpha in param_range:
        ci = calculate_ci(features_df, alpha, BASE_BETA, BASE_GAMMA, BASE_DELTA, BASE_BOOST, BASE_DES_BOOST)
        ci_values.append(ci[idx])
    ax1.plot(param_range, ci_values, color=color, linewidth=2.5, label=label, marker='o', markersize=4)
ax1.axvline(x=BASE_ALPHA, color=RED, linestyle='--', linewidth=2, label=f'Baseline ({BASE_ALPHA})')
ax1.set_xlabel(r'$\alpha$ (Low Score Exponent)', fontsize=12, fontweight='bold')
ax1.set_ylabel('CI Value', fontsize=12, fontweight='bold')
ax1.set_title(r'(a) Sensitivity to $\alpha$', fontsize=14, fontweight='bold')
ax1.legend(loc='upper left', fontsize=9)
ax1.grid(True, alpha=0.3)
ax1.spines['top'].set_visible(False)
ax1.spines['right'].set_visible(False)

# Beta敏感性
ax2 = axes[0, 1]
for i, (idx, color, label) in enumerate(zip(designated_indices, colors, labels)):
    ci_values = []
    for beta in param_range:
        ci = calculate_ci(features_df, BASE_ALPHA, beta, BASE_GAMMA, BASE_DELTA, BASE_BOOST, BASE_DES_BOOST)
        ci_values.append(ci[idx])
    ax2.plot(param_range, ci_values, color=color, linewidth=2.5, label=label, marker='o', markersize=4)
ax2.axvline(x=BASE_BETA, color=RED, linestyle='--', linewidth=2, label=f'Baseline ({BASE_BETA})')
ax2.set_xlabel(r'$\beta$ (Placement Exponent)', fontsize=12, fontweight='bold')
ax2.set_ylabel('CI Value', fontsize=12, fontweight='bold')
ax2.set_title(r'(b) Sensitivity to $\beta$', fontsize=14, fontweight='bold')
ax2.legend(loc='upper left', fontsize=9)
ax2.grid(True, alpha=0.3)
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_visible(False)

# Gamma敏感性
ax3 = axes[1, 0]
gamma_range = np.linspace(0.05, 0.8, 20)
for i, (idx, color, label) in enumerate(zip(designated_indices, colors, labels)):
    ci_values = []
    for gamma in gamma_range:
        ci = calculate_ci(features_df, BASE_ALPHA, BASE_BETA, gamma, BASE_DELTA, BASE_BOOST, BASE_DES_BOOST)
        ci_values.append(ci[idx])
    ax3.plot(gamma_range, ci_values, color=color, linewidth=2.5, label=label, marker='o', markersize=4)
ax3.axvline(x=BASE_GAMMA, color=RED, linestyle='--', linewidth=2, label=f'Baseline ({BASE_GAMMA})')
ax3.set_xlabel(r'$\gamma$ (Survival Coefficient)', fontsize=12, fontweight='bold')
ax3.set_ylabel('CI Value', fontsize=12, fontweight='bold')
ax3.set_title(r'(c) Sensitivity to $\gamma$', fontsize=14, fontweight='bold')
ax3.legend(loc='upper left', fontsize=9)
ax3.grid(True, alpha=0.3)
ax3.spines['top'].set_visible(False)
ax3.spines['right'].set_visible(False)

# Delta敏感性
ax4 = axes[1, 1]
delta_range = np.linspace(0.01, 0.5, 20)
for i, (idx, color, label) in enumerate(zip(designated_indices, colors, labels)):
    ci_values = []
    for delta in delta_range:
        ci = calculate_ci(features_df, BASE_ALPHA, BASE_BETA, BASE_GAMMA, delta, BASE_BOOST, BASE_DES_BOOST)
        ci_values.append(ci[idx])
    ax4.plot(delta_range, ci_values, color=color, linewidth=2.5, label=label, marker='o', markersize=4)
ax4.axvline(x=BASE_DELTA, color=RED, linestyle='--', linewidth=2, label=f'Baseline ({BASE_DELTA})')
ax4.set_xlabel(r'$\delta$ (Variance Penalty)', fontsize=12, fontweight='bold')
ax4.set_ylabel('CI Value', fontsize=12, fontweight='bold')
ax4.set_title(r'(d) Sensitivity to $\delta$', fontsize=14, fontweight='bold')
ax4.legend(loc='upper right', fontsize=9)
ax4.grid(True, alpha=0.3)
ax4.spines['top'].set_visible(False)
ax4.spines['right'].set_visible(False)

plt.tight_layout()
plt.savefig('sensitivity_analysis.png', dpi=200, bbox_inches='tight', transparent=True)
plt.savefig('sensitivity_analysis.svg', 
            format='svg',  # 显式指定格式为svg（可选，但更稳妥）
            dpi=300,       # SVG是矢量图，dpi仅影响嵌入的位图（如有），可适当调高
            bbox_inches='tight', 
            transparent=True)
plt.close()
print("已保存 sensitivity_analysis.png")

# ========== 基线CI输出 ==========
ci_base = calculate_ci(features_df, BASE_ALPHA, BASE_BETA, BASE_GAMMA, BASE_DELTA, BASE_BOOST, BASE_DES_BOOST)
print("\n基线参数下四位选手CI值")
for idx, name, season in zip(designated_indices, designated_names, designated_seasons):
    print(f"  {name} (S{season}): CI={ci_base[idx]:.2f}")

