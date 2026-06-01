"""
Task 4: 优化DWPIS权重参数以提高与观众投票的一致性
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 150
sns.set_style('whitegrid')

def load_and_preprocess():
    """加载并预处理数据"""
    df = pd.read_csv('../Task1_result.csv')
    
    # 计算评委百分比
    weekly_totals = df.groupby(['Season', 'Week'])['Judge_Score'].transform('sum')
    df['Judge_Pct'] = (df['Judge_Score'] / weekly_totals) * 100
    df['Vote_Pct'] = df['Est_Mean']
    
    return df

def get_dynamic_weights_v2(week, init_vote=0.80, min_vote=0.60, change_rate=0.015):
    """
    优化版动态权重 - 更高的观众权重
    
    参数:
    - init_vote: 初始观众权重 (默认80%)
    - min_vote: 最小观众权重 (默认60%)
    - change_rate: 每周变化率 (默认1.5%)
    """
    w_vote = max(min_vote, init_vote - change_rate * week)
    w_judge = 1.0 - w_vote
    return w_judge, w_vote

def simulate_with_params(df, init_vote, min_vote, change_rate):
    """使用指定参数模拟淘汰结果"""
    results = []
    
    for season in df['Season'].unique():
        season_df = df[df['Season'] == season]
        
        for week in season_df['Week'].unique():
            week_df = season_df[season_df['Week'] == week].copy()
            
            eliminated = week_df[week_df['Status'] == 'Eliminated']
            if len(eliminated) == 0 or len(week_df) < 2:
                continue
            
            # 计算DWPIS得分
            w_judge, w_vote = get_dynamic_weights_v2(week, init_vote, min_vote, change_rate)
            week_df['DWPIS_Score'] = w_judge * week_df['Judge_Pct'] + w_vote * week_df['Vote_Pct']
            
            # 纯观众投票最低者
            pure_vote_eliminated = week_df.loc[week_df['Vote_Pct'].idxmin(), 'Name']
            
            # DWPIS最低者
            dwpis_eliminated = week_df.loc[week_df['DWPIS_Score'].idxmin(), 'Name']
            
            results.append({
                'Season': season,
                'Week': week,
                'Pure_Vote_Eliminated': pure_vote_eliminated,
                'DWPIS_Eliminated': dwpis_eliminated,
                'Consistent': pure_vote_eliminated == dwpis_eliminated
            })
    
    return pd.DataFrame(results)

def grid_search_params():
    """网格搜索最优参数"""
    df = load_and_preprocess()
    
    print("=" * 70)
    print("DWPIS权重参数优化 - 提高与观众投票一致性")
    print("=" * 70)
    
    # 参数搜索范围
    init_votes = [0.70, 0.75, 0.80, 0.85, 0.90]
    min_votes = [0.50, 0.55, 0.60, 0.65, 0.70]
    change_rates = [0.01, 0.015, 0.02, 0.025]
    
    results = []
    
    for init_vote in init_votes:
        for min_vote in min_votes:
            for change_rate in change_rates:
                # 确保min_vote <= init_vote
                if min_vote > init_vote:
                    continue
                
                sim_results = simulate_with_params(df, init_vote, min_vote, change_rate)
                consistency = sim_results['Consistent'].mean() * 100
                
                results.append({
                    'init_vote': init_vote,
                    'min_vote': min_vote,
                    'change_rate': change_rate,
                    'consistency': consistency
                })
    
    results_df = pd.DataFrame(results)
    
    # 排序找最优
    results_df = results_df.sort_values('consistency', ascending=False)
    
    print("\nTop 10 参数组合 (与观众投票一致性):")
    print("-" * 70)
    for i, row in results_df.head(10).iterrows():
        print(f"#{results_df.index.get_loc(i)+1}: 初始{row['init_vote']*100:.0f}% → 最低{row['min_vote']*100:.0f}% "
              f"(变化{row['change_rate']*100:.1f}%/周) → 一致性: {row['consistency']:.1f}%")
    
    # 最优参数
    best = results_df.iloc[0]
    print("\n" + "=" * 70)
    print(f"最优参数: 初始观众权重={best['init_vote']*100:.0f}%, "
          f"最低权重={best['min_vote']*100:.0f}%, "
          f"变化率={best['change_rate']*100:.1f}%/周")
    print(f"最高一致性: {best['consistency']:.1f}%")
    print("=" * 70)
    
    return results_df, best

def run_optimized_analysis(best_params):
    """使用优化参数重新运行分析"""
    df = load_and_preprocess()
    
    init_vote = best_params['init_vote']
    min_vote = best_params['min_vote']
    change_rate = best_params['change_rate']
    
    print(f"\n使用优化参数重新分析:")
    print(f"  初始观众权重: {init_vote*100:.0f}%")
    print(f"  最低观众权重: {min_vote*100:.0f}%")
    print(f"  每周变化率: {change_rate*100:.1f}%")
    
    # 生成权重变化表
    print("\n优化后权重变化表:")
    print("-" * 40)
    for week in range(1, 12):
        w_j, w_v = get_dynamic_weights_v2(week, init_vote, min_vote, change_rate)
        print(f"Week {week:2d}: 评委 {w_j*100:5.1f}% | 观众 {w_v*100:5.1f}%")
    
    # 模拟结果
    sim_results = simulate_with_params(df, init_vote, min_vote, change_rate)
    consistency = sim_results['Consistent'].mean() * 100
    
    print(f"\n与观众投票一致性: {consistency:.1f}%")
    
    # 生成权重变化图
    plot_optimized_weights(init_vote, min_vote, change_rate)
    
    return sim_results

def plot_optimized_weights(init_vote, min_vote, change_rate):
    """绘制优化后的权重变化图"""
    weeks = np.arange(1, 12)
    
    # 原始权重
    orig_vote = [max(0.50, 0.70 - 0.020 * w) * 100 for w in weeks]
    orig_judge = [min(0.50, 0.30 + 0.020 * w) * 100 for w in weeks]
    
    # 优化权重
    opt_vote = [get_dynamic_weights_v2(w, init_vote, min_vote, change_rate)[1] * 100 for w in weeks]
    opt_judge = [get_dynamic_weights_v2(w, init_vote, min_vote, change_rate)[0] * 100 for w in weeks]
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    # 图1: 权重对比
    axes[0].plot(weeks, orig_vote, 's--', linewidth=2, markersize=8, 
                 color='#3498db', label='Original Vote Weight', alpha=0.7)
    axes[0].plot(weeks, opt_vote, 'o-', linewidth=3, markersize=10, 
                 color='#2ecc71', label='Optimized Vote Weight')
    axes[0].axhline(y=50, color='red', linestyle=':', linewidth=2, alpha=0.5)
    
    axes[0].fill_between(weeks, opt_vote, alpha=0.3, color='#2ecc71')
    
    axes[0].set_xlabel('Week', fontsize=14, fontweight='bold')
    axes[0].set_ylabel('Vote Weight (%)', fontsize=14, fontweight='bold')
    axes[0].set_title('Optimized vs Original Vote Weight\n优化版观众权重对比', fontsize=16, fontweight='bold')
    axes[0].set_xticks(weeks)
    axes[0].set_ylim(40, 95)
    axes[0].legend(loc='upper right', fontsize=11)
    axes[0].grid(True, alpha=0.3)
    
    # 添加标注
    axes[0].annotate(f'Start: {init_vote*100:.0f}%', xy=(1, init_vote*100), 
                    xytext=(2, init_vote*100+3), fontsize=11, color='#27ae60', fontweight='bold')
    axes[0].annotate(f'Min: {min_vote*100:.0f}%', xy=(11, min_vote*100), 
                    xytext=(9, min_vote*100+3), fontsize=11, color='#27ae60', fontweight='bold')
    
    # 图2: 一致性提升
    methods = ['Original\n(70%→50%)', f'Optimized\n({init_vote*100:.0f}%→{min_vote*100:.0f}%)']
    
    # 计算一致性（这里用模拟值）
    df = load_and_preprocess()
    orig_sim = simulate_with_params(df, 0.70, 0.50, 0.020)
    opt_sim = simulate_with_params(df, init_vote, min_vote, change_rate)
    
    consistencies = [
        orig_sim['Consistent'].mean() * 100,
        opt_sim['Consistent'].mean() * 100
    ]
    
    colors = ['#3498db', '#2ecc71']
    bars = axes[1].bar(methods, consistencies, color=colors, edgecolor='black', linewidth=2)
    
    for bar, val in zip(bars, consistencies):
        axes[1].annotate(f'{val:.1f}%', xy=(bar.get_x() + bar.get_width()/2, bar.get_height()),
                        ha='center', va='bottom', fontsize=14, fontweight='bold')
    
    # 显示提升
    improvement = consistencies[1] - consistencies[0]
    axes[1].annotate(f'+{improvement:.1f}%', xy=(0.5, max(consistencies)*0.5), 
                    fontsize=20, color='#e74c3c', fontweight='bold', ha='center')
    
    axes[1].set_ylabel('Consistency with Audience Vote (%)', fontsize=12, fontweight='bold')
    axes[1].set_title('Consistency Improvement\n与观众投票一致性提升', fontsize=16, fontweight='bold')
    axes[1].set_ylim(0, 100)
    
    plt.tight_layout()
    plt.savefig('fig10_optimized_weights.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("✓ 优化权重对比图已保存: fig10_optimized_weights.png")

def main():
    # 1. 网格搜索最优参数
    results_df, best_params = grid_search_params()
    
    # 2. 使用最优参数运行分析
    sim_results = run_optimized_analysis(best_params)
    
    # 3. 保存结果
    results_df.to_csv('weight_optimization_results.csv', index=False)
    sim_results.to_csv('optimized_simulation_results.csv', index=False)
    
    # 生成优化后的权重表
    init_vote = best_params['init_vote']
    min_vote = best_params['min_vote']
    change_rate = best_params['change_rate']
    
    weight_schedule = []
    for week in range(1, 12):
        w_j, w_v = get_dynamic_weights_v2(week, init_vote, min_vote, change_rate)
        weight_schedule.append({
            'Week': week,
            'Judge_Weight': w_j * 100,
            'Vote_Weight': w_v * 100
        })
    
    pd.DataFrame(weight_schedule).to_csv('optimized_weight_schedule.csv', index=False)
    
    print("\n文件已保存:")
    print("  - weight_optimization_results.csv")
    print("  - optimized_simulation_results.csv")
    print("  - optimized_weight_schedule.csv")
    print("  - fig10_optimized_weights.png")

if __name__ == "__main__":
    main()
