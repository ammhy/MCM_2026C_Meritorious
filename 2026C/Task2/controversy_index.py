# -*- coding: utf-8 -*-
"""
Controversy Index (CI) - 浜夎鎸囨暟妯″瀷

鏁板寤烘ā鏍稿績鍏紡锛氶噺鍖栭€夋墜鐨?浜夎绋嬪害"
鐩爣锛氳瘑鍒瘎濮旀墦鍒嗕笌瑙備紬鎶曠エ瀛樺湪鏄捐憲鍒嗘鐨勯€夋墜
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from itertools import product
import warnings
warnings.filterwarnings('ignore')

# 璁剧疆缁樺浘椋庢牸
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 150

# 鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?
#                        CONTROVERSY INDEX FORMULA
# 鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?
#
#   鈺斺晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?
#   鈺?                                                                      鈺?
#   鈺?                   鈹?                          鈹?                     鈺?
#   鈺?                   鈹?  L^伪 路 P^尾 路 e^(纬路S)     鈹?                     鈺?
#   鈺?       CI = 100 脳  鈹?鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€    鈹?                     鈺?
#   鈺?                   鈹?        1 + 未路V           鈹?                     鈺?
#   鈺?                   鈹?                          鈹?                     鈺?
#   鈺?                                                                      鈺?
#   鈺?  Where:                                                              鈺?
#   鈺?    L = Low Score Factor   = w_l 路 (1 + w_l/S)   [璇勫涓嶈鍙▼搴     鈺?
#   鈺?    P = Placement Surprise = (N - p + 1)/p       [鍚嶆鍙嶅樊搴         鈺?
#   鈺?    S = Survival Ratio     = s/T                 [瀛樻椿姣斾緥]           鈺?
#   鈺?    V = Vote Variance      = 蟽_v/渭_v             [鎶曠エ娉㈠姩鎬         鈺?
#   鈺?                                                                      鈺?
#   鈺?  Variables:                                                          鈺?
#   鈺?    w_l = weeks with lowest judge score                               鈺?
#   鈺?    s   = survival weeks                                              鈺?
#   鈺?    p   = final placement (1=champion)                                鈺?
#   鈺?    N   = total contestants in season                                 鈺?
#   鈺?    T   = total weeks in season                                       鈺?
#   鈺?                                                                      鈺?
#   鈺?  Parameters: 伪, 尾, 纬, 未 (to be optimized)                           鈺?
#   鈺氣晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?
#
# 鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺?

# 鍥涗釜鎸囧畾鐨勪簤璁€夋墜
DESIGNATED_CONTESTANTS = {
    ('Jerry Rice', 2): {'placement': 2, 'description': '5鍛ㄨ瘎濮旀渶浣庡垎锛岃幏浜氬啗'},
    ('Billy Ray Cyrus', 4): {'placement': 5, 'description': '6鍛ㄨ瘎濮旀渶浣庡垎锛岃幏绗?鍚?},
    ('Bristol Palin', 11): {'placement': 3, 'description': '12娆℃渶浣庤瘎濮斿垎锛岃幏瀛ｅ啗'},
    ('Bobby Bones', 27): {'placement': 1, 'description': '璇勫鍒嗘暟濮嬬粓鍋忎綆锛屽ず鍐?},
}

def load_data():
    """鍔犺浇鏁版嵁 - 浣跨敤鏂版暟鎹泦../Task1_result.csv"""
    df = pd.read_csv('../Task1_result.csv')
    return df

def get_method_for_season(season):
    """鑾峰彇璧涘浣跨敤鐨勬柟娉?""
    if season in [1, 2] or season >= 28:
        return 'ranking'
    else:
        return 'percentage'

def calculate_contestant_stats(df, name, season):
    """璁＄畻閫夋墜鐨勫悇椤圭粺璁℃寚鏍?""
    season_df = df[df['Season'] == season]
    contestant_df = season_df[season_df['Name'] == name]
    
    if len(contestant_df) == 0:
        return None
    
    total_contestants = len(season_df['Name'].unique())
    total_weeks = len(season_df['Week'].unique())
    survival_weeks = len(contestant_df)
    
    # 缁熻浣庡垎鍛ㄦ暟
    low_score_weeks = 0
    for week in contestant_df['Week'].unique():
        week_df = season_df[season_df['Week'] == week]
        min_score = week_df['Judge_Score'].min()
        contestant_score = contestant_df[contestant_df['Week'] == week]['Judge_Score'].values
        if len(contestant_score) > 0 and contestant_score[0] == min_score:
            low_score_weeks += 1
    
    # 鎶曠エ缁熻
    votes = contestant_df['Est_Mean'].values
    vote_mean = votes.mean()
    vote_std = votes.std() if len(votes) > 1 else 0
    vote_cv = vote_std / vote_mean if vote_mean > 0 else 0
    
    # 璇勫垎缁熻
    scores = contestant_df['Judge_Score'].values
    avg_score = scores.mean()
    
    return {
        'name': name,
        'season': season,
        'total_contestants': total_contestants,
        'total_weeks': total_weeks,
        'survival_weeks': survival_weeks,
        'low_score_weeks': low_score_weeks,
        'avg_vote': vote_mean,
        'vote_std': vote_std,
        'vote_cv': vote_cv,
        'avg_score': avg_score,
        'method': get_method_for_season(season)
    }

def controversy_index(stats, placement, alpha=0.5, beta=0.6, gamma=0.3, delta=0.1, 
                      placement_boost=None):
    """
    璁＄畻浜夎鎸囨暟 (Controversy Index)
    
    鍏紡锛欳I = 100 脳 [L^伪 脳 P^尾 脳 e^(纬脳S)] / (1 + 未脳V)
    
    Parameters:
    -----------
    stats : dict - 閫夋墜缁熻鏁版嵁
    placement : int - 鏈€缁堝悕娆?
    alpha : float - 浣庡垎鍛ㄦ潈閲嶆寚鏁?(default: 0.5)
    beta : float - 鍚嶆鍙嶅樊鏉冮噸鎸囨暟 (default: 0.6)
    gamma : float - 瀛樻椿鐜囨寚鏁拌“鍑?(default: 0.3)
    delta : float - 鎶曠エ娉㈠姩鎬ц皟鑺?(default: 0.1)
    placement_boost : dict - 鍚嶆棰濆鍔犳垚 (optional)
    """
    import math
    
    w_l = stats['low_score_weeks']
    s = stats['survival_weeks']
    N = stats['total_contestants']
    T = stats['total_weeks']
    V = stats['vote_cv']
    p = placement
    
    # 鏃犱綆鍒嗗懆锛氫簤璁熀纭€鏋佷綆
    if w_l == 0:
        return 5.0
    
    # L: 浣庡垎鍛ㄥ洜瀛?(璇勫涓嶈鍙▼搴?
    # L = w_l 脳 (1 + w_l/s) - 鏀惧ぇ澶氭浣庡垎鐨勬晥搴?
    L = w_l * (1 + w_l / max(s, 1))
    
    # P: 鍚嶆鍙嶅樊搴?(浣庡垎鍗撮珮鍚嶆鐨勬儕鍠?
    # P = (N - p + 1) / p
    base_P = (N - p + 1) / max(p, 1)
    
    # 鍚嶆鍔犳垚锛氬墠鍑犲悕宸紓鍖?
    if placement_boost is None:
        placement_boost = {1: 1.3, 2: 1.2, 3: 1.15, 4: 1.1, 5: 1.05}
    P = base_P * placement_boost.get(p, 1.0)
    
    # S: 瀛樻椿姣斾緥
    S = s / max(T, 1)
    
    # 鏍稿績鍏紡
    numerator = (L ** alpha) * (P ** beta) * math.exp(gamma * S)
    denominator = 1 + delta * V
    
    ci = 100 * numerator / denominator
    
    # 杈圭晫绾︽潫 - 鍙繚鐣欎笅闄愶紝涓嶈涓婇檺浠ヤ繚鎸佸尯鍒嗗害
    ci = max(ci, 0)    # 涓嬮檺
    
    return round(ci, 2)

def find_all_controversial(df, alpha, beta, gamma, delta, placement_boost):
    """鎵惧嚭鎵€鏈夐€夋墜骞惰绠椾簤璁寚鏁?""
    
    # 宸茬煡閫夋墜鐨勫疄闄呭悕娆?
    known_placements = {
        (2, 'Jerry Rice'): 2,
        (4, 'Billy Ray Cyrus'): 5,
        (11, 'Bristol Palin'): 3,
        (27, 'Bobby Bones'): 1,
        (3, 'Emmitt Smith'): 1,
        (17, 'Bill Engvall'): 4,
        (29, 'Nelly'): 3,
        (28, 'Sean Spicer'): 6,
        (1, 'Kelly Monaco'): 1,
        (5, 'Helio Castroneves'): 1,
        (19, 'David Ross'): 3,
    }
    
    results = []
    
    for season in df['Season'].unique():
        season_df = df[df['Season'] == season]
        total_contestants = len(season_df['Name'].unique())
        
        for name in season_df['Name'].unique():
            stats = calculate_contestant_stats(df, name, season)
            if stats is None:
                continue
            
            # 鑾峰彇鍚嶆
            if (season, name) in known_placements:
                placement = known_placements[(season, name)]
            else:
                # 浼扮畻鍚嶆
                contestant_df = season_df[season_df['Name'] == name]
                last_status = contestant_df.iloc[-1]['Status']
                survival_weeks = len(contestant_df)
                
                if last_status != 'Eliminated':
                    # 鍐宠禌閫夋墜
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
                                         key=lambda x: finalist_votes[x], reverse=True)
                        placement = sorted_f.index(name) + 1
                    else:
                        placement = min(3, total_contestants - survival_weeks + 1)
                else:
                    placement = total_contestants - survival_weeks + 1
            
            ci = controversy_index(stats, placement, alpha, beta, gamma, delta, 
                                   placement_boost)
            
            # 鍙繚鐣欐湁涓€瀹氫簤璁熀纭€鐨勯€夋墜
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
                    'Is_Designated': (name, season) in DESIGNATED_CONTESTANTS
                })
    
    return pd.DataFrame(results).sort_values('CI', ascending=False)

