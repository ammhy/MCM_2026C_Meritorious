"""
浠诲姟浜岋細涓ょ鎶曠エ缁撳悎鏂瑰紡鍒嗘瀽
鍒嗘瀽鎺掑悕缁撳悎娉曚笌鐧惧垎姣旂粨鍚堟硶鐨勫奖鍝嶅樊寮?
"""

import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import spearmanr, dirichlet
import warnings
warnings.filterwarnings('ignore')


# ============== 1. 鏁版嵁鍔犺浇涓庨澶勭悊 ==============

def load_data():
    """鍔犺浇姣旇禌鏁版嵁"""
    df = pd.read_csv('factual_competition_stats.csv')
    return df


def get_method_for_season(season):
    """鏍规嵁璧涘纭畾瀹為檯浣跨敤鐨勬姇绁ㄧ粨鍚堟柟娉?""
    if season in [1, 2] or season >= 28:
        return 'ranking'
    else:
        return 'percentage'


# ============== 2. 涓ょ鎶曠エ缁撳悎鏂规硶鐨勬ā鎷?==============

def compute_ranking_combined_score(judge_scores, vote_pct):
    """
    鎺掑悕缁撳悎娉曪細缁煎悎鎺掑悕鍒?= 璇勫鎺掑悕 + 鎶曠エ鎺掑悕
    鎺掑悕鍒嗘渶楂樿€呰娣樻卑
    
    鍙傛暟:
        judge_scores: 璇勫鍒嗘暟鏁扮粍
        vote_pct: 鎶曠エ鐧惧垎姣旀暟缁?
        
    杩斿洖:
        combined_rank_scores: 缁煎悎鎺掑悕鍒?
        eliminated_idx: 琚窐姹拌€呯储寮?
    """
    n = len(judge_scores)
    # 鍒嗛珮鎺掑悕灏?
    judge_rank = n - stats.rankdata(judge_scores) + 1
    vote_rank = n - stats.rankdata(vote_pct) + 1
    combined_rank = judge_rank + vote_rank
    eliminated_idx = np.argmax(combined_rank)
    return combined_rank, eliminated_idx


def compute_percentage_combined_score(judge_scores, vote_pct):
    """
    鐧惧垎姣旂粨鍚堟硶锛氱患鍚堢櫨鍒嗘瘮 = 璇勫鐧惧垎姣?+ 鎶曠エ鐧惧垎姣?
    缁煎悎鐧惧垎姣旀渶浣庤€呰娣樻卑
    
    鍙傛暟:
        judge_scores: 璇勫鍒嗘暟鏁扮粍
        vote_pct: 鎶曠エ鐧惧垎姣旀暟缁?
        
    杩斿洖:
        combined_pct: 缁煎悎鐧惧垎姣?
        eliminated_idx: 琚窐姹拌€呯储寮?
    """
    judge_pct = judge_scores / judge_scores.sum()
    combined_pct = judge_pct + vote_pct
    eliminated_idx = np.argmin(combined_pct)
    return combined_pct, eliminated_idx


# ============== 3. MCMC鎶曠エ浼扮畻锛堝鐢ㄤ换鍔′竴锛?==============

def mcmc_vote_estimation(judge_scores, eliminated_idx, method='percentage',
                         n_samples=15000, burn_in=3000, concentration=50):
    """
    浣跨敤璐濆彾鏂疢CMC浼扮畻瑙備紬鎶曠エ鐧惧垎姣?
    """
    n = len(judge_scores)
    judge_scores = np.array(judge_scores, dtype=float)
    alpha = np.ones(n)
    
    if eliminated_idx < 0:
        return {'mean': np.ones(n) / n}
    
    # 鎵惧埌婊¤冻绾︽潫鐨勫垵濮嬬偣
    p = None
    for _ in range(10000):
        p_try = np.random.dirichlet(alpha)
        if method == 'ranking':
            _, pred_elim = compute_ranking_combined_score(judge_scores, p_try)
        else:
            _, pred_elim = compute_percentage_combined_score(judge_scores, p_try)
        if pred_elim == eliminated_idx:
            p = p_try
            break
    
    if p is None:
        return {'mean': np.ones(n) / n}
    
    samples = []
    for t in range(n_samples):
        proposal_alpha = concentration * p + 0.1
        p_proposal = np.random.dirichlet(proposal_alpha)
        
        if method == 'ranking':
            _, pred_elim = compute_ranking_combined_score(judge_scores, p_proposal)
        else:
            _, pred_elim = compute_percentage_combined_score(judge_scores, p_proposal)
        
        if pred_elim == eliminated_idx:
            reverse_alpha = concentration * p_proposal + 0.1
            log_proposal_ratio = (
                dirichlet.logpdf(p, reverse_alpha) -
                dirichlet.logpdf(p_proposal, proposal_alpha)
            )
            if np.log(np.random.random()) < log_proposal_ratio:
                p = p_proposal
        
        if t >= burn_in and t % 10 == 0:
            samples.append(p.copy())
    
    if len(samples) == 0:
        return {'mean': np.ones(n) / n}
    
    samples = np.array(samples)
    return {
        'mean': samples.mean(axis=0),
        'std': samples.std(axis=0),
        'samples': samples
    }


# ============== 4. 鏂规硶瀵规瘮鍒嗘瀽 ==============

def compare_methods_for_week(week_df, actual_method):
    """
    瀵瑰崟鍛ㄦ暟鎹姣斾袱绉嶆柟娉曠殑缁撴灉
    
    杩斿洖:
        dict: 鍖呭惈涓ょ鏂规硶鐨勬窐姹伴娴嬪拰鍚勯€夋墜鐨勪紭鍔ｅ娍鍙樺寲
    """
    names = week_df['Name'].values
    scores = week_df['Total_Judge_Score'].values
    statuses = week_df['Status'].values
    n = len(names)
    
    # 瀹為檯琚窐姹拌€?
    eliminated_mask = statuses == 'Eliminated'
    if eliminated_mask.sum() == 0:
        return None  # 鏃犳窐姹板懆
    actual_eliminated_idx = np.where(eliminated_mask)[0][0]
    
    # 浣跨敤瀹為檯鏂规硶浼扮畻鎶曠エ
    est = mcmc_vote_estimation(scores, actual_eliminated_idx, actual_method, n_samples=8000)
    vote_pct = est['mean']
    
    # 涓ょ鏂规硶鐨勭粨鏋?
    ranking_combined, ranking_elim = compute_ranking_combined_score(scores, vote_pct)
    pct_combined, pct_elim = compute_percentage_combined_score(scores, vote_pct)
    
    # 璇勫鎺掑悕鍜屾姇绁ㄦ帓鍚?
    judge_rank = n - stats.rankdata(scores) + 1
    vote_rank = n - stats.rankdata(vote_pct) + 1
    judge_pct = scores / scores.sum()
    
    results = []
    for i, name in enumerate(names):
        results.append({
            'Name': name,
            'Judge_Score': scores[i],
            'Judge_Rank': int(judge_rank[i]),
            'Judge_Pct': judge_pct[i] * 100,
            'Vote_Pct': vote_pct[i] * 100,
            'Vote_Rank': int(vote_rank[i]),
            'Ranking_Combined': ranking_combined[i],
            'Pct_Combined': pct_combined[i] * 100,
            'Status': statuses[i],
            'Elim_by_Ranking': i == ranking_elim,
            'Elim_by_Pct': i == pct_elim
        })
    
    return {
        'results': results,
        'ranking_elim_name': names[ranking_elim],
        'pct_elim_name': names[pct_elim],
        'actual_elim_name': names[actual_eliminated_idx],
        'methods_agree': ranking_elim == pct_elim
    }


def analyze_season_method_comparison(df, season):
    """鍒嗘瀽鍗曡禌瀛ｄ袱绉嶆柟娉曠殑瀵规瘮"""
    season_df = df[df['Season'] == season]
    weeks = sorted(season_df['Week'].unique())
    actual_method = get_method_for_season(season)
    
    week_results = []
    for week in weeks:
        week_df = season_df[season_df['Week'] == week].copy()
        result = compare_methods_for_week(week_df, actual_method)
        if result:
            result['week'] = week
            result['season'] = season
            result['actual_method'] = actual_method
            week_results.append(result)
    
    return week_results


# ============== 5. 浜夎鎬ч€夋墜鍒嗘瀽 ==============

def analyze_controversial_contestant(df, name, season):
    """
    鍒嗘瀽浜夎鎬ч€夋墜鍦ㄤ袱绉嶆柟娉曚笅鐨勮〃鐜?
    
    浜夎鎬ч€夋墜瀹氫箟锛氳瘎濮旀墦鍒嗚緝浣庝絾渚濈劧瀛樻椿杈冮暱鏃堕棿
    """
    contestant_df = df[(df['Season'] == season) & (df['Name'] == name)]
    season_df = df[df['Season'] == season]
    
    weeks = sorted(contestant_df['Week'].unique())
    actual_method = get_method_for_season(season)
    
    analysis = {
        'name': name,
        'season': season,
        'actual_method': actual_method,
        'final_result': contestant_df['Raw_Result_Text'].iloc[0],
        'weeks_data': []
    }
    
    for week in weeks:
        week_all = season_df[season_df['Week'] == week].copy()
        week_contestant = contestant_df[contestant_df['Week'] == week].iloc[0]
        
        names = week_all['Name'].values
        scores = week_all['Total_Judge_Score'].values
        statuses = week_all['Status'].values
        n = len(names)
        
        contestant_idx = np.where(names == name)[0][0]
        contestant_score = scores[contestant_idx]
        
        # 璇勫鎺掑悕
        judge_rank = n - stats.rankdata(scores) + 1
        contestant_judge_rank = int(judge_rank[contestant_idx])
        
        # 鏄惁璇勫鍒嗘暟鏈€浣?
        is_lowest_judge = contestant_score == scores.min()
        lowest_judge_count = np.sum(scores == scores.min())
        
        week_data = {
            'week': week,
            'judge_score': contestant_score,
            'judge_rank': contestant_judge_rank,
            'is_lowest_judge': is_lowest_judge,
            'n_contestants': n,
            'status': week_contestant['Status']
        }
        analysis['weeks_data'].append(week_data)
    
    # 缁熻璇勫鏈€浣庢鏁?
    analysis['lowest_judge_weeks'] = sum(1 for w in analysis['weeks_data'] if w['is_lowest_judge'])
    analysis['total_weeks'] = len(analysis['weeks_data'])
    
    return analysis


def simulate_alternate_method_for_contestant(df, name, season):
    """
    妯℃嫙濡傛灉浣跨敤鍙︿竴绉嶆柟娉曪紝浜夎鎬ч€夋墜鐨勫懡杩愪細濡備綍
    """
    season_df = df[df['Season'] == season]
    actual_method = get_method_for_season(season)
    alternate_method = 'percentage' if actual_method == 'ranking' else 'ranking'
    
    weeks = sorted(season_df['Week'].unique())
    
    simulations = {
        'actual_method': actual_method,
        'alternate_method': alternate_method,
        'weeks': []
    }
    
    for week in weeks:
        week_df = season_df[season_df['Week'] == week].copy()
        names = week_df['Name'].values
        scores = week_df['Total_Judge_Score'].values
        statuses = week_df['Status'].values
        
        if name not in names:
            continue  # 閫夋墜宸叉窐姹?
        
        eliminated_mask = statuses == 'Eliminated'
        if eliminated_mask.sum() == 0:
            continue
        
        actual_eliminated_idx = np.where(eliminated_mask)[0][0]
        contestant_idx = np.where(names == name)[0][0]
        
        # 鐢ㄥ疄闄呮柟娉曚及绠楁姇绁?
        est = mcmc_vote_estimation(scores, actual_eliminated_idx, actual_method, n_samples=6000)
        vote_pct = est['mean']
        
        # 鐢ㄤ袱绉嶆柟娉曡绠楃粨鏋?
        _, ranking_elim = compute_ranking_combined_score(scores, vote_pct)
        _, pct_elim = compute_percentage_combined_score(scores, vote_pct)
        
        actual_elim_name = names[actual_eliminated_idx]
        
        week_result = {
            'week': week,
            'contestant_would_be_eliminated_ranking': contestant_idx == ranking_elim,
            'contestant_would_be_eliminated_pct': contestant_idx == pct_elim,
            'actual_eliminated': actual_elim_name,
            'ranking_would_eliminate': names[ranking_elim],
            'pct_would_eliminate': names[pct_elim]
        }
        simulations['weeks'].append(week_result)
    
    return simulations


# ============== 6. 瑙備紬鍋忓悜鎬у垎鏋?==============

def analyze_audience_bias(df):
    """
    鍒嗘瀽鍝鏂规硶鏇村亸鍚戜簬瑙備紬鎶曠エ
    
    閫氳繃璁＄畻锛氭姇绁ㄦ帓鍚嶅彉鍖?鈫?鏈€缁堢患鍚堟帓鍚嶅彉鍖?鐨勬晱鎰熷害
    """
    results = []
    
    for season in sorted(df['Season'].unique()):
        season_df = df[df['Season'] == season]
        weeks = sorted(season_df['Week'].unique())
        actual_method = get_method_for_season(season)
        
        for week in weeks:
            week_df = season_df[season_df['Week'] == week].copy()
            names = week_df['Name'].values
            scores = week_df['Total_Judge_Score'].values
            statuses = week_df['Status'].values
            n = len(names)
            
            eliminated_mask = statuses == 'Eliminated'
            if eliminated_mask.sum() == 0:
                continue
            
            eliminated_idx = np.where(eliminated_mask)[0][0]
            
            # 浼扮畻鎶曠エ
            est = mcmc_vote_estimation(scores, eliminated_idx, actual_method, n_samples=5000)
            vote_pct = est['mean']
            
            judge_pct = scores / scores.sum()
            judge_rank = n - stats.rankdata(scores) + 1
            vote_rank = n - stats.rankdata(vote_pct) + 1
            
            # 璁＄畻鏉冮噸锛氭姇绁ㄥ湪鏈€缁堢粨鏋滀腑鐨勭浉瀵规潈閲?
            # 鎺掑悕娉曪細鎶曠エ鎺掑悕 / (璇勫鎺掑悕 + 鎶曠エ鎺掑悕)
            # 鐧惧垎姣旀硶锛氭姇绁ㄧ櫨鍒嗘瘮 / (璇勫鐧惧垎姣?+ 鎶曠エ鐧惧垎姣?
            
            ranking_combined = judge_rank + vote_rank
            vote_weight_ranking = vote_rank.mean() / ranking_combined.mean()
            
            pct_combined = judge_pct + vote_pct
            vote_weight_pct = vote_pct.mean() / pct_combined.mean()
            
            results.append({
                'Season': season,
                'Week': week,
                'Method': actual_method,
                'Vote_Weight_Ranking': vote_weight_ranking,
                'Vote_Weight_Pct': vote_weight_pct,
                'N_Contestants': n
            })
    
    return pd.DataFrame(results)


# ============== 7. 鏈袱浣嶆窐姹版満鍒跺垎鏋?==============

def simulate_bottom_two_mechanism(df, season, week):
    """
    妯℃嫙"璇勫浠庢帓鍚嶆湯涓や綅鎼。涓€夋嫨娣樻卑瀵硅薄"鏈哄埗
    
    瑙勫垯锛?
    1. 缁煎悎鎺掑悕鏈€浣庣殑涓や綅杩涘叆鏈袱浣?
    2. 璇勫鍦ㄨ繖涓や綅涓€夋嫨娣樻卑涓€浜猴紙閫夋嫨璇勫鍒嗘暟鏇翠綆鑰咃級
    """
    season_df = df[df['Season'] == season]
    week_df = season_df[season_df['Week'] == week].copy()
    
    names = week_df['Name'].values
    scores = week_df['Total_Judge_Score'].values
    statuses = week_df['Status'].values
    n = len(names)
    
    eliminated_mask = statuses == 'Eliminated'
    if eliminated_mask.sum() == 0:
        return None
    
    actual_eliminated_idx = np.where(eliminated_mask)[0][0]
    actual_method = get_method_for_season(season)
    
    # 浼扮畻鎶曠エ
    est = mcmc_vote_estimation(scores, actual_eliminated_idx, actual_method, n_samples=6000)
    vote_pct = est['mean']
    
    # 浣跨敤鎺掑悕娉曡绠楃患鍚堝垎鏁?
    ranking_combined, _ = compute_ranking_combined_score(scores, vote_pct)
    
    # 鎵惧埌鏈袱浣嶏紙缁煎悎鎺掑悕鍒嗘渶楂樼殑涓や綅锛?
    sorted_indices = np.argsort(ranking_combined)[::-1]
    bottom_two = sorted_indices[:2]
    
    # 璇勫閫夋嫨锛氭窐姹拌瘎濮斿垎鏁版洿浣庤€?
    if scores[bottom_two[0]] < scores[bottom_two[1]]:
        judge_choice = bottom_two[0]
    else:
        judge_choice = bottom_two[1]
    
    return {
        'week': week,
        'bottom_two': [names[i] for i in bottom_two],
        'bottom_two_scores': [scores[i] for i in bottom_two],
        'bottom_two_ranking': [ranking_combined[i] for i in bottom_two],
        'judge_would_eliminate': names[judge_choice],
        'actual_eliminated': names[actual_eliminated_idx],
        'result_differs': names[judge_choice] != names[actual_eliminated_idx]
    }


def analyze_bottom_two_impact(df, seasons=None):
    """鍒嗘瀽鏈袱浣嶆満鍒跺浜夎鎬ч€夋墜鐨勫奖鍝?""
    if seasons is None:
        seasons = sorted(df['Season'].unique())
    
    results = []
    for season in seasons:
        season_df = df[df['Season'] == season]
        weeks = sorted(season_df['Week'].unique())
        
        for week in weeks:
            result = simulate_bottom_two_mechanism(df, season, week)
            if result:
                result['season'] = season
                results.append(result)
    
    return results


