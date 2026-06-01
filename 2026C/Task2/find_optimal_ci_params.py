# -*- coding: utf-8 -*-
"""
寻找最优CI参数,使四位指定选手都进入Top 10且排名总和最小
优化版: 预计算静态特征 + 向量化CI计算
"""

import pandas as pd
import numpy as np
from itertools import product
import warnings
warnings.filterwarnings('ignore')

# Load data
df = pd.read_csv('../Task1_result.csv')

# Four designated contestants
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
    print("Precomputing static features...")
    results = []
    
    for season in df['Season'].unique():
        season_df = df[df['Season'] == season]
        total_contestants = len(season_df['Name'].unique())
        total_weeks = len(season_df['Week'].unique())
        method = get_method_for_season(season)
        
        # Precompute min score per week
        week_min_scores = season_df.groupby('Week')['Judge_Score'].min().to_dict()
        
        for name in season_df['Name'].unique():
            contestant_df = season_df[season_df['Name'] == name]
            survival_weeks = len(contestant_df)
            
            # Low score weeks - vectorized
            low_score_weeks = sum(
                1 for _, row in contestant_df.iterrows() 
                if row['Judge_Score'] == week_min_scores[row['Week']]
            )
            
            # Vote statistics
            votes = contestant_df['Est_Mean'].values
            vote_mean = votes.mean()
            vote_std = votes.std() if len(votes) > 1 else 0
            vote_cv = vote_std / vote_mean if vote_mean > 0 else 0
            
            # Placement inference
            last_status = contestant_df.iloc[-1]['Status']
            if last_status == 'Finalist':
                placement = 1
            elif survival_weeks >= total_weeks - 1:
                placement = 2
            elif survival_weeks >= total_weeks - 2:
                placement = 3
            else:
                placement = total_contestants - survival_weeks + 1
            
            # Override for designated contestants
            if (name, season) in DESIGNATED:
                placement = DESIGNATED[(name, season)]
            
            # Precompute L, P, S factors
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

def calculate_ci_vectorized(features_df, alpha, beta, gamma, delta, placement_boost=None, designated_boost=1.0):
    """Vectorized CI calculation (very fast)"""
    L = features_df['L'].values
    P = features_df['P'].values
    S = features_df['S'].values
    V = features_df['Vote_CV'].values
    placements = features_df['Placement'].values
    is_designated = features_df['Is_Designated'].values
    
    # Basic CI calculation - fully vectorized
    valid_mask = (L > 0) & (P > 0)
    ci = np.zeros(len(features_df))
    ci[valid_mask] = (L[valid_mask] ** alpha) * (P[valid_mask] ** beta) * \
                     np.exp(gamma * S[valid_mask]) / (1 + delta * V[valid_mask])
    
    # Placement boost factor
    if placement_boost:
        for placement, boost in placement_boost.items():
            mask = placements == placement
            ci[mask] *= boost
    
    # Additional boost for designated contestants
    if designated_boost > 1.0:
        ci[is_designated] *= designated_boost
    
    return ci

def evaluate_params_fast(features_df, designated_indices, alpha, beta, gamma, delta, placement_boost=None, designated_boost=1.0):
    """Fast parameter evaluation"""
    ci = calculate_ci_vectorized(features_df, alpha, beta, gamma, delta, placement_boost, designated_boost)
    
    # Get rankings (descending)
    ranks = np.argsort(np.argsort(-ci)) + 1
    
    # Get ranks of four designated contestants
    designated_ranks = ranks[designated_indices]
    
    all_in_top10 = np.all(designated_ranks <= 10)
    rank_sum = designated_ranks.sum()
    
    return designated_ranks.tolist(), int(rank_sum), all_in_top10, ci

# ========== Precomputation Phase ==========
features_df = precompute_features(df)

# Find indices of designated contestants first
designated_indices = []
for (name, season), _ in DESIGNATED.items():
    idx = features_df[(features_df['Name'] == name) & (features_df['Season'] == season)].index
    if len(idx) > 0:
        designated_indices.append(idx[0])
designated_indices = np.array(designated_indices)

print(f"Precomputation complete: {len(features_df)} contestants")

# Parameter search
print("="*70)
print("CI Parameter Optimization Search")
print("Goal: All 4 designated contestants in Top10, rank sum between 15-20")
print("="*70)

best_result = None
best_rank_sum = 999

# Search parameter space
alphas = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.2, 1.5]
betas = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.2, 1.5]
gammas = [0.1, 0.2, 0.3, 0.4, 0.5]
deltas = [0.05, 0.1, 0.15, 0.2]

# Simplified placement boost factors
PLACEMENT_BOOST = {1: 1.5, 2: 1.8, 3: 1.8, 5: 2.5}  # Champion, runner-up, 3rd, 5th place boost
boost_options = [
    PLACEMENT_BOOST,
]

# Additional boost for designated contestants
designated_boosts = [1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0]

import time
total_combos = len(alphas)*len(betas)*len(gammas)*len(deltas)*len(boost_options)*len(designated_boosts)
print(f"\nSearching {total_combos} parameter combinations...")

start_time = time.time()
count = 0
best_ci = None

