import pandas as pd
import numpy as np
from scipy.optimize import linprog
from scipy.stats import dirichlet
import os
import warnings
import re

warnings.filterwarnings('ignore')

# ==========================================
# 1. 规则配置
# ==========================================

def get_season_rules(season):
    """
    S1-2: Rank
    S3-27: Percent
    S28+: Rank (Judges' Save)
    """
    if season <= 2:
        return 'rank', False
    elif 3 <= season <= 27:
        return 'percent', False
    else: 
        return 'rank', True

def parse_final_ranks(week_df):
    """解析决赛周排名 (用于决赛周的特殊约束)"""
    ranked_contestants = []
    for idx, row in week_df.iterrows():
        res = str(row['results'])
        match = re.search(r'(\d+)(st|nd|rd|th) Place', res)
        if match:
            rank = int(match.group(1))
            ranked_contestants.append((rank, row['celebrity_name']))
    ranked_contestants.sort(key=lambda x: x[0])
    return ranked_contestants

# ==========================================
# 2. 核心约束检查 (Likelihood Logic)
# ==========================================

def check_constraint(p, scores, elim_indices, method, has_judges_save, final_ranks_indices, is_finals):
    n = len(p)
    
    # --- A. 计算综合得分/排名 ---
    if method == 'percent':
        total_score = np.sum(scores)
        J_pct = (scores / total_score * 100) if total_score > 0 else (np.ones(n)/n*100)
        combined = J_pct + p
    else: # method == 'rank'
        fan_ranks = n + 1 - pd.Series(p).rank(method='min').values 
        judge_ranks = pd.Series(scores).rank(ascending=False, method='min').values
        combined = judge_ranks + fan_ranks

    # --- B. 检查淘汰约束 ---
    if elim_indices:
        elim_scores = combined[elim_indices]
        safe_mask = np.ones(n, dtype=bool)
        safe_mask[elim_indices] = False
        safe_scores = combined[safe_mask]
        
        if len(safe_scores) > 0:
            if method == 'percent':
                # 百分比制: 淘汰者必须是全场最低分 (Max Elim <= Min Safe)
                if np.max(elim_scores) > np.min(safe_scores) + 1e-5:
                    return False
            else: 
                # 排名制
                if has_judges_save:
                    # S28+: 淘汰者处于 Bottom 2 (比他好的人数 >= N-2)
                    for e_score in elim_scores:
                        better_count = np.sum(combined < e_score)
                        if better_count < (n - 2):
                            return False
                else:
                    # S1-2: 最低分淘汰 (Max Elim_RankSum >= Min Safe_RankSum)
                    # 注意: RankSum 越大越差
                    if np.min(elim_scores) < np.max(safe_scores):
                        return False

    # --- C. 检查决赛排名约束 ---
    if is_finals and len(final_ranks_indices) > 1:
        for i in range(len(final_ranks_indices) - 1):
            h_idx = final_ranks_indices[i]   # 1st
            l_idx = final_ranks_indices[i+1] # 2nd
            
            if method == 'percent':
                if combined[h_idx] <= combined[l_idx]: return False
            else:
                if combined[h_idx] > combined[l_idx]: return False
                if combined[h_idx] == combined[l_idx]:
                    if p[h_idx] <= p[l_idx]: return False # 平局票多者胜

    return True

# ==========================================
# 3. 求解器 (LP & MCMC)
# ==========================================

def solve_hard_bounds_lp(scores, elim_indices, method, n):
    """Stage 1: 线性规划计算硬边界 (仅限 Percent 模式)"""
    if method != 'percent' or not elim_indices:
        return [(0.0, 100.0)] * n
    
    total_score = np.sum(scores)
    J_pct = (scores / total_score * 100) if total_score > 0 else (np.ones(n)/n*100)
    
    A_ub = []
    b_ub = []
    
    safe_indices = [i for i in range(n) if i not in elim_indices]
    for e in elim_indices:
        for s in safe_indices:
            row = np.zeros(n)
            row[e] = 1; row[s] = -1
            A_ub.append(row)
            b_ub.append(J_pct[s] - J_pct[e])

    if not A_ub: return [(0.0, 100.0)] * n
    
    A_eq = [np.ones(n)]; b_eq = [100]
    bounds = [(0, 100) for _ in range(n)]
    
    res_bounds = []
    for i in range(n):
        res_min = linprog(np.eye(n)[i], A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method='highs')
        val_min = res_min.x[i] if res_min.success else 0.0
        res_max = linprog(-np.eye(n)[i], A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method='highs')
        val_max = res_max.x[i] if res_max.success else 100.0
        res_bounds.append((max(0, val_min), min(100, val_max)))
        
    return res_bounds

