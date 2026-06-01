"""
任务一：详细分析脚本
- 保存真实测试数据
- 一致性检验指标（非平凡指标）
- 可信度分析指标
"""

import numpy as np
import pandas as pd
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# ============== 1. 加载数据 ==============

def load_results():
    """加载阶段一和阶段二结果"""
    phase1 = pd.read_csv('phase1_boundary_results.csv')
    phase1['Boundary_Width'] = phase1['Hard_Max'] - phase1['Hard_Min']
    phase2 = pd.read_csv('phase2_mcmc_results.csv')
    original = pd.read_csv('factual_competition_stats.csv')
    return phase1, phase2, original

# ============== 2. 一致性检验指标 ==============

def consistency_analysis(phase2_df, original_df):
    """
    一致性检验指标
    
    虽然用淘汰约束采样必然满足淘汰结果，但可以检验：
    1. 边缘安全度(Margin)：淘汰者与其他选手差距有多大
    2. 跨周稳定性：同一选手各周投票是否合理变化
    3. 最终排名相关性：估算投票排名与最终淘汰顺序的相关性
    """
    results = {}
    
    # 1. 边缘安全度分析
    print("\n### 1. 边缘安全度(Margin of Safety)分析")
    print("-" * 50)
    margins = []
    for (season, week), group in phase2_df.groupby(['Season', 'Week']):
        eliminated = group[group['Status'] == 'Eliminated']
        safe = group[group['Status'] != 'Eliminated']
        if len(eliminated) > 0 and len(safe) > 0:
            elim_mean = eliminated['Est_Mean'].values[0]
            safe_min = safe['Est_Mean'].min()
            margin = safe_min - elim_mean
            margins.append({
                'Season': season, 'Week': week,
                'Elim_Est': elim_mean, 'SafeMin_Est': safe_min,
                'Margin': margin
            })
    
    margins_df = pd.DataFrame(margins)
    results['margins'] = margins_df
    
    print(f"样本量: {len(margins_df)}")
    print(f"平均边缘安全度: {margins_df['Margin'].mean():.2f}%")
    print(f"边缘安全度>0比例: {(margins_df['Margin'] > 0).mean()*100:.1f}%")
    print(f"边缘安全度>5%比例: {(margins_df['Margin'] > 5).mean()*100:.1f}%")
    print(f"边缘安全度<0（模型预测错误）: {(margins_df['Margin'] < 0).sum()}")
    
    # 2. 跨周稳定性分析
    print("\n### 2. 跨周稳定性分析")
    print("-" * 50)
    stability = []
    for (season, name), group in phase2_df.groupby(['Season', 'Name']):
        if len(group) > 2:
            votes = group.sort_values('Week')['Est_Mean'].values
            # 计算周间变化率
            changes = np.abs(np.diff(votes)) / (votes[:-1] + 1e-10)
            avg_change = np.mean(changes)
            max_change = np.max(changes)
            stability.append({
                'Season': season, 'Name': name,
                'Weeks': len(group),
                'Avg_Change': avg_change,
                'Max_Change': max_change
            })
    
    stability_df = pd.DataFrame(stability)
    results['stability'] = stability_df
    
    print(f"选手数: {len(stability_df)}")
    print(f"平均周间变化率: {stability_df['Avg_Change'].mean():.3f}")
    print(f"最大周间变化率(平均): {stability_df['Max_Change'].mean():.3f}")
    print(f"变化率<50%的比例: {(stability_df['Avg_Change'] < 0.5).mean()*100:.1f}%")
    
    # 3. 最终淘汰顺序相关性
    print("\n### 3. 最终淘汰顺序相关性")
    print("-" * 50)
    correlations = []
    for season in phase2_df['Season'].unique():
        season_df = phase2_df[phase2_df['Season'] == season]
        # 获取每个选手的平均投票估算
        contestant_votes = season_df.groupby('Name')['Est_Mean'].mean()
        # 获取淘汰顺序
        original_season = original_df[original_df['Season'] == season]
        elimination_order = {}
        for name in contestant_votes.index:
            contestant_data = original_season[original_season['Name'] == name]
            if len(contestant_data) > 0:
                max_week = contestant_data['Week'].max()
                elimination_order[name] = max_week
        
        if len(elimination_order) >= 3:
            common_names = [n for n in contestant_votes.index if n in elimination_order]
            if len(common_names) >= 3:
                votes = [contestant_votes[n] for n in common_names]
                order = [elimination_order[n] for n in common_names]
                corr, p_value = stats.spearmanr(votes, order)
                correlations.append({
                    'Season': season, 'Spearman_r': corr,
                    'P_value': p_value, 'N': len(common_names)
                })
    
    corr_df = pd.DataFrame(correlations)
    results['correlations'] = corr_df
    
    print(f"赛季数: {len(corr_df)}")
    print(f"平均Spearman相关系数: {corr_df['Spearman_r'].mean():.3f}")
    print(f"显著正相关(r>0, p<0.05)比例: {((corr_df['Spearman_r'] > 0) & (corr_df['P_value'] < 0.05)).mean()*100:.1f}%")
    
    return results

