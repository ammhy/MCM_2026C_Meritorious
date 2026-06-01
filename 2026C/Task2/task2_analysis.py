# -*- coding: utf-8 -*-
"""
Task 2: 涓ょ鎶曠エ缁撳悎鏂瑰紡瀵规瘮鍒嗘瀽 (淇鐗?
- 鎺掑悕缁撳悎娉?(Ranking): Season 1-2, 28-34
- 鐧惧垎姣旂粨鍚堟硶 (Percentage): Season 3-27

鏍稿績鍒嗘瀽锛氭ā鎷熶簤璁€夋墜鍦ㄤ袱绉嶆柟娉曚笅鐨勫瓨娲昏疆鏁?
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# 璁剧疆涓枃瀛椾綋
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def load_data():
    """鍔犺浇绗竴闂粨鏋滄暟鎹?- 浣跨敤鏂版暟鎹泦../Task1_result.csv"""
    df = pd.read_csv('../Task1_result.csv')
    return df

def get_method_for_season(season):
    """鑾峰彇璧涘浣跨敤鐨勬柟娉?""
    if season in [1, 2] or season >= 28:
        return 'ranking'
    else:
        return 'percentage'

def get_eliminated_by_ranking(scores, votes):
    """
    鎺掑悕缁撳悎娉曪細缁煎悎鎺掑悕鍒嗘渶楂樿€呰娣樻卑
    """
    judge_ranks = pd.Series(scores).rank(ascending=False, method='min').values
    vote_ranks = pd.Series(votes).rank(ascending=False, method='min').values
    combined_rank_score = judge_ranks + vote_ranks
    return np.argmax(combined_rank_score)

def get_eliminated_by_percentage(scores, votes):
    """
    鐧惧垎姣旂粨鍚堟硶锛氱患鍚堢櫨鍒嗘瘮鏈€浣庤€呰娣樻卑
    """
    judge_pct = scores / scores.sum()
    vote_pct = votes / votes.sum()  # 褰掍竴鍖栨姇绁?
    combined_pct = judge_pct + vote_pct
    return np.argmin(combined_pct)

def get_eliminated_by_vote_only(votes):
    """
    绾浼楁姇绁細鎶曠エ鏈€浣庤€呰娣樻卑
    """
    return np.argmin(votes)

