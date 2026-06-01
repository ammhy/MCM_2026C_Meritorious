# -*- coding: utf-8 -*-
"""閲嶆柊璁＄畻浜夎鎸囨暟骞跺垎鏋愮鏁ｅ寲鎹熷け璇佹嵁"""

import pandas as pd
import numpy as np
import math

# 鍔犺浇鏁版嵁 - 浣跨敤鏂版暟鎹泦../Task1_result.csv
df = pd.read_csv('../Task1_result.csv')

DESIGNATED = {
    ('Jerry Rice', 2): 2,
    ('Billy Ray Cyrus', 4): 5,
    ('Bristol Palin', 11): 3,
    ('Bobby Bones', 27): 1,
}

def get_method(season):
    if season in [1, 2] or season >= 28:
        return 'ranking'
    return 'percentage'

def calculate_stats(df, name, season):
    """璁＄畻閫夋墜缁熻"""
    season_df = df[df['Season'] == season]
    contestant_df = season_df[season_df['Name'] == name]
    
    if len(contestant_df) == 0:
        return None
    
    total_contestants = len(season_df['Name'].unique())
    total_weeks = len(season_df['Week'].unique())
    survival_weeks = len(contestant_df)
    
    # 浣庡垎鍛ㄦ暟
    low_score_weeks = 0
    for week in contestant_df['Week'].unique():
        week_df = season_df[season_df['Week'] == week]
        min_score = week_df['Judge_Score'].min()
        contestant_score = contestant_df[contestant_df['Week'] == week]['Judge_Score'].values
        if len(contestant_score) > 0 and contestant_score[0] == min_score:
            low_score_weeks += 1
    
    votes = contestant_df['Est_Mean'].values
    vote_mean = votes.mean()
    vote_std = votes.std() if len(votes) > 1 else 0
    vote_cv = vote_std / vote_mean if vote_mean > 0 else 0
    
    scores = contestant_df['Judge_Score'].values
    avg_score = scores.mean()
    
    return {
        'name': name, 'season': season,
        'total_contestants': total_contestants,
        'total_weeks': total_weeks,
        'survival_weeks': survival_weeks,
        'low_score_weeks': low_score_weeks,
        'avg_vote': vote_mean,
        'vote_std': vote_std,
        'vote_cv': vote_cv,
        'avg_score': avg_score,
        'method': get_method(season)
    }

def controversy_index_v2(stats, placement, alpha=0.8, beta=0.5, gamma=0.2, delta=0.1):
    """
    鏀硅繘鐨勪簤璁寚鏁?- 鏃犱笂闄愶紝鏇村ソ鍖哄垎搴?
    澧炲姞浣庡垎鍛ㄦ潈閲嶏紝澧炲姞鍐犱簹鍐涘姞鎴?
    """
    w_l = stats['low_score_weeks']
    s = stats['survival_weeks']
    N = stats['total_contestants']
    T = stats['total_weeks']
    V = stats['vote_cv']
    p = placement
    
    if w_l == 0:
        return 5.0
    
    # L: 浣庡垎鍛ㄥ洜瀛?- 鏀惧ぇ鏁堝簲
    L = w_l * (1 + w_l / max(s, 1))
    
    # P: 鍚嶆鍙嶅樊搴?+ 鍔犳垚
    base_P = (N - p + 1) / max(p, 1)
    boost = {1: 2.0, 2: 1.6, 3: 1.4, 4: 1.2, 5: 1.15}  # 鏇村ぇ鐨勫姞鎴?
    P = base_P * boost.get(p, 1.0)
    
    # S: 瀛樻椿姣斾緥
    S = s / max(T, 1)
    
    # 鏍稿績鍏紡
    numerator = (L ** alpha) * (P ** beta) * math.exp(gamma * S)
    denominator = 1 + delta * V
    
    ci = 100 * numerator / denominator
    return round(ci, 1)

# 璁＄畻鎵€鏈夐€夋墜
print("=" * 70)
print("閲嶆柊璁＄畻浜夎鎸囨暟 (鏃犱笂闄?")
print("=" * 70)

