"""
Phase 1: Linear Programming + Monte Carlo Boundary Estimation
阶段一：线性规划 + 蒙特卡洛边界估算

确定每位选手投票百分比的可行域边界 (Hard_Min, Hard_Max)
"""

import numpy as np
import pandas as pd
from scipy import stats
from scipy.optimize import linprog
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
    """
    检查投票百分比是否满足淘汰约束
    
    参数:
        judge_scores: 各选手评委总分数组
        vote_pct: 投票百分比数组
        eliminated_idx: 被淘汰选手索引
        method: 'ranking' 或 'percentage'
    
    返回:
        True 若满足约束
    """
    n = len(judge_scores)
    
    if method == 'ranking':
        # 排名结合法：综合排名分最高者被淘汰
        judge_rank = n - stats.rankdata(judge_scores) + 1
        vote_rank = n - stats.rankdata(vote_pct) + 1
        combined_rank = judge_rank + vote_rank
        return np.argmax(combined_rank) == eliminated_idx
    else:
        # 百分比结合法：综合百分比最低者被淘汰
        judge_pct = judge_scores / judge_scores.sum()
        combined_pct = judge_pct + vote_pct
        return np.argmin(combined_pct) == eliminated_idx

# ============== 3. 线性规划边界估算（百分比法） ==============

def lp_boundary_percentage(judge_scores, eliminated_idx):
    """
    使用线性规划计算百分比法下的投票边界
    
    对于百分比法，淘汰约束是线性的：
    p_e + s_e <= p_i + s_i  for all i != e
    即: p_e - p_i <= s_i - s_e
    """
    n = len(judge_scores)
    s_sum = judge_scores.sum()
    s_pct = judge_scores / s_sum
    e = eliminated_idx
    
    hard_min = np.zeros(n)
    hard_max = np.ones(n)
    
    for target in range(n):
        # 最小化 p[target]
        c = np.zeros(n)
        c[target] = 1
        
        # 约束: sum(p) = 1
        A_eq = np.ones((1, n))
        b_eq = np.array([1.0])
        
        # 约束: p[e] - p[i] <= s_pct[i] - s_pct[e] for all i != e
        # 即淘汰者的综合分数必须最低
        A_ub = []
        b_ub = []
        for i in range(n):
            if i != e:
                row = np.zeros(n)
                row[e] = 1
                row[i] = -1
                A_ub.append(row)
                b_ub.append(s_pct[i] - s_pct[e])
        
        A_ub = np.array(A_ub)
        b_ub = np.array(b_ub)
        
        # 边界: 0 <= p[i] <= 1
        bounds = [(0, 1) for _ in range(n)]
        
        # 求最小值
        res_min = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, 
                          bounds=bounds, method='highs')
        if res_min.success:
            hard_min[target] = max(0, res_min.x[target])
        
        # 求最大值（目标取负）
        c_max = -c
        res_max = linprog(c_max, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq,
                          bounds=bounds, method='highs')
        if res_max.success:
            hard_max[target] = min(1, res_max.x[target])
    
    return hard_min * 100, hard_max * 100  # 转为百分比

# ============== 4. 蒙特卡洛边界估算（通用） ==============

def monte_carlo_boundary(judge_scores, eliminated_idx, method, n_samples=10000):
    """
    使用蒙特卡洛采样估算投票边界
    
    参数:
        judge_scores: 各选手评委总分数组
        eliminated_idx: 被淘汰选手索引
        method: 'ranking' 或 'percentage'
        n_samples: 采样次数
    
    返回:
        hard_min, hard_max: 各选手投票百分比的边界
    """
    n = len(judge_scores)
    judge_scores = np.array(judge_scores, dtype=float)
    
    hard_min = np.ones(n) * 100
    hard_max = np.zeros(n)
    
    valid_count = 0
    valid_samples = []
    
    for _ in range(n_samples):
        # 均匀采样 Dirichlet(1,1,...,1)
        p = np.random.dirichlet(np.ones(n))
        
        if check_elimination_constraint(judge_scores, p, eliminated_idx, method):
            valid_count += 1
            p_pct = p * 100
            hard_min = np.minimum(hard_min, p_pct)
            hard_max = np.maximum(hard_max, p_pct)
            valid_samples.append(p_pct)
    
    # 计算统计量
    if valid_count > 0:
        valid_samples = np.array(valid_samples)
        mean_pct = np.mean(valid_samples, axis=0)
        std_pct = np.std(valid_samples, axis=0)
        ci_5 = np.percentile(valid_samples, 5, axis=0)
        ci_95 = np.percentile(valid_samples, 95, axis=0)
    else:
        mean_pct = np.ones(n) * 100 / n
        std_pct = np.ones(n) * 50
        ci_5 = np.zeros(n)
        ci_95 = np.ones(n) * 100
    
    return {
        'hard_min': hard_min,
        'hard_max': hard_max,
        'mean': mean_pct,
        'std': std_pct,
        'ci_5': ci_5,
        'ci_95': ci_95,
        'valid_count': valid_count,
        'valid_ratio': valid_count / n_samples
    }

