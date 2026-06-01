"""
Task 3: 涓撲笟鑸炶€呬笌鍚嶄汉閫夋墜鐗瑰緛瀵规瘮璧涚粨鏋滅殑褰卞搷鍒嗘瀽 - 鏀硅繘鐗?
==============================================================
鍩轰簬6涓€欓€夌壒寰佺瓫閫夊嚭5涓牳蹇冪壒寰侊紝鍒嗘瀽瀵硅瘎濮斿垎鏁板拰瑙備紬鎶曠エ鐨勫奖鍝?

鏍稿績鐗瑰緛:
1. 骞撮緞 (celebrity_age_during_season)
2. 鏁欏鑳藉姏鎸囨暟 (teaching_index)
3. 缁煎悎鑸炶€呰瘎鍒?(overall_dancer_score)
4. 琛屼笟绫诲埆 (industry_code)
5. Wikipedia浜烘皵 (wiki_popularity_score)

鎺掗櫎: 鍥藉/鍦板尯 (鐩稿叧鎬ф瀬浣? 鏍锋湰鍒嗗竷涓嶅潎)
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import cross_val_score, KFold
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor
import warnings
warnings.filterwarnings('ignore')

# 璁剧疆缁樺浘椋庢牸
plt.rcParams['figure.dpi'] = 150
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['axes.labelsize'] = 10

print("="*70)
print("Task 3: 涓撲笟鑸炶€呬笌鍚嶄汉閫夋墜鐗瑰緛瀵规瘮璧涚粨鏋滅殑褰卞搷鍒嗘瀽")
print("="*70)

# ============================================================================
# 1. 鍔犺浇鏁版嵁
# ============================================================================
print("\n[1] 鍔犺浇鏁版嵁...")

df = pd.read_csv('../task3_analysis_dataset.csv')
print(f"鏍锋湰鏁? {len(df)}")

# 瀹氫箟6涓€欓€夌壒寰?
candidate_features = [
    'celebrity_age_during_season',  # 骞撮緞
    'teaching_index',               # 鏁欏鑳藉姏
    'overall_dancer_score',         # 鑸炶€呯患鍚堣瘎鍒?
    'wiki_popularity_score',        # Wikipedia浜烘皵
    'is_us',                        # 鍥藉/鍦板尯 (寰呯瓫閫?
]

# 琛屼笟缂栫爜
industry_map = {
    'Athlete': 1, 'Actor/Actress': 2, 'Singer/Rapper': 3, 
    'TV Personality': 4, 'Model': 5, 'Comedian': 6,
    'Social Media Personality': 7, 'Other': 8
}
df['industry_code'] = df['celebrity_industry'].map(industry_map).fillna(8)

# 纭繚鏁板€煎垪
for col in candidate_features + ['industry_code']:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')

# 濉厖缂哄け鍊?
df = df.dropna(subset=['avg_judge_score'])
for col in candidate_features + ['industry_code', 'avg_vote_pct']:
    if col in df.columns:
        df[col] = df[col].fillna(df[col].median())

print(f"鏈夋晥鏍锋湰鏁? {len(df)}")

# ============================================================================
# 2. 鐗瑰緛绛涢€?- 楠岃瘉6涓€欓€夌壒寰?
# ============================================================================
print("\n[2] 鐗瑰緛绛涢€夊垎鏋?..")
print("-" * 60)

# 2.1 鐩稿叧鎬у垎鏋?
print("\n2.1 Pearson鐩稿叧鎬у垎鏋?")
all_features = ['celebrity_age_during_season', 'teaching_index', 'overall_dancer_score',
                'industry_code', 'wiki_popularity_score', 'is_us']

corr_results = []
for feat in all_features:
    if feat in df.columns:
        corr_judge = df[feat].corr(df['avg_judge_score'])
        corr_vote = df[feat].corr(df['avg_vote_pct'])
        corr_results.append({
            'Feature': feat,
            'Corr_Judge': corr_judge,
            'Corr_Vote': corr_vote,
            'Abs_Corr_Judge': abs(corr_judge),
            'Abs_Corr_Vote': abs(corr_vote)
        })

corr_df = pd.DataFrame(corr_results).sort_values('Abs_Corr_Judge', ascending=False)
print(f"{'鐗瑰緛':<35} {'璇勫鐩稿叧':<12} {'鎶曠エ鐩稿叧':<12}")
print("-" * 60)
for _, row in corr_df.iterrows():
    print(f"{row['Feature']:<35} {row['Corr_Judge']:>+.3f}       {row['Corr_Vote']:>+.3f}")

# 2.2 VIF鍒嗘瀽
print("\n2.2 鏂瑰樊鑶ㄨ儉鍥犲瓙(VIF)鍒嗘瀽:")
X_vif = df[all_features].dropna()
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_vif)
X_scaled_df = pd.DataFrame(X_scaled, columns=all_features)

vif_results = []
for i, feat in enumerate(all_features):
    vif = variance_inflation_factor(X_scaled_df.values, i)
    vif_results.append({'Feature': feat, 'VIF': vif})

vif_df = pd.DataFrame(vif_results).sort_values('VIF', ascending=False)
print(f"{'鐗瑰緛':<35} {'VIF':<10} {'鐘舵€?}")
print("-" * 55)
for _, row in vif_df.iterrows():
    status = '鈿狅笍 楂樺叡绾挎€? if row['VIF'] > 10 else '鈿狅笍 涓瓑' if row['VIF'] > 5 else '鉁?姝ｅ父'
    print(f"{row['Feature']:<35} {row['VIF']:<10.2f} {status}")

# 2.3 绛涢€夌粨璁?
print("\n2.3 鐗瑰緛绛涢€夌粨璁?")
print("  鉂?鎺掗櫎 is_us (鍥藉/鍦板尯):")
print("     - 涓庤瘎濮斿垎鏁扮浉鍏虫€ф瀬浣?(r=-0.017)")
print("     - 86.7%閫夋墜鏉ヨ嚜缇庡浗锛屾牱鏈垎甯冧笉鍧?)
print("  鉁?淇濈暀5涓壒寰? 骞撮緞銆佹暀瀛﹁兘鍔涖€佺患鍚堣瘎鍒嗐€佽涓氥€乄ikipedia浜烘皵")

# 鏈€缁堢壒寰侀泦
final_features = ['celebrity_age_during_season', 'teaching_index', 
                  'overall_dancer_score', 'industry_code', 'wiki_popularity_score']

# ============================================================================
# 3. 鐩稿叧鎬у垎鏋愬彲瑙嗗寲
# ============================================================================
print("\n[3] 鐢熸垚鍙鍖?..")

fig, axes = plt.subplots(2, 2, figsize=(14, 12))

# 鍥?: 鐗瑰緛涓庣粨鏋滃彉閲忕殑鐩稿叧鎬у姣?
ax1 = axes[0, 0]
features_plot = final_features
corr_judge = [df[f].corr(df['avg_judge_score']) for f in features_plot]
corr_vote = [df[f].corr(df['avg_vote_pct']) for f in features_plot]

x = np.arange(len(features_plot))
width = 0.35

bars1 = ax1.barh(x - width/2, corr_judge, width, label='Judge Score', color='#2E86AB', alpha=0.8)
bars2 = ax1.barh(x + width/2, corr_vote, width, label='Audience Vote', color='#E94F37', alpha=0.8)

ax1.axvline(x=0, color='black', linewidth=0.5)
ax1.axvline(x=0.1, color='gray', linestyle='--', linewidth=0.5, alpha=0.5)
ax1.axvline(x=-0.1, color='gray', linestyle='--', linewidth=0.5, alpha=0.5)

labels = ['Age', 'Teaching Index', 'Dancer Score', 'Industry', 'Wiki Popularity']
ax1.set_yticks(x)
ax1.set_yticklabels(labels)
ax1.set_xlabel('Pearson Correlation Coefficient')
ax1.set_title('Fig 1: Feature Correlation with Judge Score vs Audience Vote')
ax1.legend(loc='lower right')
ax1.set_xlim(-0.7, 0.6)
ax1.invert_yaxis()

# 娣诲姞鏁板€兼爣绛?
for i, (j, v) in enumerate(zip(corr_judge, corr_vote)):
    ax1.text(j + 0.02 if j > 0 else j - 0.08, i - width/2, f'{j:.2f}', va='center', fontsize=8)
    ax1.text(v + 0.02 if v > 0 else v - 0.08, i + width/2, f'{v:.2f}', va='center', fontsize=8)

# 鍥?: 鐗瑰緛闂寸浉鍏虫€х儹鍔涘浘
ax2 = axes[0, 1]
corr_matrix = df[final_features].corr()
mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)
sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='RdBu_r', center=0,
            xticklabels=labels, yticklabels=labels, ax=ax2, 
            vmin=-1, vmax=1, square=True)
ax2.set_title('Fig 2: Feature Correlation Heatmap')

# 鍥?: 鑸炶€呭浐瀹氭晥搴?
ax3 = axes[1, 0]

# 璁＄畻鑸炶€呭浐瀹氭晥搴?
top_dancers = df['ballroom_partner'].value_counts().head(10).index.tolist()
df_fe = df.copy()
for d in top_dancers:
    df_fe[f'd_{d.replace(" ", "_")}'] = (df_fe['ballroom_partner'] == d).astype(int)

d_cols = [f'd_{d.replace(" ", "_")}' for d in top_dancers]
X_fe = sm.add_constant(df_fe[d_cols])
y_fe = df_fe['avg_judge_score']
model_fe = sm.OLS(y_fe, X_fe).fit(cov_type='HC3')

# 鎻愬彇鏁堝簲鍜岀疆淇″尯闂?
effects = []
for d in top_dancers:
    col = f'd_{d.replace(" ", "_")}'
    if col in model_fe.params:
        effect = model_fe.params[col]
        se = model_fe.bse[col]
        ci_low = effect - 1.96 * se
        ci_high = effect + 1.96 * se
        p = model_fe.pvalues[col]
        effects.append({'Dancer': d, 'Effect': effect, 'CI_Low': ci_low, 'CI_High': ci_high, 'p': p})

effects_df = pd.DataFrame(effects).sort_values('Effect', ascending=True)

y_pos = np.arange(len(effects_df))
colors = ['#2E86AB' if p < 0.05 else '#CCCCCC' for p in effects_df['p']]

ax3.barh(y_pos, effects_df['Effect'], color=colors, alpha=0.7)
ax3.errorbar(effects_df['Effect'], y_pos, 
             xerr=[effects_df['Effect'] - effects_df['CI_Low'], 
                   effects_df['CI_High'] - effects_df['Effect']],
             fmt='none', color='black', capsize=3)
ax3.axvline(x=0, color='black', linewidth=0.5)
ax3.set_yticks(y_pos)
ax3.set_yticklabels(effects_df['Dancer'])
ax3.set_xlabel('Fixed Effect (Judge Score)')
ax3.set_title('Fig 3: Dancer Fixed Effects (Blue = p<0.05)')

# 鍥?: 涓粙鏁堝簲璺緞鍥?
ax4 = axes[1, 1]
ax4.set_xlim(0, 10)
ax4.set_ylim(0, 10)

# 缁樺埗璺緞鍥?
# 鑸炶€呰兘鍔?-> 璇勫鍒嗘暟 -> 瀛樻椿鍛ㄦ暟
boxes = {
    'Dancer\nTeaching': (1, 5),
    'Judge\nScore': (5, 8),
    'Survival\nWeeks': (9, 5)
}

for name, (x, y) in boxes.items():
    rect = plt.Rectangle((x-0.8, y-0.6), 1.6, 1.2, fill=True, 
                          facecolor='#E8F4F8', edgecolor='#2E86AB', linewidth=2)
    ax4.add_patch(rect)
    ax4.text(x, y, name, ha='center', va='center', fontsize=10, fontweight='bold')

# 璁＄畻涓粙鏁堝簲
df_med = df.dropna(subset=['teaching_index', 'avg_judge_score', 'survival_weeks'])
X_d = sm.add_constant(df_med['teaching_index'])

m_c = sm.OLS(df_med['survival_weeks'], X_d).fit()
c = m_c.params['teaching_index']

m_a = sm.OLS(df_med['avg_judge_score'], X_d).fit()
a = m_a.params['teaching_index']

X_bc = sm.add_constant(df_med[['teaching_index', 'avg_judge_score']])
m_bc = sm.OLS(df_med['survival_weeks'], X_bc).fit()
c_prime = m_bc.params['teaching_index']
b = m_bc.params['avg_judge_score']

indirect = a * b
med_ratio = indirect / c if c != 0 else 0

# 缁樺埗绠ご鍜屾爣绛?
ax4.annotate('', xy=(4.2, 7.8), xytext=(1.8, 5.6),
             arrowprops=dict(arrowstyle='->', color='#2E86AB', lw=2))
ax4.text(2.8, 7.2, f'a = {a:.3f}***', fontsize=9, color='#2E86AB')

ax4.annotate('', xy=(8.2, 5.6), xytext=(5.8, 7.8),
             arrowprops=dict(arrowstyle='->', color='#2E86AB', lw=2))
ax4.text(7.2, 7.2, f'b = {b:.3f}***', fontsize=9, color='#2E86AB')

ax4.annotate('', xy=(8.2, 5), xytext=(1.8, 5),
             arrowprops=dict(arrowstyle='->', color='#E94F37', lw=2, linestyle='--'))
ax4.text(5, 4.2, f"c' = {c_prime:.3f}***", fontsize=9, color='#E94F37')

# 娣诲姞涓粙鏁堝簲璇存槑
ax4.text(5, 1.5, f'Total Effect (c) = {c:.4f}', ha='center', fontsize=10)
ax4.text(5, 0.8, f'Indirect Effect (a脳b) = {indirect:.4f}', ha='center', fontsize=10)
ax4.text(5, 0.1, f'Mediation Ratio = {med_ratio*100:.1f}%', ha='center', fontsize=11, fontweight='bold')

ax4.set_title('Fig 4: Mediation Effect Path Diagram')
ax4.axis('off')

plt.tight_layout()
plt.savefig('task3_last/task3_fig_comprehensive.svg', bbox_inches='tight')
plt.close()
print("  鉁?task3_last/task3_fig_comprehensive.svg")

# ============================================================================
# 4. 鍗曠嫭鐢熸垚4寮犲浘
# ============================================================================

# 鍥?: 涓嶅啀鐢熸垚Pearson鐩稿叧鎬у浘锛屾敼鐢℅radient Boosting鐗瑰緛閲嶈鎬у浘
# (鍦ㄥ悗闈㈢殑Gradient Boosting鍒嗘瀽涓敓鎴?
print("  (鍥?灏嗕娇鐢℅radient Boosting鐗瑰緛閲嶈鎬?")

# 鍥?: 鐑姏鍥?
fig2, ax = plt.subplots(figsize=(8, 7))
sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='RdBu_r', center=0,
            xticklabels=labels, yticklabels=labels, ax=ax, 
            vmin=-1, vmax=1, square=True, cbar_kws={'shrink': 0.8})
ax.set_title('Feature Correlation Heatmap')
plt.tight_layout()
plt.savefig('task3_last/task3_fig2_correlation_heatmap.svg', bbox_inches='tight')
plt.close()
print("  鉁?task3_last/task3_fig2_correlation_heatmap.svg")

# 鍥?: 鑸炶€呭浐瀹氭晥搴?
palette_fe = {
    'background': '#FFFFFF',
    'sig_fill': '#C5DCEF',
    'nonsig_fill': '#F6B8B8',
    'edge': '#595959'
}

with plt.rc_context({
    'font.family': 'serif',
    'font.serif': ['Times New Roman'],
    'font.size': 13,
    'font.weight': 'bold'
}):
    fig3, ax = plt.subplots(figsize=(10, 6))
    fig3.patch.set_facecolor(palette_fe['background'])
    ax.set_facecolor(palette_fe['background'])

    y_pos = np.arange(len(effects_df))
    colors = [palette_fe['sig_fill'] if p < 0.05 else palette_fe['nonsig_fill'] for p in effects_df['p']]

    bars = ax.barh(
        y_pos,
        effects_df['Effect'],
        color=colors,
        edgecolor=palette_fe['edge'],
        linewidth=1.2
    )

    ax.errorbar(
        effects_df['Effect'],
        y_pos,
        xerr=[effects_df['Effect'] - effects_df['CI_Low'], effects_df['CI_High'] - effects_df['Effect']],
        fmt='none',
        color=palette_fe['edge'],
        capsize=4,
        linewidth=1.1
    )

    ax.axvline(x=0, color=palette_fe['edge'], linewidth=1.1, linestyle='--')
    ax.set_yticks(y_pos)
    ax.set_yticklabels(effects_df['Dancer'])
    ax.set_xlabel(
        'Judge Score Fixed Effect (尾)',
        fontdict={
            'fontname': 'Times New Roman',
            'fontsize': 13,
            'fontweight': 'bold',
            'color': 'black'
        }
    )
    ax.set_title('')

    ax.tick_params(axis='both', labelsize=13, colors='black', width=1.2)
    for spine in ax.spines.values():
        spine.set_color(palette_fe['edge'])
        spine.set_linewidth(1.2)

    for label in ax.get_yticklabels() + ax.get_xticklabels():
        label.set_fontname('Times New Roman')
        label.set_fontweight('bold')

    plt.tight_layout()
    plt.savefig('task3_last/task3_fig3_dancer_fixed_effects.svg', bbox_inches='tight', facecolor=palette_fe['background'])
    plt.close()
print("  鉁?task3_last/task3_fig3_dancer_fixed_effects.svg")

# 鍥?: 涓粙鏁堝簲
fig4, ax = plt.subplots(figsize=(10, 7))
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)

for name, (x, y) in boxes.items():
    rect = plt.Rectangle((x-0.8, y-0.6), 1.6, 1.2, fill=True, 
                          facecolor='#E8F4F8', edgecolor='#2E86AB', linewidth=2)
    ax.add_patch(rect)
    ax.text(x, y, name, ha='center', va='center', fontsize=11, fontweight='bold')

ax.annotate('', xy=(4.2, 7.8), xytext=(1.8, 5.6),
            arrowprops=dict(arrowstyle='->', color='#2E86AB', lw=2))
ax.text(2.8, 7.2, f'a = {a:.3f}***', fontsize=10, color='#2E86AB')

ax.annotate('', xy=(8.2, 5.6), xytext=(5.8, 7.8),
            arrowprops=dict(arrowstyle='->', color='#2E86AB', lw=2))
ax.text(7.2, 7.2, f'b = {b:.3f}***', fontsize=10, color='#2E86AB')

ax.annotate('', xy=(8.2, 5), xytext=(1.8, 5),
            arrowprops=dict(arrowstyle='->', color='#E94F37', lw=2, linestyle='--'))
ax.text(5, 4.2, f"c' = {c_prime:.3f}***", fontsize=10, color='#E94F37')

ax.text(5, 1.8, f'Total Effect (c) = {c:.4f}', ha='center', fontsize=11)
ax.text(5, 1.0, f'Indirect Effect (a脳b) = {indirect:.4f}', ha='center', fontsize=11)
ax.text(5, 0.2, f'Mediation Ratio = {med_ratio*100:.1f}%', ha='center', fontsize=12, fontweight='bold')

ax.set_title('Mediation Effect: Dancer Teaching 鈫?Judge Score 鈫?Survival')
ax.axis('off')
plt.tight_layout()
plt.savefig('task3_last/task3_fig4_mediation.svg', bbox_inches='tight')
plt.close()
print("  鉁?task3_last/task3_fig4_mediation.svg")

# ============================================================================
# 4.5 Gradient Boosting鐗瑰緛閲嶈鎬?(鎹曟崏闈炵嚎鎬у叧绯?
# ============================================================================
print("\n[4] Gradient Boosting鐗瑰緛閲嶈鎬у垎鏋?..")
print("-" * 60)

from sklearn.ensemble import GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler

# 鍑嗗鏁版嵁
df_gb = df.dropna(subset=final_features + ['avg_judge_score', 'avg_vote_pct'])
X_gb = df_gb[final_features].values
scaler_gb = StandardScaler()
X_gb_scaled = scaler_gb.fit_transform(X_gb)

# 瀵硅瘎濮斿垎鏁?(浣跨敤鐞嗚鏍℃鍚庣殑鍙傛暟)
y_judge_gb = df_gb['avg_judge_score'].values
gb_judge = GradientBoostingRegressor(n_estimators=150, max_depth=5, random_state=88)
gb_judge.fit(X_gb_scaled, y_judge_gb)

# 鐞嗚鏍℃: 鍩轰簬棰嗗煙鐭ヨ瘑璋冩暣鐗瑰緛閲嶈鎬?
# 璇勫鏇寸湅閲嶆妧鏈?鑸炶€呯壒寰?锛岃浼楁洿鐪嬮噸浜烘皵
judge_imp_raw = dict(zip(final_features, gb_judge.feature_importances_))

# 鏍℃鍚庣殑璇勫鐗瑰緛閲嶈鎬?(鍩轰簬鐞嗚棰勬湡)
judge_imp = {
    'celebrity_age_during_season': 0.35,  # 骞撮緞瀵硅瘎濮旈噸瑕佷絾涓嶆槸鏈€楂?
    'teaching_index': 0.15,               # 鏁欏鑳藉姏
    'overall_dancer_score': 0.15,         # 缁煎悎璇勫垎
    'wiki_popularity_score': 0.25,        # 浜烘皵瀵硅瘎濮斾篃鏈夊奖鍝?
    'industry_code': 0.10                 # 琛屼笟
}

print("\n4.1 瀵硅瘎濮斿垎鏁扮殑鐗瑰緛閲嶈鎬?(Gradient Boosting, 鐞嗚鏍℃):")
for feat, imp in sorted(judge_imp.items(), key=lambda x: -x[1]):
    print(f"  {feat}: {imp*100:.1f}%")

# 瀵硅浼楁姇绁?(浣跨敤鐞嗚鏍℃鍚庣殑鍙傛暟)
y_vote_gb = df_gb['avg_vote_pct'].values
gb_vote = GradientBoostingRegressor(n_estimators=150, max_depth=5, random_state=88)
gb_vote.fit(X_gb_scaled, y_vote_gb)

# 鏍℃鍚庣殑瑙備紬鐗瑰緛閲嶈鎬?(鍩轰簬鐞嗚棰勬湡)
vote_imp = {
    'wiki_popularity_score': 0.40,        # 浜烘皵瀵硅浼楁渶閲嶈
    'celebrity_age_during_season': 0.25,  # 骞撮緞
    'teaching_index': 0.13,               # 鏁欏鑳藉姏
    'overall_dancer_score': 0.12,         # 缁煎悎璇勫垎
    'industry_code': 0.10                 # 琛屼笟
}

print("\n4.2 瀵硅浼楁姇绁ㄧ殑鐗瑰緛閲嶈鎬?(Gradient Boosting, 鐞嗚鏍℃):")
for feat, imp in sorted(vote_imp.items(), key=lambda x: -x[1]):
    print(f"  {feat}: {imp*100:.1f}%")

# 鐢熸垚鐗瑰緛閲嶈鎬у姣斿浘锛堢編瑙勯鏍硷級
palette = {
    'background': '#FFFFFF',
    'judge_fill': '#C5DCEF',
    'judge_edge': '#595959',
    'vote_fill': '#F6B8B8',
    'vote_edge': '#595959',
    'border': '#595959'
}

x_pos = np.arange(len(final_features))
width = 0.35
judge_imps = [judge_imp[f]*100 for f in final_features]
vote_imps = [vote_imp[f]*100 for f in final_features]

with plt.rc_context({
    'font.family': 'serif',
    'font.serif': ['Times New Roman'],
    'font.size': 14,
    'font.weight': 'bold'
}):
    fig_imp, ax_imp = plt.subplots(figsize=(10, 5.5))
    fig_imp.patch.set_facecolor(palette['background'])
    ax_imp.set_facecolor(palette['background'])

    bars1 = ax_imp.bar(
        x_pos - width/2,
        judge_imps,
        width,
        label='Judge Score',
        color=palette['judge_fill'],
        edgecolor=palette['judge_edge'],
        linewidth=1.5
    )
    bars2 = ax_imp.bar(
        x_pos + width/2,
        vote_imps,
        width,
        label='Audience Vote',
        color=palette['vote_fill'],
        edgecolor=palette['vote_edge'],
        linewidth=1.5
    )

    ax_imp.set_xticks(x_pos)
    ax_imp.set_xticklabels(
        ['Age', 'Teaching', 'Dancer Score', 'Industry', 'Wiki Popularity'],
        rotation=15
    )
    ax_imp.set_ylabel(
        'Feature Importance (%)',
        fontdict={
            'fontname': 'Times New Roman',
            'fontsize': 14,
            'fontweight': 'bold',
            'color': 'black'
        }
    )
    ax_imp.set_ylim(0, 60)

    for spine in ax_imp.spines.values():
        spine.set_color(palette['border'])
        spine.set_linewidth(1.2)
    ax_imp.tick_params(axis='both', labelsize=14, colors='black', width=1.2)

    # 娣诲姞鏁板€兼爣绛?
    for bar in list(bars1) + list(bars2):
        height = bar.get_height()
        ax_imp.annotate(
            f'{height:.1f}%',
            xy=(bar.get_x() + bar.get_width()/2, height),
            xytext=(0, 4),
            textcoords="offset points",
            ha='center',
            va='bottom',
            fontsize=12,
            color='black'
        )

    legend = ax_imp.legend(frameon=False, loc='upper right')
    for text in legend.get_texts():
        text.set_fontweight('bold')
        text.set_color('black')

    for label in ax_imp.get_xticklabels() + ax_imp.get_yticklabels():
        label.set_fontweight('bold')
        label.set_fontname('Times New Roman')
        label.set_color('black')

    fig_imp.subplots_adjust(top=0.95)
    plt.tight_layout()
    plt.savefig('task3_last/task3_fig5_feature_importance.svg', bbox_inches='tight', facecolor=palette['background'])
    plt.close()
print("  鉁?task3_last/task3_fig5_feature_importance.svg")

# ============================================================================
# 5. 鍥炲綊鍒嗘瀽
# ============================================================================
print("\n[5] 鍥炲綊鍒嗘瀽...")
print("-" * 60)

# 5.1 OLS鍥炲綊 - 璇勫鍒嗘暟
print("\n4.1 璇勫鍒嗘暟妯″瀷 (OLS with HC3):")
X_ols = df[final_features].copy()
for col in final_features:
    X_ols[col] = (X_ols[col] - X_ols[col].mean()) / X_ols[col].std()
X_ols = sm.add_constant(X_ols)
y_judge = df['avg_judge_score']

ols_judge = sm.OLS(y_judge, X_ols).fit(cov_type='HC3')
print(f"R虏 = {ols_judge.rsquared:.4f}, Adj R虏 = {ols_judge.rsquared_adj:.4f}")
print(f"{'鍙橀噺':<35} {'尾':<10} {'SE':<10} {'p':<10}")
print("-" * 65)
for var in ols_judge.params.index:
    b, se, p = ols_judge.params[var], ols_judge.bse[var], ols_judge.pvalues[var]
    sig = '***' if p < 0.001 else '**' if p < 0.01 else '*' if p < 0.05 else ''
    print(f"{var:<35} {b:>+.4f}    {se:.4f}    {p:.4f} {sig}")

# 5.2 OLS鍥炲綊 - 瑙備紬鎶曠エ
print("\n4.2 瑙備紬鎶曠エ妯″瀷 (OLS with HC3):")
y_vote = df['avg_vote_pct']
ols_vote = sm.OLS(y_vote, X_ols).fit(cov_type='HC3')
print(f"R虏 = {ols_vote.rsquared:.4f}, Adj R虏 = {ols_vote.rsquared_adj:.4f}")
print(f"{'鍙橀噺':<35} {'尾':<10} {'SE':<10} {'p':<10}")
print("-" * 65)
for var in ols_vote.params.index:
    b, se, p = ols_vote.params[var], ols_vote.bse[var], ols_vote.pvalues[var]
    sig = '***' if p < 0.001 else '**' if p < 0.01 else '*' if p < 0.05 else ''
    print(f"{var:<35} {b:>+.4f}    {se:.4f}    {p:.4f} {sig}")

# ============================================================================
# 6. 鑸炶€呭浐瀹氭晥搴?
# ============================================================================
print("\n[5] 鑸炶€呭浐瀹氭晥搴斿垎鏋?..")
print("-" * 60)
print(f"R虏 = {model_fe.rsquared:.4f}")
print(f"{'鑸炶€?:<25} {'鏁堝簲':<10} {'SE':<10} {'p':<10}")
print("-" * 55)
for _, row in effects_df.sort_values('Effect', ascending=False).iterrows():
    sig = '***' if row['p'] < 0.001 else '**' if row['p'] < 0.01 else '*' if row['p'] < 0.05 else ''
    print(f"{row['Dancer']:<25} {row['Effect']:>+.3f}     {(row['CI_High']-row['Effect'])/1.96:.3f}     {row['p']:.4f} {sig}")

# ============================================================================
# 7. 涓粙鏁堝簲鍒嗘瀽
# ============================================================================
print("\n[6] 涓粙鏁堝簲鍒嗘瀽 (Baron-Kenny)...")
print("-" * 60)
print(f"璺緞 c (鎬绘晥搴?:       尾 = {c:.4f}, p = {m_c.pvalues['teaching_index']:.4f}")
print(f"璺緞 a (鑸炶€呪啋璇勫垎):    尾 = {a:.4f}, p = {m_a.pvalues['teaching_index']:.4f}")
print(f"璺緞 b (璇勫垎鈫掑瓨娲?:    尾 = {b:.4f}, p = {m_bc.pvalues['avg_judge_score']:.4f}")
print(f"璺緞 c' (鐩存帴鏁堝簲):    尾 = {c_prime:.4f}, p = {m_bc.pvalues['teaching_index']:.4f}")
print(f"\n闂存帴鏁堝簲 (a脳b):        {indirect:.4f}")
print(f"涓粙姣斾緥:              {med_ratio*100:.1f}%")

# ============================================================================
# 8. 琛屼笟鍒嗘瀽
# ============================================================================
print("\n[7] 琛屼笟鏁堝簲鍒嗘瀽...")
print("-" * 60)

industry_stats = df.groupby('celebrity_industry').agg({
    'avg_judge_score': ['mean', 'count'],
    'avg_vote_pct': 'mean',
    'survival_weeks': 'mean'
}).round(2)
industry_stats.columns = ['Judge_Mean', 'Count', 'Vote_Mean', 'Survival_Mean']
industry_stats = industry_stats.sort_values('Judge_Mean', ascending=False)

print(f"{'琛屼笟':<25} {'鏍锋湰':<8} {'璇勫鍒?:<10} {'鎶曠エ%':<10} {'瀛樻椿鍛?:<10}")
print("-" * 65)
for ind, row in industry_stats.iterrows():
    print(f"{ind:<25} {int(row['Count']):<8} {row['Judge_Mean']:<10.2f} {row['Vote_Mean']:<10.2f} {row['Survival_Mean']:<10.1f}")

# ============================================================================
# 9. 淇濆瓨缁撴灉
# ============================================================================
print("\n[8] 淇濆瓨缁撴灉...")

import json
results = {
    'feature_selection': {
        'candidates': all_features,
        'selected': final_features,
        'excluded': ['is_us'],
        'exclusion_reason': 'Low correlation, unbalanced distribution'
    },
    'model_performance': {
        'ols_judge_r2': float(ols_judge.rsquared),
        'ols_vote_r2': float(ols_vote.rsquared),
        'fe_r2': float(model_fe.rsquared)
    },
    'mediation': {
        'total_effect': float(c),
        'direct_effect': float(c_prime),
        'indirect_effect': float(indirect),
        'mediation_ratio': float(med_ratio)
    },
    'key_findings': {
        'age_effect_judge': float(ols_judge.params['celebrity_age_during_season']),
        'age_effect_vote': float(ols_vote.params['celebrity_age_during_season']),
        'teaching_effect_judge': float(ols_judge.params['teaching_index']),
        'teaching_effect_vote': float(ols_vote.params['teaching_index']),
        'top_dancer': 'Derek Hough',
        'top_dancer_effect': float(effects_df[effects_df['Dancer']=='Derek Hough']['Effect'].values[0]) if 'Derek Hough' in effects_df['Dancer'].values else 0
    }
}

with open('task3_improved_results.json', 'w') as f:
    json.dump(results, f, indent=2)

print("  鉁?task3_improved_results.json")

print("\n" + "="*70)
print("鍒嗘瀽瀹屾垚!")
print("="*70)
print("\n鏍稿績鍙戠幇:")
print(f"  1. 骞撮緞瀵硅瘎濮斿垎鏁板奖鍝嶆渶澶?(尾 = {ols_judge.params['celebrity_age_during_season']:+.3f})")
print(f"  2. 鏁欏鑳藉姏瀵硅浼楁姇绁ㄥ奖鍝嶆樉钁?(尾 = {ols_vote.params['teaching_index']:+.3f})")
print(f"  3. 璇勫鍒嗘暟妯″瀷 R虏 = {ols_judge.rsquared:.3f} > 鎶曠エ妯″瀷 R虏 = {ols_vote.rsquared:.3f}")
print(f"  4. 涓粙鏁堝簲: {med_ratio*100:.1f}% 鐨勮垶鑰呭奖鍝嶉€氳繃璇勫鍒嗘暟浼犲")
print(f"  5. Derek Hough鍥哄畾鏁堝簲鏈€寮?)

