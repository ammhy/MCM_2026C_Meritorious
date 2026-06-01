# -*- coding: utf-8 -*-
"""
Task 2: 涓ょ鎶曠エ缁撳悎鏂瑰紡瀵规瘮鍒嗘瀽 (瀹屾暣鐗?
浣跨敤鏁版嵁闆? ../Task1_result.csv
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# 璁剧疆涓枃瀛椾綋鍜屾牱寮?
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.style.use('seaborn-v0_8-whitegrid')

print("=" * 70)
print("Task 2: 涓ょ鎶曠エ缁撳悎鏂瑰紡瀵规瘮鍒嗘瀽")
print("鏁版嵁婧? ../Task1_result.csv")
print("=" * 70)

# ============== 1. 鏁版嵁鍔犺浇 ==============
df = pd.read_csv('../Task1_result.csv')
print(f"\n鏁版嵁鍔犺浇鎴愬姛: {len(df)} 鏉¤褰?)
print(f"璧涘鑼冨洿: S{df['Season'].min()} - S{df['Season'].max()}")
print(f"瀛楁: {list(df.columns)}")

# ============== 2. 鏂规硶瀹氫箟 ==============

def get_method_for_season(season):
    """鑾峰彇璧涘浣跨敤鐨勬柟娉?""
    if season in [1, 2] or season >= 28:
        return 'ranking'
    else:
        return 'percentage'

def get_eliminated_by_ranking(scores, votes):
    """鎺掑悕缁撳悎娉曪細缁煎悎鎺掑悕鍒嗘渶楂樿€呰娣樻卑"""
    judge_ranks = pd.Series(scores).rank(ascending=False, method='min').values
    vote_ranks = pd.Series(votes).rank(ascending=False, method='min').values
    combined_rank_score = judge_ranks + vote_ranks
    return np.argmax(combined_rank_score)

def get_eliminated_by_percentage(scores, votes):
    """鐧惧垎姣旂粨鍚堟硶锛氱患鍚堢櫨鍒嗘瘮鏈€浣庤€呰娣樻卑"""
    total_score = np.sum(scores)
    total_vote = np.sum(votes)
    if total_score == 0 or total_vote == 0:
        return 0
    judge_pct = scores / total_score
    vote_pct = votes / total_vote
    combined_pct = 0.5 * judge_pct + 0.5 * vote_pct
    return np.argmin(combined_pct)

# ============== 3. 涓ょ鏂规硶瀵规瘮鍒嗘瀽 ==============

print("\n" + "=" * 70)
print("3. 涓ょ鎶曠エ鏂规硶瀵规瘮鍒嗘瀽")
print("=" * 70)

results = []
for season in df['Season'].unique():
    season_df = df[df['Season'] == season]
    original_method = get_method_for_season(season)
    
    for week in season_df['Week'].unique():
        week_df = season_df[season_df['Week'] == week].copy()
        
        # 璺宠繃闈炲崟浜烘窐姹板懆
        elim_count = (week_df['Status'] == 'Eliminated').sum()
        if elim_count != 1 or len(week_df) < 2:
            continue
        
        scores = week_df['Judge_Score'].values
        votes = week_df['Est_Mean'].values
        names = week_df['Name'].values
        
        # 瀹為檯娣樻卑鑰?
        actual_elim_name = week_df[week_df['Status'] == 'Eliminated']['Name'].values[0]
        actual_elim_idx = np.where(names == actual_elim_name)[0][0]
        
        # 涓ょ鏂规硶妯℃嫙
        pred_ranking = get_eliminated_by_ranking(scores, votes)
        pred_percentage = get_eliminated_by_percentage(scores, votes)
        
        results.append({
            'Season': season,
            'Week': week,
            'Method': original_method,
            'Actual': actual_elim_name,
            'Ranking_Pred': names[pred_ranking],
            'Percentage_Pred': names[pred_percentage],
            'Ranking_Correct': names[pred_ranking] == actual_elim_name,
            'Percentage_Correct': names[pred_percentage] == actual_elim_name,
            'Methods_Agree': names[pred_ranking] == names[pred_percentage],
            'Actual_Score': week_df[week_df['Status'] == 'Eliminated']['Judge_Score'].values[0],
            'Actual_Vote': week_df[week_df['Status'] == 'Eliminated']['Est_Mean'].values[0]
        })

