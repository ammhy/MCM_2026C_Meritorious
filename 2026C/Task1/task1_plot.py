"""
Task 1: Visualization Script for New Results
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# Style settings
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
matplotlib.rcParams['axes.unicode_minus'] = False
plt.style.use('seaborn-v0_8-whitegrid')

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
    df = pd.read_csv('Task1_Fixed_Results.csv')
    df['CI_Width'] = df['CI_95%'] - df['CI_5%']
    return df

# ============== 1. Vote Distribution by Status ==============
def plot_vote_by_status(df):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Left: Box plot
    ax1 = axes[0]
    safe = df[df['Status'] == 'Safe']['Est_Mean']
    elim = df[df['Status'] == 'Eliminated']['Est_Mean']
    ax1.boxplot([safe, elim], labels=['Safe', 'Eliminated'])
    ax1.set_ylabel('Estimated Vote %', fontsize=12)
    ax1.set_title('Vote Estimation by Status', fontsize=14, fontweight='bold')
    
    # Add means
    ax1.scatter([1], [safe.mean()], color=COLORS['success'], s=100, zorder=5, label=f'Safe Mean={safe.mean():.1f}%')
    ax1.scatter([2], [elim.mean()], color=COLORS['danger'], s=100, zorder=5, label=f'Elim Mean={elim.mean():.1f}%')
    ax1.legend()
    
    # Right: Histogram
    ax2 = axes[1]
    ax2.hist(safe, bins=30, alpha=0.7, color=COLORS['success'], label='Safe', edgecolor='white')
    ax2.hist(elim, bins=30, alpha=0.7, color=COLORS['danger'], label='Eliminated', edgecolor='white')
    ax2.axvline(safe.mean(), color=COLORS['success'], linestyle='--', linewidth=2)
    ax2.axvline(elim.mean(), color=COLORS['danger'], linestyle='--', linewidth=2)
    ax2.set_xlabel('Estimated Vote %', fontsize=12)
    ax2.set_ylabel('Frequency', fontsize=12)
    ax2.set_title('Vote Distribution by Status', fontsize=14, fontweight='bold')
    ax2.legend()
    
    plt.tight_layout()
    plt.savefig('fig1_vote_by_status.png', dpi=300, bbox_inches='tight')
    print("Saved: fig1_vote_by_status.png")
    plt.close()

# ============== 2. Differentiation by Week ==============
def plot_differentiation_by_week(df):
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Calculate std per week
    week_stats = df.groupby('Week').agg({
        'Est_Mean': ['std', 'mean', 'count']
    }).reset_index()
    week_stats.columns = ['Week', 'Std', 'Mean', 'Count']
    
    # Left: Std by week
    ax1 = axes[0]
    ax1.bar(week_stats['Week'], week_stats['Std'], color=COLORS['primary'], edgecolor='white')
    ax1.axhline(5, color=COLORS['success'], linestyle='--', linewidth=2, label='5% threshold')
    ax1.set_xlabel('Week', fontsize=12)
    ax1.set_ylabel('Standard Deviation (%)', fontsize=12)
    ax1.set_title('Contestant Differentiation by Week', fontsize=14, fontweight='bold')
    ax1.legend()
    
    # Right: Safe contestants std
    safe_std = df[df['Status'] != 'Eliminated'].groupby('Week')['Est_Mean'].std().reset_index()
    safe_std.columns = ['Week', 'Safe_Std']
    
    ax2 = axes[1]
    ax2.bar(safe_std['Week'], safe_std['Safe_Std'], color=COLORS['secondary'], edgecolor='white')
    ax2.axhline(5, color=COLORS['success'], linestyle='--', linewidth=2, label='5% threshold')
    ax2.set_xlabel('Week', fontsize=12)
    ax2.set_ylabel('Safe Contestants Std (%)', fontsize=12)
    ax2.set_title('Safe Contestants Differentiation by Week', fontsize=14, fontweight='bold')
    ax2.legend()
    
    plt.tight_layout()
    plt.savefig('fig1_differentiation_by_week.png', dpi=300, bbox_inches='tight')
    print("Saved: fig1_differentiation_by_week.png")
    plt.close()

# ============== 3. Margin of Safety ==============
def plot_margin_of_safety(df):
    margins = []
    for (season, week), group in df.groupby(['Season', 'Week']):
        elim = group[group['Status'] == 'Eliminated']
        safe = group[group['Status'] != 'Eliminated']
        if len(elim) > 0 and len(safe) > 0:
            margin = safe['Est_Mean'].min() - elim['Est_Mean'].max()
            margins.append({'Season': season, 'Week': week, 'Margin': margin})
    
    margin_df = pd.DataFrame(margins)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.hist(margin_df['Margin'], bins=30, color=COLORS['success'], edgecolor='white', alpha=0.8)
    ax.axvline(0, color=COLORS['danger'], linestyle='--', linewidth=2, label='Zero margin')
    ax.axvline(margin_df['Margin'].mean(), color=COLORS['primary'], linestyle='-', linewidth=3, 
              label=f'Mean = {margin_df["Margin"].mean():.2f}%')
    
    ax.set_xlabel('Margin of Safety (%)', fontsize=12)
    ax.set_ylabel('Frequency', fontsize=12)
    ax.set_title('Distribution of Margin of Safety', fontsize=14, fontweight='bold')
    ax.legend()
    
    # Stats box
    positive = (margin_df['Margin'] > 0).mean() * 100
    gt5 = (margin_df['Margin'] > 5).mean() * 100
    textstr = f'N = {len(margin_df)}\nMargin > 0: {positive:.1f}%\nMargin > 5%: {gt5:.1f}%'
    props = dict(boxstyle='round', facecolor='wheat', alpha=0.8)
    ax.text(0.98, 0.98, textstr, transform=ax.transAxes, fontsize=11,
           verticalalignment='top', horizontalalignment='right', bbox=props)
    
    plt.tight_layout()
    plt.savefig('fig1_margin_of_safety.png', dpi=300, bbox_inches='tight')
    print("Saved: fig1_margin_of_safety.png")
    plt.close()

# ============== 4. Season 11 Week 5 Example ==============
def plot_s11w5_example(df):
    s11w5 = df[(df['Season'] == 11) & (df['Week'] == 5)].sort_values('Est_Mean', ascending=True)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    colors = [COLORS['danger'] if s == 'Eliminated' else COLORS['success'] for s in s11w5['Status']]
    bars = ax.barh(s11w5['Name'], s11w5['Est_Mean'], color=colors, edgecolor='white')
    
    # Add judge scores as text
    for i, (_, row) in enumerate(s11w5.iterrows()):
        ax.text(row['Est_Mean'] + 0.5, i, f"Judge: {int(row['Judge_Score'])}", 
               va='center', fontsize=10, color=COLORS['gray'])
    
    ax.set_xlabel('Estimated Vote %', fontsize=12)
    ax.set_title('Season 11 Week 5: Vote Estimation', fontsize=14, fontweight='bold')
    ax.axvline(s11w5['Est_Mean'].mean(), color=COLORS['primary'], linestyle='--', 
              linewidth=2, label=f'Mean = {s11w5["Est_Mean"].mean():.1f}%')
    ax.legend()
    
    plt.tight_layout()
    plt.savefig('fig1_s11w5_example.png', dpi=300, bbox_inches='tight')
    print("Saved: fig1_s11w5_example.png")
    plt.close()

# ============== 5. Bristol Palin Trend ==============
def plot_bristol_trend(df):
    bristol = df[(df['Season'] == 11) & (df['Name'].str.contains('Bristol', na=False))].sort_values('Week')
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    ax.plot(bristol['Week'], bristol['Est_Mean'], 'o-', color=COLORS['secondary'], 
           linewidth=2, markersize=10, label='Estimated Vote %')
    ax.fill_between(bristol['Week'], bristol['CI_5%'], bristol['CI_95%'], 
                   alpha=0.3, color=COLORS['secondary'])
    
    # Secondary axis for judge score
    ax2 = ax.twinx()
    ax2.bar(bristol['Week'], bristol['Judge_Score'], alpha=0.3, color=COLORS['gray'], label='Judge Score')
    ax2.set_ylabel('Judge Score', fontsize=12, color=COLORS['gray'])
    
    ax.set_xlabel('Week', fontsize=12)
    ax.set_ylabel('Estimated Vote %', fontsize=12)
    ax.set_title('Season 11: Bristol Palin Vote Trend', fontsize=14, fontweight='bold')
    ax.legend(loc='upper left')
    
    plt.tight_layout()
    plt.savefig('fig1_bristol_trend.png', dpi=300, bbox_inches='tight')
    print("Saved: fig1_bristol_trend.png")
    plt.close()

# ============== 6. Correlation with Judge Score ==============
def plot_judge_correlation(df):
    fig, ax = plt.subplots(figsize=(10, 6))
    
    safe = df[df['Status'] == 'Safe']
    elim = df[df['Status'] == 'Eliminated']
    
    ax.scatter(safe['Judge_Score'], safe['Est_Mean'], alpha=0.3, color=COLORS['success'], 
              label='Safe', s=30)
    ax.scatter(elim['Judge_Score'], elim['Est_Mean'], alpha=0.5, color=COLORS['danger'], 
              label='Eliminated', s=50)
    
    # Trend line
    z = np.polyfit(df['Judge_Score'], df['Est_Mean'], 1)
    p = np.poly1d(z)
    x_line = np.linspace(df['Judge_Score'].min(), df['Judge_Score'].max(), 100)
    ax.plot(x_line, p(x_line), '--', color=COLORS['primary'], linewidth=2, label='Trend')
    
    # Correlation
    corr, pval = stats.pearsonr(df['Judge_Score'], df['Est_Mean'])
    ax.text(0.05, 0.95, f'r = {corr:.3f}\np < 0.001', transform=ax.transAxes, 
           fontsize=12, verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white'))
    
    ax.set_xlabel('Judge Score', fontsize=12)
    ax.set_ylabel('Estimated Vote %', fontsize=12)
    ax.set_title('Judge Score vs Estimated Vote', fontsize=14, fontweight='bold')
    ax.legend()
    
    plt.tight_layout()
    plt.savefig('fig1_judge_correlation.png', dpi=300, bbox_inches='tight')
    print("Saved: fig1_judge_correlation.png")
    plt.close()

# ============== 7. Dashboard ==============
def plot_dashboard(df):
    fig = plt.figure(figsize=(16, 10))
    
    # 1. Vote by status pie
    ax1 = fig.add_subplot(2, 3, 1)
    safe_mean = df[df['Status'] == 'Safe']['Est_Mean'].mean()
    elim_mean = df[df['Status'] == 'Eliminated']['Est_Mean'].mean()
    ax1.pie([safe_mean, elim_mean], labels=[f'Safe\n{safe_mean:.1f}%', f'Eliminated\n{elim_mean:.1f}%'],
           colors=[COLORS['success'], COLORS['danger']], autopct='', startangle=90,
           wedgeprops={'edgecolor': 'white', 'linewidth': 2})
    ax1.set_title('Mean Vote by Status', fontsize=12, fontweight='bold')
    
    # 2. Margin distribution
    ax2 = fig.add_subplot(2, 3, 2)
    margins = []
    for (s, w), g in df.groupby(['Season', 'Week']):
        e = g[g['Status'] == 'Eliminated']
        sf = g[g['Status'] != 'Eliminated']
        if len(e) > 0 and len(sf) > 0:
            margins.append(sf['Est_Mean'].min() - e['Est_Mean'].max())
    ax2.hist(margins, bins=20, color=COLORS['success'], edgecolor='white')
    ax2.axvline(np.mean(margins), color=COLORS['danger'], linewidth=2)
    ax2.set_title(f'Margin of Safety (Mean={np.mean(margins):.1f}%)', fontsize=12, fontweight='bold')
    
    # 3. Safe differentiation
    ax3 = fig.add_subplot(2, 3, 3)
    safe_std = df[df['Status'] != 'Eliminated'].groupby(['Season', 'Week'])['Est_Mean'].std()
    ax3.hist(safe_std, bins=20, color=COLORS['primary'], edgecolor='white')
    ax3.axvline(safe_std.mean(), color=COLORS['danger'], linewidth=2)
    ax3.set_title(f'Safe Contestants Std (Mean={safe_std.mean():.1f}%)', fontsize=12, fontweight='bold')
    
    # 4. Judge correlation
    ax4 = fig.add_subplot(2, 3, 4)
    ax4.scatter(df['Judge_Score'], df['Est_Mean'], alpha=0.2, s=10, color=COLORS['primary'])
    corr, _ = stats.pearsonr(df['Judge_Score'], df['Est_Mean'])
    ax4.set_title(f'Judge vs Vote (r={corr:.3f})', fontsize=12, fontweight='bold')
    ax4.set_xlabel('Judge Score')
    ax4.set_ylabel('Est Vote %')
    
    # 5. CI Width
    ax5 = fig.add_subplot(2, 3, 5)
    ax5.hist(df['CI_Width'], bins=30, color=COLORS['secondary'], edgecolor='white')
    ax5.axvline(df['CI_Width'].mean(), color=COLORS['danger'], linewidth=2)
    ax5.set_title(f'CI Width (Mean={df["CI_Width"].mean():.1f}%)', fontsize=12, fontweight='bold')
    
    # 6. Key metrics
    ax6 = fig.add_subplot(2, 3, 6)
    metrics = [
        ('Safe Mean Vote', f'{df[df["Status"]=="Safe"]["Est_Mean"].mean():.1f}%'),
        ('Eliminated Mean Vote', f'{df[df["Status"]=="Eliminated"]["Est_Mean"].mean():.1f}%'),
        ('Mean Margin', f'{np.mean(margins):.1f}%'),
        ('Margin>0 Rate', f'{sum(m>0 for m in margins)/len(margins)*100:.1f}%'),
        ('Safe Contestants Std', f'{safe_std.mean():.1f}%'),
        ('Judge-Vote Corr', f'{corr:.3f}'),
    ]
    for i, (name, val) in enumerate(metrics):
        ax6.text(0.1, 0.85 - i*0.14, name + ':', fontsize=11, transform=ax6.transAxes)
        ax6.text(0.9, 0.85 - i*0.14, val, fontsize=11, fontweight='bold', 
                ha='right', transform=ax6.transAxes, color=COLORS['primary'])
    ax6.axis('off')
    ax6.set_title('Key Metrics', fontsize=12, fontweight='bold')
    
    plt.suptitle('Task 1: Fan Vote Estimation Dashboard', fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig('fig1_dashboard.png', dpi=300, bbox_inches='tight')
    print("Saved: fig1_dashboard.png")
    plt.close()

# ============== Main ==============
def main():
    print("="*60)
    print("Task 1: Generating Visualizations")
    print("="*60)
    
    df = load_data()
    print(f"\nLoaded {len(df)} records")
    
    print("\n1. Vote by status...")
    plot_vote_by_status(df)
    
    print("2. Differentiation by week...")
    plot_differentiation_by_week(df)
    
    print("3. Margin of safety...")
    plot_margin_of_safety(df)
    
    print("4. S11W5 example...")
    plot_s11w5_example(df)
    
    print("5. Bristol trend...")
    plot_bristol_trend(df)
    
    print("6. Judge correlation...")
    plot_judge_correlation(df)
    
    print("7. Dashboard...")
    plot_dashboard(df)
    
    print("\n" + "="*60)
    print("Done! Generated 7 figures.")
    print("="*60)

if __name__ == "__main__":
    main()