# ============== 5. 单周估算 ==============

def estimate_week(week_df, method):
    """
    估算单周的投票边界
    """
    names = week_df['Name'].values
    judge_scores = week_df['Total_Judge_Score'].values
    statuses = week_df['Status'].values
    
    # 找到被淘汰者
    eliminated_idx = -1
    for i, status in enumerate(statuses):
        if status == 'Eliminated':
            eliminated_idx = i
            break
    
    n = len(names)
    
    # 如果无淘汰，返回均匀分布
    if eliminated_idx < 0:
        return {
            'names': names,
            'judge_scores': judge_scores,
            'statuses': statuses,
            'hard_min': np.zeros(n),
            'hard_max': np.ones(n) * 100,
            'mean': np.ones(n) * 100 / n,
            'std': np.ones(n) * 100 / n,
            'ci_5': np.zeros(n),
            'ci_95': np.ones(n) * 100,
            'valid_ratio': 1.0,
            'method': method,
            'eliminated_idx': -1
        }
    
    # 蒙特卡洛估算
    mc_result = monte_carlo_boundary(judge_scores, eliminated_idx, method)
    
    # 如果是百分比法，也尝试线性规划
    if method == 'percentage':
        try:
            lp_min, lp_max = lp_boundary_percentage(judge_scores, eliminated_idx)
            # 取两者的交集（更紧的边界）
            mc_result['hard_min'] = np.maximum(mc_result['hard_min'], lp_min)
            mc_result['hard_max'] = np.minimum(mc_result['hard_max'], lp_max)
        except:
            pass
    
    return {
        'names': names,
        'judge_scores': judge_scores,
        'statuses': statuses,
        'hard_min': mc_result['hard_min'],
        'hard_max': mc_result['hard_max'],
        'mean': mc_result['mean'],
        'std': mc_result['std'],
        'ci_5': mc_result['ci_5'],
        'ci_95': mc_result['ci_95'],
        'valid_ratio': mc_result['valid_ratio'],
        'method': method,
        'eliminated_idx': eliminated_idx
    }

# ============== 6. 批量估算 ==============

def estimate_all_weeks(df, verbose=True):
    """
    估算所有周次的投票边界
    """
    results = []
    
    seasons = df['Season'].unique()
    
    for season in sorted(seasons):
        season_df = df[df['Season'] == season]
        weeks = season_df['Week'].unique()
        method = get_season_method(season)
        
        for week in sorted(weeks):
            week_df = season_df[season_df['Week'] == week]
            
            if len(week_df) < 2:
                continue
            
            if verbose:
                print(f"Processing Season {season}, Week {week} ({method})...")
            
            result = estimate_week(week_df, method)
            
            for i, name in enumerate(result['names']):
                results.append({
                    'Season': season,
                    'Week': week,
                    'Name': name,
                    'Status': result['statuses'][i],
                    'Method': method,
                    'Total_Judge_Score': result['judge_scores'][i],
                    'Hard_Min': result['hard_min'][i],
                    'Hard_Max': result['hard_max'][i],
                    'MC_Mean': result['mean'][i],
                    'MC_Std': result['std'][i],
                    'MC_CI_5': result['ci_5'][i],
                    'MC_CI_95': result['ci_95'][i],
                    'Valid_Ratio': result['valid_ratio']
                })
    
    return pd.DataFrame(results)

# ============== 7. 结果分析 ==============

