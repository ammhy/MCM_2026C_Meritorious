import pandas as pd
import numpy as np

df = pd.read_csv('Task1_Fixed_Results.csv')

print('='*60)
print('Differentiation Analysis')
print('='*60)

# 1. Standard deviation between contestants per week
week_std = df.groupby(['Season', 'Week']).apply(
    lambda x: x['Est_Mean'].std() if len(x) > 1 else 0
).reset_index(name='Std_Between')

print('\n1. Standard Deviation Between Contestants:')
print(f'   Mean: {week_std["Std_Between"].mean():.2f}%')
print(f'   Median: {week_std["Std_Between"].median():.2f}%')
print(f'   Std>5%: {(week_std["Std_Between"]>5).mean()*100:.1f}%')
print(f'   Std>10%: {(week_std["Std_Between"]>10).mean()*100:.1f}%')

# 2. Safe contestants differentiation
safe_df = df[df['Status'] == 'Safe']
safe_std = safe_df.groupby(['Season', 'Week']).apply(
    lambda x: x['Est_Mean'].std() if len(x) > 1 else 0
).reset_index(name='Safe_Std')

print('\n2. Safe Contestants Differentiation:')
print(f'   Mean Std: {safe_std["Safe_Std"].mean():.2f}%')
print(f'   Std>5%: {(safe_std["Safe_Std"]>5).mean()*100:.1f}%')

# 3. Margin between eliminated and safe
margins = []
for (season, week), group in df.groupby(['Season', 'Week']):
    elim = group[group['Status'] == 'Eliminated']
    safe = group[group['Status'] != 'Eliminated']
    if len(elim) > 0 and len(safe) > 0:
        margin = safe['Est_Mean'].min() - elim['Est_Mean'].max()
        margins.append(margin)

print('\n3. Margin (Min Safe - Max Eliminated):')
print(f'   Mean Margin: {np.mean(margins):.2f}%')
print(f'   Margin>0: {sum(m>0 for m in margins)/len(margins)*100:.1f}%')
print(f'   Margin>5%: {sum(m>5 for m in margins)/len(margins)*100:.1f}%')

# 4. Bristol Palin example
print('\n4. Season 11 Bristol Palin:')
bristol = df[(df['Season']==11) & (df['Name'].str.contains('Bristol', na=False))].sort_values('Week')
for _, row in bristol.iterrows():
    print(f'   Week {int(row["Week"])}: Est={row["Est_Mean"]:.1f}%, Judge={row["Judge_Score"]:.0f}')

# 5. Season 11 Week 5 details
print('\n5. Season 11 Week 5 All Contestants:')
s11w5 = df[(df['Season']==11) & (df['Week']==5)].sort_values('Est_Mean', ascending=False)
for _, row in s11w5.iterrows():
    status = '*' if row['Status'] == 'Eliminated' else ' '
    print(f'   {status} {row["Name"][:20]:<20} Est={row["Est_Mean"]:.1f}% Judge={row["Judge_Score"]:.0f}')

# 6. Compare with old results
print('\n6. Comparison with Phase 2 Results:')
old_df = pd.read_csv('phase2_mcmc_results.csv')
old_safe_std = old_df[old_df['Status'] != 'Eliminated'].groupby(['Season', 'Week'])['Est_Mean'].std().mean()
new_safe_std = safe_std['Safe_Std'].mean()
print(f'   Old Safe Std: {old_safe_std:.2f}%')
print(f'   New Safe Std: {new_safe_std:.2f}%')
print(f'   Improvement: {(new_safe_std - old_safe_std)/old_safe_std*100:.1f}%')