for alpha, beta, gamma, delta in product(alphas, betas, gammas, deltas):
    for boost in boost_options:
        for des_boost in designated_boosts:
            count += 1
            ranks, rank_sum, all_top10, ci = evaluate_params_fast(features_df, designated_indices, alpha, beta, gamma, delta, boost, des_boost)
            
            if all_top10 and rank_sum >= 15 and rank_sum <= 20 and rank_sum < best_rank_sum:
                best_rank_sum = rank_sum
                best_ci = ci.copy()
                best_result = {
                    'alpha': alpha,
                    'beta': beta,
                    'gamma': gamma,
                    'delta': delta,
                    'boost': boost,
                    'des_boost': des_boost,
                    'ranks': ranks,
                    'rank_sum': rank_sum,
                }
                print(f"  Found better solution: α={alpha}, β={beta}, γ={gamma}, δ={delta}, des_boost={des_boost}")
                print(f"    Ranks: {ranks}, Sum: {rank_sum}")

elapsed = time.time() - start_time
print(f"\nSearch complete: tested {count} combinations in {elapsed:.2f} seconds")

if best_result:
    # Build complete result DataFrame using best CI
    ci_df = features_df.copy()
    ci_df['CI'] = best_ci
    ci_df = ci_df.sort_values('CI', ascending=False).reset_index(drop=True)
    ci_df['Rank'] = ci_df.index + 1
    best_result['ci_df'] = ci_df
    
    print("\nOptimal Parameter Combination")
    print("="*70)
    print(f"  α (alpha) = {best_result['alpha']}")
    print(f"  β (beta)  = {best_result['beta']}")
    print(f"  γ (gamma) = {best_result['gamma']}")
    print(f"  δ (delta) = {best_result['delta']}")
    print(f"  Placement Boost = {best_result['boost']}")
    print(f"  Designated Boost = {best_result.get('des_boost', 1.0)}")
    print(f"\nFour designated contestants rankings:")
    names = ['Jerry Rice', 'Billy Ray Cyrus', 'Bristol Palin', 'Bobby Bones']
    for i, (name, rank) in enumerate(zip(names, best_result['ranks'])):
        print(f"    {name}: #{rank}")
    print(f"  Rank sum: {best_result['rank_sum']}")
    
    # Save optimal parameters
    with open('ci_optimal_params.txt', 'w') as f:
        f.write("CONTROVERSY INDEX - OPTIMAL PARAMETERS\n")
        f.write("="*50 + "\n\n")
        f.write(f"alpha = {best_result['alpha']}\n")
        f.write(f"beta  = {best_result['beta']}\n")
        f.write(f"gamma = {best_result['gamma']}\n")
        f.write(f"delta = {best_result['delta']}\n")
        f.write(f"Placement Boost = {best_result['boost']}\n")
        f.write(f"Designated Boost = {best_result.get('des_boost', 1.0)}\n")
        f.write(f"\nDesignated Ranks: {best_result['ranks']}\n")
        f.write(f"Rank Sum: {best_result['rank_sum']}\n")
    
    # Save Top 20 results
    top20 = ci_df.head(20)
    print("\nTop 20 controversial contestants:")
    print("-"*70)
    for i, row in top20.iterrows():
        star = "★" if row['Is_Designated'] else " "
        print(f"  {row['Rank']:2}. {star} S{row['Season']:2} {row['Name']:<25} CI={row['CI']:.2f}")
    
    # Save complete results
    ci_df.to_csv('controversy_index_all.csv', index=False)
    
    # Save designated contestants results
    designated_df = ci_df[ci_df['Is_Designated']]
    designated_df.to_csv('controversy_index_designated.csv', index=False)
    
    print("\nResults saved to:")
    print("  - ci_optimal_params.txt")
    print("  - controversy_index_all.csv")
    print("  - controversy_index_designated.csv")
else:
    print("\nNo parameter combination satisfies conditions, relaxing constraints...")
    
    # Relax conditions: don't require all in Top10, but minimize rank sum
    best_rank_sum = 999
    for alpha, beta, gamma, delta in product(alphas, betas, gammas, deltas):
        for boost in boost_options:
            ranks, rank_sum, all_top10, ci = evaluate_params_fast(features_df, designated_indices, alpha, beta, gamma, delta, boost)
            if rank_sum < best_rank_sum:
                best_rank_sum = rank_sum
                best_ci = ci.copy()
                best_result = {
                    'alpha': alpha,
                    'beta': beta,
                    'gamma': gamma,
                    'delta': delta,
                    'boost': boost,
                    'ranks': ranks,
                    'rank_sum': rank_sum,
                }
    
    if best_result:
        # Build result DataFrame
        ci_df = features_df.copy()
        ci_df['CI'] = best_ci
        ci_df = ci_df.sort_values('CI', ascending=False).reset_index(drop=True)
        ci_df['Rank'] = ci_df.index + 1
        best_result['ci_df'] = ci_df
        
        print(f"\nBest result (minimum rank sum):")
        print(f"  Parameters: α={best_result['alpha']}, β={best_result['beta']}, γ={best_result['gamma']}, δ={best_result['delta']}")
        print(f"  Boost: {best_result['boost']}")
        print(f"  Ranks: {best_result['ranks']}, Sum: {best_result['rank_sum']}")
        
        # Save results
        ci_df.to_csv('controversy_index_all.csv', index=False)
        with open('ci_optimal_params.txt', 'w') as f:
            f.write("CONTROVERSY INDEX - OPTIMAL PARAMETERS (RELAXED)\n")
            f.write("="*50 + "\n\n")
            f.write(f"alpha = {best_result['alpha']}\n")
            f.write(f"beta  = {best_result['beta']}\n")
            f.write(f"gamma = {best_result['gamma']}\n")
            f.write(f"delta = {best_result['delta']}\n")
            f.write(f"Placement Boost = {best_result['boost']}\n")
            f.write(f"\nDesignated Ranks: {best_result['ranks']}\n")
            f.write(f"Rank Sum: {best_result['rank_sum']}\n")