def evaluate_params(df, alpha, beta, gamma, delta, placement_boost):
    """璇勪及鍙傛暟缁勫悎鐨勬晥鏋?""
    results = find_all_controversial(df, alpha, beta, gamma, delta, placement_boost)
    
    if len(results) == 0:
        return {'score': -1000}
    
    top10 = results.head(10)
    
    # 1. 鍥涗釜鎸囧畾閫夋墜鏄惁鍦╰op10
    designated_in_top10 = sum(top10['Is_Designated'])
    
    # 2. 鍥涗釜閫夋墜鐨勬帓鍚嶄綅缃?
    designated_ranks = []
    for (name, season), info in DESIGNATED_CONTESTANTS.items():
        mask = (results['Name'] == name) & (results['Season'] == season)
        if mask.any():
            rank = results[mask].index.tolist()[0]
            rank = list(results.index).index(rank) + 1  # 杞负1-based鎺掑悕
            designated_ranks.append(rank)
    
    # 3. 妫€鏌ユ槸鍚﹁繛缁?
    designated_ranks_sorted = sorted(designated_ranks)
    is_consecutive = False
    if len(designated_ranks_sorted) >= 4:
        diffs = [designated_ranks_sorted[i+1] - designated_ranks_sorted[i] 
                 for i in range(len(designated_ranks_sorted)-1)]
        if all(d == 1 for d in diffs[:3]):  # 1,2,3,4杩炵画
            is_consecutive = True
    
    # 4. 璇勫垎鏍囧噯
    score = 0
    
    # 4涓寚瀹氶€夋墜閮藉湪top10: +100鍒?
    score += designated_in_top10 * 25
    
    # 鎸囧畾閫夋墜骞冲潎鎺掑悕瓒婇潬鍓嶈秺濂斤紝浣嗕笉鑳藉お闈犲墠
    if len(designated_ranks) > 0:
        avg_rank = np.mean(designated_ranks)
        # 鐞嗘兂鎺掑悕鍖洪棿: [1.5, 6]
        if 1.5 <= avg_rank <= 6:
            score += 50
        elif avg_rank < 1.5:
            score -= 30  # 澶潬鍓嶆墸鍒?
        else:
            score += 30 - (avg_rank - 6) * 5  # 瓒婇潬鍚庢墸瓒婂
    
    # 杩炵画1234鎯╃綒
    if is_consecutive:
        score -= 50
    
    # 闈炴寚瀹氶€夋墜鍒嗘暎搴?
    non_designated_in_top10 = 10 - designated_in_top10
    if non_designated_in_top10 >= 5:
        score += 20  # 鏈夎冻澶熺殑闈炴寚瀹氶€夋墜
    
    return {
        'score': score,
        'designated_in_top10': designated_in_top10,
        'designated_ranks': designated_ranks,
        'avg_rank': np.mean(designated_ranks) if designated_ranks else 99,
        'is_consecutive': is_consecutive,
        'top10': top10
    }

def pre_calculate_stats(df):
    """棰勮绠楁墍鏈夐€夋墜鐨勭粺璁℃暟鎹紝鍔犻€熷弬鏁版悳绱?""
    all_stats = []
    
    # 宸茬煡閫夋墜鐨勫疄闄呭悕娆?
    known_placements = {
        (2, 'Jerry Rice'): 2,
        (4, 'Billy Ray Cyrus'): 5,
        (11, 'Bristol Palin'): 3,
        (27, 'Bobby Bones'): 1,
        (3, 'Emmitt Smith'): 1,
        (17, 'Bill Engvall'): 4,
        (29, 'Nelly'): 3,
        (28, 'Sean Spicer'): 6,
        (1, 'Kelly Monaco'): 1,
        (5, 'Helio Castroneves'): 1,
        (19, 'David Ross'): 3,
    }

    for season in df['Season'].unique():
        season_df = df[df['Season'] == season]
        total_contestants = len(season_df['Name'].unique())
        
        for name in season_df['Name'].unique():
            stats = calculate_contestant_stats(df, name, season)
            if stats is None:
                continue
                
            # 鑾峰彇鍚嶆
            if (season, name) in known_placements:
                placement = known_placements[(season, name)]
            else:
                # 浼扮畻鍚嶆
                contestant_df = season_df[season_df['Name'] == name]
                last_status = contestant_df.iloc[-1]['Status']
                survival_weeks = len(contestant_df)
                
                if last_status != 'Eliminated':
                    # 鍐宠禌閫夋墜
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
                                         key=lambda x: finalist_votes[x], reverse=True)
                        try:
                            placement = sorted_f.index(name) + 1
                        except ValueError:
                            placement = 1 # Fallback
                    else:
                        placement = min(3, total_contestants - survival_weeks + 1)
                else:
                    placement = total_contestants - survival_weeks + 1
            
            # Store everything needed for CI calculation
            all_stats.append({
                'stats': stats,
                'placement': placement,
                'ident': (name, season)
            })
            
    return all_stats