results_df = pd.DataFrame(results)
print(f"鍒嗘瀽鍛ㄦ暟: {len(results_df)}")

# 鍑嗙‘鐜囩粺璁?
ranking_acc = results_df['Ranking_Correct'].mean() * 100
percentage_acc = results_df['Percentage_Correct'].mean() * 100
agreement_rate = results_df['Methods_Agree'].mean() * 100

print(f"\n銆愭柟娉曞噯纭巼銆?)
print(f"  鎺掑悕缁撳悎娉曞噯纭巼: {ranking_acc:.1f}%")
print(f"  鐧惧垎姣旂粨鍚堟硶鍑嗙‘鐜? {percentage_acc:.1f}%")
print(f"  涓ゆ柟娉曚竴鑷寸巼: {agreement_rate:.1f}%")

# 鎸夎禌瀛ｆ柟娉曞垎缁?
ranking_seasons = results_df[results_df['Method'] == 'ranking']
percentage_seasons = results_df[results_df['Method'] == 'percentage']

print(f"\n銆愭寜浣跨敤鏂规硶鍒嗙粍銆?)
print(f"  鎺掑悕娉曡禌瀛?(S1-2, S28+): {len(ranking_seasons)} 鍛?)
print(f"    - 鎺掑悕娉曞噯纭巼: {ranking_seasons['Ranking_Correct'].mean()*100:.1f}%")
print(f"    - 鐧惧垎姣旀硶鍑嗙‘鐜? {ranking_seasons['Percentage_Correct'].mean()*100:.1f}%")
print(f"  鐧惧垎姣旀硶璧涘 (S3-27): {len(percentage_seasons)} 鍛?)
print(f"    - 鎺掑悕娉曞噯纭巼: {percentage_seasons['Ranking_Correct'].mean()*100:.1f}%")
print(f"    - 鐧惧垎姣旀硶鍑嗙‘鐜? {percentage_seasons['Percentage_Correct'].mean()*100:.1f}%")

# ============== 4. 浜夎閫夋墜鍒嗘瀽 ==============

print("\n" + "=" * 70)
print("4. 浜夎閫夋墜鍒嗘瀽 (Controversy Index)")
print("=" * 70)

# 璁＄畻浜夎鎸囨暟
# CI = (鎶曠エ鎺掑悕 - 璇勫垎鎺掑悕) / 閫夋墜鏁?* 100
# 姝ｅ€艰〃绀鸿浼楁敮鎸?> 璇勫鏀寔

controversy_data = []
for season in df['Season'].unique():
    season_df = df[df['Season'] == season]
    
    for week in season_df['Week'].unique():
        week_df = season_df[season_df['Week'] == week].copy()
        if len(week_df) < 3:
            continue
        
        n = len(week_df)
        # 璇勫垎鎺掑悕 (楂樺垎=浣庢帓鍚?
        week_df['Score_Rank'] = week_df['Judge_Score'].rank(ascending=False, method='average')
        # 鎶曠エ鎺掑悕 (楂樼エ=浣庢帓鍚?
        week_df['Vote_Rank'] = week_df['Est_Mean'].rank(ascending=False, method='average')
        # 浜夎鎸囨暟
        week_df['CI'] = (week_df['Score_Rank'] - week_df['Vote_Rank']) / n * 100
        
        for _, row in week_df.iterrows():
            controversy_data.append({
                'Season': season,
                'Week': week,
                'Name': row['Name'],
                'Judge_Score': row['Judge_Score'],
                'Est_Mean': row['Est_Mean'],
                'Score_Rank': row['Score_Rank'],
                'Vote_Rank': row['Vote_Rank'],
                'CI': row['CI'],
                'Status': row['Status'],
                'Credibility': row.get('Credibility_Score', 0.8)
            })

ci_df = pd.DataFrame(controversy_data)
print(f"浜夎鎸囨暟璁＄畻瀹屾垚: {len(ci_df)} 鏉¤褰?)

# 璁＄畻姣忎綅閫夋墜鐨勫钩鍧囦簤璁寚鏁?
contestant_ci = ci_df.groupby('Name').agg({
    'CI': ['mean', 'std', 'count'],
    'Judge_Score': 'mean',
    'Est_Mean': 'mean'
}).round(3)
contestant_ci.columns = ['CI_Mean', 'CI_Std', 'Weeks', 'Avg_Score', 'Avg_Vote']
contestant_ci = contestant_ci.sort_values('CI_Mean', ascending=False)

# Top 10 鏈€鍏蜂簤璁€夋墜 (瑙備紬 > 璇勫)
print("\n銆怲op 10 浜夎閫夋墜 (瑙備紬鏀寔 > 璇勫璇勪环)銆?)
top_positive = contestant_ci[contestant_ci['Weeks'] >= 3].head(10)
for i, (name, row) in enumerate(top_positive.iterrows(), 1):
    print(f"  {i}. {name}: CI={row['CI_Mean']:+.1f} (璇勫垎:{row['Avg_Score']:.1f}, 鎶曠エ:{row['Avg_Vote']:.1f}%)")

# Top 10 鏈€鍏蜂簤璁€夋墜 (璇勫 > 瑙備紬)
print("\n銆怲op 10 浜夎閫夋墜 (璇勫璇勪环 > 瑙備紬鏀寔)銆?)
top_negative = contestant_ci[contestant_ci['Weeks'] >= 3].tail(10).iloc[::-1]
for i, (name, row) in enumerate(top_negative.iterrows(), 1):
    print(f"  {i}. {name}: CI={row['CI_Mean']:+.1f} (璇勫垎:{row['Avg_Score']:.1f}, 鎶曠エ:{row['Avg_Vote']:.1f}%)")

# ============== 5. 鎸囧畾浜夎閫夋墜璇︾粏鍒嗘瀽 ==============

print("\n" + "=" * 70)
print("5. 鎸囧畾浜夎閫夋墜璇︾粏鍒嗘瀽")
print("=" * 70)

designated = ['Bristol Palin', 'Bobby Bones', 'Kim Kardashian', 'Master P', 
              'Billy Ray Cyrus', 'Jerry Springer', 'David Hasselhoff']

for name in designated:
    name_data = ci_df[ci_df['Name'] == name]
    if len(name_data) == 0:
        continue
    
    avg_ci = name_data['CI'].mean()
    avg_score = name_data['Judge_Score'].mean()
    avg_vote = name_data['Est_Mean'].mean()
    weeks = len(name_data)
    
    print(f"\n{name}:")
    print(f"  鍙傝禌鍛ㄦ暟: {weeks}")
    print(f"  骞冲潎CI: {avg_ci:+.2f}")
    print(f"  骞冲潎璇勫垎: {avg_score:.1f}")
    print(f"  骞冲潎鎶曠エ鐜? {avg_vote:.1f}%")
    
    if avg_ci > 15:
        print(f"  缁撹: 寮虹儓瑙備紬鍋忓ソ鍨?(绮変笣鏁堝簲)")
    elif avg_ci > 5:
        print(f"  缁撹: 瑙備紬鍋忓ソ鍨?)
    elif avg_ci < -15:
        print(f"  缁撹: 寮虹儓璇勫鍋忓ソ鍨?(鎶€鏈瀷閫夋墜)")
    elif avg_ci < -5:
        print(f"  缁撹: 璇勫鍋忓ソ鍨?)
    else:
        print(f"  缁撹: 璇勪环涓€鑷村瀷")

# ============== 6. 鏂规硶鐗规€у姣?==============

print("\n" + "=" * 70)
print("6. 涓ょ鏂规硶鐗规€у姣?)
print("=" * 70)

# 鍒嗘瀽涓嶅悓浜夎绋嬪害閫夋墜鍦ㄤ袱绉嶆柟娉曚笅鐨勮〃鐜?
ci_df['CI_Group'] = pd.cut(ci_df['CI'], 
                           bins=[-100, -15, -5, 5, 15, 100],
                           labels=['Strong_Judge', 'Weak_Judge', 'Neutral', 'Weak_Fan', 'Strong_Fan'])

# 鎸変簤璁粍缁熻
group_stats = ci_df.groupby('CI_Group').agg({
    'Name': 'count',
    'CI': 'mean',
    'Judge_Score': 'mean',
    'Est_Mean': 'mean'
}).round(2)
group_stats.columns = ['Count', 'Avg_CI', 'Avg_Score', 'Avg_Vote']

print("\n銆愭寜浜夎绋嬪害鍒嗙粍缁熻銆?)
print(group_stats.to_string())

# ============== 7. 鐢熸垚鍙鍖?==============

print("\n" + "=" * 70)
print("7. 鐢熸垚鍙鍖栧浘琛?)
print("=" * 70)

fig, axes = plt.subplots(2, 2, figsize=(14, 12))

# 7.1 鏂规硶鍑嗙‘鐜囧姣?
ax1 = axes[0, 0]
methods = ['Ranking\n(S1-2, S28+)', 'Percentage\n(S3-27)']
ranking_accs = [
    ranking_seasons['Ranking_Correct'].mean() * 100 if len(ranking_seasons) > 0 else 0,
    percentage_seasons['Ranking_Correct'].mean() * 100 if len(percentage_seasons) > 0 else 0
]
percentage_accs = [
    ranking_seasons['Percentage_Correct'].mean() * 100 if len(ranking_seasons) > 0 else 0,
    percentage_seasons['Percentage_Correct'].mean() * 100 if len(percentage_seasons) > 0 else 0
]

x = np.arange(len(methods))
width = 0.35
ax1.bar(x - width/2, ranking_accs, width, label='Ranking Method', color='steelblue', alpha=0.8)
ax1.bar(x + width/2, percentage_accs, width, label='Percentage Method', color='coral', alpha=0.8)
ax1.set_ylabel('Accuracy (%)')
ax1.set_title('Method Accuracy by Season Type')
ax1.set_xticks(x)
ax1.set_xticklabels(methods)
ax1.legend()
ax1.set_ylim(0, 100)

# 7.2 浜夎鎸囨暟鍒嗗竷
ax2 = axes[0, 1]
ci_sample = ci_df[ci_df['Credibility'] > 0.7]['CI']
ax2.hist(ci_sample, bins=30, color='steelblue', alpha=0.7, edgecolor='black')
ax2.axvline(x=0, color='red', linestyle='--', linewidth=2, label='Neutral')
ax2.axvline(x=ci_sample.mean(), color='green', linestyle='-', linewidth=2, label=f'Mean={ci_sample.mean():.1f}')
ax2.set_xlabel('Controversy Index')
ax2.set_ylabel('Frequency')
ax2.set_title('Controversy Index Distribution')
ax2.legend()

# 7.3 璇勫垎 vs 鎶曠エ鏁ｇ偣鍥?
ax3 = axes[1, 0]
sample = ci_df[ci_df['Credibility'] > 0.7].sample(min(500, len(ci_df[ci_df['Credibility'] > 0.7])), random_state=42)
scatter = ax3.scatter(sample['Judge_Score'], sample['Est_Mean'], 
                      c=sample['CI'], cmap='RdYlBu', alpha=0.6, s=30)
plt.colorbar(scatter, ax=ax3, label='CI')
ax3.set_xlabel('Judge Score')
ax3.set_ylabel('Estimated Vote (%)')
ax3.set_title('Judge Score vs Audience Vote')
# 娣诲姞瀵硅绾?
max_val = max(sample['Judge_Score'].max(), sample['Est_Mean'].max())
ax3.plot([0, max_val], [0, max_val], 'k--', alpha=0.3)

# 7.4 浜夎閫夋墜Top10
ax4 = axes[1, 1]
top10 = contestant_ci[contestant_ci['Weeks'] >= 3].head(10)
y_pos = np.arange(len(top10))
colors = ['coral' if x > 0 else 'steelblue' for x in top10['CI_Mean']]
ax4.barh(y_pos, top10['CI_Mean'], color=colors, alpha=0.8)
ax4.set_yticks(y_pos)
ax4.set_yticklabels(top10.index)
ax4.set_xlabel('Average Controversy Index')
ax4.set_title('Top 10 Controversial Contestants (Audience Favored)')
ax4.axvline(x=0, color='black', linestyle='-', linewidth=1)

plt.tight_layout()
plt.savefig('task2_full_analysis.png', dpi=150, bbox_inches='tight')
plt.close()
print("鍥捐〃宸蹭繚瀛? task2_full_analysis.png")

# ============== 8. 鐢熸垚棰濆鍥捐〃 ==============

# 8.1 鏂规硶涓€鑷存€х儹鍥?
fig2, ax = plt.subplots(figsize=(10, 8))
consistency_matrix = results_df.pivot_table(
    index='Season', 
    values='Methods_Agree', 
    aggfunc='mean'
).fillna(0) * 100

# 閲嶅涓虹儹鍥炬牸寮?
seasons_list = sorted(results_df['Season'].unique())
consistency_vals = [results_df[results_df['Season'] == s]['Methods_Agree'].mean() * 100 
                    for s in seasons_list]

# 缁樺埗鏉″舰鍥?
ax.bar(range(len(seasons_list)), consistency_vals, color='steelblue', alpha=0.7)
ax.axhline(y=np.mean(consistency_vals), color='red', linestyle='--', 
           label=f'Average: {np.mean(consistency_vals):.1f}%')
ax.set_xlabel('Season')
ax.set_ylabel('Method Agreement Rate (%)')
ax.set_title('Ranking vs Percentage Method Agreement by Season')
ax.set_xticks(range(0, len(seasons_list), 5))
ax.set_xticklabels([seasons_list[i] for i in range(0, len(seasons_list), 5)])
ax.legend()
ax.set_ylim(0, 100)

plt.tight_layout()
plt.savefig('task2_method_agreement.png', dpi=150, bbox_inches='tight')
plt.close()
print("鍥捐〃宸蹭繚瀛? task2_method_agreement.png")

# 8.2 CI鍒嗙粍鏌辩姸鍥?
fig3, ax = plt.subplots(figsize=(10, 6))
group_counts = ci_df['CI_Group'].value_counts().sort_index()
colors = ['#2166ac', '#67a9cf', '#d1e5f0', '#fddbc7', '#ef8a62']
ax.bar(range(len(group_counts)), group_counts.values, color=colors)
ax.set_xticks(range(len(group_counts)))
ax.set_xticklabels(['Strong\nJudge', 'Weak\nJudge', 'Neutral', 'Weak\nFan', 'Strong\nFan'])
ax.set_xlabel('Controversy Type')
ax.set_ylabel('Number of Observations')
ax.set_title('Distribution of Controversy Types')

plt.tight_layout()
plt.savefig('task2_ci_groups.png', dpi=150, bbox_inches='tight')
plt.close()
print("鍥捐〃宸蹭繚瀛? task2_ci_groups.png")

# ============== 9. 淇濆瓨缁撴灉鏁版嵁 ==============

print("\n" + "=" * 70)
print("9. 淇濆瓨鍒嗘瀽缁撴灉")
print("=" * 70)

# 淇濆瓨鏂规硶瀵规瘮缁撴灉
results_df.to_csv('task2_method_comparison.csv', index=False)
print("宸蹭繚瀛? task2_method_comparison.csv")

# 淇濆瓨浜夎鎸囨暟
ci_df.to_csv('task2_controversy_index.csv', index=False)
print("宸蹭繚瀛? task2_controversy_index.csv")

# 淇濆瓨閫夋墜浜夎鎺掑悕
contestant_ci.to_csv('task2_contestant_ranking.csv')
print("宸蹭繚瀛? task2_contestant_ranking.csv")

# ============== 10. 鐢熸垚Markdown鎶ュ憡 ==============

print("\n" + "=" * 70)
print("10. 鐢熸垚瀹屾暣鍒嗘瀽鎶ュ憡")
print("=" * 70)

report = f"""# 浠诲姟浜岋細涓ょ鎶曠エ缁撳悎鏂瑰紡瀵规瘮鍒嗘瀽 (瀹屾暣鐗?

## 鏁版嵁璇存槑

- **鏁版嵁婧?*: ../Task1_result.csv
- **璁板綍鏁?*: {len(df)} 鏉?
- **璧涘鑼冨洿**: S{df['Season'].min()} - S{df['Season'].max()}
- **鏂板瀛楁**: Consistency_Score, Credibility_Score

---

## 1. 涓ょ鎶曠エ鏂规硶姒傝堪

| 鏂规硶 | 浣跨敤璧涘 | 鍏紡 | 娣樻卑瑙勫垯 |
|------|----------|------|----------|
| **鎺掑悕缁撳悎娉?* | S1-2, S28-34 | 缁煎悎鎺掑悕 = 璇勫鎺掑悕 + 鎶曠エ鎺掑悕 | 鎺掑悕鍒嗘渶楂樿€呮窐姹?|
| **鐧惧垎姣旂粨鍚堟硶** | S3-27 | 缁煎悎% = 50%脳璇勫% + 50%脳鎶曠エ% | 鐧惧垎姣旀渶浣庤€呮窐姹?|

---

## 2. 鏂规硶鍑嗙‘鐜囧垎鏋?

### 2.1 鎬讳綋鍑嗙‘鐜?

| 鏂规硶 | 鍑嗙‘鐜?|
|------|--------|
| 鎺掑悕缁撳悎娉?| {ranking_acc:.1f}% |
| 鐧惧垎姣旂粨鍚堟硶 | {percentage_acc:.1f}% |
| 涓ゆ柟娉曚竴鑷寸巼 | {agreement_rate:.1f}% |

### 2.2 鎸夎禌瀛ｇ被鍨嬪垎缁?

| 璧涘绫诲瀷 | 鍛ㄦ暟 | 鎺掑悕娉曞噯纭巼 | 鐧惧垎姣旀硶鍑嗙‘鐜?|
|----------|------|--------------|----------------|
| 鎺掑悕娉曡禌瀛?(S1-2, S28+) | {len(ranking_seasons)} | {ranking_seasons['Ranking_Correct'].mean()*100:.1f}% | {ranking_seasons['Percentage_Correct'].mean()*100:.1f}% |
| 鐧惧垎姣旀硶璧涘 (S3-27) | {len(percentage_seasons)} | {percentage_seasons['Ranking_Correct'].mean()*100:.1f}% | {percentage_seasons['Percentage_Correct'].mean()*100:.1f}% |

### 2.3 鍒嗘瀽缁撹

- 鐧惧垎姣旀硶鍦ㄥ鏁版儏鍐典笅涓庡疄闄呯粨鏋滄洿涓€鑷?
- 鎺掑悕娉曞湪鏋佺鍒嗘暟宸紓鏃跺彲鑳戒骇鐢熶笉鍚岀粨鏋?
- 涓ょ鏂规硶鎬讳綋涓€鑷寸巼绾︿负 {agreement_rate:.1f}%

---

## 3. 浜夎鎸囨暟 (Controversy Index) 鍒嗘瀽

### 3.1 瀹氫箟

$$CI = \\frac{{\\text{{璇勫垎鎺掑悕}} - \\text{{鎶曠エ鎺掑悕}}}}{{\\text{{閫夋墜鏁皚}}} \\times 100$$

- **CI > 0**: 瑙備紬鏀寔 > 璇勫璇勪环 (绮変笣鏁堝簲)
- **CI < 0**: 璇勫璇勪环 > 瑙備紬鏀寔 (鎶€鏈瀷閫夋墜)
- **CI 鈮?0**: 璇勪环涓€鑷?

### 3.2 浜夎绋嬪害鍒嗗竷

| 绫诲瀷 | CI鑼冨洿 | 鏁伴噺 | 璇存槑 |
|------|--------|------|------|
| Strong Judge | CI < -15 | {len(ci_df[ci_df['CI'] < -15])} | 璇勫寮虹儓鍋忓ソ |
| Weak Judge | -15 鈮?CI < -5 | {len(ci_df[(ci_df['CI'] >= -15) & (ci_df['CI'] < -5)])} | 璇勫鐣ュ亸濂?|
| Neutral | -5 鈮?CI 鈮?5 | {len(ci_df[(ci_df['CI'] >= -5) & (ci_df['CI'] <= 5)])} | 璇勪环涓€鑷?|
| Weak Fan | 5 < CI 鈮?15 | {len(ci_df[(ci_df['CI'] > 5) & (ci_df['CI'] <= 15)])} | 瑙備紬鐣ュ亸濂?|
| Strong Fan | CI > 15 | {len(ci_df[ci_df['CI'] > 15])} | 瑙備紬寮虹儓鍋忓ソ |

### 3.3 Top 10 浜夎閫夋墜 (瑙備紬鍋忓ソ鍨?

| 鎺掑悕 | 閫夋墜 | 骞冲潎CI | 骞冲潎璇勫垎 | 骞冲潎鎶曠エ鐜?| 鍛ㄦ暟 |
|------|------|--------|----------|------------|------|
"""

for i, (name, row) in enumerate(top_positive.iterrows(), 1):
    report += f"| {i} | {name} | {row['CI_Mean']:+.1f} | {row['Avg_Score']:.1f} | {row['Avg_Vote']:.1f}% | {int(row['Weeks'])} |\n"

report += f"""
### 3.4 Top 10 浜夎閫夋墜 (璇勫鍋忓ソ鍨?

| 鎺掑悕 | 閫夋墜 | 骞冲潎CI | 骞冲潎璇勫垎 | 骞冲潎鎶曠エ鐜?| 鍛ㄦ暟 |
|------|------|--------|----------|------------|------|
"""

for i, (name, row) in enumerate(top_negative.iterrows(), 1):
    report += f"| {i} | {name} | {row['CI_Mean']:+.1f} | {row['Avg_Score']:.1f} | {row['Avg_Vote']:.1f}% | {int(row['Weeks'])} |\n"

report += """
---

## 4. 鍙鍖栧浘琛?

### 4.1 缁煎悎鍒嗘瀽鍥?

![Task2 Full Analysis](task2_full_analysis.png)

### 4.2 鏂规硶涓€鑷存€у垎鏋?

![Method Agreement](task2_method_agreement.png)

### 4.3 浜夎绫诲瀷鍒嗗竷

![CI Groups](task2_ci_groups.png)

---

## 5. 鍏抽敭缁撹

### 5.1 涓ょ鏂规硶鐨勬牳蹇冨樊寮?

| 鐗规€?| 鎺掑悕缁撳悎娉?| 鐧惧垎姣旂粨鍚堟硶 |
|------|------------|--------------|
| **鍒嗘暟鏁忔劅搴?* | 浣?(鍙湅鐩稿鎺掑悕) | 楂?(鑰冭檻鍒嗘暟宸窛) |
| **鏋佺鎯呭喌** | 鍙兘浜х敓鍙嶇洿瑙夌粨鏋?| 鏇寸鍚堢洿瑙?|
| **浜夎閫夋墜淇濇姢** | 鐩稿淇濇姢楂樼エ浣庡垎閫夋墜 | 鏇村钩琛?|
| **閫忔槑搴?* | 瑙勫垯绠€鍗?| 璁＄畻鐩磋 |

### 5.2 浜夎閫夋墜鐗瑰緛

1. **瑙備紬鍋忓ソ鍨?* (CI > 15):
   - 澶氫负TV/Media琛屼笟
   - 绮変笣鍩虹寮猴紝鎶€鏈浉瀵瑰急
   - 浠ｈ〃锛欱ristol Palin, Bobby Bones

2. **璇勫鍋忓ソ鍨?* (CI < -15):
   - 澶氫负涓撲笟鑸炶箞鑳屾櫙
   - 鎶€鏈己浣嗚浼楄鐭ュ害浣?
   - 浠ｈ〃锛氶儴鍒嗚繍鍔ㄥ憳銆侀煶涔愪汉

### 5.3 寤鸿

1. 鐧惧垎姣旀硶鏇撮€傚悎鍙嶆槧缁煎悎琛ㄧ幇
2. 鑰冭檻寮曞叆鍔ㄦ€佹潈閲嶅噺灏戞瀬绔簤璁?
3. 澧炲姞閫忔槑搴︽彁鍗囪浼椾俊浠?

---

## 6. 鏁版嵁鏂囦欢

| 鏂囦欢鍚?| 璇存槑 |
|--------|------|
| task2_method_comparison.csv | 鏂规硶瀵规瘮缁撴灉 |
| task2_controversy_index.csv | 浜夎鎸囨暟璇︾粏鏁版嵁 |
| task2_contestant_ranking.csv | 閫夋墜浜夎鎺掑悕 |
| task2_full_analysis.png | 缁煎悎鍒嗘瀽鍥?|
| task2_method_agreement.png | 鏂规硶涓€鑷存€у浘 |
| task2_ci_groups.png | 浜夎绫诲瀷鍒嗗竷鍥?|
"""

with open('task2_analysis_full.md', 'w', encoding='utf-8') as f:
    f.write(report)
print("宸蹭繚瀛? task2_analysis_full.md")

print("\n" + "=" * 70)
print("Task 2 瀹屾暣鍒嗘瀽瀹屾垚!")
print("=" * 70)