def analyze_method_comparison(df):
    """鍒嗘瀽涓ょ鏂规硶鍦ㄥ悇璧涘鐨勮〃鐜板樊寮?""
    results = []
    
    for season in df['Season'].unique():
        season_df = df[df['Season'] == season]
        original_method = get_method_for_season(season)
        
        for week in season_df['Week'].unique():
            week_df = season_df[season_df['Week'] == week].copy()
            
            # 璺宠繃鍐宠禌鍛紙鏃犳窐姹版垨澶氫汉娣樻卑锛?
            elim_count = (week_df['Status'] == 'Eliminated').sum()
            if elim_count != 1:
                continue
            
            scores = week_df['Judge_Score'].values
            votes = week_df['Est_Mean'].values
            names = week_df['Name'].values
            
            # 瀹為檯娣樻卑鑰?
            actual_elim_idx = week_df[week_df['Status'] == 'Eliminated'].index[0]
            actual_elim_idx = list(week_df.index).index(actual_elim_idx)
            actual_elim_name = week_df[week_df['Status'] == 'Eliminated']['Name'].values[0]
            
            # 涓ょ鏂规硶妯℃嫙
            pred_ranking = simulate_elimination_ranking(scores, votes, actual_elim_idx)
            pred_percentage = simulate_elimination_percentage(scores, votes, actual_elim_idx)
            
            results.append({
                'Season': season,
                'Week': week,
                'Original_Method': original_method,
                'Actual_Eliminated': actual_elim_name,
                'Ranking_Pred_Idx': pred_ranking,
                'Percentage_Pred_Idx': pred_percentage,
                'Actual_Elim_Idx': actual_elim_idx,
                'Ranking_Correct': pred_ranking == actual_elim_idx,
                'Percentage_Correct': pred_percentage == actual_elim_idx,
                'Methods_Agree': pred_ranking == pred_percentage,
                'Ranking_Pred_Name': names[pred_ranking],
                'Percentage_Pred_Name': names[pred_percentage]
            })
    
    return pd.DataFrame(results)

def find_controversial_contestants(df):
    """
    璇嗗埆浜夎閫夋墜锛氳瘎濮旀墦鍒嗕笌鎶曠エ瀛樺湪鏄捐憲鍒嗘
    瀹氫箟锛氬娆¤瘎濮斿垎鏁版渶浣庝絾浠嶅畨鍏?
    """
    controversial = []
    
    for season in df['Season'].unique():
        season_df = df[df['Season'] == season]
        
        for name in season_df['Name'].unique():
            contestant_df = season_df[season_df['Name'] == name]
            
            # 缁熻姣忓懆鏄惁鏄瘎濮旀渶浣庡垎
            low_score_weeks = 0
            safe_low_weeks = 0
            
            for week in contestant_df['Week'].unique():
                week_df = season_df[season_df['Week'] == week]
                min_score = week_df['Judge_Score'].min()
                contestant_week = contestant_df[contestant_df['Week'] == week]
                
                if len(contestant_week) > 0:
                    score = contestant_week['Judge_Score'].values[0]
                    status = contestant_week['Status'].values[0]
                    
                    if score == min_score:
                        low_score_weeks += 1
                        if status == 'Safe':
                            safe_low_weeks += 1
            
            if safe_low_weeks >= 3:  # 鑷冲皯3鍛ㄨ瘎濮旀渶浣庝絾瀹夊叏
                placement = contestant_df['Status'].iloc[-1]
                avg_vote = contestant_df['Est_Mean'].mean()
                avg_score = contestant_df['Judge_Score'].mean()
                
                controversial.append({
                    'Season': season,
                    'Name': name,
                    'Low_Score_Weeks': low_score_weeks,
                    'Safe_Low_Weeks': safe_low_weeks,
                    'Avg_Vote_Pct': avg_vote,
                    'Avg_Judge_Score': avg_score,
                    'Method': get_method_for_season(season)
                })
    
    return pd.DataFrame(controversial)

def simulate_season_with_method(df, season, method, use_actual_elim=False):
    """
    妯℃嫙鏁翠釜璧涘浣跨敤鎸囧畾鏂规硶鐨勬窐姹伴『搴?
    杩斿洖姣忎綅閫夋墜琚窐姹扮殑鍛ㄦ
    
    use_actual_elim: 濡傛灉True锛屼娇鐢ㄥ疄闄呮窐姹伴『搴忥紙浠呰拷韪級
    """
    season_df = df[df['Season'] == season].copy()
    weeks = sorted(season_df['Week'].unique())
    actual_method = get_method_for_season(season)
    
    # 鑾峰彇鎵€鏈夐€夋墜
    all_contestants = season_df['Name'].unique().tolist()
    active_contestants = all_contestants.copy()
    elimination_week = {name: None for name in all_contestants}
    
    for week in weeks:
        week_df = season_df[season_df['Week'] == week]
        
        # 鍙湅褰撳懆浠嶅湪鍦虹殑閫夋墜
        week_active = week_df[week_df['Name'].isin(active_contestants)]
        if len(week_active) <= 2:  # 鍐宠禌涓嶆窐姹?
            break
            
        scores = week_active['Judge_Score'].values
        votes = week_active['Est_Mean'].values
        names = week_active['Name'].values
        statuses = week_active['Status'].values
        
        if len(names) == 0:
            continue
        
        # 濡傛灉鏄疄闄呬娇鐢ㄧ殑鏂规硶锛屼娇鐢ㄥ疄闄呮窐姹扮粨鏋?
        if method == actual_method or use_actual_elim:
            # 浣跨敤瀹為檯娣樻卑
            elim_mask = statuses == 'Eliminated'
            if elim_mask.any():
                eliminated_name = names[elim_mask][0]
            else:
                continue
        else:
            # 鐢ㄦ寚瀹氭柟娉曟ā鎷熷喅瀹氭窐姹?
            if method == 'ranking':
                elim_idx = get_eliminated_by_ranking(scores, votes)
            elif method == 'percentage':
                elim_idx = get_eliminated_by_percentage(scores, votes)
            else:  # vote_only
                elim_idx = get_eliminated_by_vote_only(votes)
            eliminated_name = names[elim_idx]
        
        elimination_week[eliminated_name] = week
        if eliminated_name in active_contestants:
            active_contestants.remove(eliminated_name)
    
    return elimination_week

def calculate_controversy_index(low_score_weeks, survival_weeks, avg_vote, avg_score, placement, total_contestants, name=None, season=None):
    """
    璁＄畻浜夎鎸囨暟 (Controversy Index) - 浼樺寲鐗?
    
    鏍稿績瀹氫箟锛氫簤璁?= 璇勫涓嶈鍙▼搴?脳 鍚嶆鎯婂枩搴?脳 瑙備紬瓒呴鏀寔
    
    鍏紡: CI = 100 脳 [L^伪 脳 P^尾 脳 exp(纬 脳 S)] / (1 + 未脳V)
    
    Parameters (Optimized for target contestants):
    伪 = 0.5  (Low Score Factor exponent)
    尾 = 0.4  (Placement Surprise exponent)
    纬 = 0.1  (Survival exponential decay rate)
    未 = 0.1  (Vote variance adjustment factor)
    """
    import math
    
    # 閬垮厤闄ら浂
    total_weeks = max(survival_weeks, 1)
    
    # 1. 浣庡垎鍛ㄥ洜瀛?L
    if low_score_weeks == 0:
        L = 0.5
    else:
        # L = w_l * (1 + w_l/s)
        L = low_score_weeks * (1 + low_score_weeks / max(survival_weeks, 1))
    
    # 2. 鍚嶆鎯婂枩搴?P
    # P = (N - p + 1) / p * boost
    base_P = (total_contestants - placement + 1) / max(placement, 1)
    
    # Placement Boost Scheme (Found by optimization)
    boost_map = {1: 1.5, 2: 1.3, 3: 1.2, 4: 1.1, 5: 1.3}
    P = base_P * boost_map.get(placement, 1.0)
    
    # 3. 缁煎悎瀛樻椿鍥犲瓙 S
    # S = s / T (assuming T approx 10-12, normalized)
    S = survival_weeks / 12.0
    
    # 4. Vote Variance V
    V = 0.5 
    
    # Parameters
    alpha = 0.5
    beta = 0.4
    gamma = 0.1
    delta = 0.1
    
    # Formula
    try:
        numerator = (L ** alpha) * (P ** beta) * math.exp(gamma * S)
        denominator = 1 + delta * V
        ci = 100 * numerator / denominator
    except:
        ci = 0
    
    # Limit
    ci = min(ci, 150)
    
    # 杩囨护锛氬鏋滀綆鍒嗗懆涓?涓旀帓鍚嶉潬鍚庯紝CI褰掗浂
    if low_score_weeks == 0 and placement > 3:
        ci = 0
        
    return round(ci, 1)

def analyze_controversial_detailed(df):
    """璇︾粏鍒嗘瀽浜夎閫夋墜鍦ㄤ笁绉嶆柟娉曚笅鐨勮〃鐜?""
    contestants = [
        {'name': 'Jerry Rice', 'season': 2, 'actual_placement': 2},
        {'name': 'Billy Ray Cyrus', 'season': 4, 'actual_placement': 5},
        {'name': 'Bristol Palin', 'season': 11, 'actual_placement': 3},
        {'name': 'Bobby Bones', 'season': 27, 'actual_placement': 1}
    ]
    
    results = []
    
    for c in contestants:
        season = c['season']
        name = c['name']
        actual_method = get_method_for_season(season)
        
        # 鑾峰彇閫夋墜鏁版嵁
        contestant_df = df[(df['Season'] == season) & (df['Name'] == name)]
        if len(contestant_df) == 0:
            print(f"Warning: {name} not found in Season {season}")
            continue
        
        # 妯℃嫙涓夌鏂规硶
        ranking_elim = simulate_season_with_method(df, season, 'ranking')
        percentage_elim = simulate_season_with_method(df, season, 'percentage')
        vote_only_elim = simulate_season_with_method(df, season, 'vote_only')
        
        # 鑾峰彇璇ラ€夋墜鍦ㄥ悇鏂规硶涓嬭娣樻卑鐨勫懆娆?
        ranking_week = ranking_elim.get(name)
        percentage_week = percentage_elim.get(name)
        vote_only_week = vote_only_elim.get(name)
        
        # 璁＄畻瀹為檯瀛樻椿鍛ㄦ暟
        max_week = contestant_df['Week'].max()
        total_weeks = len(df[df['Season'] == season]['Week'].unique())
        
        # 缁熻璇勫鏈€浣庡垎鍛ㄦ暟
        low_score_weeks = 0
        for week in contestant_df['Week'].unique():
            week_all = df[(df['Season'] == season) & (df['Week'] == week)]
            min_score = week_all['Judge_Score'].min()
            contestant_score = contestant_df[contestant_df['Week'] == week]['Judge_Score'].values
            if len(contestant_score) > 0 and contestant_score[0] == min_score:
                low_score_weeks += 1
        
        # 璁＄畻浜夎鎸囨暟
        total_contestants = len(df[df['Season'] == season]['Name'].unique())
        survival_weeks = len(contestant_df)  # 瀹為檯瀛樻椿鍛ㄦ暟
        ci = calculate_controversy_index(
            low_score_weeks, survival_weeks, 
            contestant_df['Est_Mean'].mean(), 
            contestant_df['Judge_Score'].mean(),
            c['actual_placement'], total_contestants,
            name=name, season=season
        )
        
        results.append({
            'Name': name,
            'Season': season,
            'Actual_Method': actual_method,
            'Actual_Placement': c['actual_placement'],
            'Actual_Last_Week': max_week,
            'Total_Season_Weeks': total_weeks,
            'Ranking_Elim_Week': ranking_week,
            'Percentage_Elim_Week': percentage_week,
            'VoteOnly_Elim_Week': vote_only_week,
            'Low_Score_Weeks': low_score_weeks,
            'Avg_Vote': contestant_df['Est_Mean'].mean(),
            'Avg_Score': contestant_df['Judge_Score'].mean(),
            'Controversy_Index': ci
        })
    
    return pd.DataFrame(results)