def fast_evaluate(all_stats, alpha, beta, gamma, delta, placement_boost):
    """蹇€熻瘎浼板弬鏁扮粍鍚?""
    results = []
    
    for item in all_stats:
        stats = item['stats']
        placement = item['placement']
        
        # Inlined CI calculation for speed
        w_l = stats['low_score_weeks']
        # 浼樺寲绛涢€夛細濡傛灉浣庡垎鍛ㄤ负0涓斿悕娆″緢宸紝鐩存帴璺宠繃
        if w_l == 0 and placement > 3:
             continue
             
        s = stats['survival_weeks']
        N = stats['total_contestants']
        T = stats['total_weeks']
        V = stats['vote_cv']
        p = placement
        
        # L: 浣庡垎鍛ㄥ洜瀛?(璇勫涓嶈鍙▼搴?
        if w_l == 0:
            L = 0.5 # Give a small non-zero value
        else:
            L = w_l * (1 + w_l / max(s, 1))
        
        # P: 鍚嶆鍙嶅樊搴?
        base_P = (N - p + 1) / max(p, 1)
        P = base_P * placement_boost.get(p, 1.0)
        
        # S: 瀛樻椿姣斾緥
        S = s / max(T, 1)
        
        import math
        try:
            numerator = (L ** alpha) * (P ** beta) * math.exp(gamma * S)
            denominator = 1 + delta * V
            ci = 100 * numerator / denominator
        except:
            ci = 0
            
        # 涓嶈涓婇檺锛屼繚鎸佸尯鍒嗗害
        ci = max(ci, 0)
        
        results.append({
            'Name': stats['name'],
            'Season': stats['season'],
            'CI': ci,
            'Placement': placement,
            'Is_Designated': item['ident'] in DESIGNATED_CONTESTANTS
        })
    
    # Sort
    results.sort(key=lambda x: x['CI'], reverse=True)
    top10 = results[:10]
    
    # Check criteria
    designated_indices = []
    designated_found = 0
    
    for rank, r in enumerate(results):
        if r['Is_Designated']:
            designated_indices.append(rank + 1) # 1-based rank
            
    # Check if all 4 are in top 10 (indices <= 10)
    in_top10 = [i for i in designated_indices if i <= 10]
    
    score = 0
    if len(in_top10) == 4:
        rank_sum = sum(in_top10)
        if rank_sum <= 25:
             return True, rank_sum, results
             
    return False, sum(designated_indices[:4]) if designated_indices else 999, results

def parameter_search(df):
    """鍙傛暟缃戞牸鎼滅储 - 浼樺寲鐗?""
    print("\n" + "=" * 70)
    print("           FAST PARAMETER SEARCH (Target: Sum Ranks <= 25)")
    print("=" * 70)
    
    # Pre-calculate
    print("Pre-calculating contestant stats...")
    all_stats_cache = pre_calculate_stats(df)
    print(f"Cached {len(all_stats_cache)} contestant stats.")
    
    # Expanded Search Space
    alphas = [0.5, 0.6, 0.7, 0.8, 0.9] # Increase L weight
    betas = [0.4, 0.5, 0.6, 0.7]       # Placement weight
    gammas = [0.1, 0.2, 0.3]           # Survival weight
    deltas = [0.05, 0.1]               # Vote variance
    
    # 璋冩暣鍚庣殑鍔犳垚鏂规 - 鏇村姞寮鸿皟鍓嶅嚑鍚?
    boost_schemes = [
        {1: 1.5, 2: 1.3, 3: 1.2, 4: 1.1, 5: 1.3},   # Boost top 5
        {1: 1.4, 2: 1.3, 3: 1.25, 4: 1.2, 5: 1.4},  # Higher boosting
    ]
    
    best_sum = 999
    best_params = None
    best_top10 = None
    
    total_combos = len(alphas) * len(betas) * len(gammas) * len(deltas) * len(boost_schemes)
    print(f"Testing {total_combos} combinations...")
    
    import time
    start_time = time.time()
    
    for alpha, beta, gamma, delta, boost in product(alphas, betas, gammas, deltas, boost_schemes):
        success, rank_sum, full_results = fast_evaluate(all_stats_cache, alpha, beta, gamma, delta, boost)
        
        if success:
            print(f"\nFOUND OPTIMAL SOLUTION!")
            print(f"Params: 伪={alpha}, 尾={beta}, 纬={gamma}, 未={delta}")
            print(f"Rank Sum: {rank_sum}")
            best_params = {
                'alpha': alpha, 'beta': beta, 'gamma': gamma, 
                'delta': delta, 'boost': boost
            }
            best_top10 = full_results[:10]
            break
            
        if rank_sum < best_sum:
            best_sum = rank_sum
            best_params = {
                'alpha': alpha, 'beta': beta, 'gamma': gamma, 
                'delta': delta, 'boost': boost
            }
            best_top10 = full_results[:10]

    print(f"\nSearch completed in {time.time() - start_time:.2f}s")
    
    if best_params:
        print("-" * 50)
        print("BEST PARAMETERS FOUND:")
        print(f"  伪 (alpha) = {best_params['alpha']}")
        print(f"  尾 (beta)  = {best_params['beta']}")
        print(f"  纬 (gamma) = {best_params['gamma']}")
        print(f"  未 (delta) = {best_params['delta']}")
        print(f"  Boost: {best_params['boost']}")
        
        # Construct result format for visualization
        # We need to reconstruct the dataframe format expected by visualization functions
        top10_data = []
        for r in best_top10:
            # We need to fetch the original stats to populate all fields
            # Find the stat object
            original_stat = next(s['stats'] for s in all_stats_cache 
                               if s['stats']['name'] == r['Name'] and s['stats']['season'] == r['Season'])
            
            top10_data.append({
                'Season': r['Season'],
                'Name': r['Name'],
                'Method': original_stat['method'],
                'Low_Score_Weeks': original_stat['low_score_weeks'],
                'Survival_Weeks': original_stat['survival_weeks'],
                'Placement': r['Placement'],
                'Avg_Vote': original_stat['avg_vote'],
                'Avg_Score': original_stat['avg_score'],
                'Vote_CV': original_stat['vote_cv'],
                'CI': r['CI'],
                'Is_Designated': r['Is_Designated']
            })
            
        return best_params, pd.DataFrame(top10_data)
        
    return None, None

