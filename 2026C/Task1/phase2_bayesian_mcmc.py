"""
Phase 2: Bayesian MCMC Posterior Inference
阶段二：贝叶斯MCMC后验推断

在阶段一确定的边界约束内，使用MCMC采样进行后验推断
"""

import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import dirichlet
import warnings
warnings.filterwarnings('ignore')

# ============== 1. 数据加载 ==============

def load_data():
    """加载比赛数据"""
    df = pd.read_csv('factual_competition_stats.csv')
    return df

def get_season_method(season):
    """获取赛季使用的投票方法"""
    if season in [1, 2] or season >= 28:
        return 'ranking'
    else:
        return 'percentage'

# ============== 2. 淘汰约束检查 ==============

def check_elimination_constraint(judge_scores, vote_pct, eliminated_idx, method):
    """检查投票百分比是否满足淘汰约束"""
    n = len(judge_scores)
    
    if method == 'ranking':
        judge_rank = n - stats.rankdata(judge_scores) + 1
        vote_rank = n - stats.rankdata(vote_pct) + 1
        combined_rank = judge_rank + vote_rank
        return np.argmax(combined_rank) == eliminated_idx
    else:
        judge_pct = judge_scores / judge_scores.sum()
        combined_pct = judge_pct + vote_pct
        return np.argmin(combined_pct) == eliminated_idx

# ============== 3. MCMC采样 ==============

def mcmc_vote_estimation(judge_scores, eliminated_idx, method='percentage',
                         alpha_0=1.0, n_samples=20000, burn_in=5000, 
                         concentration=50, verbose=False):
    """
    使用贝叶斯MCMC估算观众投票百分比
    
    参数:
        judge_scores: 各选手评委总分数组
        eliminated_idx: 被淘汰选手索引（0-indexed），-1表示无淘汰
        method: 'ranking' 或 'percentage'
        alpha_0: Dirichlet先验参数（均匀先验=1）
        n_samples: 采样次数
        burn_in: 预热期
        concentration: 提议分布浓度参数
    
    返回:
        dict: 包含均值、标准差、置信区间等
    """
    n = len(judge_scores)
    judge_scores = np.array(judge_scores, dtype=float)
    
    # 均匀先验
    alpha = np.ones(n) * alpha_0
    
    # 如果没有淘汰，返回均匀分布
    if eliminated_idx < 0:
        return {
            'mean': np.ones(n) / n * 100,
            'std': np.ones(n) * np.sqrt((n-1) / (n**2 * (n+1))) * 100,
            'ci_5': np.ones(n) * 1.0,
            'ci_95': np.ones(n) * (100.0 * 2/n),
            'cv': np.ones(n) * 1.0,
            'n_valid_samples': 0
        }
    
    # 找到一个满足约束的初始点
    max_init_tries = 10000
    p = None
    for _ in range(max_init_tries):
        p_try = np.random.dirichlet(alpha)
        if check_elimination_constraint(judge_scores, p_try, eliminated_idx, method):
            p = p_try
            break
    
    if p is None:
        if verbose:
            print(f"警告：无法找到满足约束的初始点")
        return {
            'mean': np.ones(n) / n * 100,
            'std': np.ones(n) * 50,
            'ci_5': np.ones(n) * 0.01,
            'ci_95': np.ones(n) * 99.99,
            'cv': np.ones(n) * 1.0,
            'n_valid_samples': 0
        }
    
    samples = []
    accepted = 0
    
    for t in range(n_samples):
        # 提议分布：以当前p为中心的Dirichlet
        proposal_alpha = concentration * p + 0.1
        p_proposal = np.random.dirichlet(proposal_alpha)
        
        # 检查淘汰约束
        if check_elimination_constraint(judge_scores, p_proposal, eliminated_idx, method):
            # 计算MH接受概率
            reverse_alpha = concentration * p_proposal + 0.1
            log_proposal_ratio = (
                dirichlet.logpdf(p, reverse_alpha) -
                dirichlet.logpdf(p_proposal, proposal_alpha)
            )
            
            if np.log(np.random.random()) < log_proposal_ratio:
                p = p_proposal
                accepted += 1
        
        # 收集样本（跳过预热期，间隔采样）
        if t >= burn_in and t % 10 == 0:
            samples.append(p.copy())
    
    samples = np.array(samples)
    
    if len(samples) == 0:
        return {
            'mean': np.ones(n) / n * 100,
            'std': np.ones(n) * 50,
            'ci_5': np.ones(n) * 0.01,
            'ci_95': np.ones(n) * 99.99,
            'cv': np.ones(n) * 1.0,
            'n_valid_samples': 0
        }
    
    # 计算后验统计量（转换为百分比）
    mean_pct = np.mean(samples, axis=0) * 100
    std_pct = np.std(samples, axis=0) * 100
    ci_5 = np.percentile(samples, 5, axis=0) * 100
    ci_95 = np.percentile(samples, 95, axis=0) * 100
    
    # 计算变异系数
    cv = std_pct / (mean_pct + 1e-10)
    
    return {
        'mean': mean_pct,
        'std': std_pct,
        'ci_5': ci_5,
        'ci_95': ci_95,
        'cv': cv,
        'n_valid_samples': len(samples),
        'acceptance_rate': accepted / n_samples
    }