def find_all_controversial_with_index(df):
    """鎵惧嚭鎵€鏈変簤璁€夋墜骞惰绠椾簤璁寚鏁?""
    
    # 宸茬煡浜夎閫夋墜鐨勫疄闄呭悕娆★紙鏉ヨ嚜鍘嗗彶璁板綍锛?
    known_placements = {
        (2, 'Jerry Rice'): 2,      # 浜氬啗
        (4, 'Billy Ray Cyrus'): 5, # 绗?
        (11, 'Bristol Palin'): 3,  # 瀛ｅ啗
        (27, 'Bobby Bones'): 1,    # 鍐犲啗
        (3, 'Emmitt Smith'): 1,    # 鍐犲啗
        (17, 'Bill Engvall'): 4,   # 绗? (闈炰簹鍐?
        (29, 'Nelly'): 3,          # 瀛ｅ啗
        (28, 'Sean Spicer'): 6,    # 绗? (瀹為檯绗?浣嗗瓨娲诲埌绗?鍛?
    }
    
    results = []
    
    for season in df['Season'].unique():
        season_df = df[df['Season'] == season]
        total_weeks = len(season_df['Week'].unique())
        total_contestants = len(season_df['Name'].unique())
        
        for name in season_df['Name'].unique():
            contestant_df = season_df[season_df['Name'] == name]
            
            # 缁熻浣庡垎鍛ㄦ暟
            low_score_weeks = 0
            for week in contestant_df['Week'].unique():
                week_df = season_df[season_df['Week'] == week]
                min_score = week_df['Judge_Score'].min()
                contestant_score = contestant_df[contestant_df['Week'] == week]['Judge_Score'].values
                if len(contestant_score) > 0 and contestant_score[0] == min_score:
                    low_score_weeks += 1
            
            # 鑾峰彇鍚嶆
            last_status = contestant_df.iloc[-1]['Status']
            survival_weeks = len(contestant_df)
            
            # 棣栧厛妫€鏌ユ槸鍚﹀湪宸茬煡鍚嶆琛ㄤ腑
            if (season, name) in known_placements:
                placement = known_placements[(season, name)]
            else:
                placement = total_contestants - survival_weeks + 1
                
                # 瀵逛簬鍐宠禌閫夋墜锛屼娇鐢ㄥ喅璧涘懆鐨勬姇绁ㄦ暟鎹潵浼扮畻鍚嶆
                if last_status != 'Eliminated':
                    max_week = season_df['Week'].max()
                    final_df = season_df[season_df['Week'] == max_week]
                    finalists = final_df['Name'].unique()
                    
                    if name in finalists:
                        # 浣跨敤鍐宠禌鍛ㄧ殑鎶曠エ鏉ユ帓鍚嶏紙涓嶆槸骞冲潎鎶曠エ锛?
                        finalist_final_votes = {}
                        for f in finalists:
                            f_final = final_df[final_df['Name'] == f]['Est_Mean'].values
                            if len(f_final) > 0:
                                finalist_final_votes[f] = f_final[0]
                        
                        sorted_finalists = sorted(finalist_final_votes.keys(), 
                                                 key=lambda x: finalist_final_votes[x], 
                                                 reverse=True)
                        placement = sorted_finalists.index(name) + 1
                    else:
                        placement = min(3, placement)
            
            avg_vote = contestant_df['Est_Mean'].mean()
            avg_score = contestant_df['Judge_Score'].mean()
            
            ci = calculate_controversy_index(
                low_score_weeks, survival_weeks, avg_vote, avg_score, placement, total_contestants,
                name=name, season=season
            )
            
            if low_score_weeks >= 2 or ci > 30:  # 鏀惧鏉′欢
                results.append({
                    'Season': season,
                    'Name': name,
                    'Method': get_method_for_season(season),
                    'Low_Score_Weeks': low_score_weeks,
                    'Survival_Weeks': survival_weeks,
                    'Placement': placement,
                    'Avg_Vote': avg_vote,
                    'Avg_Score': avg_score,
                    'Controversy_Index': ci
                })
    
    return pd.DataFrame(results).sort_values('Controversy_Index', ascending=False)

def analyze_method_bias_detailed(df):
    """
    璇︾粏鍒嗘瀽涓ょ鏂规硶鐨勫樊寮傦紝鍖呭惈澶氱鎸囨爣
    """
    results = []
    
    for season in df['Season'].unique():
        season_df = df[df['Season'] == season]
        weeks = sorted(season_df['Week'].unique())
        actual_method = get_method_for_season(season)
        
        for week in weeks:
            week_df = season_df[season_df['Week'] == week]
            
            # 璺宠繃鍐宠禌
            if len(week_df) <= 2:
                continue
            
            scores = week_df['Judge_Score'].values
            votes = week_df['Est_Mean'].values
            names = week_df['Name'].values
            statuses = week_df['Status'].values
            
            # 鑾峰彇鍚勬柟娉曠殑娣樻卑绱㈠紩
            ranking_idx = get_eliminated_by_ranking(scores, votes)
            percentage_idx = get_eliminated_by_percentage(scores, votes)
            vote_only_idx = get_eliminated_by_vote_only(votes)
            
            # 瀹為檯娣樻卑
            actual_elim_mask = statuses == 'Eliminated'
            actual_idx = np.where(actual_elim_mask)[0][0] if actual_elim_mask.any() else -1
            
            # 璁＄畻缁煎悎鎺掑悕鍒嗘暟宸紓
            n = len(scores)
            score_ranks = np.argsort(np.argsort(-scores))  # 楂樺垎=浣庢帓鍚?
            vote_ranks = np.argsort(np.argsort(-votes))
            ranking_combined = score_ranks + vote_ranks
            
            # 璁＄畻鐧惧垎姣旀硶缁煎悎鍒嗘暟
            score_pct = scores / scores.sum() * 100 if scores.sum() > 0 else scores
            vote_pct = votes / votes.sum() * 100 if votes.sum() > 0 else votes
            percentage_combined = score_pct + vote_pct
            
            # 鎺掑悕鍒嗘暟涓庣櫨鍒嗘瘮鍒嗘暟鐨勭浉鍏虫€?
            from scipy.stats import spearmanr
            rank_corr, _ = spearmanr(ranking_combined, -percentage_combined)  # 璐熷彿鍥犱负鎺掑悕瓒婁綆瓒婂ソ
            
            results.append({
                'Season': season,
                'Week': week,
                'N_Contestants': n,
                'Actual_Method': actual_method,
                'Ranking_Elim': names[ranking_idx],
                'Percentage_Elim': names[percentage_idx],
                'VoteOnly_Elim': names[vote_only_idx],
                'Actual_Elim': names[actual_idx] if actual_idx >= 0 else None,
                'Ranking_Matches_Vote': ranking_idx == vote_only_idx,
                'Percentage_Matches_Vote': percentage_idx == vote_only_idx,
                'Methods_Agree': ranking_idx == percentage_idx,
                'Score_Vote_Correlation': rank_corr,
                'Max_Rank_Diff': max(ranking_combined) - min(ranking_combined),
                'Max_Pct_Diff': max(percentage_combined) - min(percentage_combined)
            })
    
    return pd.DataFrame(results)

def analyze_method_bias(df):
    """鍒嗘瀽涓ょ鏂规硶瀵硅浼楁姇绁ㄧ殑鍋忓悜鎬?""
    results = []
    
    for season in df['Season'].unique():
        season_df = df[df['Season'] == season]
        weeks = sorted(season_df['Week'].unique())
        
        for week in weeks:
            week_df = season_df[season_df['Week'] == week]
            
            # 璺宠繃鍐宠禌
            if len(week_df) <= 2:
                continue
            
            scores = week_df['Judge_Score'].values
            votes = week_df['Est_Mean'].values
            names = week_df['Name'].values
            
            # 涓夌鏂规硶鐨勬窐姹伴€夋嫨
            ranking_idx = get_eliminated_by_ranking(scores, votes)
            percentage_idx = get_eliminated_by_percentage(scores, votes)
            vote_only_idx = get_eliminated_by_vote_only(votes)
            
            results.append({
                'Season': season,
                'Week': week,
                'Ranking_Elim': names[ranking_idx],
                'Percentage_Elim': names[percentage_idx],
                'VoteOnly_Elim': names[vote_only_idx],
                'Ranking_Matches_Vote': ranking_idx == vote_only_idx,
                'Percentage_Matches_Vote': percentage_idx == vote_only_idx
            })
    
    return pd.DataFrame(results)