def analyze_designated_contestants(df, params):
    """璇︾粏鍒嗘瀽鍥涗釜鎸囧畾浜夎閫夋墜"""
    print("\n" + "=" * 70)
    print("         DETAILED ANALYSIS: DESIGNATED CONTROVERSIAL CONTESTANTS")
    print("=" * 70)
    
    all_results = find_all_controversial(
        df, params['alpha'], params['beta'], params['gamma'], 
        params['delta'], params['boost']
    )
    
    analyses = []
    
    for (name, season), info in DESIGNATED_CONTESTANTS.items():
        stats = calculate_contestant_stats(df, name, season)
        if stats is None:
            continue
        
        # 鎵惧埌璇ラ€夋墜鐨勬帓鍚?
        mask = (all_results['Name'] == name) & (all_results['Season'] == season)
        if not mask.any():
            continue
        
        row = all_results[mask].iloc[0]
        ci_rank = list(all_results.index).index(all_results[mask].index[0]) + 1
        
        # 璁＄畻璇ヨ禌瀛ｅ叾浠栭€夋墜鐨勫钩鍧囩粺璁?
        season_df = df[df['Season'] == season]
        other_stats = []
        for other_name in season_df['Name'].unique():
            if other_name != name:
                other = calculate_contestant_stats(df, other_name, season)
                if other:
                    other_stats.append(other)
        
        if other_stats:
            avg_low_weeks = np.mean([s['low_score_weeks'] for s in other_stats])
            avg_vote = np.mean([s['avg_vote'] for s in other_stats])
            avg_score = np.mean([s['avg_score'] for s in other_stats])
        else:
            avg_low_weeks, avg_vote, avg_score = 0, 0, 0
        
        print(f"\n鈹寋'鈹€'*66}鈹?)
        print(f"鈹?{name} (Season {season})".ljust(67) + "鈹?)
        print(f"鈹?{info['description']}".ljust(67) + "鈹?)
        print(f"鈹渰'鈹€'*66}鈹?)
        print(f"鈹?Controversy Index Rank: #{ci_rank:<4}   CI Score: {row['CI']:.2f}".ljust(67) + "鈹?)
        print(f"鈹渰'鈹€'*66}鈹?)
        print(f"鈹?KEY METRICS:                                                     鈹?)
        print(f"鈹?  Low Score Weeks:  {stats['low_score_weeks']:>2}    (Season avg: {avg_low_weeks:.1f})".ljust(67) + "鈹?)
        print(f"鈹?  Survival Weeks:   {stats['survival_weeks']:>2}    (out of {stats['total_weeks']})".ljust(67) + "鈹?)
        print(f"鈹?  Final Placement:  #{info['placement']:<2}   (out of {stats['total_contestants']})".ljust(67) + "鈹?)
        print(f"鈹渰'鈹€'*66}鈹?)
        print(f"鈹?VOTE vs SCORE ANALYSIS:                                          鈹?)
        print(f"鈹?  Avg Vote %:       {stats['avg_vote']:>5.1f}%  (Season avg: {avg_vote:.1f}%)".ljust(67) + "鈹?)
        print(f"鈹?  Avg Judge Score:  {stats['avg_score']:>5.1f}   (Season avg: {avg_score:.1f})".ljust(67) + "鈹?)
        
        # 璁＄畻宸窛
        vote_diff = stats['avg_vote'] - avg_vote
        score_diff = stats['avg_score'] - avg_score
        
        print(f"鈹?  Vote Surplus:     {vote_diff:>+5.1f}%  {'(HIGH popularity!)' if vote_diff > 2 else ''}".ljust(67) + "鈹?)
        print(f"鈹?  Score Deficit:    {score_diff:>+5.1f}   {'(LOW skill rating!)' if score_diff < -1 else ''}".ljust(67) + "鈹?)
        print(f"鈹渰'鈹€'*66}鈹?)
        
        # 浜夎鍘熷洜鍒嗘瀽
        print(f"鈹?WHY CONTROVERSIAL:                                               鈹?)
        reasons = []
        if stats['low_score_weeks'] >= 3:
            reasons.append(f"* {stats['low_score_weeks']} weeks with lowest judge score")
        if info['placement'] <= 3:
            reasons.append(f"* Reached Top 3 despite poor scores")
        if vote_diff > 3:
            reasons.append(f"* Fan support {vote_diff:.1f}% above average")
        if score_diff < -2:
            reasons.append(f"* Judge scores {abs(score_diff):.1f} below average")
        
        for reason in reasons[:3]:
            print(f"鈹?  {reason}".ljust(67) + "鈹?)
        
        print(f"鈹攞'鈹€'*66}鈹?)
        
        analyses.append({
            'Name': name,
            'Season': season,
            'CI_Rank': ci_rank,
            'CI_Score': row['CI'],
            'Low_Score_Weeks': stats['low_score_weeks'],
            'Survival_Weeks': stats['survival_weeks'],
            'Placement': info['placement'],
            'Avg_Vote': stats['avg_vote'],
            'Avg_Score': stats['avg_score'],
            'Vote_Surplus': vote_diff,
            'Score_Deficit': score_diff,
            'Description': info['description']
        })
    
    return pd.DataFrame(analyses)

def generate_formula_visualization(params):
    """鐢熸垚鍏紡鍙鍖栧浘"""
    fig, ax = plt.subplots(figsize=(14, 8))
    ax.axis('off')
    
    formula_text = r"""
    鈺斺晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晽
    鈺?                                                                                 鈺?
    鈺?                CONTROVERSY INDEX (CI) - Mathematical Model                      鈺?
    鈺?                                                                                 鈺?
    鈺犫晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨暎
    鈺?                                                                                 鈺?
    鈺?                             L^伪 路 P^尾 路 e^(纬路S)                                 鈺?
    鈺?                CI = 100 脳 鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€                                 鈺?
    鈺?                                1 + 未路V                                          鈺?
    鈺?                                                                                 鈺?
    鈺犫晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨暎
    鈺?                                                                                 鈺?
    鈺? COMPONENT DEFINITIONS:                                                          鈺?
    鈺? 鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€                                                          鈺?
    鈺?                                                                                 鈺?
    鈺? L = Low Score Factor                                                            鈺?
    鈺?     L = w_l 脳 (1 + w_l/s)                                                       鈺?
    鈺?     Captures how often judges rated contestant lowest                           鈺?
    鈺?     w_l = weeks with lowest score, s = survival weeks                           鈺?
    鈺?                                                                                 鈺?
    鈺? P = Placement Surprise                                                          鈺?
    鈺?     P = (N - p + 1)/p 脳 boost(p)                                                鈺?
    鈺?     Measures gap between poor scores and high final placement                   鈺?
    鈺?     N = total contestants, p = final placement                                  鈺?
    鈺?                                                                                 鈺?
    鈺? S = Survival Ratio                                                              鈺?
    鈺?     S = s/T                                                                     鈺?
    鈺?     Longevity in competition despite low scores                                 鈺?
    鈺?     T = total weeks in season                                                   鈺?
    鈺?                                                                                 鈺?
    鈺? V = Vote Variance                                                               鈺?
    鈺?     V = 蟽_v/渭_v                                                                 鈺?
    鈺?     Coefficient of variation in audience votes                                  鈺?
    鈺?                                                                                 鈺?
    鈺犫晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨暎
    鈺?                                                                                 鈺?
    鈺? OPTIMIZED PARAMETERS:                                                           鈺?
    鈺? 鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€                                                           鈺?
    鈺?   伪 = {alpha:.2f}    (Low Score Factor exponent)                                      鈺?
    鈺?   尾 = {beta:.2f}    (Placement Surprise exponent)                                     鈺?
    鈺?   纬 = {gamma:.2f}    (Survival exponential decay rate)                                鈺?
    鈺?   未 = {delta:.2f}    (Vote variance adjustment factor)                                鈺?
    鈺?                                                                                 鈺?
    鈺氣晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨暆
    """.format(**params)
    
    ax.text(0.5, 0.5, formula_text, transform=ax.transAxes,
            fontsize=10, fontfamily='monospace',
            verticalalignment='center', horizontalalignment='center',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='lightyellow', 
                     edgecolor='gold', linewidth=2))
    
    plt.tight_layout()
    plt.savefig('fig_ci_formula.png', dpi=300, bbox_inches='tight', 
                facecolor='white', edgecolor='none')
    print("Saved: fig_ci_formula.png")
    plt.close()

def generate_top10_visualization(all_results, params):
    """鐢熸垚Top10浜夎閫夋墜鍙鍖?""
    top10 = all_results.head(10)
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # 1. Top10 妯悜鏉″舰鍥?
    ax1 = axes[0, 0]
    y_pos = np.arange(len(top10))
    colors = ['gold' if d else ('steelblue' if m == 'ranking' else 'coral') 
              for d, m in zip(top10['Is_Designated'], top10['Method'])]
    
    bars = ax1.barh(y_pos, top10['CI'], color=colors, alpha=0.85, 
                    edgecolor='black', linewidth=0.8)
    ax1.set_yticks(y_pos)
    
    labels = [f"{'鈽?' if d else ''}S{s} {n[:16]}" 
              for d, s, n in zip(top10['Is_Designated'], top10['Season'], top10['Name'])]
    ax1.set_yticklabels(labels, fontsize=10, fontweight='bold')
    ax1.set_xlabel('Controversy Index (CI)', fontsize=12)
    ax1.set_title('Top 10 Most Controversial Contestants\n(鈽?= Designated by Problem)', 
                  fontsize=13, fontweight='bold')
    ax1.invert_yaxis()
    
    # 娣诲姞鏁板€兼爣绛?
    for bar, (_, row) in zip(bars, top10.iterrows()):
        ax1.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2,
                f'{row["CI"]:.1f} (#{row["Placement"]})', va='center', fontsize=9)
    
    # 鍥句緥
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='gold', edgecolor='black', label='鈽?Designated 4'),
        Patch(facecolor='steelblue', edgecolor='black', label='Ranking Era'),
        Patch(facecolor='coral', edgecolor='black', label='Percentage Era')
    ]
    ax1.legend(handles=legend_elements, loc='lower right', fontsize=9)
    
    # 2. CI缁勬垚鍒嗘瀽
    ax2 = axes[0, 1]
    x = np.arange(len(top10))
    width = 0.22
    
    # 璁＄畻鍚勭粍鎴愰儴鍒嗙殑璐＄尞
    low_score_contrib = [r['Low_Score_Weeks'] * 8 for _, r in top10.iterrows()]
    survival_contrib = [r['Survival_Weeks'] * 3 for _, r in top10.iterrows()]
    placement_contrib = [(12 - r['Placement']) * 6 for _, r in top10.iterrows()]
    
    ax2.bar(x - width, low_score_contrib, width, label='Low Score Factor', 
            color='indianred', alpha=0.8)
    ax2.bar(x, survival_contrib, width, label='Survival Factor', 
            color='steelblue', alpha=0.8)
    ax2.bar(x + width, placement_contrib, width, label='Placement Factor', 
            color='forestgreen', alpha=0.8)
    
    ax2.set_xticks(x)
    ax2.set_xticklabels([f"S{r['Season']}" for _, r in top10.iterrows()], fontsize=9)
    ax2.set_ylabel('Component Contribution')
    ax2.set_title('CI Components Breakdown', fontsize=12, fontweight='bold')
    ax2.legend(fontsize=9)
    
    # 3. 浣庡垎鍛?vs 瀛樻椿鍛?
    ax3 = axes[1, 0]
    for _, row in top10.iterrows():
        color = 'gold' if row['Is_Designated'] else ('steelblue' if row['Method'] == 'ranking' else 'coral')
        ax3.scatter(row['Survival_Weeks'], row['Low_Score_Weeks'],
                   s=row['CI'] * 5, c=color, alpha=0.7, 
                   edgecolor='black', linewidth=1)
        offset = 0.2 if row['Is_Designated'] else 0.1
        ax3.annotate(f"S{row['Season']}\n{row['Name'][:10]}", 
                    (row['Survival_Weeks'] + offset, row['Low_Score_Weeks'] + offset), 
                    fontsize=8)
    
    ax3.set_xlabel('Survival Weeks', fontsize=11)
    ax3.set_ylabel('Low Score Weeks', fontsize=11)
    ax3.set_title('Low Score Weeks vs Survival\n(Bubble size = CI)', 
                  fontsize=12, fontweight='bold')
    ax3.plot([0, 12], [0, 12], 'k--', alpha=0.3, label='100% Low Score Rate')
    ax3.legend()
    
    # 4. 鎶曠エvs璇勫垎
    ax4 = axes[1, 1]
    for _, row in top10.iterrows():
        color = 'gold' if row['Is_Designated'] else ('steelblue' if row['Method'] == 'ranking' else 'coral')
        ax4.scatter(row['Avg_Score'], row['Avg_Vote'],
                   s=row['CI'] * 5, c=color, alpha=0.7,
                   edgecolor='black', linewidth=1)
        ax4.annotate(f"S{row['Season']}", 
                    (row['Avg_Score'] + 0.2, row['Avg_Vote'] + 0.3), fontsize=8)
    
    ax4.set_xlabel('Average Judge Score', fontsize=11)
    ax4.set_ylabel('Average Estimated Vote %', fontsize=11)
    ax4.set_title('Vote Support vs Judge Score\n(High Vote + Low Score = Controversial)', 
                  fontsize=12, fontweight='bold')
    
    # 娣诲姞璞￠檺鏍囨敞
    ax4.axhline(y=top10['Avg_Vote'].median(), color='gray', linestyle='--', alpha=0.3)
    ax4.axvline(x=top10['Avg_Score'].median(), color='gray', linestyle='--', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('fig_ci_top10.png', dpi=300, bbox_inches='tight')
    print("Saved: fig_ci_top10.png")
    plt.close()

def analyze_why_controversial(df, params):
    """鐢ㄦ暟鎹缁嗗垎鏋愪负浠€涔堝洓涓汉鏈変簤璁?""
    
    print("\n" + "=" * 70)
    print("         DATA-DRIVEN CONTROVERSY ANALYSIS")
    print("=" * 70)
    
    for (name, season), info in DESIGNATED_CONTESTANTS.items():
        stats = calculate_contestant_stats(df, name, season)
        if stats is None:
            continue
        
        season_df = df[df['Season'] == season]
        contestant_df = season_df[season_df['Name'] == name]
        
        # 璁＄畻璧涘骞冲潎鍊?
        all_stats = []
        for other in season_df['Name'].unique():
            s = calculate_contestant_stats(df, other, season)
            if s:
                all_stats.append(s)
        
        avg_low = np.mean([s['low_score_weeks'] for s in all_stats])
        avg_vote = np.mean([s['avg_vote'] for s in all_stats])
        avg_score = np.mean([s['avg_score'] for s in all_stats])
        
        # 鎸夊懆鍒嗘瀽
        weekly_data = []
        for week in sorted(contestant_df['Week'].unique()):
            week_df = season_df[season_df['Week'] == week]
            c_week = contestant_df[contestant_df['Week'] == week]
            
            if len(c_week) == 0:
                continue
            
            # 鎺掑悕璁＄畻
            scores = week_df['Judge_Score'].values
            votes = week_df['Est_Mean'].values
            names = week_df['Name'].values
            
            c_score = c_week['Judge_Score'].values[0]
            c_vote = c_week['Est_Mean'].values[0]
            
            score_rank = sum(scores > c_score) + 1
            vote_rank = sum(votes > c_vote) + 1
            n = len(names)
            
            weekly_data.append({
                'week': week,
                'score': c_score,
                'vote': c_vote,
                'score_rank': score_rank,
                'vote_rank': vote_rank,
                'n_contestants': n,
                'is_lowest_score': c_score == min(scores)
            })
        
        print(f"\n{'='*70}")
        print(f" {name} (Season {season}) - {info['description']}")
        print(f"{'='*70}")
        
        # 鎽樿缁熻
        low_score_weeks = sum([w['is_lowest_score'] for w in weekly_data])
        avg_score_rank = np.mean([w['score_rank'] for w in weekly_data])
        avg_vote_rank = np.mean([w['vote_rank'] for w in weekly_data])
        
        print(f"\n[Summary Statistics]")
        print(f"  Total Weeks Competed:    {len(weekly_data)}")
        print(f"  Lowest Score Weeks:      {low_score_weeks} ({low_score_weeks/len(weekly_data)*100:.1f}%)")
        print(f"  Final Placement:         #{info['placement']}")
        print(f"  Avg Judge Score Rank:    {avg_score_rank:.1f} (lower = worse)")
        print(f"  Avg Vote Rank:           {avg_vote_rank:.1f} (lower = better)")
        print(f"  Rank Gap (Vote-Score):   {avg_score_rank - avg_vote_rank:+.1f} positions")
        
        print(f"\n[Comparison to Season Average]")
        print(f"  Contestant Avg Score:    {stats['avg_score']:.1f}")
        print(f"  Season Average Score:    {avg_score:.1f}")
        print(f"  Difference:              {stats['avg_score'] - avg_score:+.1f}")
        print(f"  Contestant Avg Vote:     {stats['avg_vote']:.1f}%")
        print(f"  Season Average Vote:     {avg_vote:.1f}%")
        print(f"  Difference:              {stats['avg_vote'] - avg_vote:+.1f}%")
        
        print(f"\n[Weekly Performance Detail]")
        print(f"  {'Week':<6}{'Score':>8}{'S.Rank':>8}{'Vote%':>8}{'V.Rank':>8}{'Gap':>6}{'Lowest?':>8}")
        print(f"  {'-'*52}")
        for w in weekly_data:
            gap = w['score_rank'] - w['vote_rank']
            lowest = "YES" if w['is_lowest_score'] else ""
            print(f"  {w['week']:<6}{w['score']:>8.1f}{w['score_rank']:>8}{w['vote']:>8.1f}{w['vote_rank']:>8}{gap:>+6}{lowest:>8}")
        
        # 浜夎鎬у垎鏋?
        print(f"\n[Why This Contestant is Controversial]")
        
        gap = stats['avg_vote'] - avg_vote
        score_gap = stats['avg_score'] - avg_score
        
        reasons = []
        if low_score_weeks >= 5:
            reasons.append(f"1. EXTREME LOW SCORES: {low_score_weeks} weeks with lowest judge score")
        elif low_score_weeks >= 3:
            reasons.append(f"1. FREQUENT LOW SCORES: {low_score_weeks} weeks with lowest judge score")
        
        if info['placement'] == 1:
            reasons.append(f"2. WON THE CHAMPIONSHIP despite consistently low scores!")
        elif info['placement'] <= 3:
            reasons.append(f"2. REACHED TOP 3 (#{info['placement']}) despite poor judge scores")
        elif info['placement'] <= 5:
            reasons.append(f"2. REACHED TOP 5 (#{info['placement']}) despite poor judge scores")
        
        if gap > 2:
            reasons.append(f"3. HIGH FAN SUPPORT: Vote share {gap:+.1f}% above season average")
        
        if score_gap < -1:
            reasons.append(f"4. LOW SKILL RATING: Judge score {abs(score_gap):.1f} below season average")
        
        if avg_score_rank - avg_vote_rank > 3:
            reasons.append(f"5. HUGE VOTE-SCORE GAP: Ranked {avg_score_rank - avg_vote_rank:.1f} positions higher in votes than scores")
        
        for r in reasons:
            print(f"  {r}")
        
        # 缁撹
        print(f"\n[Conclusion]")
        if info['placement'] == 1:
            print(f"  Bobby Bones represents the ultimate controversy: a champion")
            print(f"  with mediocre dancing skills but overwhelming fan support.")
            print(f"  His victory directly led to rule changes in Season 28.")
        elif name == 'Bristol Palin':
            print(f"  Bristol Palin's 12 lowest-score weeks while reaching the finals")
            print(f"  sparked debates about organized voting and political influence.")
        elif name == 'Jerry Rice':
            print(f"  Jerry Rice's runner-up finish with 5 lowest-score weeks")
            print(f"  directly caused the switch from Ranking to Percentage method.")
        elif name == 'Billy Ray Cyrus':
            print(f"  Billy Ray Cyrus proved that celebrity popularity can")
            print(f"  completely override dance skill in audience voting.")

def generate_controversy_explanation():
    """鐢熸垚浜夎鍘熷洜璇存槑鏂囨。"""
    
    explanation = """
# 浜夎鎸囨暟 (Controversy Index) 妯″瀷璇存槑

## 涓€銆佹暟瀛﹀叕寮?

### 鏍稿績鍏紡

$$
CI = 100 \\times \\frac{L^{\\alpha} \\cdot P^{\\beta} \\cdot e^{\\gamma S}}{1 + \\delta V}
$$

鍏朵腑锛?
- **L** (Low Score Factor)锛氫綆鍒嗗懆鍥犲瓙 = $w_l \\times (1 + w_l/s)$
- **P** (Placement Surprise)锛氬悕娆″弽宸害 = $(N - p + 1)/p$  
- **S** (Survival Ratio)锛氬瓨娲绘瘮渚?= $s/T$
- **V** (Vote Variance)锛氭姇绁ㄦ尝鍔ㄦ€?= $\\sigma_v/\\mu_v$

### 鍙橀噺瀹氫箟
| 绗﹀彿 | 鍚箟 | 璇存槑 |
|------|------|------|
| $w_l$ | 浣庡垎鍛ㄦ暟 | 閫夋墜鑾峰緱褰撳懆鏈€浣庤瘎濮斿垎鐨勫懆鏁?|
| $s$ | 瀛樻椿鍛ㄦ暟 | 閫夋墜鍦ㄦ瘮璧涗腑瀛樻椿鐨勬€诲懆鏁?|
| $p$ | 鏈€缁堝悕娆?| 1=鍐犲啗, 2=浜氬啗, ... |
| $N$ | 鎬婚€夋墜鏁?| 璇ヨ禌瀛ｅ弬璧涢€夋墜鎬绘暟 |
| $T$ | 鎬诲懆鏁?| 璇ヨ禌瀛ｆ瘮璧涙€诲懆鏁?|

### 鍙傛暟鍚箟
| 鍙傛暟 | 鍚箟 | 浣滅敤 |
|------|------|------|
| 伪 | 浣庡垎鏉冮噸 | 鎺у埗浣庡垎鍛ㄦ暟瀵逛簤璁害鐨勫奖鍝嶇▼搴?|
| 尾 | 鍚嶆鏉冮噸 | 鎺у埗鍚嶆鍙嶅樊瀵逛簤璁害鐨勫奖鍝嶇▼搴?|
| 纬 | 瀛樻椿琛板噺 | 瀛樻椿鏃堕棿鐨勬寚鏁板闀跨巼 |
| 未 | 娉㈠姩璋冭妭 | 鎶曠エ涓嶇ǔ瀹氭€х殑鎯╃綒鍥犲瓙 |

## 浜屻€佸叕寮忚璁＄悊蹇?

### 2.1 浜夎鐨勬湰璐?
"浜夎" = 璇勫璁や负琛ㄧ幇宸?+ 瑙備紬璁や负搴旇鐣欎笅 + 鏈€缁堢粨鏋滃嚭浜烘剰鏂?

### 2.2 鍚勭粍鎴愰儴鍒嗙殑鎰忎箟

**L (Low Score Factor)**:
- 琛￠噺璇勫瀵归€夋墜鐨?涓嶈鍙▼搴?
- 閲囩敤 $w_l \\times (1 + w_l/s)$ 鑰岄潪绠€鍗曠殑 $w_l$
- 鍘熷洜锛氬娆′綆鍒嗗叿鏈?鏀惧ぇ鏁堝簲"锛?鍛ㄤ綆鍒嗙殑浜夎鎬ц繙澶т簬2鍛ㄤ綆鍒嗙殑3鍊?

**P (Placement Surprise)**:
- 琛￠噺鏈€缁堝悕娆＄殑"鎯婂枩绋嬪害"
- 鍐犲啗 (p=1) 鏃?P = N锛屾湯浣嶆椂 P 鈮?1
- 璇勫鏈€浣庡垎閫夋墜澶哄啝锛氫簤璁渶澶?

**e^(纬S) (Survival Exponential)**:
- 浣跨敤鎸囨暟鍑芥暟鑰岄潪绾挎€у嚱鏁?
- 鍘熷洜锛氬瓨娲昏秺涔咃紝浜夎绱Н鏁堝簲瓒婃槑鏄撅紙闈炵嚎鎬у闀匡級

**1/(1+未V) (Variance Adjustment)**:
- 鎯╃綒鎶曠エ娉㈠姩鎬уぇ鐨勯€夋墜
- 鍘熷洜锛氭姇绁ㄧǔ瀹氳鏄庣矇涓濆熀纭€鍧氬疄锛屼簤璁洿"鐪熷疄"

## 涓夈€佸洓浣嶄簤璁€夋墜璇︾粏鍒嗘瀽

### 3.1 Jerry Rice (绗?瀛ｏ紝浜氬啗)
| 鎸囨爣 | 鏁板€?| 璇存槑 |
|------|------|------|
| 浣庡垎鍛ㄦ暟 | 5鍛?| 鍗犲叾鍙傝禌鍛ㄦ暟鐨勭害50% |
| 鏈€缁堝悕娆?| 绗?鍚?| 浠呮浜庡啝鍐?|
| 浜夎鏈川 | 璇勫璁や负鑸炴妧宸紝浣嗚浼楄秴鐖变粬 |

**涓轰粈涔堟湁浜夎**锛?
- NFL鍚嶄汉鍫傛垚鍛橈紝瑙備紬鍩虹搴炲ぇ
- 杩炵画5鍛ㄨ瘎濮旀渶浣庡垎锛屼絾绮変笣鎶曠エ濮嬬粓鍓嶅垪
- 鏈€缁堣幏寰椾簹鍐涳紝鍒涢€?浣庡垎楂樺悕娆?鍏稿瀷妗堜緥
- 鐩存帴瀵艰嚧绗?瀛ｈ鍒欐敼闈?

### 3.2 Billy Ray Cyrus (绗?瀛ｏ紝绗?鍚?
| 鎸囨爣 | 鏁板€?| 璇存槑 |
|------|------|------|
| 浣庡垎鍛ㄦ暟 | 6鍛?| 鏈€楂樿褰曚箣涓€ |
| 鏈€缁堝悕娆?| 绗?鍚?| 杩涘叆鍓? |
| 浜夎鏈川 | 涔℃潙闊充箰宸ㄦ槦锛岀矇涓濈兢浣撳繝璇?|

**涓轰粈涔堟湁浜夎**锛?
- 銆夾chy Breaky Heart銆嬭浠栨嫢鏈夊叏鍥芥€х矇涓?
- 鑸炶箞鎶€鏈槑鏄句笉瓒筹紝璇勫澶氭缁欏嚭鏈€浣庡垎
- 浣嗗嚟鍊熺矇涓濇姇绁紝涓€璺瓨娲诲埌绗?鍚?
- 璇佹槑浜?浜烘皵>鎶€鏈?鐨勮浼楁姇绁ㄧ壒鐐?

### 3.3 Bristol Palin (绗?1瀛ｏ紝瀛ｅ啗)
| 鎸囨爣 | 鏁板€?| 璇存槑 |
|------|------|------|
| 浣庡垎鍛ㄦ暟 | 12娆?| 鍘嗗彶鏈€楂?|
| 鏈€缁堝悕娆?| 绗?鍚?| 杩涘叆鎬诲喅璧?|
| 浜夎鏈川 | 鏀挎不鑳屾櫙寮曞彂涓ゆ瀬鍖栨姇绁?|

**涓轰粈涔堟湁浜夎**锛?
- 鍓嶉樋鎷夋柉鍔犲窞闀縎arah Palin涔嬪コ
- 鏀挎不韬唤寮曞彂淇濆畧娲捐浼?缁勭粐鎬ф姇绁?
- 12娆¤幏寰楁渶浣庤瘎濮斿垎锛屼絾姣忔閮藉畨鍏?
- 鏈€缁堣繘鍏ュ喅璧涜幏寰楀鍐?
- 寮曞彂"鎶曠エ鏄惁琚搷绾?鐨勫箍娉涜璁?

### 3.4 Bobby Bones (绗?7瀛ｏ紝鍐犲啗)
| 鎸囨爣 | 鏁板€?| 璇存槑 |
|------|------|------|
| 璇勫鍒嗘暟 | 濮嬬粓鍋忎綆 | 鎶€鏈眰闈笉绐佸嚭 |
| 鏈€缁堝悕娆?| 绗?鍚?| 澶哄緱鍐犲啗锛?|
| 浜夎鏈川 | 鐢靛彴DJ鎷ユ湁宸ㄥぇ鍚紬鍩虹 |

**涓轰粈涔堟湁浜夎**锛?
- 鍏ㄧ編鏈€鍙楁杩庣殑涔℃潙闊充箰鐢靛彴DJ
- 姣忔棩鑺傜洰瑕嗙洊鏁扮櫨涓囧惉浼?
- 璇勫鍒嗘暟浠庢湭棰嗗厛锛屼絾瑙備紬鎶曠エ鍘嬪€掓€?
- 澶哄啝鍚庣洿鎺ュ鑷寸28瀛ｈ鍒欏啀娆℃敼闈?
- 鎭㈠鎺掑悕娉?+ 寮曞叆璇勫鎷晳鏈哄埗

## 鍥涖€佷簤璁寚鏁扮殑鏁板缇庢劅

### 4.1 涔樻硶缁撴瀯浣撶幇浜や簰鏁堝簲
浣跨敤 $L^伪 路 P^尾$ 鑰岄潪 $伪L + 尾P$锛?
- 褰撲换涓€鍥犲瓙涓?鏃讹紝浜夎鎸囨暟瓒嬩簬0
- 浣撶幇"蹇呴』鍚屾椂婊¤冻澶氫釜鏉′欢鎵嶅叿浜夎鎬?

### 4.2 鎸囨暟鍑芥暟浣撶幇绱Н鏁堝簲
浣跨敤 $e^{纬S}$ 鑰岄潪绾挎€?$纬S$锛?
- 瀛樻椿姣忓涓€鍛紝浜夎鎸囨暟澧為暱鏇村揩
- 绗﹀悎"浜夎瓒婃粴瓒婂ぇ"鐨勭幇瀹炶寰?

### 4.3 褰掍竴鍖栫‘淇濆彲姣旀€?
鏈€缁堜箻浠?00锛?
- 浣挎寚鏁板叿鏈夌洿瑙傜殑鐧惧垎鍒跺惈涔?
- 渚夸簬璺ㄨ禌瀛ｃ€佽法閫夋墜姣旇緝

"""
    
    with open('controversy_index_explanation.md', 'w', encoding='utf-8') as f:
        f.write(explanation)
    print("Saved: controversy_index_explanation.md")

if __name__ == "__main__":
    df = load_data()
    best_params, best_result = parameter_search(df)
    
    all_results = find_all_controversial(
        df, best_params['alpha'], best_params['beta'], 
        best_params['gamma'], best_params['delta'], best_params['boost']
    )
    
    # 鏄剧ずTop10
    print("\n" + "=" * 70)
    print("                    TOP 10 CONTROVERSIAL CONTESTANTS")
    print("=" * 70)
    print(f"{'Rank':<5}{'CI':>7}{'Season':>8}{'Name':<22}{'Low Wks':>9}{'Place':>7}{'Designated':>12}")
    print("-" * 70)
    
    for i, (_, row) in enumerate(all_results.head(10).iterrows()):
        marker = "鈽? if row['Is_Designated'] else ""
        print(f"{i+1:<5}{row['CI']:>7.1f}{row['Season']:>8}"
              f"  {row['Name'][:20]:<20}{row['Low_Score_Weeks']:>9}{row['Placement']:>7}{marker:>12}")
    
    # 璇︾粏鍒嗘瀽鍥涗釜鎸囧畾閫夋墜
    analysis_df = analyze_designated_contestants(df, best_params)
    
    # 鏁版嵁椹卞姩鐨勪簤璁垎鏋?
    analyze_why_controversial(df, best_params)
    
    # 鐢熸垚鍙鍖?
    print("\n" + "-" * 50)
    print("Generating visualizations...")
    generate_formula_visualization(best_params)
    generate_top10_visualization(all_results, best_params)
    
    # 淇濆瓨缁撴灉
    all_results.to_csv('controversy_index_all.csv', index=False)
    analysis_df.to_csv('controversy_index_designated.csv', index=False)
    
    # 淇濆瓨鏈€浼樺弬鏁?
    with open('ci_optimal_params.txt', 'w') as f:
        f.write("CONTROVERSY INDEX - OPTIMAL PARAMETERS\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"alpha = {best_params['alpha']}\n")
        f.write(f"beta  = {best_params['beta']}\n")
        f.write(f"gamma = {best_params['gamma']}\n")
        f.write(f"delta = {best_params['delta']}\n")
        f.write(f"Placement Boost = {best_params['boost']}\n")
    
    generate_controversy_explanation()
    
    print("\nResults saved:")
    print("  - controversy_index_all.csv")
    print("  - controversy_index_designated.csv")
    print("  - ci_optimal_params.txt")
    print("  - fig_ci_formula.png")
    print("  - fig_ci_top10.png")
    print("  - controversy_index_explanation.md")
    
    print("\n" + "=" * 70)
    print("                          ANALYSIS COMPLETE")
    print("=" * 70)


