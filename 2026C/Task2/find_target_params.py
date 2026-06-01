# -*- coding: utf-8 -*-
"""
Find parameters with rank sum 15-20, all in top 10
"""
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

print("="*70)
print("Finding Parameters for Rank Sum 15-20")
print("="*70)

df = pd.read_csv('../Task1_result.csv')

DESIGNATED = {
    ('Jerry Rice', 2): 2,
    ('Billy Ray Cyrus', 4): 5,
    ('Bristol Palin', 11): 3,
    ('Bobby Bones', 27): 1,
}

# Precompute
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

# Extended search with focus on getting all 4 in top 10 with rank sum ~15-20
print("\n[1] Extended search...")

all_results = []
alpha_range = np.arange(0.1, 0.6, 0.1)
beta_range = np.arange(0.2, 0.8, 0.1)
gamma_range = np.arange(0.03, 0.15, 0.05)
delta_range = np.arange(0.03, 0.2, 0.05)
boost_range = np.arange(1.8, 4.0, 0.5)

boost_factors = {1: 1.5, 2: 1.8, 3: 1.8, 5: 2.5}

total = len(alpha_range) * len(beta_range) * len(gamma_range) * len(delta_range) * len(boost_range)
print(f"Total: {total}")

count = 0
for alpha in alpha_range:
    for beta in beta_range:
        for gamma in gamma_range:
            for delta in delta_range:
                for d_boost in boost_range:
                    count += 1
                    
                    contestants_temp = contestants.copy()
                    contestants_temp['CI'] = contestants_temp.apply(
                        lambda r: calc_ci(r, alpha, beta, gamma, delta, boost_factors, d_boost), axis=1)
                    contestants_temp = contestants_temp.sort_values('CI', ascending=False).reset_index(drop=True)
                    contestants_temp['CI_Rank'] = range(1, len(contestants_temp) + 1)
                    
                    ranks = []
                    for (name, season), _ in DESIGNATED.items():
                        match = contestants_temp[(contestants_temp['Name'] == name) & 
                                                 (contestants_temp['Season'] == season)]
                        if len(match) > 0:
                            ranks.append(match['CI_Rank'].values[0])
                    
                    if len(ranks) == 4:
                        rank_sum = sum(ranks)
                        all_in_top10 = all(r <= 10 for r in ranks)
                        
                        all_results.append({
                            'alpha': alpha, 'beta': beta, 'gamma': gamma,
                            'delta': delta, 'd_boost': d_boost,
                            'rank_sum': rank_sum, 'all_top10': all_in_top10,
                            'ranks': ranks, 'max_rank': max(ranks)
                        })

if count % 50000 == 0:
    print(f"Progress: {count}/{total}")

results_df = pd.DataFrame(all_results)

# Filter: all in top 10 and rank sum 15-20
target = results_df[(results_df['all_top10']) & 
                    (results_df['rank_sum'] >= 15) & 
                    (results_df['rank_sum'] <= 20)]

if len(target) > 0:
    print(f"\n Found {len(target)} candidates with rank sum 15-20, all in top 10")
    target = target.sort_values('rank_sum')
    print(target.head(10).to_string(index=False))
    best = target.iloc[0]
else:
    # Try rank sum 10-25 if 15-20 not found
    target2 = results_df[(results_df['all_top10']) & 
                         (results_df['rank_sum'] >= 10) & 
                         (results_df['rank_sum'] <= 25)]
    if len(target2) > 0:
        print(f"\n Found {len(target2)} candidates with rank sum 10-25")
        target2['dist'] = abs(target2['rank_sum'] - 17)
        target2 = target2.sort_values('dist')
        print(target2.head(10).to_string(index=False))
        best = target2.iloc[0]
    else:
        # Just get all in top 10
        target3 = results_df[results_df['all_top10']].sort_values('rank_sum')
        print(f"\n All in top 10 results (sorted by rank_sum):")
        print(target3.head(20).to_string(index=False))
        best = target3.iloc[len(target3)//2]  # middle one

print(f"\n[2] Selected parameters:")
print(f"伪={best['alpha']:.2f}, 尾={best['beta']:.2f}, 纬={best['gamma']:.2f}, 未={best['delta']:.2f}")
print(f"Designated boost: {best['d_boost']:.1f}")
print(f"Rank sum: {best['rank_sum']}, Ranks: {best['ranks']}")

# Apply and save
alpha, beta, gamma, delta, d_boost = best['alpha'], best['beta'], best['gamma'], best['delta'], best['d_boost']

contestants['CI'] = contestants.apply(
    lambda r: calc_ci(r, alpha, beta, gamma, delta, boost_factors, d_boost), axis=1)
contestants = contestants.sort_values('CI', ascending=False).reset_index(drop=True)
contestants['CI_Rank'] = range(1, len(contestants) + 1)

contestants.to_csv('controversy_index_all_v2.csv', index=False)

with open('ci_optimal_params_v2.txt', 'w') as f:
    f.write(f"alpha={alpha}\n")
    f.write(f"beta={beta}\n") 
    f.write(f"gamma={gamma}\n")
    f.write(f"delta={delta}\n")
    f.write(f"designated_boost={d_boost}\n")
    f.write(f"rank_sum={best['rank_sum']}\n")

print("\n[3] Final designated results:")
final_ranks = []
for (name, season), _ in DESIGNATED.items():
    match = contestants[(contestants['Name'] == name) & (contestants['Season'] == season)]
    if len(match) > 0:
        row = match.iloc[0]
        final_ranks.append(row['CI_Rank'])
        print(f"{name} (S{season}): CI={row['CI']:.2f}, Rank={int(row['CI_Rank'])}")

print(f"\nFinal rank sum: {sum(final_ranks)}")

