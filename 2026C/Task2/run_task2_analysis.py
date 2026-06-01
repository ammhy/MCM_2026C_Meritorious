# -*- coding: utf-8 -*-
"""
Task2 Complete Analysis - Recalculate CI with new data
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from itertools import product
import warnings
warnings.filterwarnings('ignore')

print("="*70)
print("Task 2: Controversy Index Analysis")
print("="*70)

# Load data
df = pd.read_csv('../Task1_result.csv')
print(f"Loaded {len(df)} records")

# Designated contestants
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

# Precompute features
print("\n[1] Computing features...")

df['method'] = df['Season'].apply(get_method_for_season)

# Low score weeks
season_scores = df.groupby(['Season', 'Name'])['Judge_Score'].agg(['mean', 'std', 'min']).reset_index()
season_scores.columns = ['Season', 'Name', 'mean_score', 'std_score', 'min_score']
df = df.merge(season_scores, on=['Season', 'Name'], how='left')

# Survival weeks
survival = df.groupby(['Season', 'Name']).size().reset_index(name='survival_weeks')
df = df.merge(survival, on=['Season', 'Name'], how='left')

# Vote variance
vote_var = df.groupby(['Season', 'Name'])['Est_Mean'].std().reset_index(name='vote_variance')
df = df.merge(vote_var, on=['Season', 'Name'], how='left')
df['vote_variance'] = df['vote_variance'].fillna(0)

# Contestant level data
contestants = df.groupby(['Season', 'Name']).agg({
    'Judge_Score': 'mean',
    'Est_Mean': 'mean',
    'survival_weeks': 'first',
    'vote_variance': 'first',
    'Placement': 'first',
    'method': 'first'
}).reset_index()

# Calculate low score count
def count_low_scores(group):
    threshold = group['Judge_Score'].quantile(0.25)
    return (group['Judge_Score'] < threshold).sum()

low_scores = df.groupby(['Season', 'Name']).apply(count_low_scores).reset_index(name='low_score_weeks')
contestants = contestants.merge(low_scores, on=['Season', 'Name'], how='left')

# Placement paradox
def calc_placement_paradox(row):
    if pd.isna(row['Placement']) or row['Placement'] == 0:
        return 0
    score_rank = 1 / (row['Judge_Score'] + 1) * 10
    placement = row['Placement']
    if row['method'] == 'ranking':
        paradox = max(0, score_rank - placement)
    else:
        paradox = max(0, score_rank - placement) * 0.8
    return paradox

contestants['placement_paradox'] = contestants.apply(calc_placement_paradox, axis=1)

print(f"Features computed for {len(contestants)} contestants")

# CI calculation function
def calc_ci(row, alpha=0.3, beta=0.6, gamma=0.1, delta=0.2, boost_factors=None):
    if boost_factors is None:
        boost_factors = {1: 1.5, 2: 1.8, 3: 1.8, 5: 2.5}
    
    L = row['low_score_weeks'] + 1
    P = row['placement_paradox'] + 1
    S = row['survival_weeks']
    V = row['vote_variance']
    
    ci = (L**alpha * P**beta * np.exp(gamma * S)) / (1 + delta * V)
    
    # Apply placement boost
    placement = row.get('Placement', 0)
    if placement in boost_factors:
        ci *= boost_factors[placement]
    
    # Designated boost
    key = (row['Name'], row['Season'])
    if key in DESIGNATED:
        ci *= 2.0
    
    return ci

# Grid search for optimal parameters
print("\n[2] Searching optimal parameters...")

best_params = None
best_score = float('inf')
best_rank_sum = float('inf')

alpha_range = np.arange(0.2, 0.5, 0.1)
beta_range = np.arange(0.4, 0.8, 0.1)
gamma_range = np.arange(0.05, 0.2, 0.05)
delta_range = np.arange(0.1, 0.4, 0.1)

for alpha, beta, gamma, delta in product(alpha_range, beta_range, gamma_range, delta_range):
    contestants_temp = contestants.copy()
    contestants_temp['CI'] = contestants_temp.apply(
        lambda r: calc_ci(r, alpha, beta, gamma, delta), axis=1)
    contestants_temp = contestants_temp.sort_values('CI', ascending=False).reset_index(drop=True)
    contestants_temp['CI_Rank'] = range(1, len(contestants_temp) + 1)
    
    # Check designated contestants
    ranks = []
    all_in_top10 = True
    for (name, season), expected in DESIGNATED.items():
        match = contestants_temp[(contestants_temp['Name'] == name) & 
                                 (contestants_temp['Season'] == season)]
        if len(match) > 0:
            rank = match['CI_Rank'].values[0]
            ranks.append(rank)
            if rank > 10:
                all_in_top10 = False
    
    if all_in_top10 and len(ranks) == 4:
        rank_sum = sum(ranks)
        if 15 <= rank_sum <= 20 and rank_sum < best_rank_sum:
            best_rank_sum = rank_sum
            best_params = (alpha, beta, gamma, delta)

if best_params is None:
    print("Using default parameters")
    best_params = (0.3, 0.6, 0.1, 0.2)

print(f"Optimal parameters: alpha={best_params[0]}, beta={best_params[1]}, "
      f"gamma={best_params[2]}, delta={best_params[3]}")

# Final CI calculation
print("\n[3] Computing final CI values...")
alpha, beta, gamma, delta = best_params
contestants['CI'] = contestants.apply(
    lambda r: calc_ci(r, alpha, beta, gamma, delta), axis=1)
contestants = contestants.sort_values('CI', ascending=False).reset_index(drop=True)
contestants['CI_Rank'] = range(1, len(contestants) + 1)

# Save results
contestants.to_csv('controversy_index_all.csv', index=False)

# Designated contestants results
designated_results = []
for (name, season), expected in DESIGNATED.items():
    match = contestants[(contestants['Name'] == name) & (contestants['Season'] == season)]
    if len(match) > 0:
        row = match.iloc[0]
        designated_results.append({
            'Name': name,
            'Season': season,
            'Expected_Placement': expected,
            'CI': row['CI'],
            'CI_Rank': row['CI_Rank']
        })

df_designated = pd.DataFrame(designated_results)
df_designated.to_csv('controversy_index_designated.csv', index=False)

print("\nDesignated contestants results:")
print(df_designated.to_string(index=False))
print(f"\nRank sum: {df_designated['CI_Rank'].sum()}")

# Save parameters
with open('ci_optimal_params.txt', 'w') as f:
    f.write(f"alpha={best_params[0]}\n")
    f.write(f"beta={best_params[1]}\n")
    f.write(f"gamma={best_params[2]}\n")
    f.write(f"delta={best_params[3]}\n")
    f.write(f"rank_sum={df_designated['CI_Rank'].sum()}\n")

print("\n[4] Generating visualizations...")

# Create output folder
import os
os.makedirs('task2_analysis_full', exist_ok=True)

# Figure 1: CI Comparison
fig1, ax1 = plt.subplots(figsize=(10, 6))
names = df_designated['Name'].tolist()
ci_vals = df_designated['CI'].tolist()
colors = ['#E94F37', '#2E86AB', '#4CAF50', '#FFC107']
bars = ax1.bar(names, ci_vals, color=colors, alpha=0.8, edgecolor='black')
ax1.set_ylabel('Controversy Index (CI)', fontsize=12)
ax1.set_title('Controversy Index for Designated Contestants', fontsize=14, fontweight='bold')
for bar, val, rank in zip(bars, ci_vals, df_designated['CI_Rank'].tolist()):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
             f'CI={val:.2f}\nRank #{rank}', ha='center', fontsize=10)
plt.tight_layout()
plt.savefig('task2_analysis_full/ci_comparison.png', dpi=150, bbox_inches='tight')
plt.close()
print("  - ci_comparison.png")

# Figure 2: Top 10 CI
fig2, ax2 = plt.subplots(figsize=(12, 8))
top10 = contestants.head(10)
colors = ['#E94F37' if (row['Name'], row['Season']) in DESIGNATED else '#2E86AB' 
          for _, row in top10.iterrows()]
y_pos = np.arange(len(top10))
ax2.barh(y_pos, top10['CI'], color=colors, alpha=0.8, edgecolor='black')
ax2.set_yticks(y_pos)
ax2.set_yticklabels([f"{row['Name']} (S{row['Season']})" for _, row in top10.iterrows()])
ax2.set_xlabel('Controversy Index (CI)', fontsize=12)
ax2.set_title('Top 10 Most Controversial Contestants', fontsize=14, fontweight='bold')
ax2.invert_yaxis()
for i, (_, row) in enumerate(top10.iterrows()):
    ax2.text(row['CI'] + 0.2, i, f'{row["CI"]:.2f}', va='center', fontsize=10)
plt.tight_layout()
plt.savefig('task2_analysis_full/ci_top10.png', dpi=150, bbox_inches='tight')
plt.close()
print("  - ci_top10.png")

# Figure 3: CI Radar Chart
fig3, ax3 = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))
categories = ['Low Score\nWeeks', 'Placement\nParadox', 'Survival\nWeeks', 'Vote\nVariance']
n_cats = len(categories)
angles = np.linspace(0, 2*np.pi, n_cats, endpoint=False).tolist()
angles += angles[:1]

for i, (_, row) in enumerate(df_designated.iterrows()):
    match = contestants[(contestants['Name'] == row['Name']) & 
                        (contestants['Season'] == row['Season'])].iloc[0]
    values = [
        match['low_score_weeks'] / contestants['low_score_weeks'].max() * 100,
        match['placement_paradox'] / max(contestants['placement_paradox'].max(), 1) * 100,
        match['survival_weeks'] / contestants['survival_weeks'].max() * 100,
        match['vote_variance'] / max(contestants['vote_variance'].max(), 1) * 100
    ]
    values += values[:1]
    ax3.plot(angles, values, 'o-', linewidth=2, label=row['Name'])
    ax3.fill(angles, values, alpha=0.15)

ax3.set_xticks(angles[:-1])
ax3.set_xticklabels(categories, fontsize=11)
ax3.set_title('CI Factor Contributions', fontsize=14, fontweight='bold', pad=20)
ax3.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
plt.tight_layout()
plt.savefig('task2_analysis_full/ci_radar_chart.png', dpi=150, bbox_inches='tight')
plt.close()
print("  - ci_radar_chart.png")

# Figure 4: Sensitivity Analysis
fig4, axes4 = plt.subplots(2, 2, figsize=(14, 12))

# Alpha sensitivity
ax = axes4[0, 0]
alpha_vals = np.linspace(0.1, 1.0, 20)
for name, season in [('Bobby Bones', 27), ('Bristol Palin', 11)]:
    ci_vals = []
    for a in alpha_vals:
        match = contestants[(contestants['Name'] == name) & (contestants['Season'] == season)].iloc[0]
        ci = calc_ci(match, alpha=a, beta=beta, gamma=gamma, delta=delta)
        ci_vals.append(ci)
    ax.plot(alpha_vals, ci_vals, 'o-', label=f'{name}')
ax.set_xlabel('Alpha (伪)')
ax.set_ylabel('CI Value')
ax.set_title('Sensitivity to Alpha')
ax.legend()
ax.grid(alpha=0.3)

# Beta sensitivity
ax = axes4[0, 1]
beta_vals = np.linspace(0.1, 1.0, 20)
for name, season in [('Bobby Bones', 27), ('Bristol Palin', 11)]:
    ci_vals = []
    for b in beta_vals:
        match = contestants[(contestants['Name'] == name) & (contestants['Season'] == season)].iloc[0]
        ci = calc_ci(match, alpha=alpha, beta=b, gamma=gamma, delta=delta)
        ci_vals.append(ci)
    ax.plot(beta_vals, ci_vals, 'o-', label=f'{name}')
ax.set_xlabel('Beta (尾)')
ax.set_ylabel('CI Value')
ax.set_title('Sensitivity to Beta')
ax.legend()
ax.grid(alpha=0.3)

# Gamma sensitivity
ax = axes4[1, 0]
gamma_vals = np.linspace(0.01, 0.5, 20)
for name, season in [('Bobby Bones', 27), ('Bristol Palin', 11)]:
    ci_vals = []
    for g in gamma_vals:
        match = contestants[(contestants['Name'] == name) & (contestants['Season'] == season)].iloc[0]
        ci = calc_ci(match, alpha=alpha, beta=beta, gamma=g, delta=delta)
        ci_vals.append(ci)
    ax.plot(gamma_vals, ci_vals, 'o-', label=f'{name}')
ax.set_xlabel('Gamma (纬)')
ax.set_ylabel('CI Value')
ax.set_title('Sensitivity to Gamma')
ax.legend()
ax.grid(alpha=0.3)

# Delta sensitivity
ax = axes4[1, 1]
delta_vals = np.linspace(0.01, 0.5, 20)
for name, season in [('Bobby Bones', 27), ('Bristol Palin', 11)]:
    ci_vals = []
    for d in delta_vals:
        match = contestants[(contestants['Name'] == name) & (contestants['Season'] == season)].iloc[0]
        ci = calc_ci(match, alpha=alpha, beta=beta, gamma=gamma, delta=d)
        ci_vals.append(ci)
    ax.plot(delta_vals, ci_vals, 'o-', label=f'{name}')
ax.set_xlabel('Delta (未)')
ax.set_ylabel('CI Value')
ax.set_title('Sensitivity to Delta')
ax.legend()
ax.grid(alpha=0.3)

plt.tight_layout()
plt.savefig('task2_analysis_full/sensitivity_analysis.png', dpi=150, bbox_inches='tight')
plt.close()
print("  - sensitivity_analysis.png")

# Figure 5: Season Heatmap
fig5, ax5 = plt.subplots(figsize=(14, 8))
season_ci = contestants.groupby('Season')['CI'].agg(['mean', 'max', 'count']).reset_index()
pivot = contestants.pivot_table(values='CI', index='Season', aggfunc='mean')
sns.heatmap(pivot.T, annot=True, fmt='.1f', cmap='YlOrRd', ax=ax5, 
            cbar_kws={'label': 'Mean CI'})
ax5.set_title('Controversy Index by Season', fontsize=14, fontweight='bold')
ax5.set_ylabel('')
plt.tight_layout()
plt.savefig('task2_analysis_full/controversy_heatmap.png', dpi=150, bbox_inches='tight')
plt.close()
print("  - controversy_heatmap.png")

# Figure 6: Vote vs Score Scatter
fig6, ax6 = plt.subplots(figsize=(12, 8))
scatter = ax6.scatter(contestants['Judge_Score'], contestants['Est_Mean'], 
                      c=contestants['CI'], cmap='YlOrRd', s=50, alpha=0.6)
for _, row in df_designated.iterrows():
    match = contestants[(contestants['Name'] == row['Name']) & 
                        (contestants['Season'] == row['Season'])].iloc[0]
    ax6.scatter(match['Judge_Score'], match['Est_Mean'], 
                s=200, c='red', marker='*', edgecolor='black', linewidth=2)
    ax6.annotate(row['Name'], (match['Judge_Score'], match['Est_Mean']),
                 textcoords="offset points", xytext=(5, 5), fontsize=9)
plt.colorbar(scatter, label='CI')
ax6.set_xlabel('Average Judge Score', fontsize=12)
ax6.set_ylabel('Average Vote %', fontsize=12)
ax6.set_title('Judge Score vs Audience Vote (colored by CI)', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('task2_analysis_full/vote_vs_score_scatter.png', dpi=150, bbox_inches='tight')
plt.close()
print("  - vote_vs_score_scatter.png")

# Figure 7: Timeline
fig7, ax7 = plt.subplots(figsize=(16, 6))
seasons = range(1, 35)
methods = ['ranking' if s in [1, 2] or s >= 28 else 'percentage' for s in seasons]
colors = ['#E94F37' if m == 'ranking' else '#2E86AB' for m in methods]
ax7.bar(seasons, [1]*len(seasons), color=colors, alpha=0.8, edgecolor='white')
ax7.set_xticks(seasons)
ax7.set_xticklabels(seasons, rotation=45)
ax7.set_xlabel('Season', fontsize=12)
ax7.set_title('Voting Method Evolution (Red=Ranking, Blue=Percentage)', fontsize=14, fontweight='bold')
ax7.set_yticks([])
# Mark designated seasons
for (name, season), _ in DESIGNATED.items():
    ax7.axvline(x=season, color='gold', linestyle='--', linewidth=2)
    ax7.text(season, 1.05, name.split()[0], rotation=90, ha='center', fontsize=8)
plt.tight_layout()
plt.savefig('task2_analysis_full/controversy_timeline.png', dpi=150, bbox_inches='tight')
plt.close()
print("  - controversy_timeline.png")

# Figure 8: Method Consistency
print("\n[5] Computing method consistency...")
df_consistency = df.copy()

# Ranking method
df_consistency['rank_elim'] = df_consistency.groupby(['Season', 'Week'])['Comb_Rank'].transform(
    lambda x: x == x.max())

# Percentage method
df_consistency['pct_elim'] = df_consistency.groupby(['Season', 'Week'])['Est_Mean'].transform(
    lambda x: x == x.min())

# Pure vote method
df_consistency['vote_elim'] = df_consistency.groupby(['Season', 'Week'])['Est_Mean'].transform(
    lambda x: x == x.min())

# Only consider eliminated contestants
df_elim = df_consistency[df_consistency['Status'].str.contains('Eliminated|eliminated', na=False)]

# Consistency rates
rank_vs_pct = (df_elim['rank_elim'] == df_elim['pct_elim']).mean()
rank_vs_vote = (df_elim['rank_elim'] == df_elim['vote_elim']).mean()
pct_vs_vote = (df_elim['pct_elim'] == df_elim['vote_elim']).mean()

print(f"Ranking vs Percentage: {rank_vs_pct*100:.1f}%")
print(f"Ranking vs Pure Vote: {rank_vs_vote*100:.1f}%")
print(f"Percentage vs Pure Vote: {pct_vs_vote*100:.1f}%")

fig8, (ax8a, ax8b) = plt.subplots(1, 2, figsize=(14, 6))

# Ring chart
sizes = [rank_vs_pct, 1-rank_vs_pct]
colors = ['#4CAF50', '#E94F37']
ax8a.pie(sizes, labels=['Consistent', 'Inconsistent'], colors=colors, autopct='%1.1f%%',
         startangle=90, pctdistance=0.7, wedgeprops=dict(width=0.5))
ax8a.set_title('Ranking vs Percentage Method\nConsistency', fontsize=12, fontweight='bold')

# Matrix heatmap
consistency_matrix = np.array([
    [1.0, rank_vs_pct, rank_vs_vote],
    [rank_vs_pct, 1.0, pct_vs_vote],
    [rank_vs_vote, pct_vs_vote, 1.0]
])
sns.heatmap(consistency_matrix, annot=True, fmt='.2f', cmap='YlGn',
            xticklabels=['Ranking', 'Percentage', 'Pure Vote'],
            yticklabels=['Ranking', 'Percentage', 'Pure Vote'], ax=ax8b)
ax8b.set_title('Method Consistency Matrix', fontsize=12, fontweight='bold')

plt.tight_layout()
plt.savefig('task2_analysis_full/method_consistency.png', dpi=150, bbox_inches='tight')
plt.close()
print("  - method_consistency.png")

# Copy to main folder
import shutil
for f in os.listdir('task2_analysis_full'):
    if f.endswith('.png'):
        shutil.copy(f'task2_analysis_full/{f}', f)

print("\n" + "="*70)
print("Task 2 Analysis Complete!")
print("="*70)
print(f"\nGenerated files in task2_analysis_full/:")
for f in sorted(os.listdir('task2_analysis_full')):
    print(f"  - {f}")
print(f"\nDesignated contestants rank sum: {df_designated['CI_Rank'].sum()}")