def compute_score_based_prior(scores, score_weight=3.0):
    """
    计算基于评委分数的先验分布参数
    评委分数越高，先验alpha越大，期望投票越高
    使用更强的权重来增加区分度
    """
    n = len(scores)
    if np.max(scores) == np.min(scores):
        return np.ones(n)
    
    # 归一化分数到[0.3, 3]范围，增大差异
    normalized = (scores - np.min(scores)) / (np.max(scores) - np.min(scores) + 1e-10)
    prior_alpha = 0.3 + normalized * score_weight  # [0.3, 3.3]
    return prior_alpha

def compute_rank_prior(scores, n):
    """
    基于排名的先验：排名靠前的选手获得更多投票
    """
    ranks = pd.Series(scores).rank(ascending=False, method='min').values
    # 排名越高(数值越小)，alpha越大
    prior_alpha = 1 + (n - ranks) / n  # [1, 2]
    return prior_alpha

def mcmc_solver(scores, elim_indices, method, has_judges_save, final_ranks_indices, is_finals, 
                prev_votes=None, n_samples=5000):
    """
    Stage 2: MCMC 采样
    改进：1. 基于评委分数的先验 2. 跨周连续性约束
    """
    n = len(scores)
    samples = []
    
    # 计算信息先验（基于评委分数）
    if method == 'percent':
        # 百分比法：评委分数高≈观众投票高，使用更强的先验
        prior_alpha = compute_score_based_prior(scores, score_weight=4.0)
    else:
        # 排名法：使用更强的排名先验
        ranks = pd.Series(scores).rank(ascending=False, method='min').values
        prior_alpha = 0.5 + (n - ranks) / n * 3.0  # [0.5, 3.5]
    
    # 如果有上周投票数据，加入连续性
    if prev_votes is not None and len(prev_votes) == n:
        continuity_alpha = (prev_votes / 100.0) * 3 + 0.5  # 基于上周投票
        prior_alpha = 0.6 * prior_alpha + 0.4 * continuity_alpha
    
    # 初始化：使用先验期望
    current_p = (prior_alpha / np.sum(prior_alpha)) * 100
    
    # 寻找可行起点
    for _ in range(5000):
        prop = np.random.dirichlet(prior_alpha) * 100
        if check_constraint(prop, scores, elim_indices, method, has_judges_save, final_ranks_indices, is_finals):
            current_p = prop
            break

    # 采样循环
    total_iters = 1000 + n_samples
    concentration = 80  # 增加浓度参数，减少随机性
    accept_count = 0
    
    for t in range(total_iters):
        # 混合先验和当前状态
        prop_alpha = (current_p / 100.0) * concentration * 0.7 + prior_alpha * 0.3 + 0.1
        proposal_p = np.random.dirichlet(prop_alpha) * 100
        
        if check_constraint(proposal_p, scores, elim_indices, method, has_judges_save, final_ranks_indices, is_finals):
            # 计算 MH 接受概率（包含先验）
            rev_alpha = (proposal_p / 100.0) * concentration * 0.7 + prior_alpha * 0.3 + 0.1
            
            # 似然比（使用先验引导）
            log_prior_ratio = dirichlet.logpdf(proposal_p/100, prior_alpha) - dirichlet.logpdf(current_p/100, prior_alpha)
            log_proposal_ratio = dirichlet.logpdf(current_p/100, rev_alpha) - dirichlet.logpdf(proposal_p/100, prop_alpha)
            
            log_alpha = log_prior_ratio + log_proposal_ratio
            if np.log(np.random.rand()) < log_alpha:
                current_p = proposal_p
                accept_count += 1
        
        if t >= 1000 and t % 5 == 0:
            samples.append(current_p)
            
    if not samples: # Fallback
        return np.random.dirichlet(prior_alpha, size=100) * 100, 0.0
        
    return np.array(samples), accept_count / total_iters

# ==========================================
# 4. 主处理流程 (核心修改：集合差集逻辑)
# ==========================================