# ============== 4. 单周估算 ==============

def estimate_week_phase2(week_df, method):
    """阶段二：单周MCMC估算"""
    names = week_df['Name'].values
    judge_scores = week_df['Total_Judge_Score'].values
    statuses = week_df['Status'].values
    
    # 找到被淘汰者
    eliminated_idx = -1
    for i, status in enumerate(statuses):
        if status == 'Eliminated':
            eliminated_idx = i
            break
    
    # MCMC估算
    mcmc_result = mcmc_vote_estimation(judge_scores, eliminated_idx, method)
    
    return {
        'names': names,
        'judge_scores': judge_scores,
        'statuses': statuses,
        'mean': mcmc_result['mean'],
        'std': mcmc_result['std'],
        'ci_5': mcmc_result['ci_5'],
        'ci_95': mcmc_result['ci_95'],
        'cv': mcmc_result['cv'],
        'n_valid_samples': mcmc_result['n_valid_samples'],
        'method': method,
        'eliminated_idx': eliminated_idx
    }

# ============== 5. 批量估算 ==============

def estimate_all_weeks_phase2(df, verbose=True):
    """阶段二：估算所有周次"""
    results = []
    
    seasons = df['Season'].unique()
    total_weeks = sum(len(df[df['Season']==s]['Week'].unique()) for s in seasons)
    processed = 0
    
    for season in sorted(seasons):
        season_df = df[df['Season'] == season]
        weeks = season_df['Week'].unique()
        method = get_season_method(season)
        
        for week in sorted(weeks):
            week_df = season_df[season_df['Week'] == week]
            
            if len(week_df) < 2:
                continue
            
            processed += 1
            if verbose:
                print(f"[{processed}/{total_weeks}] Season {season}, Week {week} ({method})...")
            
            result = estimate_week_phase2(week_df, method)
            
            for i, name in enumerate(result['names']):
                results.append({
                    'Season': season,
                    'Week': week,
                    'Name': name,
                    'Status': result['statuses'][i],
                    'Method': method,
                    'Total_Judge_Score': result['judge_scores'][i],
                    'Est_Mean': result['mean'][i],
                    'Est_Std': result['std'][i],
                    'CI_5': result['ci_5'][i],
                    'CI_95': result['ci_95'][i],
                    'CV': result['cv'][i]
                })
    
    return pd.DataFrame(results)

# ============== 6. 结果分析 ==============