def analyze_phase1_results(results_df):
    """
    分析阶段一结果的局限性
    """
    print("\n" + "="*60)
    print("阶段一结果分析：线性规划 + 蒙特卡洛边界估算")
    print("="*60)
    
    # 1. 边界宽度分析
    results_df['Boundary_Width'] = results_df['Hard_Max'] - results_df['Hard_Min']
    
    print("\n### 1. 边界宽度统计")
    print(f"平均边界宽度: {results_df['Boundary_Width'].mean():.2f}%")
    print(f"最小边界宽度: {results_df['Boundary_Width'].min():.2f}%")
    print(f"最大边界宽度: {results_df['Boundary_Width'].max():.2f}%")
    
    # 2. 按状态分析
    print("\n### 2. 按选手状态分析")
    for status in ['Safe', 'Eliminated', 'Finalist']:
        subset = results_df[results_df['Status'] == status]
        if len(subset) > 0:
            print(f"\n{status}:")
            print(f"  平均Hard_Min: {subset['Hard_Min'].mean():.2f}%")
            print(f"  平均Hard_Max: {subset['Hard_Max'].mean():.2f}%")
            print(f"  平均边界宽度: {subset['Boundary_Width'].mean():.2f}%")
    
    # 3. 按方法分析
    print("\n### 3. 按投票方法分析")
    for method in ['ranking', 'percentage']:
        subset = results_df[results_df['Method'] == method]
        if len(subset) > 0:
            print(f"\n{method}:")
            print(f"  样本量: {len(subset)}")
            print(f"  平均边界宽度: {subset['Boundary_Width'].mean():.2f}%")
            print(f"  平均有效采样比例: {subset['Valid_Ratio'].mean():.4f}")
    
    # 4. 局限性总结
    print("\n### 4. 阶段一局限性总结")
    print("-"*50)
    
    wide_boundary = (results_df['Boundary_Width'] > 50).sum()
    total = len(results_df)
    print(f"1. 边界过宽问题: {wide_boundary}/{total} ({100*wide_boundary/total:.1f}%) 样本边界宽度>50%")
    
    low_info = (results_df['Boundary_Width'] > 80).sum()
    print(f"2. 信息量不足: {low_info}/{total} ({100*low_info/total:.1f}%) 样本边界宽度>80%")
    
    eliminated_df = results_df[results_df['Status'] == 'Eliminated']
    if len(eliminated_df) > 0:
        elim_narrow = (eliminated_df['Hard_Max'] < 30).sum()
        print(f"3. 被淘汰者约束有效: {elim_narrow}/{len(eliminated_df)} ({100*elim_narrow/len(eliminated_df):.1f}%) 被淘汰者Hard_Max<30%")
    
    print("\n结论: 阶段一能确定边界，但边界较宽，需要阶段二（贝叶斯MCMC）进行细化。")
    
    return results_df

# ============== 8. 主函数 ==============

def main():
    print("="*60)
    print("Phase 1: Linear Programming + Monte Carlo Boundary Estimation")
    print("阶段一：线性规划 + 蒙特卡洛边界估算")
    print("="*60)
    
    # 加载数据
    print("\n加载数据...")
    df = load_data()
    print(f"数据加载完成: {len(df)} 条记录")
    
    # 估算所有周次
    print("\n开始边界估算...")
    results_df = estimate_all_weeks(df, verbose=True)
    
    # 保存结果
    output_file = 'phase1_boundary_results.csv'
    results_df.to_csv(output_file, index=False)
    print(f"\n结果已保存至: {output_file}")
    
    # 分析结果
    results_df = analyze_phase1_results(results_df)
    
    # 展示几个典型案例
    print("\n### 5. 典型案例展示")
    print("-"*50)
    
    # 案例1: 第1季第2周
    case1 = results_df[(results_df['Season'] == 1) & (results_df['Week'] == 2)]
    if len(case1) > 0:
        print("\n案例1: 第1季第2周 (排名法)")
        print(case1[['Name', 'Status', 'Total_Judge_Score', 'Hard_Min', 'Hard_Max', 'Boundary_Width']].to_string(index=False))
    
    # 案例2: 第11季Bristol Palin
    case2 = results_df[(results_df['Season'] == 11) & (results_df['Name'].str.contains('Bristol', na=False))]
    if len(case2) > 0:
        print("\n案例2: 第11季Bristol Palin (百分比法)")
        print(case2[['Week', 'Status', 'Total_Judge_Score', 'Hard_Min', 'Hard_Max', 'MC_Mean']].head(5).to_string(index=False))
    
    print("\n" + "="*60)
    print("阶段一完成。请查看结果文件和局限性分析。")
    print("="*60)
    
    return results_df

if __name__ == "__main__":
    main()