def main():
    file_path = '2026_MCM_Problem_C_Data.csv'
    if not os.path.exists(file_path):
        print(f"Error: Cannot find {file_path}")
        return

    df = pd.read_csv(file_path)
    # 动态获取所有周数列
    score_cols = [c for c in df.columns if 'score' in c and 'judge' in c]
    all_week_nums = sorted(list(set([int(re.search(r'week(\d+)', c).group(1)) for c in score_cols])))
    
    all_results = []

    for season in sorted(df['season'].unique()):
        season_df = df[df['season'] == season]
        
        # 1. 构建该赛季每周的参赛名单 (Contestant Map)
        # 格式: { week_num: set([name1, name2, ...]) }
        weekly_contestants = {}
        valid_weeks = []
        
        for w in all_week_nums:
            w_cols = [c for c in score_cols if f'week{w}_' in c]
            if not w_cols: continue
            
            # 找出本周得分为正的选手
            # 注意: 数据中淘汰后分数为0，没参加为NaN或0
            active_mask = season_df[w_cols].sum(axis=1) > 0
            participants = set(season_df[active_mask]['celebrity_name'].tolist())
            
            if participants:
                weekly_contestants[w] = participants
                valid_weeks.append(w)
        
        if not valid_weeks: continue
        
        max_week = max(valid_weeks)
        rule, save_rule = get_season_rules(season)
        print(f"\n[Season {season}] ({rule})")

        # 2. 逐周处理
        for i, week in enumerate(valid_weeks):
            # 获取本周数据
            w_cols = [c for c in score_cols if f'week{week}_' in c]
            mask = season_df[w_cols].sum(axis=1) > 0
            week_df = season_df[mask].copy()
            week_df['total_judge_score'] = week_df[w_cols].sum(axis=1)
            
            contestants = week_df['celebrity_name'].tolist()
            name_to_idx = {name: i for i, name in enumerate(contestants)}
            n = len(contestants)
            is_finals = (week == max_week)

            # --- 核心修改：通过集合差集判断淘汰 ---
            # 如果某人在本周名单中，但不在下周名单中，则视为本周被淘汰
            # 只有当不是最后一周时才进行此检查
            if not is_finals and (i + 1 < len(valid_weeks)):
                next_week_num = valid_weeks[i+1]
                current_set = weekly_contestants[week]
                next_set = weekly_contestants[next_week_num]
                
                # 差集：本周在，下周不在 -> 被淘汰
                elim_names = list(current_set - next_set)
            else:
                # 决赛周不使用差集逻辑 (因为没有下周)
                elim_names = []

            elim_indices = [name_to_idx[name] for name in elim_names if name in name_to_idx]
            
            # 解析决赛排名 (仅用于决赛周约束)
            final_ranks = parse_final_ranks(week_df)
            final_ranks_indices = [name_to_idx[n] for r, n in final_ranks if n in name_to_idx]

            print(f"  Week {week}: {n} couples. Eliminated: {elim_names}")

            # --- 计算 ---
            hard_bounds = solve_hard_bounds_lp(scores=week_df['total_judge_score'].values, 
                                             elim_indices=elim_indices, method=rule, n=n)
            
            # 获取上周投票（如有）
            prev_votes = None
            if i > 0:
                prev_week = valid_weeks[i-1]
                prev_results = [r for r in all_results if r['Season'] == season and r['Week'] == prev_week]
                if prev_results:
                    prev_vote_map = {r['Name']: r['Est_Mean'] for r in prev_results}
                    prev_votes = np.array([prev_vote_map.get(name, 100/n) for name in contestants])
            
            samples, acc = mcmc_solver(scores=week_df['total_judge_score'].values,
                                     elim_indices=elim_indices, method=rule, 
                                     has_judges_save=save_rule, 
                                     final_ranks_indices=final_ranks_indices, is_finals=is_finals,
                                     prev_votes=prev_votes)

            # --- 保存 ---
            for idx, name in enumerate(contestants):
                vals = samples[:, idx]
                
                if idx in elim_indices: status = 'Eliminated'
                elif is_finals and any(r[1] == name for r in final_ranks): status = 'Finalist'
                else: status = 'Safe'

                all_results.append({
                    'Season': season, 'Week': week, 'Name': name,
                    'Judge_Score': week_df.iloc[idx]['total_judge_score'],
                    'Status': status,
                    'Est_Mean': np.mean(vals),
                    'CI_5%': np.percentile(vals, 5), 'CI_95%': np.percentile(vals, 95),
                    'Hard_Min': hard_bounds[idx][0], 'Hard_Max': hard_bounds[idx][1]
                })

    pd.DataFrame(all_results).to_csv('Task1_Fixed_Results.csv', index=False)
    print("\nDone.")

if __name__ == '__main__':
    main()