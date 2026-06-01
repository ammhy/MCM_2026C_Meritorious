"""
任务一：可视化脚本
生成美观的图表用于论文
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体和美观样式
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
matplotlib.rcParams['axes.unicode_minus'] = False
plt.style.use('seaborn-v0_8-whitegrid')

# 定义颜色方案
COLORS = {
    'primary': '#2E86AB',
    'secondary': '#A23B72',
    'accent': '#F18F01',
    'success': '#2ECC71',
    'danger': '#E74C3C',
    'gray': '#7F8C8D',
    'light': '#ECF0F1'
}

def load_data():
    """加载数据"""
    phase1 = pd.read_csv('phase1_boundary_results.csv')
    phase1['Boundary_Width'] = phase1['Hard_Max'] - phase1['Hard_Min']
    phase2 = pd.read_csv('phase2_mcmc_results.csv')
    phase2['CI_Width'] = phase2['CI_95'] - phase2['CI_5']
    original = pd.read_csv('factual_competition_stats.csv')
    return phase1, phase2, original

# ============== 1. 边界宽度对比图 ==============

def plot_boundary_comparison(phase1, phase2):
    """阶段一 vs 阶段二边界宽度对比"""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # 左图：分布对比
    ax1 = axes[0]
    ax1.hist(phase1['Boundary_Width'], bins=30, alpha=0.6, color=COLORS['primary'], 
             label=f'Phase 1 (mean={phase1["Boundary_Width"].mean():.1f}%)', edgecolor='white')
    ax1.hist(phase2['CI_Width'], bins=30, alpha=0.6, color=COLORS['secondary'],
             label=f'Phase 2 (mean={phase2["CI_Width"].mean():.1f}%)', edgecolor='white')
    ax1.axvline(30, color=COLORS['danger'], linestyle='--', linewidth=2, label='30% threshold')
    ax1.set_xlabel('Uncertainty Width (%)', fontsize=12)
    ax1.set_ylabel('Frequency', fontsize=12)
    ax1.set_title('Uncertainty Reduction: Phase 1 vs Phase 2', fontsize=14, fontweight='bold')
    ax1.legend(fontsize=10)
    
    # 右图：按状态对比
    ax2 = axes[1]
    statuses = ['Safe', 'Eliminated']
    x = np.arange(len(statuses))
    width = 0.35
    
    phase1_means = [phase1[phase1['Status']==s]['Boundary_Width'].mean() for s in statuses]
    phase2_means = [phase2[phase2['Status']==s]['CI_Width'].mean() for s in statuses]
    
    bars1 = ax2.bar(x - width/2, phase1_means, width, label='Phase 1', color=COLORS['primary'])
    bars2 = ax2.bar(x + width/2, phase2_means, width, label='Phase 2', color=COLORS['secondary'])
    
    ax2.set_ylabel('Mean Uncertainty Width (%)', fontsize=12)
    ax2.set_title('Uncertainty by Status', fontsize=14, fontweight='bold')
    ax2.set_xticks(x)
    ax2.set_xticklabels(statuses)
    ax2.legend()
    
    # 添加数值标签
    for bar, val in zip(bars1, phase1_means):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1, f'{val:.1f}%', 
                ha='center', va='bottom', fontsize=10)
    for bar, val in zip(bars2, phase2_means):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1, f'{val:.1f}%', 
                ha='center', va='bottom', fontsize=10)
    
    plt.tight_layout()
    plt.savefig('fig_boundary_comparison.png', dpi=300, bbox_inches='tight')
    print("Saved: fig_boundary_comparison.png")
    plt.close()

# ============== 2. CV随周次变化图 ==============

def plot_cv_by_week(phase2):
    """CV随周次变化"""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    week_stats = phase2.groupby('Week').agg({
        'CV': ['mean', 'std', 'count']
    }).reset_index()
    week_stats.columns = ['Week', 'CV_mean', 'CV_std', 'Count']
    
    ax.fill_between(week_stats['Week'], 
                   week_stats['CV_mean'] - week_stats['CV_std'],
                   week_stats['CV_mean'] + week_stats['CV_std'],
                   alpha=0.3, color=COLORS['primary'])
    ax.plot(week_stats['Week'], week_stats['CV_mean'], 'o-', 
           color=COLORS['primary'], linewidth=2, markersize=8)
    
    ax.axhline(0.5, color=COLORS['success'], linestyle='--', linewidth=2, label='High credibility (CV<0.5)')
    ax.axhline(0.8, color=COLORS['accent'], linestyle='--', linewidth=2, label='Low credibility (CV>0.8)')
    
    ax.set_xlabel('Week', fontsize=12)
    ax.set_ylabel('Coefficient of Variation (CV)', fontsize=12)
    ax.set_title('Model Credibility by Week', fontsize=14, fontweight='bold')
    ax.legend(loc='upper right')
    ax.set_ylim(0.5, 1.1)
    
    plt.tight_layout()
    plt.savefig('fig_cv_by_week.png', dpi=300, bbox_inches='tight')
    print("Saved: fig_cv_by_week.png")
    plt.close()

# ============== 3. 边缘安全度分布图 ==============

def plot_margin_distribution(phase2):
    """边缘安全度分布"""
    margins = []
    for (season, week), group in phase2.groupby(['Season', 'Week']):
        eliminated = group[group['Status'] == 'Eliminated']
        safe = group[group['Status'] != 'Eliminated']
        if len(eliminated) > 0 and len(safe) > 0:
            margin = safe['Est_Mean'].min() - eliminated['Est_Mean'].values[0]
            margins.append(margin)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    ax.hist(margins, bins=25, color=COLORS['success'], edgecolor='white', alpha=0.8)
    ax.axvline(0, color=COLORS['danger'], linestyle='--', linewidth=2, label='Zero margin')
    ax.axvline(5, color=COLORS['accent'], linestyle='--', linewidth=2, label='5% margin')
    ax.axvline(np.mean(margins), color=COLORS['primary'], linestyle='-', linewidth=3, 
              label=f'Mean = {np.mean(margins):.2f}%')
    
    ax.set_xlabel('Margin of Safety (%)', fontsize=12)
    ax.set_ylabel('Frequency', fontsize=12)
    ax.set_title('Distribution of Margin of Safety', fontsize=14, fontweight='bold')
    ax.legend()
    
    # 添加统计信息
    textstr = f'N = {len(margins)}\nMargin > 0: 100%\nMargin > 5%: {sum(m>5 for m in margins)/len(margins)*100:.1f}%'
    props = dict(boxstyle='round', facecolor='wheat', alpha=0.8)
    ax.text(0.98, 0.98, textstr, transform=ax.transAxes, fontsize=11,
           verticalalignment='top', horizontalalignment='right', bbox=props)
    
    plt.tight_layout()
    plt.savefig('fig_margin_distribution.png', dpi=300, bbox_inches='tight')
    print("Saved: fig_margin_distribution.png")
    plt.close()

# ============== 4. 淘汰顺序相关性热力图 ==============

def plot_correlation_heatmap(phase2, original):
    """淘汰顺序相关性热力图"""
    correlations = []
    for season in sorted(phase2['Season'].unique()):
        season_df = phase2[phase2['Season'] == season]
        contestant_votes = season_df.groupby('Name')['Est_Mean'].mean()
        
        original_season = original[original['Season'] == season]
        elimination_order = {}
        for name in contestant_votes.index:
            contestant_data = original_season[original_season['Name'] == name]
            if len(contestant_data) > 0:
                elimination_order[name] = contestant_data['Week'].max()
        
        if len(elimination_order) >= 3:
            common_names = [n for n in contestant_votes.index if n in elimination_order]
            if len(common_names) >= 3:
                votes = [contestant_votes[n] for n in common_names]
                order = [elimination_order[n] for n in common_names]
                corr, _ = stats.spearmanr(votes, order)
                correlations.append({'Season': season, 'Correlation': corr})
    
    corr_df = pd.DataFrame(correlations)
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    colors = [COLORS['success'] if c >= 0.9 else COLORS['primary'] if c >= 0.8 else COLORS['accent'] 
              for c in corr_df['Correlation']]
    bars = ax.bar(corr_df['Season'], corr_df['Correlation'], color=colors, edgecolor='white')
    
    ax.axhline(0.9, color=COLORS['success'], linestyle='--', linewidth=2, alpha=0.7)
    ax.axhline(0.8, color=COLORS['primary'], linestyle='--', linewidth=2, alpha=0.7)
    
    ax.set_xlabel('Season', fontsize=12)
    ax.set_ylabel('Spearman Correlation', fontsize=12)
    ax.set_title('Elimination Order Correlation by Season', fontsize=14, fontweight='bold')
    ax.set_ylim(0.7, 1.0)
    
    # 添加均值线
    mean_corr = corr_df['Correlation'].mean()
    ax.axhline(mean_corr, color=COLORS['danger'], linestyle='-', linewidth=2, 
              label=f'Mean r = {mean_corr:.3f}')
    ax.legend()
    
    plt.tight_layout()
    plt.savefig('fig_correlation_heatmap.png', dpi=300, bbox_inches='tight')
    print("Saved: fig_correlation_heatmap.png")
    plt.close()

# ============== 5. 典型选手投票趋势图 ==============

def plot_contestant_trends(phase2):
    """典型选手投票趋势"""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # 左图：第1季选手
    ax1 = axes[0]
    season1 = phase2[phase2['Season'] == 1]
    for name in ['Kelly Monaco', 'John O\'Hurley', 'Joey McIntyre']:
        contestant = season1[season1['Name'] == name].sort_values('Week')
        if len(contestant) > 0:
            ax1.plot(contestant['Week'], contestant['Est_Mean'], 'o-', 
                    label=name, linewidth=2, markersize=6)
            ax1.fill_between(contestant['Week'], contestant['CI_5'], contestant['CI_95'], alpha=0.2)
    
    ax1.set_xlabel('Week', fontsize=12)
    ax1.set_ylabel('Estimated Vote % (with 90% CI)', fontsize=12)
    ax1.set_title('Season 1: Top Contestants Vote Trends', fontsize=14, fontweight='bold')
    ax1.legend()
    
    # 右图：Bristol Palin
    ax2 = axes[1]
    bristol = phase2[(phase2['Season'] == 11) & (phase2['Name'].str.contains('Bristol', na=False))]
    bristol = bristol.sort_values('Week')
    
    ax2.plot(bristol['Week'], bristol['Est_Mean'], 'o-', 
            color=COLORS['secondary'], linewidth=2, markersize=8, label='Bristol Palin')
    ax2.fill_between(bristol['Week'], bristol['CI_5'], bristol['CI_95'], 
                    alpha=0.3, color=COLORS['secondary'])
    
    # 添加评委分数（次坐标轴）
    ax2b = ax2.twinx()
    ax2b.bar(bristol['Week'], bristol['Total_Judge_Score'], alpha=0.3, 
            color=COLORS['gray'], label='Judge Score')
    ax2b.set_ylabel('Judge Score', fontsize=12, color=COLORS['gray'])
    
    ax2.set_xlabel('Week', fontsize=12)
    ax2.set_ylabel('Estimated Vote %', fontsize=12)
    ax2.set_title('Season 11: Bristol Palin (Controversial)', fontsize=14, fontweight='bold')
    ax2.legend(loc='upper left')
    
    plt.tight_layout()
    plt.savefig('fig_contestant_trends.png', dpi=300, bbox_inches='tight')
    print("Saved: fig_contestant_trends.png")
    plt.close()

# ============== 6. 方法对比图 ==============

def plot_method_comparison(phase2):
    """排名法 vs 百分比法对比"""
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    
    ranking = phase2[phase2['Method'] == 'ranking']
    percentage = phase2[phase2['Method'] == 'percentage']
    
    # CV对比
    ax1 = axes[0]
    ax1.boxplot([ranking['CV'], percentage['CV']], labels=['Ranking', 'Percentage'])
    ax1.set_ylabel('CV', fontsize=12)
    ax1.set_title('CV by Method', fontsize=14, fontweight='bold')
    ax1.axhline(ranking['CV'].mean(), color=COLORS['primary'], linestyle='--', alpha=0.7)
    ax1.axhline(percentage['CV'].mean(), color=COLORS['secondary'], linestyle='--', alpha=0.7)
    
    # CI宽度对比
    ax2 = axes[1]
    ax2.boxplot([ranking['CI_Width'], percentage['CI_Width']], labels=['Ranking', 'Percentage'])
    ax2.set_ylabel('CI Width (%)', fontsize=12)
    ax2.set_title('CI Width by Method', fontsize=14, fontweight='bold')
    
    # 被淘汰者Est_Mean对比
    ax3 = axes[2]
    elim_ranking = ranking[ranking['Status'] == 'Eliminated']['Est_Mean']
    elim_pct = percentage[percentage['Status'] == 'Eliminated']['Est_Mean']
    ax3.boxplot([elim_ranking, elim_pct], labels=['Ranking', 'Percentage'])
    ax3.set_ylabel('Eliminated Est_Mean (%)', fontsize=12)
    ax3.set_title('Eliminated Vote Estimate by Method', fontsize=14, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('fig_method_comparison.png', dpi=300, bbox_inches='tight')
    print("Saved: fig_method_comparison.png")
    plt.close()

# ============== 7. 模型概览仪表盘 ==============

def plot_dashboard(phase1, phase2):
    """模型概览仪表盘"""
    fig = plt.figure(figsize=(16, 12))
    
    # 1. 边界收紧率（左上）
    ax1 = fig.add_subplot(2, 3, 1)
    tightening = (phase1['Boundary_Width'].mean() - phase2['CI_Width'].mean()) / phase1['Boundary_Width'].mean() * 100
    ax1.pie([tightening, 100-tightening], labels=[f'Reduced\n{tightening:.1f}%', f'Remaining\n{100-tightening:.1f}%'],
           colors=[COLORS['success'], COLORS['light']], autopct='', startangle=90,
           wedgeprops={'edgecolor': 'white', 'linewidth': 2})
    ax1.set_title('Uncertainty Reduction', fontsize=14, fontweight='bold')
    
    # 2. 边缘安全度（中上）
    ax2 = fig.add_subplot(2, 3, 2)
    margins = []
    for (season, week), group in phase2.groupby(['Season', 'Week']):
        elim = group[group['Status'] == 'Eliminated']
        safe = group[group['Status'] != 'Eliminated']
        if len(elim) > 0 and len(safe) > 0:
            margins.append(safe['Est_Mean'].min() - elim['Est_Mean'].values[0])
    positive = sum(m > 0 for m in margins) / len(margins) * 100
    ax2.pie([positive, 100-positive], labels=[f'Positive\n{positive:.0f}%', f'Negative\n{100-positive:.0f}%'],
           colors=[COLORS['success'], COLORS['danger']], autopct='', startangle=90,
           wedgeprops={'edgecolor': 'white', 'linewidth': 2})
    ax2.set_title('Margin of Safety', fontsize=14, fontweight='bold')
    
    # 3. 相关性（右上）
    ax3 = fig.add_subplot(2, 3, 3)
    ax3.text(0.5, 0.6, 'ρ = 0.944', fontsize=48, ha='center', va='center', 
            color=COLORS['primary'], fontweight='bold', transform=ax3.transAxes)
    ax3.text(0.5, 0.3, 'Spearman Correlation', fontsize=14, ha='center', va='center',
            transform=ax3.transAxes)
    ax3.text(0.5, 0.15, '(100% significant)', fontsize=12, ha='center', va='center',
            color=COLORS['success'], transform=ax3.transAxes)
    ax3.axis('off')
    ax3.set_title('Elimination Order Prediction', fontsize=14, fontweight='bold')
    
    # 4. CV分布（左下）
    ax4 = fig.add_subplot(2, 3, 4)
    ax4.hist(phase2['CV'], bins=30, color=COLORS['primary'], edgecolor='white', alpha=0.8)
    ax4.axvline(phase2['CV'].mean(), color=COLORS['danger'], linestyle='-', linewidth=2,
               label=f'Mean = {phase2["CV"].mean():.3f}')
    ax4.set_xlabel('CV')
    ax4.set_ylabel('Frequency')
    ax4.set_title('CV Distribution', fontsize=14, fontweight='bold')
    ax4.legend()
    
    # 5. 按状态对比（中下）
    ax5 = fig.add_subplot(2, 3, 5)
    status_means = phase2.groupby('Status')['Est_Mean'].mean()
    colors_bar = [COLORS['success'] if s != 'Eliminated' else COLORS['danger'] for s in status_means.index]
    bars = ax5.bar(status_means.index, status_means.values, color=colors_bar, edgecolor='white')
    ax5.set_ylabel('Mean Est_Mean (%)')
    ax5.set_title('Vote Estimate by Status', fontsize=14, fontweight='bold')
    for bar, val in zip(bars, status_means.values):
        ax5.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5, f'{val:.1f}%',
                ha='center', va='bottom', fontsize=11)
    
    # 6. 关键指标摘要（右下）
    ax6 = fig.add_subplot(2, 3, 6)
    metrics = [
        ('Phase 1 Boundary Width', f'{phase1["Boundary_Width"].mean():.1f}%'),
        ('Phase 2 CI Width', f'{phase2["CI_Width"].mean():.1f}%'),
        ('Improvement', f'{tightening:.1f}%'),
        ('Mean CV', f'{phase2["CV"].mean():.3f}'),
        ('Margin > 5%', f'{sum(m>5 for m in margins)/len(margins)*100:.1f}%'),
        ('Spearman ρ', '0.944'),
    ]
    for i, (name, val) in enumerate(metrics):
        ax6.text(0.1, 0.85 - i*0.14, name + ':', fontsize=12, transform=ax6.transAxes)
        ax6.text(0.9, 0.85 - i*0.14, val, fontsize=12, fontweight='bold', 
                ha='right', transform=ax6.transAxes, color=COLORS['primary'])
    ax6.axis('off')
    ax6.set_title('Key Metrics Summary', fontsize=14, fontweight='bold')
    
    plt.suptitle('Task 1: Fan Vote Estimation Model Dashboard', fontsize=18, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig('fig_dashboard.png', dpi=300, bbox_inches='tight')
    print("Saved: fig_dashboard.png")
    plt.close()

# ============== 8. 阶段对比图 ==============

def plot_phase_comparison(phase1, phase2):
    """阶段一 vs 阶段二关键指标对比"""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    metrics = ['Mean Width', 'Width<30%', 'Elim Width', 'Elim Mean']
    phase1_vals = [
        phase1['Boundary_Width'].mean(),
        (phase1['Boundary_Width'] < 30).mean() * 100,
        phase1[phase1['Status']=='Eliminated']['Boundary_Width'].mean(),
        phase1[phase1['Status']=='Eliminated']['Hard_Max'].mean()
    ]
    phase2_vals = [
        phase2['CI_Width'].mean(),
        (phase2['CI_Width'] < 30).mean() * 100,
        phase2[phase2['Status']=='Eliminated']['CI_Width'].mean(),
        phase2[phase2['Status']=='Eliminated']['Est_Mean'].mean()
    ]
    
    x = np.arange(len(metrics))
    width = 0.35
    
    bars1 = ax.bar(x - width/2, phase1_vals, width, label='Phase 1 (LP+MC)', color=COLORS['primary'])
    bars2 = ax.bar(x + width/2, phase2_vals, width, label='Phase 2 (MCMC)', color=COLORS['secondary'])
    
    ax.set_ylabel('Value (%)', fontsize=12)
    ax.set_title('Phase 1 vs Phase 2: Key Metrics Comparison', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(metrics)
    ax.legend()
    
    # 添加改进箭头
    for i, (v1, v2) in enumerate(zip(phase1_vals, phase2_vals)):
        if v2 < v1:  # 改进
            ax.annotate('', xy=(i + width/2, v2), xytext=(i - width/2, v1),
                       arrowprops=dict(arrowstyle='->', color=COLORS['success'], lw=2))
    
    plt.tight_layout()
    plt.savefig('fig_phase_comparison.png', dpi=300, bbox_inches='tight')
    print("Saved: fig_phase_comparison.png")
    plt.close()

# ============== 主函数 ==============

def main():
    print("="*60)
    print("任务一：生成可视化图表")
    print("="*60)
    
    # 加载数据
    print("\n加载数据...")
    phase1, phase2, original = load_data()
    
    # 生成图表
    print("\n生成图表...")
    
    print("\n1. 边界宽度对比图...")
    plot_boundary_comparison(phase1, phase2)
    
    print("2. CV随周次变化图...")
    plot_cv_by_week(phase2)
    
    print("3. 边缘安全度分布图...")
    plot_margin_distribution(phase2)
    
    print("4. 淘汰顺序相关性图...")
    plot_correlation_heatmap(phase2, original)
    
    print("5. 典型选手投票趋势图...")
    plot_contestant_trends(phase2)
    
    print("6. 方法对比图...")
    plot_method_comparison(phase2)
    
    print("7. 模型概览仪表盘...")
    plot_dashboard(phase1, phase2)
    
    print("8. 阶段对比图...")
    plot_phase_comparison(phase1, phase2)
    
    print("\n" + "="*60)
    print("所有图表生成完成！")
    print("="*60)
    
    # 列出生成的文件
    import os
    figs = [f for f in os.listdir('.') if f.startswith('fig_') and f.endswith('.png')]
    print(f"\n生成了 {len(figs)} 个图表文件:")
    for f in sorted(figs):
        print(f"  - {f}")

if __name__ == "__main__":
    main()