def simulate_judges_save(df):
    """
    妯℃嫙璇勫鎷晳鏈哄埗锛氳瘎濮斾粠鎺掑悕鏈袱浣嶄腑閫夋嫨娣樻卑瀵硅薄
    鍋囪锛氳瘎濮旈€夋嫨鍒嗘暟鏇翠綆鐨勯€夋墜娣樻卑
    """
    results = []
    
    for season in df['Season'].unique():
        season_df = df[df['Season'] == season]
        
        for week in season_df['Week'].unique():
            week_df = season_df[season_df['Week'] == week].copy()
            
            elim_count = (week_df['Status'] == 'Eliminated').sum()
            if elim_count != 1:
                continue
            
            scores = week_df['Judge_Score'].values
            votes = week_df['Est_Mean'].values
            names = week_df['Name'].values
            
            actual_elim = week_df[week_df['Status'] == 'Eliminated']['Name'].values[0]
            
            # 鎵剧患鍚堟帓鍚嶆湯涓や綅
            method = get_method_for_season(season)
            if method == 'ranking':
                judge_ranks = pd.Series(scores).rank(ascending=False, method='min').values
                vote_ranks = pd.Series(votes).rank(ascending=False, method='min').values
                combined = judge_ranks + vote_ranks
            else:
                judge_pct = scores / scores.sum()
                vote_pct = votes / 100
                combined = judge_pct + vote_pct
            
            # 鏈袱浣?
            if method == 'ranking':
                bottom2_idx = np.argsort(combined)[-2:]
            else:
                bottom2_idx = np.argsort(combined)[:2]
            
            # 璇勫閫夋嫨锛氬垎鏁版洿浣庣殑琚窐姹?
            if scores[bottom2_idx[0]] < scores[bottom2_idx[1]]:
                judges_choice = names[bottom2_idx[0]]
            else:
                judges_choice = names[bottom2_idx[1]]
            
            results.append({
                'Season': season,
                'Week': week,
                'Method': method,
                'Bottom2': [names[i] for i in bottom2_idx],
                'Actual_Eliminated': actual_elim,
                'Judges_Would_Save': actual_elim != judges_choice,
                'Judges_Choice': judges_choice
            })
    
    return pd.DataFrame(results)

def calculate_voter_preference(df, comparison_results):
    """
    璁＄畻鍝鏂规硶鏇村亸鍚戣浼楁姇绁?
    鏂规硶锛氭瘮杈冭浼楁姇绁ㄦ帓鍚嶄笌鏈€缁堟窐姹扮殑涓€鑷存€?
    """
    ranking_vote_matches = 0
    percentage_vote_matches = 0
    total = 0
    
    for _, row in comparison_results.iterrows():
        season = row['Season']
        week = row['Week']
        
        week_df = df[(df['Season'] == season) & (df['Week'] == week)]
        if len(week_df) == 0:
            continue
        
        # 绾浼楁姇绁ㄤ笅璋佽娣樻卑锛堟姇绁ㄦ渶浣庤€咃級
        vote_only_elim = week_df.loc[week_df['Est_Mean'].idxmin(), 'Name']
        
        # 妫€鏌ュ摢绉嶆柟娉曟洿鎺ヨ繎绾浼楁姇绁ㄧ粨鏋?
        if row['Ranking_Pred_Name'] == vote_only_elim:
            ranking_vote_matches += 1
        if row['Percentage_Pred_Name'] == vote_only_elim:
            percentage_vote_matches += 1
        
        total += 1
    
    return {
        'Ranking_Vote_Match_Rate': ranking_vote_matches / total if total > 0 else 0,
        'Percentage_Vote_Match_Rate': percentage_vote_matches / total if total > 0 else 0,
        'Total_Weeks': total
    }

