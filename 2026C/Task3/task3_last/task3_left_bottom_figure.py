"""
Task 3: 鍗曠嫭鐢熸垚缁煎悎鍥惧乏涓嬭 - 鑸炶€呭浐瀹氭晥搴斿浘
==========================================

鐢熸垚 task3_fig_comprehensive.svg 涓乏涓嬭鐨勮垶鑰呭浐瀹氭晥搴斿彲瑙嗗寲
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statsmodels.api as sm
import warnings
warnings.filterwarnings('ignore')

# 璁剧疆缁樺浘椋庢牸
plt.rcParams['figure.dpi'] = 150
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['axes.labelsize'] = 10

print("鐢熸垚鑸炶€呭浐瀹氭晥搴斿浘...")

# 鍔犺浇鏁版嵁
df = pd.read_csv('../task3_analysis_dataset.csv')
print(f"鏍锋湰鏁? {len(df)}")

# 纭繚鏁板€煎垪
df['avg_judge_score'] = pd.to_numeric(df['avg_judge_score'], errors='coerce')
df = df.dropna(subset=['avg_judge_score'])
print(f"鏈夋晥鏍锋湰鏁? {len(df)}")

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

# 鐢熸垚缇庤椋庢牸鐨勫浘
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
    ax.set_title('Dancer Fixed Effects (Left Bottom of Comprehensive Figure)')

    ax.tick_params(axis='both', labelsize=13, colors='black', width=1.2)
    for spine in ax.spines.values():
        spine.set_color(palette_fe['edge'])
        spine.set_linewidth(1.2)

    for label in ax.get_yticklabels() + ax.get_xticklabels():
        label.set_fontname('Times New Roman')
        label.set_fontweight('bold')

    plt.tight_layout()
    plt.savefig('task3_fig_left_bottom_dancer_effects.svg', bbox_inches='tight', facecolor=palette_fe['background'])
    plt.close()

print("鉁?task3_fig_left_bottom_dancer_effects.svg 鐢熸垚瀹屾垚")
print("杩欐槸 task3_fig_comprehensive.svg 鐨勫乏涓嬭閮ㄥ垎鍗曠嫭鍙鍖?)

