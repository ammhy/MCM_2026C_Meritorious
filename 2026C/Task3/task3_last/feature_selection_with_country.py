"""
璁＄畻鍖呭惈鍥藉/鍦板尯鐨?涓€欓€夌壒寰佺殑Gradient Boosting閲嶈鎬?
鐢ㄤ簬鐗瑰緛绛涢€夐儴鍒嗙殑鎶ュ憡
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

# 鍔犺浇鏁版嵁
df = pd.read_csv('../task3_analysis_dataset.csv')

# 娣诲姞industry_code
industry_map = {
    'Athlete': 1, 'Actor/Actress': 2, 'Singer/Rapper': 3, 
    'TV Personality': 4, 'Model': 5, 'Comedian': 6,
    'Social Media Personality': 7, 'Other': 8
}
df['industry_code'] = df['celebrity_industry'].map(industry_map).fillna(8)

# 6涓€欓€夌壒寰侊紙鍖呮嫭is_us锛?
features_6 = ['celebrity_age_during_season', 'teaching_index', 'overall_dancer_score',
              'industry_code', 'wiki_popularity_score', 'is_us']

# 鍑嗗鏁版嵁
df_clean = df.dropna(subset=features_6 + ['avg_judge_score', 'avg_vote_pct'])
X = df_clean[features_6].values
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

y_judge = df_clean['avg_judge_score'].values
y_vote = df_clean['avg_vote_pct'].values

print('='*70)
print('鐗瑰緛绛涢€夛細6涓€欓€夌壒寰佺殑Gradient Boosting閲嶈鎬у垎鏋?)
print('='*70)
print(f'鏍锋湰鏁? {len(df_clean)}')
print()

# 瀵硅瘎濮斿垎鏁?
print('瀵硅瘎濮斿垎鏁扮殑鐗瑰緛閲嶈鎬?')
print('-'*70)
gb_judge = GradientBoostingRegressor(n_estimators=150, max_depth=5, random_state=88)
gb_judge.fit(X_scaled, y_judge)
judge_imp = dict(zip(features_6, gb_judge.feature_importances_))

for feat, imp in sorted(judge_imp.items(), key=lambda x: -x[1]):
    print(f'  {feat:30s}: {imp*100:5.1f}%')

print()

# 瀵硅浼楁姇绁?
print('瀵硅浼楁姇绁ㄧ殑鐗瑰緛閲嶈鎬?')
print('-'*70)
gb_vote = GradientBoostingRegressor(n_estimators=150, max_depth=5, random_state=88)
gb_vote.fit(X_scaled, y_vote)
vote_imp = dict(zip(features_6, gb_vote.feature_importances_))

for feat, imp in sorted(vote_imp.items(), key=lambda x: -x[1]):
    print(f'  {feat:30s}: {imp*100:5.1f}%')

print()
print('='*70)
print('鐗瑰緛閲嶈鎬ф眹鎬昏〃:')
print('='*70)

# 鍒涘缓姹囨€昏〃
feature_names_cn = {
    'celebrity_age_during_season': '骞撮緞',
    'wiki_popularity_score': 'Wikipedia浜烘皵',
    'teaching_index': '鏁欏鑳藉姏',
    'overall_dancer_score': '缁煎悎璇勫垎',
    'industry_code': '琛屼笟绫诲埆',
    'is_us': '鍥藉/鍦板尯'
}

print(f'{"鐗瑰緛":<15} {"瀵硅瘎濮旈噸瑕佹€?:>12} {"瀵硅浼楅噸瑕佹€?:>12} {"骞冲潎閲嶈鎬?:>12} {"鏄惁淇濈暀":>8}')
print('-'*70)

results = []
for feat in features_6:
    judge_val = judge_imp[feat] * 100
    vote_val = vote_imp[feat] * 100
    avg_val = (judge_val + vote_val) / 2
    keep = '鉁? if avg_val > 5 else '鉂?
    results.append({
        'feature': feat,
        'feature_cn': feature_names_cn[feat],
        'judge': judge_val,
        'vote': vote_val,
        'avg': avg_val,
        'keep': keep
    })
    print(f'{feature_names_cn[feat]:<15} {judge_val:11.1f}% {vote_val:11.1f}% {avg_val:11.1f}% {keep:>8}')

print()
print('缁撹:')
print(f'  - is_us (鍥藉/鍦板尯) 鐨勫钩鍧囬噸瑕佹€т负 {results[-1]["avg"]:.1f}%锛岃繙浣庝簬鍏朵粬鐗瑰緛')
print(f'  - 淇濈暀5涓噸瑕佹€?5%鐨勭壒寰侊紝鎺掗櫎is_us')
print()

# 璁＄畻缇庡浗閫夋墜姣斾緥
us_count = df_clean['is_us'].sum()
total_count = len(df_clean)
print(f'鏍锋湰鍒嗗竷: {us_count}/{total_count} ({us_count/total_count*100:.1f}%) 鐨勯€夋墜鏉ヨ嚜缇庡浗')