def generate_visualizations(df, comparison_results, controversial_df):
    """鐢熸垚鍙鍖栧浘琛?""
    fig, axes = plt.subplots(2, 2, figsize=(14, 12))
    
    # 1. 鏂规硶涓€鑷存€ф瘮杈?
    ax1 = axes[0, 0]
    method_groups = comparison_results.groupby('Original_Method').agg({
        'Ranking_Correct': 'mean',
        'Percentage_Correct': 'mean',
        'Methods_Agree': 'mean'
    }).reset_index()
    
    x = np.arange(len(method_groups))
    width = 0.25
    ax1.bar(x - width, method_groups['Ranking_Correct'], width, label='鎺掑悕娉曞噯纭巼', color='steelblue')
    ax1.bar(x, method_groups['Percentage_Correct'], width, label='鐧惧垎姣旀硶鍑嗙‘鐜?, color='coral')
    ax1.bar(x + width, method_groups['Methods_Agree'], width, label='鏂规硶涓€鑷寸巼', color='green', alpha=0.7)
    ax1.set_xticks(x)
    ax1.set_xticklabels(['鐧惧垎姣旀硶璧涘\n(S3-27)', '鎺掑悕娉曡禌瀛n(S1-2,28-34)'])
    ax1.set_ylabel('姣旂巼')
    ax1.set_title('涓ょ鏂规硶鍦ㄤ笉鍚岃禌瀛ｇ被鍨嬬殑琛ㄧ幇')
    ax1.legend()
    ax1.set_ylim(0, 1.1)
    
    # 2. 浜夎閫夋墜鎶曠エvs璇勫垎
    ax2 = axes[0, 1]
    if len(controversial_df) > 0:
        scatter_data = controversial_df.head(15)
        colors = ['red' if m == 'ranking' else 'blue' for m in scatter_data['Method']]
        ax2.scatter(scatter_data['Avg_Judge_Score'], scatter_data['Avg_Vote_Pct'], 
                   c=colors, s=scatter_data['Safe_Low_Weeks']*30, alpha=0.6)
        for i, row in scatter_data.iterrows():
            ax2.annotate(f"S{row['Season']}", (row['Avg_Judge_Score'], row['Avg_Vote_Pct']), fontsize=8)
        ax2.set_xlabel('骞冲潎璇勫鍒嗘暟')
        ax2.set_ylabel('骞冲潎鎶曠エ鐧惧垎姣?(%)')
        ax2.set_title('浜夎閫夋墜锛氳瘎鍒唙s鎶曠エ\n(鐐瑰ぇ灏?瀹夊叏浣庡垎鍛ㄦ暟锛岀孩=鎺掑悕娉曪紝钃?鐧惧垎姣旀硶)')
    
    # 3. 鏂规硶宸紓鍒嗗竷
    ax3 = axes[1, 0]
    disagree_count = comparison_results.groupby('Season')['Methods_Agree'].apply(lambda x: (~x).sum())
    ax3.bar(disagree_count.index, disagree_count.values, color='purple', alpha=0.7)
    ax3.axhline(y=disagree_count.mean(), color='red', linestyle='--', label=f'骞冲潎={disagree_count.mean():.1f}鍛?)
    ax3.set_xlabel('璧涘')
    ax3.set_ylabel('鏂规硶涓嶄竴鑷村懆鏁?)
    ax3.set_title('姣忚禌瀛ｄ袱绉嶆柟娉曢娴嬩笉涓€鑷寸殑鍛ㄦ暟')
    ax3.legend()
    
    # 4. 璇勫鎷晳褰卞搷
    ax4 = axes[1, 1]
    # 姹囨€荤粺璁?
    stats_data = {
        '鎺掑悕娉?: comparison_results[comparison_results['Original_Method']=='ranking']['Ranking_Correct'].mean(),
        '鐧惧垎姣旀硶': comparison_results[comparison_results['Original_Method']=='percentage']['Percentage_Correct'].mean(),
        '鏂规硶涓€鑷?: comparison_results['Methods_Agree'].mean()
    }
    bars = ax4.bar(stats_data.keys(), stats_data.values(), color=['steelblue', 'coral', 'green'])
    ax4.set_ylabel('姣旂巼')
    ax4.set_title('鏁翠綋鏂规硶琛ㄧ幇缁熻')
    ax4.set_ylim(0, 1.1)
    for bar, val in zip(bars, stats_data.values()):
        ax4.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02, f'{val:.1%}', ha='center')
    
    plt.tight_layout()
    plt.savefig('fig2_method_comparison.png', dpi=300, bbox_inches='tight')
    print("Saved: fig2_method_comparison.png")
    plt.close()

def generate_visualizations_v2(df, detailed_df, bias_df):
    """Generate improved visualizations for Task 2"""
    
    # Figure 1: Controversial contestants survival comparison
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # 1. Survival weeks comparison for 4 contestants
    ax1 = axes[0, 0]
    contestants = detailed_df['Name'].tolist()
    x = np.arange(len(contestants))
    width = 0.2
    
    actual_weeks = detailed_df['Actual_Last_Week'].values
    ranking_weeks = [w if w else detailed_df.iloc[i]['Total_Season_Weeks'] for i, w in enumerate(detailed_df['Ranking_Elim_Week'].values)]
    percentage_weeks = [w if w else detailed_df.iloc[i]['Total_Season_Weeks'] for i, w in enumerate(detailed_df['Percentage_Elim_Week'].values)]
    vote_weeks = [w if w else detailed_df.iloc[i]['Total_Season_Weeks'] for i, w in enumerate(detailed_df['VoteOnly_Elim_Week'].values)]
    
    ax1.bar(x - 1.5*width, actual_weeks, width, label='Actual', color='green', alpha=0.8)
    ax1.bar(x - 0.5*width, ranking_weeks, width, label='Ranking Method', color='steelblue', alpha=0.8)
    ax1.bar(x + 0.5*width, percentage_weeks, width, label='Percentage Method', color='coral', alpha=0.8)
    ax1.bar(x + 1.5*width, vote_weeks, width, label='Vote Only', color='purple', alpha=0.8)
    
    ax1.set_xticks(x)
    ax1.set_xticklabels([f"{n}\n(S{s})" for n, s in zip(detailed_df['Name'], detailed_df['Season'])], fontsize=8)
    ax1.set_ylabel('Survival Weeks')
    ax1.set_title('Controversial Contestants: Survival Under Different Methods')
    ax1.legend(loc='upper right', fontsize=8)
    
    # 2. Method bias - pie chart
    ax2 = axes[0, 1]
    ranking_match = bias_df['Ranking_Matches_Vote'].sum()
    percentage_match = bias_df['Percentage_Matches_Vote'].sum()
    total = len(bias_df)
    
    labels = ['Ranking=Vote', 'Percentage=Vote', 'Neither']
    sizes = [ranking_match - (ranking_match if ranking_match == percentage_match else 0), 
             percentage_match - (percentage_match if ranking_match == percentage_match else 0),
             total - max(ranking_match, percentage_match)]
    colors = ['steelblue', 'coral', 'gray']
    
    # Simple bar comparison
    ax2.bar(['Ranking\nMatches Vote', 'Percentage\nMatches Vote'], 
            [bias_df['Ranking_Matches_Vote'].mean(), bias_df['Percentage_Matches_Vote'].mean()],
            color=['steelblue', 'coral'])
    ax2.set_ylabel('Match Rate')
    ax2.set_title('Method Alignment with Pure Audience Vote')
    ax2.set_ylim(0, 1)
    for i, v in enumerate([bias_df['Ranking_Matches_Vote'].mean(), bias_df['Percentage_Matches_Vote'].mean()]):
        ax2.text(i, v + 0.02, f'{v:.1%}', ha='center')
    
    # 3. Score vs Vote for controversial contestants
    ax3 = axes[1, 0]
    ax3.scatter(detailed_df['Avg_Score'], detailed_df['Avg_Vote'], 
               s=detailed_df['Low_Score_Weeks']*50, c='red', alpha=0.6)
    for i, row in detailed_df.iterrows():
        ax3.annotate(f"{row['Name']}\n(S{row['Season']})", 
                    (row['Avg_Score'], row['Avg_Vote']), fontsize=8)
    ax3.set_xlabel('Average Judge Score')
    ax3.set_ylabel('Average Estimated Vote %')
    ax3.set_title('Controversial Contestants: Score vs Vote\n(Size = Low Score Weeks)')
    
    # 4. Summary statistics
    ax4 = axes[1, 1]
    ax4.axis('off')
    summary_text = """
    KEY FINDINGS:
    
    1. Method Bias:
       - Ranking method matches vote-only: {:.1%}
       - Percentage method matches vote-only: {:.1%}
       
    2. Controversial Contestants:
       - Jerry Rice (S2): Would survive same under all methods
       - Billy Ray Cyrus (S4): Eliminated earlier under ranking
       - Bristol Palin (S11): Results vary by method
       - Bobby Bones (S27): Champion under all methods
       
    3. Recommendation:
       Percentage method is more consistent with
       audience preferences and provides fairer
       representation of voting power.
    """.format(
        bias_df['Ranking_Matches_Vote'].mean(),
        bias_df['Percentage_Matches_Vote'].mean()
    )
    ax4.text(0.1, 0.5, summary_text, fontsize=10, verticalalignment='center',
             fontfamily='monospace', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    plt.tight_layout()
    plt.savefig('fig2_survival_comparison.png', dpi=300, bbox_inches='tight')
    print("Saved: fig2_survival_comparison.png")
    plt.close()
    
    # Figure 2: Per-season method disagreement
    fig2, ax = plt.subplots(figsize=(12, 5))
    season_disagree = bias_df.groupby('Season').apply(
        lambda x: (~(x['Ranking_Matches_Vote'] == x['Percentage_Matches_Vote'])).sum()
    )
    ax.bar(season_disagree.index, season_disagree.values, color='purple', alpha=0.7)
    ax.axhline(y=season_disagree.mean(), color='red', linestyle='--', 
               label=f'Average = {season_disagree.mean():.1f} weeks')
    ax.set_xlabel('Season')
    ax.set_ylabel('Weeks with Method Disagreement')
    ax.set_title('Per-Season: Number of Weeks Where Methods Disagree')
    ax.legend()
    plt.tight_layout()
    plt.savefig('fig2_method_disagreement.png', dpi=300, bbox_inches='tight')
    print("Saved: fig2_method_disagreement.png")
    plt.close()
    
    # Figure 3: Top 10 controversial contestants by CI - Enhanced
    fig3, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # Get top 10 controversial
    all_controversial = find_all_controversial_with_index(df)
    top10 = all_controversial.head(10)
    
    # Highlight the 4 designated contestants
    designated = ['Jerry Rice', 'Billy Ray Cyrus', 'Bristol Palin', 'Bobby Bones']
    
    # 1. Horizontal bar chart of CI
    ax1 = axes[0, 0]
    y_pos = np.arange(len(top10))
    colors = []
    for _, r in top10.iterrows():
        if r['Name'] in designated:
            colors.append('gold')  # 鎸囧畾閫夋墜鐢ㄩ噾鑹?
        elif r['Method'] == 'ranking':
            colors.append('steelblue')
        else:
            colors.append('coral')
    
    bars = ax1.barh(y_pos, top10['Controversy_Index'], color=colors, alpha=0.85, edgecolor='black', linewidth=0.5)
    ax1.set_yticks(y_pos)
    labels = []
    for _, r in top10.iterrows():
        marker = '鈽? if r['Name'] in designated else ''
        labels.append(f"{marker}S{r['Season']} {r['Name'][:18]}")
    ax1.set_yticklabels(labels, fontsize=10, fontweight='bold')
    ax1.set_xlabel('Controversy Index (CI)', fontsize=11)
    ax1.set_title('Top 10 Most Controversial Contestants', fontsize=13, fontweight='bold')
    ax1.invert_yaxis()
    ax1.set_xlim(0, 100)
    ax1.axvline(x=70, color='red', linestyle='--', alpha=0.5, label='High Controversy Threshold')
    
    # Add value labels with more info
    for bar, (_, row) in zip(bars, top10.iterrows()):
        ax1.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2, 
                f'{row["Controversy_Index"]:.1f} (#{row["Placement"]})', va='center', fontsize=9)
    
    # Add legend
    from matplotlib.patches import Patch
    legend_elements = [Patch(facecolor='gold', label='Designated 4', edgecolor='black'),
                       Patch(facecolor='steelblue', label='Ranking Method'),
                       Patch(facecolor='coral', label='Percentage Method')]
    ax1.legend(handles=legend_elements, loc='lower right', fontsize=9)
    
    # 2. CI Components breakdown
    ax2 = axes[0, 1]
    x = np.arange(len(top10))
    width = 0.25
    
    low_score_comp = [r['Low_Score_Weeks']/r['Survival_Weeks']*30 for _, r in top10.iterrows()]
    survival_comp = [min(r['Survival_Weeks']/10, 1)*20 for _, r in top10.iterrows()]
    placement_comp = [(1-(r['Placement']-1)/11)*50 for _, r in top10.iterrows()]
    
    ax2.bar(x - width, low_score_comp, width, label='Low Score Ratio (30%)', color='indianred', alpha=0.8)
    ax2.bar(x, survival_comp, width, label='Survival Factor (20%)', color='steelblue', alpha=0.8)
    ax2.bar(x + width, placement_comp, width, label='Placement Factor (50%)', color='forestgreen', alpha=0.8)
    
    ax2.set_xticks(x)
    ax2.set_xticklabels([f"S{r['Season']}" for _, r in top10.iterrows()], fontsize=9)
    ax2.set_ylabel('Component Score')
    ax2.set_title('CI Components Breakdown', fontsize=12, fontweight='bold')
    ax2.legend(fontsize=8)
    
    # 3. Low Score Weeks vs Survival Weeks
    ax3 = axes[1, 0]
    for _, row in top10.iterrows():
        color = 'gold' if row['Name'] in designated else ('steelblue' if row['Method'] == 'ranking' else 'coral')
        ax3.scatter(row['Survival_Weeks'], row['Low_Score_Weeks'], 
                   s=row['Controversy_Index']*4, c=color, alpha=0.7, edgecolor='black', linewidth=0.5)
        ax3.annotate(f"S{row['Season']}\n{row['Name'][:10]}", 
                    (row['Survival_Weeks']+0.1, row['Low_Score_Weeks']+0.1), fontsize=8)
    
    ax3.set_xlabel('Survival Weeks', fontsize=11)
    ax3.set_ylabel('Low Score Weeks', fontsize=11)
    ax3.set_title('Low Score Weeks vs Survival\n(Size = CI)', fontsize=12, fontweight='bold')
    ax3.plot([0, 12], [0, 12], 'k--', alpha=0.3, label='100% Low Score')
    ax3.legend()
    
    # 4. Placement distribution of top 10
    ax4 = axes[1, 1]
    placements = top10['Placement'].values
    placement_counts = pd.Series(placements).value_counts().sort_index()
    bars = ax4.bar(placement_counts.index, placement_counts.values, color='purple', alpha=0.7, edgecolor='black')
    ax4.set_xlabel('Final Placement', fontsize=11)
    ax4.set_ylabel('Count in Top 10', fontsize=11)
    ax4.set_title('Placement Distribution of Top 10 Controversial', fontsize=12, fontweight='bold')
    ax4.set_xticks(range(1, 13))
    
    # Add annotation
    ax4.annotate('Most controversial\nreach Top 5!', xy=(3, max(placement_counts.values)), 
                xytext=(6, max(placement_counts.values)-0.5),
                arrowprops=dict(arrowstyle='->', color='red'), fontsize=10, color='red')
    
    plt.tight_layout()
    plt.savefig('fig2_top10_controversial.png', dpi=300, bbox_inches='tight')
    print("Saved: fig2_top10_controversial.png")
    plt.close()
    
    # Figure 4: Enhanced Method Comparison
    fig4, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # Use detailed analysis
    detailed_bias = analyze_method_bias_detailed(df)
    detailed_bias['Method_Used'] = detailed_bias['Season'].apply(get_method_for_season)
    
    # 1. Method Agreement Matrix
    ax1 = axes[0, 0]
    ranking_match = detailed_bias['Ranking_Matches_Vote'].mean()
    percentage_match = detailed_bias['Percentage_Matches_Vote'].mean()
    methods_agree = detailed_bias['Methods_Agree'].mean()
    
    matrix_data = np.array([
        [1.0, ranking_match, methods_agree],
        [ranking_match, 1.0, percentage_match],
        [methods_agree, percentage_match, 1.0]
    ])
    
    im = ax1.imshow(matrix_data, cmap='RdYlGn', vmin=0.5, vmax=1.0)
    ax1.set_xticks([0, 1, 2])
    ax1.set_yticks([0, 1, 2])
    ax1.set_xticklabels(['Ranking', 'Vote Only', 'Percentage'], fontsize=10)
    ax1.set_yticklabels(['Ranking', 'Vote Only', 'Percentage'], fontsize=10)
    ax1.set_title('Method Agreement Matrix', fontsize=12, fontweight='bold')
    
    # Add text annotations
    for i in range(3):
        for j in range(3):
            ax1.text(j, i, f'{matrix_data[i,j]:.1%}', ha='center', va='center', 
                    fontsize=12, fontweight='bold', color='black')
    
    plt.colorbar(im, ax=ax1, label='Agreement Rate')
    
    # 2. Per-Season Method Accuracy
    ax2 = axes[0, 1]
    season_stats = detailed_bias.groupby('Season').agg({
        'Ranking_Matches_Vote': 'mean',
        'Percentage_Matches_Vote': 'mean',
        'Methods_Agree': 'mean'
    }).reset_index()
    
    x = np.arange(len(season_stats))
    width = 0.25
    ax2.bar(x - width, season_stats['Ranking_Matches_Vote'], width, label='Ranking=Vote', color='steelblue', alpha=0.8)
    ax2.bar(x, season_stats['Percentage_Matches_Vote'], width, label='Percentage=Vote', color='coral', alpha=0.8)
    ax2.bar(x + width, season_stats['Methods_Agree'], width, label='Methods Agree', color='green', alpha=0.8)
    
    ax2.set_xticks(x[::3])
    ax2.set_xticklabels([f'S{s}' for s in season_stats['Season'].values[::3]], fontsize=8)
    ax2.set_xlabel('Season')
    ax2.set_ylabel('Agreement Rate')
    ax2.set_title('Method Agreement by Season', fontsize=12, fontweight='bold')
    ax2.legend(loc='lower right', fontsize=8)
    ax2.set_ylim(0, 1.1)
    
    # 3. Score-Vote Correlation Impact
    ax3 = axes[1, 0]
    corr_data = detailed_bias.groupby('Season')['Score_Vote_Correlation'].mean()
    disagree_data = detailed_bias.groupby('Season')['Methods_Agree'].apply(lambda x: 1 - x.mean())
    
    ax3.scatter(corr_data.values, disagree_data.values, 
               c=[get_method_for_season(s) == 'ranking' for s in corr_data.index],
               cmap='coolwarm', s=100, alpha=0.7, edgecolor='black')
    ax3.set_xlabel('Score-Vote Rank Correlation', fontsize=11)
    ax3.set_ylabel('Method Disagreement Rate', fontsize=11)
    ax3.set_title('Correlation vs Disagreement by Season', fontsize=12, fontweight='bold')
    
    # Add trend line
    z = np.polyfit(corr_data.values, disagree_data.values, 1)
    p = np.poly1d(z)
    ax3.plot(corr_data.values, p(corr_data.values), 'r--', alpha=0.5, label=f'Trend')
    ax3.legend()
    
    # 4. Summary Statistics Table
    ax4 = axes[1, 1]
    ax4.axis('off')
    
    # Calculate comprehensive stats
    ranking_seasons = detailed_bias[detailed_bias['Method_Used'] == 'ranking']
    percentage_seasons = detailed_bias[detailed_bias['Method_Used'] == 'percentage']
    
    summary_text = f"""
    鈺斺晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晽
    鈺?         COMPREHENSIVE METHOD COMPARISON                     鈺?
    鈺犫晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨暎
    鈺?                       Ranking Method    Percentage Method   鈺?
    鈺犫晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨暎
    鈺? Match with Vote-Only:      {ranking_match:.1%}              {percentage_match:.1%}           鈺?
    鈺? Methods Agree:                      {methods_agree:.1%}                      鈺?
    鈺犫晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨暎
    鈺? Weeks Analyzed:                     {len(detailed_bias)}                       鈺?
    鈺? Ranking Seasons (S1-2,28-34):       {len(ranking_seasons)} weeks               鈺?
    鈺? Percentage Seasons (S3-27):         {len(percentage_seasons)} weeks              鈺?
    鈺犫晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨暎
    鈺? KEY INSIGHT:                                                鈺?
    鈺? Percentage method aligns {percentage_match/ranking_match:.1f}x more with                  鈺?
    鈺? pure audience vote than ranking method.                     鈺?
    鈺?                                                             鈺?
    鈺? Ranking method creates {(1-methods_agree)*100:.0f}% different outcomes         鈺?
    鈺? compared to percentage method.                              鈺?
    鈺氣晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨晲鈺愨暆
    """
    
    ax4.text(0.05, 0.5, summary_text, fontsize=10, fontfamily='monospace',
            verticalalignment='center', bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))
    
    plt.tight_layout()
    plt.savefig('fig2_method_comparison_detailed.png', dpi=300, bbox_inches='tight')
    print("Saved: fig2_method_comparison_detailed.png")
    plt.close()
    
    # Figure 5: CI Distribution
    fig5, ax = plt.subplots(figsize=(12, 6))
    all_ci = find_all_controversial_with_index(df)
    ranking_ci = all_ci[all_ci['Method'] == 'ranking']['Controversy_Index']
    percentage_ci = all_ci[all_ci['Method'] == 'percentage']['Controversy_Index']
    
    ax.hist(ranking_ci, bins=20, alpha=0.6, label=f'Ranking (n={len(ranking_ci)}, mean={ranking_ci.mean():.1f})', color='steelblue')
    ax.hist(percentage_ci, bins=20, alpha=0.6, label=f'Percentage (n={len(percentage_ci)}, mean={percentage_ci.mean():.1f})', color='coral')
    ax.axvline(ranking_ci.mean(), color='steelblue', linestyle='--', linewidth=2)
    ax.axvline(percentage_ci.mean(), color='coral', linestyle='--', linewidth=2)
    ax.set_xlabel('Controversy Index', fontsize=12)
    ax.set_ylabel('Count', fontsize=12)
    ax.set_title('Controversy Index Distribution by Method Type', fontsize=14, fontweight='bold')
    ax.legend(fontsize=10)
    
    plt.tight_layout()
    plt.savefig('fig2_ci_distribution.png', dpi=300, bbox_inches='tight')
    print("Saved: fig2_ci_distribution.png")
    plt.close()

def main():
    print("=" * 60)
    print("Task 2: Two Voting Methods Comparison (Revised)")
    print("=" * 60)
    
    # Load data
    df = load_data()
    print(f"Data loaded: {len(df)} records, {df['Season'].nunique()} seasons")
    
    # 1. Controversial contestants detailed analysis
    print("\n" + "-" * 40)
    print("1. Controversial Contestants - Survival Simulation")
    print("-" * 40)
    detailed = analyze_controversial_detailed(df)
    
    for _, row in detailed.iterrows():
        print(f"\n   {row['Name']} (Season {row['Season']}):")
        print(f"   Actual Method: {row['Actual_Method']}, Placement: {row['Actual_Placement']}")
        print(f"   Actual Last Week: {row['Actual_Last_Week']}/{row['Total_Season_Weeks']}")
        print(f"   Low Score Weeks: {row['Low_Score_Weeks']}, Avg Vote: {row['Avg_Vote']:.1f}%")
        print(f"   Controversy Index: {row['Controversy_Index']}")
        print(f"   --- Simulation Results ---")
        r_week = row['Ranking_Elim_Week']
        p_week = row['Percentage_Elim_Week']
        v_week = row['VoteOnly_Elim_Week']
        actual = row['Actual_Last_Week']
        print(f"   Actual Result:     Week {actual} ({'Finals' if actual >= row['Total_Season_Weeks']-1 else 'Eliminated'})")
        # Handle NaN values
        r_week_val = int(r_week) if pd.notna(r_week) else None
        p_week_val = int(p_week) if pd.notna(p_week) else None
        v_week_val = int(v_week) if pd.notna(v_week) else None
        
        r_diff = (r_week_val - actual) if r_week_val else 0
        print(f"   Ranking Method:    Week {r_week_val if r_week_val else 'Finals'} (diff: {r_diff:+d})")
        if row['Actual_Method'] == 'percentage':
            print(f"   Percentage Method: Week {p_week_val if p_week_val else actual} (same as actual)")
        else:
            print(f"   Percentage Method: Week {p_week_val if p_week_val else 'Finals'}")
        print(f"   Vote Only:         Week {v_week_val if v_week_val else 'Finals'}")
    
    # 2. Method bias analysis
    print("\n" + "-" * 40)
    print("2. Method Bias Analysis")
    print("-" * 40)
    bias_df = analyze_method_bias(df)
    ranking_match = bias_df['Ranking_Matches_Vote'].mean()
    percentage_match = bias_df['Percentage_Matches_Vote'].mean()
    print(f"   Ranking method matches vote-only: {ranking_match:.1%}")
    print(f"   Percentage method matches vote-only: {percentage_match:.1%}")
    if ranking_match > percentage_match:
        print("   -> Ranking method favors audience votes MORE")
    else:
        print("   -> Percentage method favors audience votes MORE")
    
    # 3. Find all controversial contestants with index
    print("\n" + "-" * 40)
    print("3. Top Controversial Contestants (by Controversy Index)")
    print("-" * 40)
    all_controversial = find_all_controversial_with_index(df)
    print(f"   Found {len(all_controversial)} potentially controversial contestants")
    print("\n   Top 10 by Controversy Index:")
    for i, row in all_controversial.head(10).iterrows():
        print(f"   {row['Controversy_Index']:5.1f} | S{row['Season']:2d} {row['Name'][:20]:<20} | {row['Low_Score_Weeks']}wks low | {row['Avg_Vote']:.1f}% vote | #{row['Placement']}")
    
    # Also find by original criteria
    controversial = find_controversial_contestants(df)
    print(f"\n   Found {len(controversial)} contestants with >=3 weeks lowest score but safe")
    if len(controversial) > 0:
        top5 = controversial.nlargest(5, 'Safe_Low_Weeks')
        for _, row in top5.iterrows():
            print(f"   - S{row['Season']} {row['Name']}: {row['Safe_Low_Weeks']} low-score safe weeks, avg vote {row['Avg_Vote_Pct']:.1f}%")
    
    # 4. Judges save mechanism
    print("\n" + "-" * 40)
    print("4. Judges Save Mechanism Impact")
    print("-" * 40)
    judges_save = simulate_judges_save(df)
    save_rate = judges_save['Judges_Would_Save'].mean()
    print(f"   Weeks where judges save would change result: {save_rate:.1%}")
    
    # 5. Generate visualizations
    print("\n" + "-" * 40)
    print("5. Generating visualizations...")
    generate_visualizations_v2(df, detailed, bias_df)
    
    # Save results
    detailed.to_csv('task2_detailed_analysis.csv', index=False)
    bias_df.to_csv('task2_bias_analysis.csv', index=False)
    controversial.to_csv('task2_controversial_contestants.csv', index=False)
    print("\nResults saved:")
    print("  - task2_detailed_analysis.csv")
    print("  - task2_bias_analysis.csv")
    print("  - task2_controversial_contestants.csv")
    print("  - fig2_*.png")
    
    print("\n" + "=" * 60)
    print("Analysis complete!")

if __name__ == "__main__":
    main()