def analyze_phase2_results(results_df):
    """分析阶段二结果"""
    print("\n" + "="*60)
    print("阶段二结果分析：贝叶斯MCMC后验推断")
    print("="*60)
    
    # 1. CV分析
    print("\n### 1. 可信度（CV）统计")
    print(f"平均CV: {results_df['CV'].mean():.3f}")
    print(f"CV标准差: {results_df['CV'].std():.3f}")
    print(f"最小CV: {results_df['CV'].min():.3f}")
    print(f"最大CV: {results_df['CV'].max():.3f}")
    
    # 2. 按状态分析
    print("\n### 2. 按选手状态分析")
    for status in ['Safe', 'Eliminated', 'Finalist']:
        subset = results_df[results_df['Status'] == status]
        if len(subset) > 0:
            print(f"\n{status}:")
            print(f"  样本量: {len(subset)}")
            print(f"  平均Est_Mean: {subset['Est_Mean'].mean():.2f}%")
            print(f"  平均CV: {subset['CV'].mean():.3f}")
    
    # 3. 按方法分析
    print("\n### 3. 按投票方法分析")
    for method in ['ranking', 'percentage']:
        subset = results_df[results_df['Method'] == method]
        if len(subset) > 0:
            print(f"\n{method}:")
            print(f"  样本量: {len(subset)}")
            print(f"  平均CV: {subset['CV'].mean():.3f}")
    
    # 4. 按周次分析
    print("\n### 4. 按周次分析CV变化")
    week_cv = results_df.groupby('Week')['CV'].mean()
    for week in sorted(week_cv.index)[:10]:
        print(f"  第{week}周: CV = {week_cv[week]:.3f}")
    
    # 5. 与阶段一对比
    print("\n### 5. 阶段二改进总结")
    print("-"*50)
    
    ci_width = results_df['CI_95'] - results_df['CI_5']
    print(f"平均置信区间宽度: {ci_width.mean():.2f}%")
    print(f"置信区间宽度<30%比例: {(ci_width < 30).sum() / len(ci_width) * 100:.1f}%")
    
    low_cv = (results_df['CV'] < 0.5).sum()
    total = len(results_df)
    print(f"CV<0.5（高可信度）比例: {low_cv}/{total} ({100*low_cv/total:.1f}%)")
    
    return results_df

# ============== 7. 主函数 ==============

def main():
    print("="*60)
    print("Phase 2: Bayesian MCMC Posterior Inference")
    print("阶段二：贝叶斯MCMC后验推断")
    print("="*60)
    
    # 加载数据
    print("\n加载数据...")
    df = load_data()
    print(f"数据加载完成: {len(df)} 条记录")
    
    # 估算所有周次
    print("\n开始MCMC估算...")
    results_df = estimate_all_weeks_phase2(df, verbose=True)
    
    # 保存结果
    output_file = 'phase2_mcmc_results.csv'
    results_df.to_csv(output_file, index=False)
    print(f"\n结果已保存至: {output_file}")
    
    # 分析结果
    results_df = analyze_phase2_results(results_df)
    
    # 展示典型案例
    print("\n### 6. 典型案例展示")
    print("-"*50)
    
    # 案例1: 第1季第2周
    case1 = results_df[(results_df['Season'] == 1) & (results_df['Week'] == 2)]
    if len(case1) > 0:
        print("\n案例1: 第1季第2周 (排名法)")
        print(case1[['Name', 'Status', 'Total_Judge_Score', 'Est_Mean', 'CV']].to_string(index=False))
    
    # 案例2: Bristol Palin
    case2 = results_df[(results_df['Season'] == 11) & (results_df['Name'].str.contains('Bristol', na=False))]
    if len(case2) > 0:
        print("\n案例2: 第11季Bristol Palin (百分比法)")
        print(case2[['Week', 'Status', 'Total_Judge_Score', 'Est_Mean', 'CV']].head(5).to_string(index=False))
    
    print("\n" + "="*60)
    print("阶段二完成。请查看结果文件。")
    print("="*60)
    
    return results_df

if __name__ == "__main__":
    main()