# ============== 3. 可信度分析指标 ==============

def credibility_analysis(phase1_df, phase2_df):
    """
    可信度分析指标
    
    1. CV分析（变异系数）
    2. 置信区间宽度分析
    3. 边界收紧率（阶段二相比阶段一）
    4. 信息增益
    """
    results = {}
    
    # 1. CV分析
    print("\n### 1. 变异系数(CV)分析")
    print("-" * 50)
    cv_stats = phase2_df.groupby('Status')['CV'].agg(['mean', 'std', 'min', 'max'])
    print(cv_stats)
    results['cv_by_status'] = cv_stats
    
    # 2. 置信区间宽度分析
    print("\n### 2. 置信区间宽度分析")
    print("-" * 50)
    phase2_df['CI_Width'] = phase2_df['CI_95'] - phase2_df['CI_5']
    ci_stats = phase2_df.groupby('Status')['CI_Width'].agg(['mean', 'std', 'min', 'max'])
    print(ci_stats)
    results['ci_by_status'] = ci_stats
    
    # 3. 边界收紧率（需要合并阶段一和阶段二）
    print("\n### 3. 边界收紧率分析")
    print("-" * 50)
    # 合并数据
    merged = phase2_df.merge(
        phase1_df[['Season', 'Week', 'Name', 'Hard_Min', 'Hard_Max', 'Boundary_Width']],
        on=['Season', 'Week', 'Name'],
        how='left'
    )
    merged['Tightening_Ratio'] = (merged['Boundary_Width'] - merged['CI_Width']) / (merged['Boundary_Width'] + 1e-10)
    
    print(f"平均边界收紧率: {merged['Tightening_Ratio'].mean()*100:.1f}%")
    print(f"收紧率>50%比例: {(merged['Tightening_Ratio'] > 0.5).mean()*100:.1f}%")
    results['tightening'] = merged[['Season', 'Week', 'Name', 'Boundary_Width', 'CI_Width', 'Tightening_Ratio']]
    
    # 4. 信息增益分析
    print("\n### 4. 信息增益分析")
    print("-" * 50)
    # 熵减少：均匀分布的熵 vs MCMC后验的熵
    info_gain = []
    for (season, week), group in phase2_df.groupby(['Season', 'Week']):
        n = len(group)
        uniform_entropy = np.log(n)  # 均匀分布熵
        # 估算后验熵（使用CV近似）
        avg_cv = group['CV'].mean()
        posterior_entropy = uniform_entropy * avg_cv  # 简化近似
        gain = uniform_entropy - posterior_entropy
        info_gain.append({
            'Season': season, 'Week': week, 'N': n,
            'Uniform_Entropy': uniform_entropy,
            'Est_Posterior_Entropy': posterior_entropy,
            'Info_Gain': gain
        })
    
    info_df = pd.DataFrame(info_gain)
    results['info_gain'] = info_df
    
    print(f"平均信息增益: {info_df['Info_Gain'].mean():.3f} nats")
    print(f"相对熵减少: {(info_df['Info_Gain'] / info_df['Uniform_Entropy']).mean()*100:.1f}%")
    
    return results

# ============== 4. 保存真实数据摘要 ==============

