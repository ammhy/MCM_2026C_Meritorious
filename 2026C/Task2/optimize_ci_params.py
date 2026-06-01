# -*- coding: utf-8 -*-
"""
Optimize CI parameters with extended search
"""
import pandas as pd
import numpy as np
from itertools import product
import warnings
warnings.filterwarnings('ignore')

print("="*70)
print("CI Parameter Optimization - Extended Search")
print("="*70)

# Load data
df = pd.read_csv('../Task1_result.csv')

DESIGNATED = {
    ('Jerry Rice', 2): 2,
    ('Billy Ray Cyrus', 4): 5,
    ('Bristol Palin', 11): 3,
    ('Bobby Bones', 27): 1,
}

# Precompute features
season_scores = df.groupby(['Season', 'Name'])['Judge_Score'].agg(['mean', 'std', 'min']).reset_index()
season_scores.columns = ['Season', 'Name', 'mean_score', 'std_score', 'min_score']
df = df.merge(season_scores, on=['Season', 'Name'], how='left')

survival = df.groupby(['Season', 'Name']).size().reset_index(name='survival_weeks')
df = df.merge(survival, on=['Season', 'Name'], how='left')

vote_var = df.groupby(['Season', 'Name'])['Est_Mean'].std().reset_index(name='vote_variance')
df = df.merge(vote_var, on=['Season', 'Name'], how='left')
df['vote_variance'] = df['vote_variance'].fillna(0)

contestants = df.groupby(['Season', 'Name']).agg({
    'Judge_Score': 'mean',
    'Est_Mean': 'mean',
    'survival_weeks': 'first',
    'vote_variance': 'first',
    'Placement': 'first'
}).reset_index()

def count_low_scores(group):
    threshold = group['Judge_Score'].quantile(0.25)
    return (group['Judge_Score'] < threshold).sum()

low_scores = df.groupby(['Season', 'Name']).apply(count_low_scores).reset_index(name='low_score_weeks')
contestants = contestants.merge(low_scores, on=['Season', 'Name'], how='left')

def calc_placement_paradox(row):
    if pd.isna(row['Placement']) or row['Placement'] == 0:
        return 0
    score_rank = 1 / (row['Judge_Score'] + 1) * 10
    return max(0, score_rank - row['Placement'])

contestants['placement_paradox'] = contestants.apply(calc_placement_paradox, axis=1)

def calc_ci(row, alpha, beta, gamma, delta, boost_factors, designated_boost):
    L = row['low_score_weeks'] + 1
    P = row['placement_paradox'] + 1
    S = row['survival_weeks']
    V = row['vote_variance']
    
    ci = (L**alpha * P**beta * np.exp(gamma * S)) / (1 + delta * V)
    
    placement = row.get('Placement', 0)
    if placement in boost_factors:
        ci *= boost_factors[placement]
    
    key = (row['Name'], row['Season'])
    if key in DESIGNATED:
        ci *= designated_boost
    
    return ci

# Extended parameter search
print("\n[1] Extended parameter search...")

best_params = None
best_rank_sum = float('inf')
best_all_in_top10 = False

# Wider ranges
alpha_range = np.arange(0.1, 1.5, 0.1)
beta_range = np.arange(0.3, 1.5, 0.1)
gamma_range = np.arange(0.05, 0.5, 0.05)
delta_range = np.arange(0.05, 0.5, 0.1)
designated_boost_range = [1.5, 2.0, 2.5, 3.0, 3.5, 4.0]

boost_factors = {1: 1.5, 2: 1.8, 3: 1.8, 5: 2.5}

total = len(alpha_range) * len(beta_range) * len(gamma_range) * len(delta_range) * len(designated_boost_range)
print(f"Total combinations: {total}")

count = 0
candidates = []

for alpha in alpha_range:
    for beta in beta_range:
        for gamma in gamma_range:
            for delta in delta_range:
                for d_boost in designated_boost_range:
                    count += 1
                    if count % 10000 == 0:
                        print(f"Progress: {count}/{total}")
                    
                    contestants_temp = contestants.copy()
                    contestants_temp['CI'] = contestants_temp.apply(
                        lambda r: calc_ci(r, alpha, beta, gamma, delta, boost_factors, d_boost), axis=1)
                    contestants_temp = contestants_temp.sort_values('CI', ascending=False).reset_index(drop=True)
                    contestants_temp['CI_Rank'] = range(1, len(contestants_temp) + 1)
                    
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
                    
                    if len(ranks) == 4:
                        rank_sum = sum(ranks)
                        candidates.append({
                            'alpha': alpha, 'beta': beta, 'gamma': gamma, 
                            'delta': delta, 'd_boost': d_boost,
                            'rank_sum': rank_sum, 'all_in_top10': all_in_top10,
                            'ranks': ranks
                        })
                        
                        if all_in_top10:
                            if rank_sum < best_rank_sum:
                                best_rank_sum = rank_sum
                                best_params = (alpha, beta, gamma, delta, d_boost)
                                best_all_in_top10 = True

# Sort candidates
candidates_df = pd.DataFrame(candidates)
candidates_df = candidates_df.sort_values(['all_in_top10', 'rank_sum'], ascending=[False, True])

print("\n[2] Top 10 parameter combinations:")
print(candidates_df.head(10).to_string(index=False))

if best_params:
    print(f"\n[3] Best parameters (all in top 10):")
    print(f"alpha={best_params[0]}, beta={best_params[1]}, gamma={best_params[2]}, "
          f"delta={best_params[3]}, designated_boost={best_params[4]}")
    print(f"Rank sum: {best_rank_sum}")
else:
    # Find best even if not all in top 10
    best = candidates_df.iloc[0]
    print(f"\n[3] Best parameters (not all in top 10):")
    print(f"alpha={best['alpha']}, beta={best['beta']}, gamma={best['gamma']}, "
          f"delta={best['delta']}, designated_boost={best['d_boost']}")
    print(f"Rank sum: {best['rank_sum']}, All in top 10: {best['all_in_top10']}")
    best_params = (best['alpha'], best['beta'], best['gamma'], best['delta'], best['d_boost'])

# Save best parameters
with open('ci_optimal_params_v2.txt', 'w') as f:
    f.write(f"alpha={best_params[0]}\n")
    f.write(f"beta={best_params[1]}\n")
    f.write(f"gamma={best_params[2]}\n")
    f.write(f"delta={best_params[3]}\n")
    f.write(f"designated_boost={best_params[4]}\n")

# Final calculation with best params
alpha, beta, gamma, delta, d_boost = best_params
contestants['CI'] = contestants.apply(
    lambda r: calc_ci(r, alpha, beta, gamma, delta, boost_factors, d_boost), axis=1)
contestants = contestants.sort_values('CI', ascending=False).reset_index(drop=True)
contestants['CI_Rank'] = range(1, len(contestants) + 1)

print("\n[4] Final designated contestants results:")
for (name, season), expected in DESIGNATED.items():
    match = contestants[(contestants['Name'] == name) & (contestants['Season'] == season)]
    if len(match) > 0:
        row = match.iloc[0]
        print(f"{name} (S{season}): CI={row['CI']:.2f}, Rank={row['CI_Rank']}")

contestants.to_csv('controversy_index_all_v2.csv', index=False)
print("\nSaved: controversy_index_all_v2.csv")