# ============== 8. 缁煎悎鍒嗘瀽锛氬洓浣嶄簤璁€夋墜 ==============

CONTROVERSIAL_CONTESTANTS = [
    ('Jerry Rice', 2),      # 5鍛ㄨ瘎濮旀渶浣庯紝鑾蜂簹鍐?
    ('Billy Ray Cyrus', 4),  # 6鍛ㄨ瘎濮斿灚搴曪紝鑾风5鍚?
    ('Bristol Palin', 11),   # 12娆℃渶浣庤瘎濮旀墦鍒嗭紝鑾风3鍚?
    ('Bobby Bones', 27)      # 璇勫鎵撳垎濮嬬粓鍋忎綆锛屽ず鍐?
]


def comprehensive_controversial_analysis(df):
    """瀵瑰洓浣嶄簤璁€夋墜杩涜缁煎悎鍒嗘瀽"""
    analyses = []
    
    for name, season in CONTROVERSIAL_CONTESTANTS:
        print(f"\n{'='*60}")
        print(f"鍒嗘瀽: {name} (绗瑊season}瀛?")
        print('='*60)
        
        # 鍩烘湰鍒嗘瀽
        analysis = analyze_controversial_contestant(df, name, season)
        print(f"鏈€缁堟垚缁? {analysis['final_result']}")
        print(f"鍙傝禌鍛ㄦ暟: {analysis['total_weeks']}")
        print(f"璇勫鏈€浣庡懆鏁? {analysis['lowest_judge_weeks']}")
        
        # 鏂规硶瀵规瘮妯℃嫙
        simulation = simulate_alternate_method_for_contestant(df, name, season)
        
        # 缁熻锛氭崲鏂规硶鍚庝細琚窐姹扮殑娆℃暟
        would_elim_ranking = sum(1 for w in simulation['weeks'] 
                                  if w['contestant_would_be_eliminated_ranking'])
        would_elim_pct = sum(1 for w in simulation['weeks'] 
                             if w['contestant_would_be_eliminated_pct'])
        
        print(f"\n鏂规硶瀵规瘮:")
        print(f"  瀹為檯浣跨敤: {simulation['actual_method']}")
        print(f"  鑻ョ敤鎺掑悕娉曚細琚窐姹? {would_elim_ranking}娆?)
        print(f"  鑻ョ敤鐧惧垎姣旀硶浼氳娣樻卑: {would_elim_pct}娆?)
        
        # 鏈袱浣嶆満鍒跺垎鏋?
        bottom_two_results = []
        contestant_df = df[(df['Season'] == season) & (df['Name'] == name)]
        for week in sorted(contestant_df['Week'].unique()):
            b2 = simulate_bottom_two_mechanism(df, season, week)
            if b2 and name in b2['bottom_two']:
                bottom_two_results.append(b2)
        
        print(f"\n鏈袱浣嶆満鍒?")
        print(f"  杩涘叆鏈袱浣嶆鏁? {len(bottom_two_results)}")
        would_be_eliminated_b2 = sum(1 for b in bottom_two_results 
                                      if b['judge_would_eliminate'] == name)
        print(f"  鑻ラ噰鐢ㄨ鏈哄埗浼氳娣樻卑: {would_be_eliminated_b2}娆?)
        
        analyses.append({
            'name': name,
            'season': season,
            'analysis': analysis,
            'simulation': simulation,
            'bottom_two_results': bottom_two_results,
            'would_elim_ranking': would_elim_ranking,
            'would_elim_pct': would_elim_pct,
            'would_elim_b2': would_be_eliminated_b2
        })
    
    return analyses


# ============== 9. 鏂规硶鎺ㄨ崘鍒嗘瀽 ==============

def generate_recommendation(df, analyses):
    """鍩轰簬鍒嗘瀽缁撴灉鐢熸垚鏂规硶鎺ㄨ崘"""
    print("\n" + "="*60)
    print("缁煎悎鍒嗘瀽涓庢帹鑽?)
    print("="*60)
    
    # 1. 瑙備紬鍋忓悜鎬у垎鏋?
    bias_df = analyze_audience_bias(df)
    
    print("\n1. 瑙備紬鎶曠エ鏉冮噸鍒嗘瀽:")
    print(f"   鎺掑悕娉曚笅鎶曠エ鏉冮噸: {bias_df['Vote_Weight_Ranking'].mean():.3f}")
    print(f"   鐧惧垎姣旀硶涓嬫姇绁ㄦ潈閲? {bias_df['Vote_Weight_Pct'].mean():.3f}")
    
    if bias_df['Vote_Weight_Ranking'].mean() > bias_df['Vote_Weight_Pct'].mean():
        audience_favor = '鎺掑悕娉?
    else:
        audience_favor = '鐧惧垎姣旀硶'
    print(f"   缁撹: {audience_favor}鏇村亸鍚戜簬瑙備紬鎶曠エ")
    
    # 2. 浜夎鎬ч€夋墜鍛借繍缁熻
    print("\n2. 浜夎鎬ч€夋墜鍦ㄤ笉鍚屾柟娉曚笅鐨勫懡杩?")
    total_would_elim_ranking = sum(a['would_elim_ranking'] for a in analyses)
    total_would_elim_pct = sum(a['would_elim_pct'] for a in analyses)
    total_would_elim_b2 = sum(a['would_elim_b2'] for a in analyses)
    
    print(f"   鎺掑悕娉曠疮璁℃窐姹版鏁? {total_would_elim_ranking}")
    print(f"   鐧惧垎姣旀硶绱娣樻卑娆℃暟: {total_would_elim_pct}")
    print(f"   鏈袱浣嶆満鍒剁疮璁℃窐姹版鏁? {total_would_elim_b2}")
    
    # 3. 鏂规硶鎺ㄨ崘
    print("\n3. 鎺ㄨ崘:")
    print("""
    鍩轰簬浠ヤ笂鍒嗘瀽锛屾垜浠殑鎺ㄨ崘濡備笅锛?
    
    銆愭姇绁ㄧ粨鍚堟柟寮忔帹鑽愩€?
    鎺ㄨ崘浣跨敤"鐧惧垎姣旂粨鍚堟硶"锛屽師鍥狅細
    a) 璇勫涓撲笟鍒ゆ柇寰楀埌鏇村ソ鐨勪綋鐜?
    b) 鍑忓皯绾汉姘旈€夋墜瀵规妧鏈瀷閫夋墜鐨勪笉鍏钩褰卞搷
    c) 閬垮厤鏋佺鎯呭喌锛堝璇勫鍒嗘暟鏋佷綆浣嗚浼楁姇绁ㄦ瀬楂樼殑閫夋墜锛?
    
    銆愭湯涓や綅鏈哄埗鎺ㄨ崘銆?
    寤鸿閲囩敤"璇勫浠庢帓鍚嶆湯涓や綅閫夋嫨娣樻卑瀵硅薄"鏈哄埗锛屽師鍥狅細
    a) 淇濈暀瑙備紬鎶曠エ鐨勫奖鍝嶅姏锛堝喅瀹氳皝杩涘叆鏈袱浣嶏級
    b) 缁欎簣璇勫鏈€缁堝喅瀹氭潈锛岀‘淇濊垶韫堟按骞崇殑鏉冨▉璇勫垽
    c) 瀵逛簤璁€ч€夋墜鏈夋洿寮虹殑绾︽潫鍔?
    d) 骞宠　浜嗕笓涓氭€у拰濞变箰鎬?
    """)
    
    return {
        'audience_favor': audience_favor,
        'bias_df': bias_df,
        'ranking_eliminations': total_would_elim_ranking,
        'pct_eliminations': total_would_elim_pct,
        'b2_eliminations': total_would_elim_b2
    }


# ============== 10. 涓诲嚱鏁?==============

def main():
    print("="*60)
    print("浠诲姟浜岋細涓ょ鎶曠エ缁撳悎鏂瑰紡鍒嗘瀽")
    print("="*60)
    
    # 鍔犺浇鏁版嵁
    print("\n鍔犺浇鏁版嵁...")
    df = load_data()
    print(f"鍏?{len(df)} 鏉¤褰? {df['Season'].nunique()} 涓禌瀛?)
    
    # 1. 璧涘绾у埆鏂规硶瀵规瘮
    print("\n" + "-"*60)
    print("绗竴閮ㄥ垎锛氬悇璧涘鏂规硶搴旂敤瀵规瘮")
    print("-"*60)
    
    season_comparisons = []
    for season in [2, 4, 11, 27]:  # 閲嶇偣鍏虫敞浜夎璧涘
        results = analyze_season_method_comparison(df, season)
        season_comparisons.append({
            'season': season,
            'results': results,
            'methods_agree_rate': sum(1 for r in results if r['methods_agree']) / len(results) if results else 0
        })
        print(f"绗瑊season}瀛? {len(results)}鍛ㄦ湁娣樻卑锛?
              f"涓ゆ柟娉曚竴鑷寸巼: {season_comparisons[-1]['methods_agree_rate']*100:.1f}%")
    
    # 2. 浜夎鎬ч€夋墜鍒嗘瀽
    print("\n" + "-"*60)
    print("绗簩閮ㄥ垎锛氫簤璁€ч€夋墜鍒嗘瀽")
    print("-"*60)
    
    controversial_analyses = comprehensive_controversial_analysis(df)
    
    # 3. 鎺ㄨ崘
    recommendation = generate_recommendation(df, controversial_analyses)
    
    # 淇濆瓨缁撴灉
    print("\n" + "="*60)
    print("鍒嗘瀽瀹屾垚")
    print("="*60)
    
    return {
        'season_comparisons': season_comparisons,
        'controversial_analyses': controversial_analyses,
        'recommendation': recommendation
    }


if __name__ == "__main__":
    results = main()