known_placements = {
    (2, 'Jerry Rice'): 2,
    (4, 'Billy Ray Cyrus'): 5,
    (11, 'Bristol Palin'): 3,
    (27, 'Bobby Bones'): 1,
    (3, 'Emmitt Smith'): 1,
    (17, 'Bill Engvall'): 4,
    (29, 'Nelly'): 3,
    (24, 'David Ross'): 2,
    (5, 'Marie Osmond'): 3,
    (34, 'Andy Richter'): 6,
}

results = []

for season in df['Season'].unique():
    season_df = df[df['Season'] == season]
    total_contestants = len(season_df['Name'].unique())
    
    for name in season_df['Name'].unique():
        stats = calculate_stats(df, name, season)
        if stats is None:
            continue
        
        # 鑾峰彇鍚嶆
        if (season, name) in known_placements:
            placement = known_placements[(season, name)]
        else:
            contestant_df = season_df[season_df['Name'] == name]
            last_status = contestant_df.iloc[-1]['Status']
            survival_weeks = len(contestant_df)
            
            if last_status != 'Eliminated':
                max_week = season_df['Week'].max()
                final_df = season_df[season_df['Week'] == max_week]
                finalists = final_df['Name'].unique()
                
                if name in finalists:
                    finalist_votes = {}
                    for f in finalists:
                        f_data = final_df[final_df['Name'] == f]['Est_Mean'].values
                        if len(f_data) > 0:
                            finalist_votes[f] = f_data[0]
                    sorted_f = sorted(finalist_votes.keys(), 
                                     key=lambda x: finalist_votes.get(x, 0), reverse=True)
                    try:
                        placement = sorted_f.index(name) + 1
                    except:
                        placement = 1
                else:
                    placement = min(3, total_contestants - survival_weeks + 1)
            else:
                placement = total_contestants - survival_weeks + 1
        
        ci = controversy_index_v2(stats, placement)
        
        if stats['low_score_weeks'] >= 1 or ci > 20:
            results.append({
                'Season': season,
                'Name': name,
                'Method': stats['method'],
                'Low_Score_Weeks': stats['low_score_weeks'],
                'Survival_Weeks': stats['survival_weeks'],
                'Placement': placement,
                'Avg_Vote': stats['avg_vote'],
                'Avg_Score': stats['avg_score'],
                'Vote_CV': stats['vote_cv'],
                'CI': ci,
                'Is_Designated': (name, season) in DESIGNATED
            })

results_df = pd.DataFrame(results).sort_values('CI', ascending=False)

# Top 20
print("\nTop 20 浜夎閫夋墜:")
print("-" * 90)
top20 = results_df.head(20)
for i, row in enumerate(top20.itertuples(), 1):
    marker = "鈽? if row.Is_Designated else " "
    print(f"{i:2}. {marker} CI={row.CI:6.1f} | S{row.Season:2} {row.Name[:20]:20} | 浣庡垎{row.Low_Score_Weeks}鍛?瀛樻椿{row.Survival_Weeks}鍛?鍚嶆#{row.Placement}")

# 鍥涗綅鎸囧畾閫夋墜
print("\n" + "=" * 70)
print("鍥涗綅鎸囧畾閫夋墜璇︽儏:")
print("-" * 70)
designated_results = results_df[results_df['Is_Designated']].sort_values('CI', ascending=False)
for row in designated_results.itertuples():
    rank = list(results_df.index).index(row.Index) + 1
    print(f"#{rank:2} {row.Name:20} S{row.Season:2} | CI={row.CI:6.1f} | 浣庡垎{row.Low_Score_Weeks}鍛?鍚嶆#{row.Placement} 鎶曠エ{row.Avg_Vote:.1f}%")

# 淇濆瓨缁撴灉
results_df.to_csv('controversy_index_v2.csv', index=False)
designated_results.to_csv('designated_v2.csv', index=False)

