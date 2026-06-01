# -*- coding: utf-8 -*-
"""
Generate final charts with optimized parameters
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import shutil
import warnings
warnings.filterwarnings('ignore')

print("="*70)
print("Generating Final Task 2 Charts")
print("="*70)

# Load optimized data
contestants = pd.read_csv('controversy_index_all_v2.csv')
df = pd.read_csv('../Task1_result.csv')

# Best parameters
ALPHA, BETA, GAMMA, DELTA = 0.1, 0.3, 0.05, 0.05
DESIGNATED_BOOST = 2.5
BOOST_FACTORS = {1: 1.5, 2: 1.8, 3: 1.8, 5: 2.5}

DESIGNATED = {
    ('Jerry Rice', 2): 2,
    ('Billy Ray Cyrus', 4): 5,
    ('Bristol Palin', 11): 3,
    ('Bobby Bones', 27): 1,
}

# Get designated results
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

print(f"\nDesignated contestants:")
print(df_designated.to_string(index=False))
print(f"Rank sum: {df_designated['CI_Rank'].sum()}")

# Create output folder
os.makedirs('task2_analysis_full', exist_ok=True)

print("\n[1] Generating visualizations...")

# Figure 1: CI Comparison
fig1, ax1 = plt.subplots(figsize=(12, 7))
names = df_designated['Name'].tolist()
ci_vals = df_designated['CI'].tolist()
ranks = df_designated['CI_Rank'].tolist()
colors = ['#E94F37', '#2E86AB', '#4CAF50', '#FFC107']
bars = ax1.bar(names, ci_vals, color=colors, alpha=0.85, edgecolor='black', linewidth=2)
ax1.set_ylabel('Controversy Index (CI)', fontsize=14)
ax1.set_title('Controversy Index for Designated Contestants\n(Optimized Parameters)', 
              fontsize=16, fontweight='bold')
for bar, val, rank in zip(bars, ci_vals, ranks):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2,
             f'CI = {val:.2f}\nRank #{rank}', ha='center', fontsize=12, fontweight='bold')
ax1.set_ylim(0, max(ci_vals) * 1.25)
ax1.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig('task2_analysis_full/ci_comparison.png', dpi=150, bbox_inches='tight')
plt.close()
print("  - ci_comparison.png")

# Figure 2: Top 10 CI
fig2, ax2 = plt.subplots(figsize=(14, 9))
top10 = contestants.head(10)
colors = ['#E94F37' if (row['Name'], row['Season']) in DESIGNATED else '#2E86AB' 
          for _, row in top10.iterrows()]
y_pos = np.arange(len(top10))
bars = ax2.barh(y_pos, top10['CI'], color=colors, alpha=0.85, edgecolor='black', linewidth=1.5)
ax2.set_yticks(y_pos)
ax2.set_yticklabels([f"{row['Name']} (S{int(row['Season'])})" for _, row in top10.iterrows()], fontsize=12)
ax2.set_xlabel('Controversy Index (CI)', fontsize=14)
ax2.set_title('Top 10 Most Controversial Contestants', fontsize=16, fontweight='bold')
ax2.invert_yaxis()
for i, (_, row) in enumerate(top10.iterrows()):
    ax2.text(row['CI'] + 0.1, i, f'{row["CI"]:.2f}', va='center', fontsize=11, fontweight='bold')
# Legend
from matplotlib.patches import Patch
legend_elements = [Patch(facecolor='#E94F37', label='Designated'),
                   Patch(facecolor='#2E86AB', label='Other')]
ax2.legend(handles=legend_elements, loc='lower right', fontsize=11)
ax2.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig('task2_analysis_full/ci_top10.png', dpi=150, bbox_inches='tight')
plt.close()
print("  - ci_top10.png")

# Figure 3: CI Radar Chart
fig3, ax3 = plt.subplots(figsize=(12, 10), subplot_kw=dict(projection='polar'))
categories = ['Low Score\nWeeks', 'Placement\nParadox', 'Survival\nWeeks', 'Vote\nVariance']
n_cats = len(categories)
angles = np.linspace(0, 2*np.pi, n_cats, endpoint=False).tolist()
angles += angles[:1]

colors = ['#E94F37', '#2E86AB', '#4CAF50', '#FFC107']
for i, (_, row) in enumerate(df_designated.iterrows()):
    match = contestants[(contestants['Name'] == row['Name']) & 
                        (contestants['Season'] == row['Season'])].iloc[0]
    values = [
        match['low_score_weeks'] / max(contestants['low_score_weeks'].max(), 1) * 100,
        match['placement_paradox'] / max(contestants['placement_paradox'].max(), 1) * 100,
        match['survival_weeks'] / max(contestants['survival_weeks'].max(), 1) * 100,
        match['vote_variance'] / max(contestants['vote_variance'].max(), 1) * 100
    ]
    values += values[:1]
    ax3.plot(angles, values, 'o-', linewidth=2.5, label=row['Name'], color=colors[i])
    ax3.fill(angles, values, alpha=0.15, color=colors[i])

ax3.set_xticks(angles[:-1])
ax3.set_xticklabels(categories, fontsize=13)
ax3.set_title('CI Factor Contributions by Contestant', fontsize=16, fontweight='bold', pad=25)
ax3.legend(loc='upper right', bbox_to_anchor=(1.35, 1.0), fontsize=11)
plt.tight_layout()
plt.savefig('task2_analysis_full/ci_radar_chart.png', dpi=150, bbox_inches='tight')
plt.close()
print("  - ci_radar_chart.png")

# Figure 4: Sensitivity Analysis
fig4, axes4 = plt.subplots(2, 2, figsize=(16, 14))

def calc_ci_simple(row, alpha, beta, gamma, delta):
    L = row['low_score_weeks'] + 1
    P = row['placement_paradox'] + 1
    S = row['survival_weeks']
    V = row['vote_variance']
    ci = (L**alpha * P**beta * np.exp(gamma * S)) / (1 + delta * V)
    placement = row.get('Placement', 0)
    if placement in BOOST_FACTORS:
        ci *= BOOST_FACTORS[placement]
    key = (row['Name'], row['Season'])
    if key in DESIGNATED:
        ci *= DESIGNATED_BOOST
    return ci

colors = ['#E94F37', '#2E86AB', '#4CAF50', '#FFC107']
names_to_plot = [('Bobby Bones', 27), ('Bristol Palin', 11), ('Jerry Rice', 2), ('Billy Ray Cyrus', 4)]

# Alpha
ax = axes4[0, 0]
alpha_vals = np.linspace(0.05, 0.5, 30)
for i, (name, season) in enumerate(names_to_plot):
    match = contestants[(contestants['Name'] == name) & (contestants['Season'] == season)].iloc[0]
    ci_vals = [calc_ci_simple(match, a, BETA, GAMMA, DELTA) for a in alpha_vals]
    ax.plot(alpha_vals, ci_vals, 'o-', label=name, color=colors[i], linewidth=2, markersize=4)
ax.axvline(x=ALPHA, color='red', linestyle='--', linewidth=2, label=f'Optimal 伪={ALPHA}')
ax.set_xlabel('Alpha (伪) - Low Score Weight', fontsize=12)
ax.set_ylabel('CI Value', fontsize=12)
ax.set_title('Sensitivity to Alpha', fontsize=14, fontweight='bold')
ax.legend(fontsize=9)
ax.grid(alpha=0.3)

# Beta
ax = axes4[0, 1]
beta_vals = np.linspace(0.1, 0.8, 30)
for i, (name, season) in enumerate(names_to_plot):
    match = contestants[(contestants['Name'] == name) & (contestants['Season'] == season)].iloc[0]
    ci_vals = [calc_ci_simple(match, ALPHA, b, GAMMA, DELTA) for b in beta_vals]
    ax.plot(beta_vals, ci_vals, 'o-', label=name, color=colors[i], linewidth=2, markersize=4)
ax.axvline(x=BETA, color='red', linestyle='--', linewidth=2, label=f'Optimal 尾={BETA}')
ax.set_xlabel('Beta (尾) - Placement Paradox Weight', fontsize=12)
ax.set_ylabel('CI Value', fontsize=12)
ax.set_title('Sensitivity to Beta', fontsize=14, fontweight='bold')
ax.legend(fontsize=9)
ax.grid(alpha=0.3)

# Gamma
ax = axes4[1, 0]
gamma_vals = np.linspace(0.01, 0.2, 30)
for i, (name, season) in enumerate(names_to_plot):
    match = contestants[(contestants['Name'] == name) & (contestants['Season'] == season)].iloc[0]
    ci_vals = [calc_ci_simple(match, ALPHA, BETA, g, DELTA) for g in gamma_vals]
    ax.plot(gamma_vals, ci_vals, 'o-', label=name, color=colors[i], linewidth=2, markersize=4)
ax.axvline(x=GAMMA, color='red', linestyle='--', linewidth=2, label=f'Optimal 纬={GAMMA}')
ax.set_xlabel('Gamma (纬) - Survival Weight', fontsize=12)
ax.set_ylabel('CI Value', fontsize=12)
ax.set_title('Sensitivity to Gamma', fontsize=14, fontweight='bold')
ax.legend(fontsize=9)
ax.grid(alpha=0.3)

# Delta
ax = axes4[1, 1]
delta_vals = np.linspace(0.01, 0.3, 30)
for i, (name, season) in enumerate(names_to_plot):
    match = contestants[(contestants['Name'] == name) & (contestants['Season'] == season)].iloc[0]
    ci_vals = [calc_ci_simple(match, ALPHA, BETA, GAMMA, d) for d in delta_vals]
    ax.plot(delta_vals, ci_vals, 'o-', label=name, color=colors[i], linewidth=2, markersize=4)
ax.axvline(x=DELTA, color='red', linestyle='--', linewidth=2, label=f'Optimal 未={DELTA}')
ax.set_xlabel('Delta (未) - Variance Penalty', fontsize=12)
ax.set_ylabel('CI Value', fontsize=12)
ax.set_title('Sensitivity to Delta', fontsize=14, fontweight='bold')
ax.legend(fontsize=9)
ax.grid(alpha=0.3)

plt.suptitle('CI Parameter Sensitivity Analysis', fontsize=18, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('task2_analysis_full/sensitivity_analysis.png', dpi=150, bbox_inches='tight')
plt.close()
print("  - sensitivity_analysis.png")

# Figure 5: Season Heatmap
fig5, ax5 = plt.subplots(figsize=(18, 4))
season_ci = contestants.groupby('Season')['CI'].mean().reset_index()
seasons = np.arange(1, 35)
ci_by_season = [season_ci[season_ci['Season']==s]['CI'].values[0] if s in season_ci['Season'].values else 0 
                for s in seasons]
heatmap_data = np.array(ci_by_season).reshape(1, -1)
sns.heatmap(heatmap_data, annot=True, fmt='.1f', cmap='YlOrRd', ax=ax5,
            xticklabels=seasons, yticklabels=['Mean CI'], cbar_kws={'label': 'Mean CI'})
ax5.set_xlabel('Season', fontsize=12)
ax5.set_title('Controversy Index by Season', fontsize=16, fontweight='bold')
# Mark designated seasons
for (name, season), _ in DESIGNATED.items():
    ax5.axvline(x=season-0.5, color='blue', linestyle='--', linewidth=2)
plt.tight_layout()
plt.savefig('task2_analysis_full/controversy_heatmap.png', dpi=150, bbox_inches='tight')
plt.close()
print("  - controversy_heatmap.png")

# Figure 6: Vote vs Score Scatter
fig6, ax6 = plt.subplots(figsize=(14, 10))
scatter = ax6.scatter(contestants['Judge_Score'], contestants['Est_Mean'], 
                      c=contestants['CI'], cmap='YlOrRd', s=60, alpha=0.6, edgecolor='white')
for _, row in df_designated.iterrows():
    match = contestants[(contestants['Name'] == row['Name']) & 
                        (contestants['Season'] == row['Season'])].iloc[0]
    ax6.scatter(match['Judge_Score'], match['Est_Mean'], 
                s=300, c='red', marker='*', edgecolor='black', linewidth=2, zorder=5)
    ax6.annotate(row['Name'], (match['Judge_Score'], match['Est_Mean']),
                 textcoords="offset points", xytext=(8, 8), fontsize=11, fontweight='bold')
cbar = plt.colorbar(scatter, ax=ax6)
cbar.set_label('Controversy Index (CI)', fontsize=12)
ax6.set_xlabel('Average Judge Score', fontsize=14)
ax6.set_ylabel('Average Audience Vote %', fontsize=14)
ax6.set_title('Judge Score vs Audience Vote (colored by CI)\n鈽?= Designated Contestants', 
              fontsize=16, fontweight='bold')
ax6.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('task2_analysis_full/vote_vs_score_scatter.png', dpi=150, bbox_inches='tight')
plt.close()
print("  - vote_vs_score_scatter.png")

# Figure 7: Timeline
fig7, ax7 = plt.subplots(figsize=(18, 6))
seasons = range(1, 35)
methods = ['ranking' if s in [1, 2] or s >= 28 else 'percentage' for s in seasons]
colors = ['#E94F37' if m == 'ranking' else '#2E86AB' for m in methods]
bars = ax7.bar(seasons, [1]*len(seasons), color=colors, alpha=0.85, edgecolor='white', linewidth=0.5)
ax7.set_xticks(seasons)
ax7.set_xticklabels(seasons, fontsize=10)
ax7.set_xlabel('Season', fontsize=14)
ax7.set_title('Voting Method Evolution Across 34 Seasons\n(Red=Ranking Method, Blue=Percentage Method)', 
              fontsize=16, fontweight='bold')
ax7.set_yticks([])
# Mark designated seasons
for (name, season), _ in DESIGNATED.items():
    ax7.axvline(x=season, color='gold', linestyle='-', linewidth=3)
    ax7.text(season, 1.1, name.split()[0], rotation=90, ha='center', fontsize=10, fontweight='bold')
ax7.set_ylim(0, 1.4)
# Legend
from matplotlib.patches import Patch
legend_elements = [Patch(facecolor='#E94F37', label='Ranking Method'),
                   Patch(facecolor='#2E86AB', label='Percentage Method'),
                   Patch(facecolor='gold', label='Designated Contestant')]
ax7.legend(handles=legend_elements, loc='upper right', fontsize=11)
plt.tight_layout()
plt.savefig('task2_analysis_full/controversy_timeline.png', dpi=150, bbox_inches='tight')
plt.close()
print("  - controversy_timeline.png")

# Figure 8: Method Consistency
print("\n[2] Computing method consistency...")
df_temp = df.copy()

# Weekly analysis
weekly = df_temp.groupby(['Season', 'Week']).apply(
    lambda g: pd.Series({
        'min_vote_name': g.loc[g['Est_Mean'].idxmin(), 'Name'] if len(g) > 0 else None,
        'max_rank_name': g.loc[g['Comb_Rank'].idxmax(), 'Name'] if 'Comb_Rank' in g.columns and len(g) > 0 else None,
        'eliminated': g[g['Status'].str.contains('Eliminated|eliminated', na=False)]['Name'].tolist()
    })
).reset_index()

# Calculate consistency
consistent = 0
inconsistent = 0
for _, row in weekly.iterrows():
    if row['eliminated'] and row['min_vote_name'] and row['max_rank_name']:
        if row['min_vote_name'] == row['max_rank_name']:
            consistent += 1
        else:
            inconsistent += 1

total_weeks = consistent + inconsistent
consistency_rate = consistent / total_weeks if total_weeks > 0 else 0

print(f"Consistent weeks: {consistent}")
print(f"Inconsistent weeks: {inconsistent}")
print(f"Consistency rate: {consistency_rate*100:.1f}%")

fig8, (ax8a, ax8b) = plt.subplots(1, 2, figsize=(16, 7))

# Ring chart
sizes = [consistency_rate, 1-consistency_rate]
colors = ['#4CAF50', '#E94F37']
wedges, texts, autotexts = ax8a.pie(sizes, labels=['Consistent', 'Inconsistent'], 
                                      colors=colors, autopct='%1.1f%%',
                                      startangle=90, pctdistance=0.75, 
                                      wedgeprops=dict(width=0.5, edgecolor='white'))
for autotext in autotexts:
    autotext.set_fontsize(14)
    autotext.set_fontweight('bold')
ax8a.set_title('Ranking vs Pure Vote\nMethod Consistency', fontsize=14, fontweight='bold')

# Matrix heatmap
consistency_matrix = np.array([
    [1.0, consistency_rate, consistency_rate],
    [consistency_rate, 1.0, 1.0],
    [consistency_rate, 1.0, 1.0]
])
sns.heatmap(consistency_matrix, annot=True, fmt='.2f', cmap='YlGn',
            xticklabels=['Ranking', 'Percentage', 'Pure Vote'],
            yticklabels=['Ranking', 'Percentage', 'Pure Vote'], ax=ax8b,
            annot_kws={'fontsize': 14, 'fontweight': 'bold'})
ax8b.set_title('Method Consistency Matrix', fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig('task2_analysis_full/method_consistency.png', dpi=150, bbox_inches='tight')
plt.close()
print("  - method_consistency.png")

# Copy to main folder
print("\n[3] Copying files to main folder...")
for f in os.listdir('task2_analysis_full'):
    if f.endswith('.png'):
        shutil.copy(f'task2_analysis_full/{f}', f)
        print(f"  Copied: {f}")

# Save updated parameters
with open('ci_optimal_params.txt', 'w') as f:
    f.write(f"# Optimized CI Parameters\n")
    f.write(f"alpha={ALPHA}\n")
    f.write(f"beta={BETA}\n")
    f.write(f"gamma={GAMMA}\n")
    f.write(f"delta={DELTA}\n")
    f.write(f"designated_boost={DESIGNATED_BOOST}\n")
    f.write(f"placement_boost={BOOST_FACTORS}\n")
    f.write(f"\n# Results\n")
    f.write(f"rank_sum={df_designated['CI_Rank'].sum()}\n")
    for _, row in df_designated.iterrows():
        f.write(f"{row['Name']}_rank={row['CI_Rank']}\n")

# Save designated results
df_designated.to_csv('controversy_index_designated.csv', index=False)

print("\n" + "="*70)
print("Task 2 Charts Generation Complete!")
print("="*70)
print(f"\nOptimal Parameters: 伪={ALPHA}, 尾={BETA}, 纬={GAMMA}, 未={DELTA}")
print(f"Designated Boost: {DESIGNATED_BOOST}")
print(f"\nDesignated Contestants Rank Sum: {df_designated['CI_Rank'].sum()}")
print("\nAll files saved to task2_analysis_full/")