def save_empirical_summary(phase1_df, phase2_df, consistency_results, credibility_results):
    """保存真实测试数据摘要"""
    
    summary_file = 'Task1_Empirical_Results.md'
    
    with open(summary_file, 'w', encoding='utf-8') as f:
        f.write("# 任务一：实证结果摘要\n\n")
        f.write("## 1. 阶段一结果（线性规划+蒙特卡洛）\n\n")
        
        # 阶段一统计
        f.write("### 1.1 边界宽度统计\n\n")
        f.write("| 指标 | 值 |\n")
        f.write("|------|----|\n")
        f.write(f"| 平均边界宽度 | {phase1_df['Boundary_Width'].mean():.2f}% |\n")
        f.write(f"| 边界宽度标准差 | {phase1_df['Boundary_Width'].std():.2f}% |\n")
        f.write(f"| 边界宽度<30%比例 | {(phase1_df['Boundary_Width'] < 30).mean()*100:.1f}% |\n")
        f.write(f"| 边界宽度>50%比例 | {(phase1_df['Boundary_Width'] > 50).mean()*100:.1f}% |\n")
        
        # 被淘汰者边界
        elim1 = phase1_df[phase1_df['Status'] == 'Eliminated']
        if len(elim1) > 0:
            f.write(f"\n### 1.2 被淘汰者边界\n\n")
            f.write("| 指标 | 值 |\n")
            f.write("|------|----|\n")
            f.write(f"| 被淘汰者Hard_Max平均 | {elim1['Hard_Max'].mean():.2f}% |\n")
            f.write(f"| Hard_Max<30%比例 | {(elim1['Hard_Max'] < 30).mean()*100:.1f}% |\n")
        
        f.write("\n---\n\n")
        f.write("## 2. 阶段二结果（贝叶斯MCMC）\n\n")
        
        # 阶段二统计
        phase2_df['CI_Width'] = phase2_df['CI_95'] - phase2_df['CI_5']
        f.write("### 2.1 置信区间统计\n\n")
        f.write("| 指标 | 值 |\n")
        f.write("|------|----|\n")
        f.write(f"| 平均CI宽度 | {phase2_df['CI_Width'].mean():.2f}% |\n")
        f.write(f"| CI宽度标准差 | {phase2_df['CI_Width'].std():.2f}% |\n")
        f.write(f"| CI宽度<30%比例 | {(phase2_df['CI_Width'] < 30).mean()*100:.1f}% |\n")
        
        f.write("\n### 2.2 变异系数(CV)统计\n\n")
        f.write("| 指标 | 值 |\n")
        f.write("|------|----|\n")
        f.write(f"| 平均CV | {phase2_df['CV'].mean():.3f} |\n")
        f.write(f"| CV标准差 | {phase2_df['CV'].std():.3f} |\n")
        f.write(f"| CV<0.5比例 | {(phase2_df['CV'] < 0.5).mean()*100:.1f}% |\n")
        
        # 被淘汰者
        elim2 = phase2_df[phase2_df['Status'] == 'Eliminated']
        if len(elim2) > 0:
            f.write(f"\n### 2.3 被淘汰者估算\n\n")
            f.write("| 指标 | 值 |\n")
            f.write("|------|----|\n")
            f.write(f"| 被淘汰者Est_Mean平均 | {elim2['Est_Mean'].mean():.2f}% |\n")
            f.write(f"| 被淘汰者CV平均 | {elim2['CV'].mean():.3f} |\n")
        
        f.write("\n---\n\n")
        f.write("## 3. 一致性检验结果\n\n")
        
        # 边缘安全度
        margins = consistency_results['margins']
        f.write("### 3.1 边缘安全度(Margin of Safety)\n\n")
        f.write("定义：最低安全选手的Est_Mean - 被淘汰者Est_Mean\n\n")
        f.write("| 指标 | 值 |\n")
        f.write("|------|----|\n")
        f.write(f"| 样本量 | {len(margins)} |\n")
        f.write(f"| 平均边缘安全度 | {margins['Margin'].mean():.2f}% |\n")
        f.write(f"| 边缘安全度>0比例 | {(margins['Margin'] > 0).mean()*100:.1f}% |\n")
        f.write(f"| 边缘安全度>5%比例 | {(margins['Margin'] > 5).mean()*100:.1f}% |\n")
        
        # 跨周稳定性
        stability = consistency_results['stability']
        f.write("\n### 3.2 跨周稳定性\n\n")
        f.write("定义：同一选手各周投票估算的周间变化率\n\n")
        f.write("| 指标 | 值 |\n")
        f.write("|------|----|\n")
        f.write(f"| 选手数 | {len(stability)} |\n")
        f.write(f"| 平均周间变化率 | {stability['Avg_Change'].mean():.3f} |\n")
        f.write(f"| 变化率<50%比例 | {(stability['Avg_Change'] < 0.5).mean()*100:.1f}% |\n")
        
        # 淘汰顺序相关性
        corr = consistency_results['correlations']
        f.write("\n### 3.3 淘汰顺序Spearman相关性\n\n")
        f.write("定义：平均投票估算与最终淘汰轮次的相关性\n\n")
        f.write("| 指标 | 值 |\n")
        f.write("|------|----|\n")
        f.write(f"| 赛季数 | {len(corr)} |\n")
        f.write(f"| 平均Spearman r | {corr['Spearman_r'].mean():.3f} |\n")
        f.write(f"| 显著正相关比例 | {((corr['Spearman_r'] > 0) & (corr['P_value'] < 0.05)).mean()*100:.1f}% |\n")
        
        f.write("\n---\n\n")
        f.write("## 4. 可信度分析结果\n\n")
        
        # 边界收紧率
        tightening = credibility_results['tightening']
        f.write("### 4.1 边界收紧率（阶段二 vs 阶段一）\n\n")
        f.write("定义：(阶段一边界宽度 - 阶段二CI宽度) / 阶段一边界宽度\n\n")
        f.write("| 指标 | 值 |\n")
        f.write("|------|----|\n")
        f.write(f"| 平均收紧率 | {tightening['Tightening_Ratio'].mean()*100:.1f}% |\n")
        f.write(f"| 收紧率>50%比例 | {(tightening['Tightening_Ratio'] > 0.5).mean()*100:.1f}% |\n")
        
        # 信息增益
        info = credibility_results['info_gain']
        f.write("\n### 4.2 信息增益\n\n")
        f.write("定义：均匀分布熵 - 后验分布估计熵\n\n")
        f.write("| 指标 | 值 |\n")
        f.write("|------|----|\n")
        f.write(f"| 平均信息增益 | {info['Info_Gain'].mean():.3f} nats |\n")
        f.write(f"| 相对熵减少 | {(info['Info_Gain'] / info['Uniform_Entropy']).mean()*100:.1f}% |\n")
        
        f.write("\n---\n\n")
        f.write("## 5. 典型案例\n\n")
        
        # 案例1
        case1 = phase2_df[(phase2_df['Season'] == 1) & (phase2_df['Week'] == 2)]
        if len(case1) > 0:
            f.write("### 5.1 第1季第2周（排名法）\n\n")
            f.write("| 选手 | 状态 | 评委分 | Est_Mean(%) | CV |\n")
            f.write("|------|------|--------|-------------|----|\n")
            for _, row in case1.iterrows():
                f.write(f"| {row['Name']} | {row['Status']} | {row['Total_Judge_Score']:.0f} | {row['Est_Mean']:.2f} | {row['CV']:.3f} |\n")
        
        # 案例2：Bristol Palin
        case2 = phase2_df[(phase2_df['Season'] == 11) & (phase2_df['Name'].str.contains('Bristol', na=False))]
        if len(case2) > 0:
            f.write("\n### 5.2 第11季Bristol Palin（争议选手，百分比法）\n\n")
            f.write("| 周次 | 状态 | 评委分 | Est_Mean(%) | CV |\n")
            f.write("|------|------|--------|-------------|----|\n")
            for _, row in case2.head(8).iterrows():
                f.write(f"| {row['Week']} | {row['Status']} | {row['Total_Judge_Score']:.0f} | {row['Est_Mean']:.2f} | {row['CV']:.3f} |\n")
    
    print(f"\n实证结果摘要已保存至: {summary_file}")
    return summary_file

# ============== 5. 主函数 ==============

def main():
    print("="*60)
    print("任务一：详细分析")
    print("="*60)
    
    # 加载数据
    print("\n加载数据...")
    phase1_df, phase2_df, original_df = load_results()
    print(f"阶段一: {len(phase1_df)} 条记录")
    print(f"阶段二: {len(phase2_df)} 条记录")
    
    # 一致性分析
    print("\n" + "="*60)
    print("一致性检验")
    print("="*60)
    consistency_results = consistency_analysis(phase2_df, original_df)
    
    # 可信度分析
    print("\n" + "="*60)
    print("可信度分析")
    print("="*60)
    credibility_results = credibility_analysis(phase1_df, phase2_df)
    
    # 保存摘要
    print("\n" + "="*60)
    print("保存实证结果")
    print("="*60)
    save_empirical_summary(phase1_df, phase2_df, consistency_results, credibility_results)
    
    print("\n" + "="*60)
    print("分析完成！")
    print("="*60)

if __name__ == "__main__":
    main()
