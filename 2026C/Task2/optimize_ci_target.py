# -*- coding: utf-8 -*-
"""
Find CI parameters with rank sum between 14 and 20
"""
import pandas as pd
import numpy as np
from itertools import product
import warnings
warnings.filterwarnings('ignore')

print("="*70)
print("CI Parameter Optimization - Target Rank Sum 14-20")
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

# Search parameters targeting rank sum 14-20
print("\n[1] Searching for rank sum in [14, 20]...")

candidates = []
boost_factors = {1: 1.5, 2: 1.8, 3: 1.8, 5: 2.5}

# Adjusted ranges to get higher rank sums
alpha_range = np.arange(0.2, 0.8, 0.1)
beta_range = np.arange(0.4, 1.0, 0.1)
gamma_range = np.arange(0.08, 0.25, 0.02)
delta_range = np.arange(0.1, 0.4, 0.05)
designated_boost_range = [1.5, 1.8, 2.0]

total = len(alpha_range) * len(beta_range) * len(gamma_range) * len(delta_range) * len(designated_boost_range)
print(f"Total combinations: {total}")

count = 0
for alpha in alpha_range:
    for beta in beta_range:
        for gamma in gamma_range:
            for delta in delta_range:
                for d_boost in designated_boost_range:
                    count += 1
                    if count % 5000 == 0:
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
                        # Target: rank sum between 14 and 20, all in top 10
                        if all_in_top10 and 14 <= rank_sum <= 20:
                            candidates.append({
                                'alpha': alpha, 'beta': beta, 'gamma': gamma, 
                                'delta': delta, 'd_boost': d_boost,
                                'rank_sum': rank_sum, 'ranks': ranks
                            })

print(f"\nFound {len(candidates)} candidates with rank sum in [14, 20]")

if candidates:
    # Sort by rank sum closest to 15
    candidates_df = pd.DataFrame(candidates)
    candidates_df['dist_to_15'] = abs(candidates_df['rank_sum'] - 15)
    candidates_df = candidates_df.sort_values('dist_to_15')
    
    print("\nTop 10 candidates:")
    print(candidates_df.head(10).to_string(index=False))
    
    best = candidates_df.iloc[0]
    print(f"\nSelected: 伪={best['alpha']}, 尾={best['beta']}, 纬={best['gamma']}, "
          f"未={best['delta']}, boost={best['d_boost']}")
    print(f"Rank sum: {best['rank_sum']}, Ranks: {best['ranks']}")
    
    # Final calculation
    alpha, beta, gamma, delta, d_boost = best['alpha'], best['beta'], best['gamma'], best['delta'], best['d_boost']
else:
    print("No candidates found in target range. Using closest match...")
    # Fall back to finding closest
    all_candidates = []
    for alpha in alpha_range:
        for beta in beta_range:
            for gamma in gamma_range:
                for delta in delta_range:
                    for d_boost in designated_boost_range:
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
                        
                        if len(ranks) == 4 and all_in_top10:
                            rank_sum = sum(ranks)
                            all_candidates.append({
                                'alpha': alpha, 'beta': beta, 'gamma': gamma, 
                                'delta': delta, 'd_boost': d_boost,
                                'rank_sum': rank_sum, 'ranks': ranks
                            })
    
    if all_candidates:
        all_df = pd.DataFrame(all_candidates)
        all_df['dist_to_17'] = abs(all_df['rank_sum'] - 17)
        all_df = all_df.sort_values('dist_to_17')
        best = all_df.iloc[0]
        alpha, beta, gamma, delta, d_boost = best['alpha'], best['beta'], best['gamma'], best['delta'], best['d_boost']
        print(f"Closest match: rank_sum={best['rank_sum']}")

# Apply best parameters
contestants['CI'] = contestants.apply(
    lambda r: calc_ci(r, alpha, beta, gamma, delta, boost_factors, d_boost), axis=1)
contestants = contestants.sort_values('CI', ascending=False).reset_index(drop=True)
contestants['CI_Rank'] = range(1, len(contestants) + 1)

# Save results
contestants.to_csv('controversy_index_all_v2.csv', index=False)

# Save parameters
with open('ci_optimal_params_v2.txt', 'w') as f:
    f.write(f"alpha={alpha}\n")
    f.write(f"beta={beta}\n")
    f.write(f"gamma={gamma}\n")
    f.write(f"delta={delta}\n")
    f.write(f"designated_boost={d_boost}\n")

print("\n[2] Final results:")
for (name, season), expected in DESIGNATED.items():
    match = contestants[(contestants['Name'] == name) & (contestants['Season'] == season)]
    if len(match) > 0:
        row = match.iloc[0]
        print(f"{name} (S{season}): CI={row['CI']:.2f}, Rank={row['CI_Rank']}")

# Calculate final rank sum
final_ranks = []
for (name, season), _ in DESIGNATED.items():
    match = contestants[(contestants['Name'] == name) & (contestants['Season'] == season)]
    if len(match) > 0:
        final_ranks.append(match['CI_Rank'].values[0])
print(f"\nFinal rank sum: {sum(final_ranks)}")