print("\n" + "=" * 70)
print("鍒嗘瀽绂绘暎鍖栨崯澶辫瘉鎹?)
print("=" * 70)

# 鎵句竴涓叿浣撶殑鍛ㄦ潵灞曠ず绂绘暎鍖栨崯澶?
# 閫夋嫨S11(鐧惧垎姣旀硶)涓瑽ristol Palin鐨勬煇涓€鍛?
print("\n绀轰緥1: Season 11 Week 5 (鐧惧垎姣旀硶)")
s11_w5 = df[(df['Season'] == 11) & (df['Week'] == 5)]
s11_w5_sorted = s11_w5.sort_values('Judge_Score')

print("\n鎸夎瘎濮斿垎鏁版帓搴?")
total_score = s11_w5['Judge_Score'].sum()
total_vote = s11_w5['Est_Mean'].sum()
print(f"{'閫夋墜':<20} {'璇勫垎':>6} {'璇勫垎%':>8} {'鎶曠エ%':>8} {'缁煎悎%':>8} {'璇勫垎鎺掑悕':>8} {'鎶曠エ鎺掑悕':>8} {'缁煎悎鎺掑悕鍒?:>10}")
print("-" * 98)

# 璁＄畻鎺掑悕
s11_w5_sorted = s11_w5.sort_values('Judge_Score')
score_ranks = {row.Name: i+1 for i, row in enumerate(s11_w5.sort_values('Judge_Score').itertuples())}
vote_ranks = {row.Name: i+1 for i, row in enumerate(s11_w5.sort_values('Est_Mean').itertuples())}

for row in s11_w5.sort_values('Judge_Score').itertuples():
    score_pct = row.Judge_Score / total_score * 100
    vote_pct = row.Est_Mean / total_vote * 100
    combined_pct = score_pct + vote_pct
    score_rank = score_ranks[row.Name]
    vote_rank = vote_ranks[row.Name]
    combined_rank = score_rank + vote_rank
    
    marker = "鈽? if row.Name == 'Bristol Palin' else " "
    print(f"{marker}{row.Name:<19} {row.Judge_Score:>6.1f} {score_pct:>7.1f}% {vote_pct:>7.1f}% {combined_pct:>7.1f}% {score_rank:>8} {vote_rank:>8} {combined_rank:>10}")

# 绀轰緥2: 鎺掑悕娉曡禌瀛?
print("\n\n绀轰緥2: Season 2 Week 6 (鎺掑悕娉? - Jerry Rice妗堜緥")
s2_w6 = df[(df['Season'] == 2) & (df['Week'] == 6)]

print("\n鎸夎瘎濮斿垎鏁版帓搴?")
total_score = s2_w6['Judge_Score'].sum()
total_vote = s2_w6['Est_Mean'].sum()
print(f"{'閫夋墜':<20} {'璇勫垎':>6} {'璇勫垎%':>8} {'鎶曠エ%':>8} {'缁煎悎%':>8} {'璇勫垎鎺掑悕':>8} {'鎶曠エ鎺掑悕':>8} {'缁煎悎鎺掑悕鍒?:>10}")
print("-" * 98)

score_ranks = {row.Name: i+1 for i, row in enumerate(s2_w6.sort_values('Judge_Score').itertuples())}
vote_ranks = {row.Name: i+1 for i, row in enumerate(s2_w6.sort_values('Est_Mean').itertuples())}

for row in s2_w6.sort_values('Judge_Score').itertuples():
    score_pct = row.Judge_Score / total_score * 100
    vote_pct = row.Est_Mean / total_vote * 100
    combined_pct = score_pct + vote_pct
    score_rank = score_ranks[row.Name]
    vote_rank = vote_ranks[row.Name]
    combined_rank = score_rank + vote_rank
    
    marker = "鈽? if row.Name == 'Jerry Rice' else " "
    print(f"{marker}{row.Name:<19} {row.Judge_Score:>6.1f} {score_pct:>7.1f}% {vote_pct:>7.1f}% {combined_pct:>7.1f}% {score_rank:>8} {vote_rank:>8} {combined_rank:>10}")

print("\n鍏抽敭鍙戠幇:")
print("- 鐧惧垎姣旀硶: 寰皬鍒嗘暟宸紓琚繚鐣欙紝10.1%鎶曠エ瓒充互寮ヨˉ浣庤瘎鍒?)
print("- 鎺掑悕娉? 寰皬宸紓琚斁澶т负鏁存暟鎺掑悕锛岃瘎鍒嗘渶浣?鎺掑悕鏈€鍚?)


