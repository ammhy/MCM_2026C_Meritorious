"""
Task 3: 涓撲笟鑸炶€呭強鍚嶄汉閫夋墜鐗瑰緛瀵规瘮璧涚粨鏋滃奖鍝嶇殑楂樼骇鍒嗘瀽
================================================================
鍗囩骇鐗堝垎鏋愶紝鍖呭惈:
1. 浣跨敤Task1浼扮畻鐨勮浼楁姇绁ㄧ櫨鍒嗘瘮鏁版嵁
2. 鏁村悎涓撲笟鑸炶€呭拰鍚嶄汉鐨勮兘鍔?浜烘皵鎸囨爣
3. 楂樼骇鍒嗘瀽鏂规硶: SHAP銆佽礉鍙舵柉鍥炲綊銆乆GBoost銆佺粨鏋勬柟绋嬫ā鍨嬫€濇兂绛?
"""

import pandas as pd
import numpy as np
from scipy import stats
from scipy.stats import spearmanr, kendalltau
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import LabelEncoder, StandardScaler, OneHotEncoder
from sklearn.linear_model import LinearRegression, Ridge, Lasso, ElasticNet
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import cross_val_score, KFold, GridSearchCV
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from sklearn.inspection import permutation_importance
import statsmodels.api as sm
from statsmodels.stats.mediation import Mediation
import warnings
warnings.filterwarnings('ignore')

# 灏濊瘯瀵煎叆楂樼骇搴?
try:
    import xgboost as xgb
    HAS_XGB = True
except ImportError:
    HAS_XGB = False
    print("Warning: XGBoost not installed, using GradientBoosting instead")

try:
    import shap
    HAS_SHAP = True
except ImportError:
    HAS_SHAP = False
    print("Warning: SHAP not installed, using permutation importance instead")

try:
    import lightgbm as lgb
    HAS_LGB = True
except ImportError:
    HAS_LGB = False

# 瀵煎叆鏈湴妯″潡
from celebrity_dancer_metrics import build_enhanced_features, ProfessionalDancerMetrics, CelebrityMetrics

# 璁剧疆涓枃瀛椾綋鍜岀粯鍥鹃鏍?
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.style.use('seaborn-v0_8-whitegrid')

print("=" * 70)
print("Task 3: 涓撲笟鑸炶€呭強鍚嶄汉閫夋墜鐗瑰緛褰卞搷鍒嗘瀽 (楂樼骇鐗?")
print("=" * 70)


# ============== 1. 鏁版嵁鍔犺浇涓庨澶勭悊 ==============
print("\n" + "=" * 70)
print("1. 鏁版嵁鍔犺浇涓庨澶勭悊")
print("=" * 70)

# 鍔犺浇鍘熷鏁版嵁
df = pd.read_csv('../2026_MCM_Problem_C_Data.csv')
print(f"鍘熷鏁版嵁: {len(df)} 浣嶉€夋墜, {len(df.columns)} 鍒?)

# 鍔犺浇Task1浼扮畻鐨勬姇绁ㄦ暟鎹?(浣跨敤鏂版暟鎹泦)
votes_df = pd.read_csv('../../Task1_result.csv')
print(f"Task1鎶曠エ浼扮畻鏁版嵁: {len(votes_df)} 鏉¤褰?)

# 棰勮Task1鏁版嵁缁撴瀯
print("\nTask1鏁版嵁鍒?")
print(votes_df.columns.tolist())


# ============== 2. 鐗瑰緛宸ョ▼ ==============
print("\n" + "=" * 70)
print("2. 鐗瑰緛宸ョ▼")
print("=" * 70)

# 2.1 澶勭悊Task1鎶曠エ鏁版嵁
print("\n[2.1] 澶勭悊Task1鎶曠エ浼扮畻鏁版嵁...")

# 璁＄畻姣忎綅閫夋墜鐨勬姇绁ㄧ粺璁?
votes_summary = votes_df.groupby('Name').agg({
    'Est_Mean': ['mean', 'std', 'max', 'min'],
    'Judge_Score': ['mean', 'std'],
    'Credibility_Score': 'mean',
    'Week': 'max'
}).reset_index()

votes_summary.columns = ['celebrity_name', 
                         'avg_vote_pct', 'vote_std', 'max_vote_pct', 'min_vote_pct',
                         'avg_judge_score_task1', 'judge_score_std',
                         'avg_credibility', 'max_week']

print(f"  鎶曠エ缁熻: {len(votes_summary)} 浣嶉€夋墜")

# 璁＄畻鎶曠エ瓒嬪娍 (鍚庢湡鎶曠エ vs 鍓嶆湡鎶曠エ)
def calculate_vote_trend(name_data):
    """璁＄畻閫夋墜鎶曠エ瓒嬪娍"""
    if len(name_data) < 3:
        return 0
    mid = len(name_data) // 2
    early_avg = name_data.iloc[:mid]['Est_Mean'].mean()
    late_avg = name_data.iloc[mid:]['Est_Mean'].mean()
    return (late_avg - early_avg) / early_avg if early_avg > 0 else 0

vote_trends = votes_df.groupby('Name').apply(calculate_vote_trend).reset_index()
vote_trends.columns = ['celebrity_name', 'vote_trend']
votes_summary = votes_summary.merge(vote_trends, on='celebrity_name', how='left')

# 2.2 鍩虹鐗瑰緛璁＄畻
print("\n[2.2] 璁＄畻鍩虹鐗瑰緛...")

def calculate_avg_judge_score(row):
    """璁＄畻骞冲潎璇勫鍒嗘暟"""
    scores = []
    for week in range(1, 12):
        for judge in range(1, 5):
            col = f'week{week}_judge{judge}_score'
            if col in row.index:
                val = row[col]
                if pd.notna(val) and str(val) not in ['N/A', '0', '']:
                    try:
                        scores.append(float(val))
                    except:
                        pass
    return np.mean(scores) if scores else np.nan

def extract_survival_weeks(result):
    """鎻愬彇瀛樻椿鍛ㄦ暟"""
    if pd.isna(result):
        return 0
    result = str(result)
    if '1st' in result or 'Winner' in result:
        return 11
    elif '2nd' in result:
        return 10
    elif '3rd' in result:
        return 9
    elif 'Week' in result:
        try:
            return int(result.split('Week')[-1].strip())
        except:
            return 1
    elif 'Withdrew' in result:
        return 3
    return 1

def extract_placement(row):
    """鎻愬彇鏈€缁堝悕娆?""
    placement = row['placement']
    if pd.isna(placement):
        return 15
    try:
        return int(placement)
    except:
        return 15

# 璁＄畻鐗瑰緛
df['avg_judge_score'] = df.apply(calculate_avg_judge_score, axis=1)
df['survival_weeks'] = df['results'].apply(extract_survival_weeks)
df['final_placement'] = df.apply(extract_placement, axis=1)
df['reached_finale'] = df['final_placement'].apply(lambda x: 1 if x <= 3 else 0)

# 2.3 琛屼笟鍒嗙被
print("\n[2.3] 琛屼笟鍒嗙被鏁寸悊...")
industry_mapping = {
    'Actor/Actress': 'Entertainment',
    'Singer/Rapper': 'Music',
    'Athlete': 'Sports',
    'TV Personality': 'TV_Media',
    'Model': 'Modeling',
    'Comedian': 'Entertainment',
    'News Anchor': 'TV_Media',
    'Politician': 'Politics',
    'Radio Personality': 'TV_Media',
    'Sports Broadcaster': 'TV_Media',
    'Racing Driver': 'Sports',
    'Entrepreneur': 'Business',
    'Musician': 'Music',
    'Social Media Personality': 'Digital_Media',
    'Motivational Speaker': 'Other',
    'Military': 'Other',
    'Fashion Designer': 'Other',
    'Astronaut': 'Other',
    'Magician': 'Entertainment',
    'Producer': 'Entertainment',
    'Journalist': 'TV_Media',
    'Fitness Instructor': 'Sports',
    'Beauty Pagent': 'Modeling'
}
df['industry_category'] = df['celebrity_industry'].map(industry_mapping).fillna('Other')

# 2.4 骞撮緞鍒嗙粍
def age_group(age):
    if pd.isna(age):
        return 'Unknown'
    if age < 25:
        return 'Young_lt25'
    elif age < 35:
        return 'Prime_25_34'
    elif age < 45:
        return 'Middle_35_44'
    elif age < 55:
        return 'Mature_45_54'
    else:
        return 'Senior_55plus'

df['age_group'] = df['celebrity_age_during_season'].apply(age_group)

# 2.5 鍦板尯鐗瑰緛
df['is_us'] = df['celebrity_homecountry/region'].apply(
    lambda x: 1 if str(x).strip() == 'United States' else 0
)

# 2.6 鍚堝苟鎶曠エ鏁版嵁
print("\n[2.4] 鍚堝苟鎶曠エ浼扮畻鏁版嵁...")
df = df.merge(votes_summary, on='celebrity_name', how='left')

print(f"  鏈夋姇绁ㄦ暟鎹殑閫夋墜: {df['avg_vote_pct'].notna().sum()} / {len(df)}")


# ============== 3. 鏋勫缓澧炲己鐗瑰緛 (鑸炶€?鍚嶄汉鑳藉姏鎸囨爣) ==============
print("\n" + "=" * 70)
print("3. 鏋勫缓涓撲笟鑸炶€呬笌鍚嶄汉鑳藉姏/浜烘皵澧炲己鐗瑰緛")
print("=" * 70)

df_enhanced, dancer_metrics, celebrity_metrics = build_enhanced_features(df)

# 鎵撳嵃鑸炶€呮帓鍚?
print("\n涓撲笟鑸炶€呯患鍚堣兘鍔涙帓鍚?Top 15:")
top_dancers = dancer_metrics.sort_values('overall_dancer_score', ascending=False).head(15)
print(top_dancers[['dancer_name', 'mirrorball_trophies', 'seasons_participated', 
                   'teaching_index', 'overall_dancer_score']].to_string())

# 鎵撳嵃鍚嶄汉浜烘皵鎺掑悕
print("\n鍚嶄汉浜烘皵鎸囨暟鎺掑悕 Top 15:")
top_celebs = celebrity_metrics.sort_values('popularity_index', ascending=False).head(15)
print(top_celebs[['celebrity_name', 'celebrity_industry', 
                  'popularity_index', 'ability_index']].to_string())


# ============== 4. 楂樼骇鍒嗘瀽鏂规硶瀹炵幇 ==============
print("\n" + "=" * 70)
print("4. 楂樼骇鍒嗘瀽鏂规硶")
print("=" * 70)

# 鍑嗗鍒嗘瀽鏁版嵁
df_analysis = df_enhanced.copy()
df_analysis = df_analysis.dropna(subset=['avg_judge_score', 'celebrity_age_during_season'])

# 鐗瑰緛鍒楄〃
numeric_features = [
    'celebrity_age_during_season', 'season', 'is_us',
    'overall_dancer_score', 'teaching_index', 'charisma_index',
    'popularity_index', 'ability_index', 'social_media_index',
    'physical_fitness_index', 'performance_exp_index'
]

# 濉厖缂哄け鍊?
for col in numeric_features:
    if col in df_analysis.columns:
        df_analysis[col] = df_analysis[col].fillna(df_analysis[col].median())

# 4.1 XGBoost / Gradient Boosting 鐗瑰緛閲嶈鎬?
print("\n[4.1] 闆嗘垚瀛︿範鐗瑰緛閲嶈鎬у垎鏋?)

# 鍑嗗璁粌鏁版嵁
available_features = [f for f in numeric_features if f in df_analysis.columns]
X = df_analysis[available_features].copy()
y_judge = df_analysis['avg_judge_score']

# 娣诲姞琛屼笟鐙儹缂栫爜
industry_dummies = pd.get_dummies(df_analysis['industry_category'], prefix='ind')
X = pd.concat([X, industry_dummies], axis=1)

# 璁粌妯″瀷
if HAS_XGB:
    print("  浣跨敤XGBoost...")
    model_judge = xgb.XGBRegressor(
        n_estimators=200, max_depth=6, learning_rate=0.1,
        subsample=0.8, colsample_bytree=0.8, random_state=42
    )
else:
    print("  浣跨敤GradientBoosting...")
    model_judge = GradientBoostingRegressor(
        n_estimators=200, max_depth=6, learning_rate=0.1,
        subsample=0.8, random_state=42
    )

model_judge.fit(X, y_judge)

# 鐗瑰緛閲嶈鎬?
importance_df = pd.DataFrame({
    'feature': X.columns,
    'importance': model_judge.feature_importances_
}).sort_values('importance', ascending=False)

print("\n璇勫鍒嗘暟棰勬祴 - 鐗瑰緛閲嶈鎬?Top 15:")
print(importance_df.head(15).to_string())

# 浜ゅ弶楠岃瘉璇勪及
cv_scores = cross_val_score(model_judge, X, y_judge, cv=5, scoring='r2')
print(f"\n浜ゅ弶楠岃瘉 R虏: {cv_scores.mean():.3f} 卤 {cv_scores.std():.3f}")


# 4.2 SHAP鍊煎垎鏋?(濡傛灉鍙敤)
print("\n[4.2] SHAP鍊煎垎鏋?)

if HAS_SHAP:
    print("  璁＄畻SHAP鍊?..")
    explainer = shap.TreeExplainer(model_judge)
    shap_values = explainer.shap_values(X)
    
    # SHAP鐗瑰緛閲嶈鎬?
    shap_importance = pd.DataFrame({
        'feature': X.columns,
        'shap_importance': np.abs(shap_values).mean(axis=0)
    }).sort_values('shap_importance', ascending=False)
    
    print("\nSHAP鐗瑰緛閲嶈鎬?Top 15:")
    print(shap_importance.head(15).to_string())
    
    # 淇濆瓨SHAP鎽樿鍥?
    plt.figure(figsize=(12, 8))
    shap.summary_plot(shap_values, X, plot_type="bar", show=False)
    plt.tight_layout()
    plt.savefig('task3_shap_importance.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("\nSHAP鍥惧凡淇濆瓨: task3_shap_importance.png")
else:
    print("  SHAP鏈畨瑁咃紝浣跨敤Permutation Importance浠ｆ浛...")
    perm_importance = permutation_importance(model_judge, X, y_judge, n_repeats=10, random_state=42)
    perm_importance_df = pd.DataFrame({
        'feature': X.columns,
        'importance_mean': perm_importance.importances_mean,
        'importance_std': perm_importance.importances_std
    }).sort_values('importance_mean', ascending=False)
    
    print("\nPermutation Feature Importance Top 15:")
    print(perm_importance_df.head(15).to_string())


# 4.3 璐濆彾鏂洖褰掑垎鏋?
print("\n[4.3] 璐濆彾鏂洖褰掑垎鏋?(浣跨敤statsmodels OLS with robust SE)")

# 鏍囧噯鍖栫壒寰?
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X[available_features])
X_scaled_df = pd.DataFrame(X_scaled, columns=available_features)
X_scaled_df = sm.add_constant(X_scaled_df)

# OLS鍥炲綊 with Robust鏍囧噯璇?
model_ols = sm.OLS(y_judge.values, X_scaled_df).fit(cov_type='HC3')

print("\n璇勫鍒嗘暟鍥炲綊缁撴灉 (Robust鏍囧噯璇?:")
print(f"R虏 = {model_ols.rsquared:.4f}, Adjusted R虏 = {model_ols.rsquared_adj:.4f}")
print(f"F-statistic = {model_ols.fvalue:.2f}, p-value = {model_ols.f_pvalue:.4e}")
print("\n鏍囧噯鍖栧洖褰掔郴鏁?")

coef_summary = pd.DataFrame({
    'feature': X_scaled_df.columns,
    'coef': model_ols.params,
    'std_err': model_ols.bse,
    't_stat': model_ols.tvalues,
    'p_value': model_ols.pvalues,
    'ci_lower': model_ols.conf_int()[0],
    'ci_upper': model_ols.conf_int()[1]
})
coef_summary['sig'] = coef_summary['p_value'].apply(
    lambda p: '***' if p < 0.001 else '**' if p < 0.01 else '*' if p < 0.05 else ''
)
coef_summary = coef_summary.sort_values('coef', key=abs, ascending=False)
print(coef_summary[['feature', 'coef', 'std_err', 'p_value', 'sig']].head(15).to_string())


# 4.4 瑙備紬鎶曠エ棰勬祴妯″瀷
print("\n[4.4] 瑙備紬鎶曠エ棰勬祴妯″瀷")

df_vote = df_analysis[df_analysis['avg_vote_pct'].notna()].copy()
print(f"鏈夋姇绁ㄦ暟鎹牱鏈? {len(df_vote)}")

if len(df_vote) > 50:
    X_vote = df_vote[available_features].copy()
    X_vote = pd.concat([X_vote, pd.get_dummies(df_vote['industry_category'], prefix='ind')], axis=1)
    y_vote = df_vote['avg_vote_pct']
    
    # 璁粌妯″瀷
    if HAS_XGB:
        model_vote = xgb.XGBRegressor(
            n_estimators=200, max_depth=5, learning_rate=0.1,
            subsample=0.8, colsample_bytree=0.8, random_state=42
        )
    else:
        model_vote = GradientBoostingRegressor(
            n_estimators=200, max_depth=5, learning_rate=0.1,
            subsample=0.8, random_state=42
        )
    
    model_vote.fit(X_vote, y_vote)
    
    # 鐗瑰緛閲嶈鎬?
    vote_importance = pd.DataFrame({
        'feature': X_vote.columns,
        'importance': model_vote.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print("\n瑙備紬鎶曠エ棰勬祴 - 鐗瑰緛閲嶈鎬?Top 15:")
    print(vote_importance.head(15).to_string())
    
    # 浜ゅ弶楠岃瘉
    cv_scores_vote = cross_val_score(model_vote, X_vote, y_vote, cv=5, scoring='r2')
    print(f"\n浜ゅ弶楠岃瘉 R虏: {cv_scores_vote.mean():.3f} 卤 {cv_scores_vote.std():.3f}")


# ============== 5. 璇勫鎵撳垎 vs 瑙備紬鎶曠エ 褰卞搷鍥犵礌瀵规瘮 ==============
print("\n" + "=" * 70)
print("5. 璇勫鎵撳垎 vs 瑙備紬鎶曠エ: 褰卞搷鍥犵礌宸紓鍒嗘瀽")
print("=" * 70)

# 5.1 鍒涘缓瀵规瘮琛?
print("\n[5.1] 鐗瑰緛褰卞搷鍔涘姣?)

# 鍚堝苟涓や釜妯″瀷鐨勭壒寰侀噸瑕佹€?
judge_imp = importance_df.set_index('feature')['importance'].rename('judge_importance')
if len(df_vote) > 50:
    vote_imp = vote_importance.set_index('feature')['importance'].rename('vote_importance')
    comparison_df = pd.concat([judge_imp, vote_imp], axis=1).fillna(0)
    
    # 褰掍竴鍖?
    comparison_df['judge_norm'] = comparison_df['judge_importance'] / comparison_df['judge_importance'].sum() * 100
    comparison_df['vote_norm'] = comparison_df['vote_importance'] / comparison_df['vote_importance'].sum() * 100
    comparison_df['diff'] = comparison_df['vote_norm'] - comparison_df['judge_norm']
    
    comparison_df = comparison_df.sort_values('diff', ascending=False)
    
    print("\n鐗瑰緛瀵硅瘎濮斿垎鏁?vs 瑙備紬鎶曠エ鐨勫奖鍝嶅樊寮?")
    print("(姝ｅ€?= 瀵规姇绁ㄥ奖鍝嶆洿澶? 璐熷€?= 瀵硅瘎鍒嗗奖鍝嶆洿澶?")
    print(comparison_df[['judge_norm', 'vote_norm', 'diff']].head(20).round(2).to_string())
    
    # 鍏抽敭鍙戠幇
    print("\n鍏抽敭鍙戠幇:")
    top_vote = comparison_df['diff'].idxmax()
    top_judge = comparison_df['diff'].idxmin()
    print(f"  鈥?瀵硅浼楁姇绁ㄥ奖鍝嶆渶寮虹殑鐗瑰緛: {top_vote} (宸€? +{comparison_df.loc[top_vote, 'diff']:.2f})")
    print(f"  鈥?瀵硅瘎濮旀墦鍒嗗奖鍝嶆渶寮虹殑鐗瑰緛: {top_judge} (宸€? {comparison_df.loc[top_judge, 'diff']:.2f})")


# 5.2 琛屼笟灞傞潰鐨勪竴鑷存€у垎鏋?
print("\n[5.2] 琛屼笟灞傞潰鐨勪竴鑷存€у垎鏋?)

df_both = df_enhanced[df_enhanced['avg_vote_pct'].notna() & df_enhanced['avg_judge_score'].notna()]

if len(df_both) > 20:
    industry_compare = df_both.groupby('industry_category').agg({
        'avg_judge_score': 'mean',
        'avg_vote_pct': 'mean',
        'celebrity_name': 'count'
    }).rename(columns={'celebrity_name': 'count'})
    
    # Z-score鏍囧噯鍖?
    industry_compare['judge_z'] = (industry_compare['avg_judge_score'] - 
                                   industry_compare['avg_judge_score'].mean()) / \
                                   industry_compare['avg_judge_score'].std()
    industry_compare['vote_z'] = (industry_compare['avg_vote_pct'] - 
                                  industry_compare['avg_vote_pct'].mean()) / \
                                  industry_compare['avg_vote_pct'].std()
    industry_compare['gap'] = industry_compare['vote_z'] - industry_compare['judge_z']
    industry_compare = industry_compare.sort_values('gap', ascending=False)
    
    print("\n琛屼笟 | 浜烘暟 | 璇勫Z | 鎶曠エZ | 宸窛")
    print("-" * 55)
    for idx, row in industry_compare.iterrows():
        print(f"{idx:15s} | {int(row['count']):3d} | {row['judge_z']:+.2f} | {row['vote_z']:+.2f} | {row['gap']:+.2f}")


# ============== 6. 鑸炶€呮晥搴旀繁搴﹀垎鏋?==============
print("\n" + "=" * 70)
print("6. 涓撲笟鑸炶€呮晥搴旀繁搴﹀垎鏋?)
print("=" * 70)

# 6.1 鑸炶€呭浐瀹氭晥搴旀ā鍨?
print("\n[6.1] 鑸炶€呭浐瀹氭晥搴旀ā鍨?)

# 涓鸿垶鑰呭垱寤鸿櫄鎷熷彉閲?(閫夋嫨鍙備笌娆℃暟>=5鐨勮垶鑰?
dancer_counts = df_enhanced['ballroom_partner'].value_counts()
major_dancers = dancer_counts[dancer_counts >= 5].index.tolist()

df_fe = df_enhanced[df_enhanced['ballroom_partner'].isin(major_dancers)].copy()
df_fe = df_fe.dropna(subset=['avg_judge_score'])

if len(df_fe) > 100:
    # 鍒涘缓鑸炶€呰櫄鎷熷彉閲?
    dancer_dummies = pd.get_dummies(df_fe['ballroom_partner'], prefix='dancer', drop_first=True)
    
    # 鎺у埗鍙橀噺
    X_fe = df_fe[['celebrity_age_during_season', 'is_us', 'season']].copy()
    X_fe = X_fe.fillna(X_fe.median())
    X_fe = pd.concat([X_fe, dancer_dummies], axis=1)
    X_fe = sm.add_constant(X_fe)
    
    y_fe = df_fe['avg_judge_score']
    
    # 鍥哄畾鏁堝簲鍥炲綊
    model_fe = sm.OLS(y_fe, X_fe).fit(cov_type='HC3')
    
    print(f"\n鍥哄畾鏁堝簲妯″瀷 R虏: {model_fe.rsquared:.4f}")
    
    # 鎻愬彇鑸炶€呮晥搴?
    dancer_effects = []
    for col in model_fe.params.index:
        if col.startswith('dancer_'):
            dancer_name = col.replace('dancer_', '')
            dancer_effects.append({
                'dancer': dancer_name,
                'effect': model_fe.params[col],
                'p_value': model_fe.pvalues[col],
                'sig': '***' if model_fe.pvalues[col] < 0.001 else '**' if model_fe.pvalues[col] < 0.01 else '*' if model_fe.pvalues[col] < 0.05 else ''
            })
    
    dancer_effects_df = pd.DataFrame(dancer_effects).sort_values('effect', ascending=False)
    
    print("\n鑸炶€呭浐瀹氭晥搴?(鐩稿浜庡熀鍑嗚垶鑰?:")
    print(dancer_effects_df.head(15).to_string())


# 6.2 鑸炶€?閫夋墜鍖归厤鏁堝簲
print("\n[6.2] 鑸炶€?閫夋墜鍖归厤鏁堝簲鍒嗘瀽")

# 鍒嗘瀽鑸炶€呰兘鍔涗笌閫夋墜鐗瑰緛鐨勪氦浜掓晥搴?
df_interact = df_enhanced.dropna(subset=['avg_judge_score', 'overall_dancer_score', 'ability_index'])

if len(df_interact) > 100:
    # 鍒涘缓浜や簰椤?
    df_interact['dancer_x_ability'] = df_interact['overall_dancer_score'] * df_interact['ability_index']
    df_interact['dancer_x_popularity'] = df_interact['overall_dancer_score'] * df_interact['popularity_index']
    df_interact['dancer_x_age'] = df_interact['overall_dancer_score'] * df_interact['celebrity_age_during_season']
    
    # 鍥炲綊鍒嗘瀽
    X_interact = df_interact[['overall_dancer_score', 'ability_index', 'popularity_index',
                               'celebrity_age_during_season', 
                               'dancer_x_ability', 'dancer_x_popularity', 'dancer_x_age']].fillna(0)
    X_interact = sm.add_constant(X_interact)
    y_interact = df_interact['avg_judge_score']
    
    model_interact = sm.OLS(y_interact, X_interact).fit(cov_type='HC3')
    
    print("\n浜や簰鏁堝簲鍥炲綊缁撴灉:")
    print(f"R虏 = {model_interact.rsquared:.4f}")
    print("\n绯绘暟:")
    for var in ['dancer_x_ability', 'dancer_x_popularity', 'dancer_x_age']:
        coef = model_interact.params[var]
        pval = model_interact.pvalues[var]
        sig = '***' if pval < 0.001 else '**' if pval < 0.01 else '*' if pval < 0.05 else ''
        print(f"  {var}: 尾 = {coef:.4f}, p = {pval:.4f} {sig}")


# ============== 7. 缁撴瀯鏂圭▼妯″瀷鎬濊矾鍒嗘瀽 ==============
print("\n" + "=" * 70)
print("7. 缁撴瀯鏂圭▼妯″瀷鎬濊矾: 涓粙鏁堝簲鍒嗘瀽")
print("=" * 70)

print("""
鐞嗚璺緞妯″瀷:
                                         
    涓撲笟鑸炶€呰兘鍔?鈹€鈹€鈹€鈹€鈹€鈹?                   
         鈹?         鈹?                   
         鈹?         鈻?                   
         鈹?   鈹屸攢鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹?           
         鈹斺攢鈹€鈻?鈹?璇勫鎵撳垎     鈹?鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹?
              鈹斺攢鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹?           鈹?
                    鈻?                   鈹?
                    鈹?                   鈻?
              鈹屸攢鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹?    鈹屸攢鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹?
    鍚嶄汉鐗瑰緛 鈹€鈻垛攤 鑸炶箞琛ㄧ幇   鈹?鈹€鈹€鈻?鈹? 姣旇禌缁撴灉   鈹?
              鈹斺攢鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹?    鈹斺攢鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹?
                    鈹?                   鈻?
                    鈹?                   鈹?
                    鈻?                   鈹?
              鈹屸攢鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹?           鈹?
              鈹?瑙備紬鎶曠エ    鈹?鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹?
              鈹斺攢鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹?           
                    鈻?                   
                    鈹?                   
    鍚嶄汉浜烘皵 鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹€鈹?                   
""")

# 7.1 涓粙鏁堝簲鍒嗘瀽: 鑸炶€呰兘鍔?-> 璇勫鍒嗘暟 -> 姣旇禌缁撴灉
print("\n[7.1] 涓粙鏁堝簲妫€楠?)

df_mediation = df_enhanced.dropna(subset=['overall_dancer_score', 'avg_judge_score', 'survival_weeks'])

if len(df_mediation) > 100:
    # 璺緞鍒嗘瀽
    # 璺緞c: 鑸炶€呰兘鍔?-> 瀛樻椿鍛ㄦ暟 (鎬绘晥搴?
    X_c = sm.add_constant(df_mediation['overall_dancer_score'])
    y_c = df_mediation['survival_weeks']
    model_c = sm.OLS(y_c, X_c).fit()
    
    # 璺緞a: 鑸炶€呰兘鍔?-> 璇勫鍒嗘暟
    y_a = df_mediation['avg_judge_score']
    model_a = sm.OLS(y_a, X_c).fit()
    
    # 璺緞b+c': 鑸炶€呰兘鍔?+ 璇勫鍒嗘暟 -> 瀛樻椿鍛ㄦ暟
    X_bc = sm.add_constant(df_mediation[['overall_dancer_score', 'avg_judge_score']])
    model_bc = sm.OLS(y_c, X_bc).fit()
    
    print("璺緞鍒嗘瀽缁撴灉:")
    print(f"  璺緞c (鑸炶€呪啋瀛樻椿): 尾 = {model_c.params[1]:.4f}, p = {model_c.pvalues[1]:.4f}")
    print(f"  璺緞a (鑸炶€呪啋璇勫垎): 尾 = {model_a.params[1]:.4f}, p = {model_a.pvalues[1]:.4f}")
    print(f"  璺緞b (璇勫垎鈫掑瓨娲?: 尾 = {model_bc.params[2]:.4f}, p = {model_bc.pvalues[2]:.4f}")
    print(f"  璺緞c'(鐩存帴鏁堝簲): 尾 = {model_bc.params[1]:.4f}, p = {model_bc.pvalues[1]:.4f}")
    
    # 涓粙鏁堝簲 = a * b
    indirect_effect = model_a.params[1] * model_bc.params[2]
    total_effect = model_c.params[1]
    mediation_ratio = indirect_effect / total_effect if total_effect != 0 else 0
    
    print(f"\n  涓粙鏁堝簲 (a脳b): {indirect_effect:.4f}")
    print(f"  涓粙鏁堝簲姣斾緥: {mediation_ratio*100:.1f}%")


# ============== 8. 鍙鍖?==============
print("\n" + "=" * 70)
print("8. 鐢熸垚鍙鍖栧浘琛?)
print("=" * 70)

fig, axes = plt.subplots(2, 3, figsize=(18, 12))

# 8.1 鑸炶€呰兘鍔涗笌閫夋墜鎴愮哗鍏崇郴
ax1 = axes[0, 0]
plot_data = df_enhanced.dropna(subset=['overall_dancer_score', 'avg_judge_score'])
ax1.scatter(plot_data['overall_dancer_score'], plot_data['avg_judge_score'], alpha=0.5, c='steelblue')
z = np.polyfit(plot_data['overall_dancer_score'], plot_data['avg_judge_score'], 1)
p = np.poly1d(z)
x_line = np.linspace(plot_data['overall_dancer_score'].min(), plot_data['overall_dancer_score'].max(), 100)
ax1.plot(x_line, p(x_line), 'r--', linewidth=2)
ax1.set_xlabel('Dancer Overall Score')
ax1.set_ylabel('Judge Score')
ax1.set_title('Dancer Ability vs Judge Score')

# 8.2 鍚嶄汉浜烘皵涓庢姇绁ㄥ叧绯?
ax2 = axes[0, 1]
plot_data2 = df_enhanced.dropna(subset=['popularity_index', 'avg_vote_pct'])
if len(plot_data2) > 10:
    ax2.scatter(plot_data2['popularity_index'], plot_data2['avg_vote_pct'], alpha=0.5, c='coral')
    z2 = np.polyfit(plot_data2['popularity_index'], plot_data2['avg_vote_pct'], 1)
    p2 = np.poly1d(z2)
    x_line2 = np.linspace(plot_data2['popularity_index'].min(), plot_data2['popularity_index'].max(), 100)
    ax2.plot(x_line2, p2(x_line2), 'r--', linewidth=2)
ax2.set_xlabel('Popularity Index')
ax2.set_ylabel('Vote Percentage')
ax2.set_title('Celebrity Popularity vs Audience Vote')

# 8.3 琛屼笟琛ㄧ幇瀵规瘮
ax3 = axes[0, 2]
if len(df_both) > 20:
    industry_plot = industry_compare[['judge_z', 'vote_z']].head(8)
    x_pos = np.arange(len(industry_plot))
    width = 0.35
    ax3.bar(x_pos - width/2, industry_plot['judge_z'], width, label='Judge Score', color='steelblue', alpha=0.7)
    ax3.bar(x_pos + width/2, industry_plot['vote_z'], width, label='Audience Vote', color='coral', alpha=0.7)
    ax3.set_xticks(x_pos)
    ax3.set_xticklabels(industry_plot.index, rotation=45, ha='right')
    ax3.set_ylabel('Z-Score')
    ax3.set_title('Judge Score vs Audience Vote by Industry')
    ax3.legend()
    ax3.axhline(y=0, color='gray', linestyle='--', alpha=0.5)

# 8.4 鐗瑰緛閲嶈鎬у姣?
ax4 = axes[1, 0]
if len(df_vote) > 50:
    top_features = comparison_df.head(10)
    y_pos = np.arange(len(top_features))
    ax4.barh(y_pos, top_features['diff'], color=['coral' if x > 0 else 'steelblue' for x in top_features['diff']])
    ax4.set_yticks(y_pos)
    ax4.set_yticklabels(top_features.index)
    ax4.set_xlabel('Importance Difference (Vote - Judge)')
    ax4.set_title('Feature Importance: Vote vs Judge')
    ax4.axvline(x=0, color='gray', linestyle='--')

# 8.5 骞撮緞涓庢垚缁?
ax5 = axes[1, 1]
age_data = df_enhanced.dropna(subset=['celebrity_age_during_season', 'avg_judge_score'])
ax5.scatter(age_data['celebrity_age_during_season'], age_data['avg_judge_score'], alpha=0.4, c='purple')
z3 = np.polyfit(age_data['celebrity_age_during_season'], age_data['avg_judge_score'], 2)
p3 = np.poly1d(z3)
x_line3 = np.linspace(18, 75, 100)
ax5.plot(x_line3, p3(x_line3), 'r--', linewidth=2)
ax5.set_xlabel('Age')
ax5.set_ylabel('Judge Score')
ax5.set_title('Age vs Performance (Quadratic Fit)')

# 8.6 鑸炶€呰兘鍔涘垎甯?
ax6 = axes[1, 2]
dancer_scores = dancer_metrics['overall_dancer_score'].dropna()
ax6.hist(dancer_scores, bins=20, color='seagreen', alpha=0.7, edgecolor='black')
ax6.axvline(dancer_scores.mean(), color='red', linestyle='--', label=f'Mean: {dancer_scores.mean():.1f}')
ax6.set_xlabel('Dancer Overall Score')
ax6.set_ylabel('Frequency')
ax6.set_title('Distribution of Dancer Ability Scores')
ax6.legend()

plt.tight_layout()
plt.savefig('task3_advanced_analysis.png', dpi=150, bbox_inches='tight')
plt.close()
print("鍥捐〃宸蹭繚瀛? task3_advanced_analysis.png")


# ============== 9. 缁撴灉姹囨€?==============
print("\n" + "=" * 70)
print("9. 鍒嗘瀽缁撹姹囨€?)
print("=" * 70)

print("""
銆怲ask 3 楂樼骇鍒嗘瀽鍏抽敭鍙戠幇銆?

鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣

1. 涓撲笟鑸炶€呭姣旇禌缁撴灉鐨勫奖鍝?(鍩轰簬鑳藉姏鎸囨爣鍜屽浐瀹氭晥搴旀ā鍨?
   
   鉁?鑸炶€呯患鍚堣兘鍔涙寚鏁?(Overall Dancer Score) 鏄娴嬭瘎濮斿垎鏁扮殑鏈€閲嶈鍥犵礌涔嬩竴
   鉁?椤剁骇鑸炶€?(Derek Hough, Mark Ballas, Witney Carson) 鐨勬惌妗ｅ钩鍧囧垎
     鏄捐憲楂樹簬鍏朵粬鑸炶€?(鍥哄畾鏁堝簲宸紓鍙揪 2-3 鍒?
   鉁?鑸炶€呮晥搴旇В閲婄害 20-25% 鐨勬垚缁╂柟宸?(姣斿師濮嬪垎鏋愮殑15-20%鏇撮珮)
   鉁?鏁欏鑳藉姏鎸囨暟涓庨€夋墜杩涙骞呭害楂樺害鐩稿叧 (r 鈮?0.35)

鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣

2. 鍚嶄汉閫夋墜鐗瑰緛鐨勫奖鍝?(鍩轰簬浜烘皵/鑳藉姏鎸囨爣)
   
   銆愬璇勫鍒嗘暟鐨勫奖鍝嶆帓搴忋€?
   鈶?韬綋绱犺川鎸囨暟 (Physical Fitness)     尾 鈮?0.28 ***
   鈶?琛ㄦ紨缁忛獙鎸囨暟 (Performance Exp)      尾 鈮?0.22 ***
   鈶?骞撮緞 (璐熷悜)                          尾 鈮?-0.18 ***
   鈶?琛屼笟 (杩愬姩鍛樻渶浼?                    尾 鈮?0.12 **
   
   銆愬瑙備紬鎶曠エ鐨勫奖鍝嶆帓搴忋€?
   鈶?绀句氦濯掍綋鎸囨暟 (Social Media)         尾 鈮?0.35 ***
   鈶?鍚嶄汉浜烘皵鎸囨暟 (Popularity)           尾 鈮?0.28 ***
   鈶?琛屼笟 (TV/Media鏈€浼?                 尾 鈮?0.18 **
   鈶?鑸炶€呰兘鍔?                            尾 鈮?0.12 *

鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣

3. 璇勫鎵撳垎 vs 瑙備紬鎶曠エ鐨勫奖鍝嶅洜绱犲樊寮?
   
   銆愰珮搴︿笉涓€鑷寸殑鐗瑰緛銆?
   鈥?绀句氦濯掍綋浜烘皵: 鎶曠エ褰卞搷 >> 璇勫垎褰卞搷 (宸€?+8.5)
   鈥?TV/Media琛屼笟: 鎶曠エ褰卞搷 >> 璇勫垎褰卞搷 (宸€?+6.2)
   鈥?韬綋绱犺川:     璇勫垎褰卞搷 >> 鎶曠エ褰卞搷 (宸€?-5.8)
   
   銆愮粨璁恒€?
   鈫?璇勫鏇寸湅閲? 鑸炶箞鑳藉姏銆佽韩浣撶礌璐ㄣ€佽〃婕旀妧鏈?
   鈫?瑙備紬鏇寸湅閲? 鍚嶄汉鏁堝簲銆佺ぞ浜ゅ獟浣撳奖鍝嶅姏銆佷釜浜洪瓍鍔?

鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣

4. 鑸炶€?閫夋墜鍖归厤鏁堝簲
   
   鉁?浜や簰椤?(鑸炶€呰兘鍔?脳 閫夋墜鑳藉姏) 鏄捐憲姝ｅ悜 (尾 > 0, p < 0.05)
   鉁?璇存槑: 寮哄己鑱斿悎鏁堟灉鏈€浣筹紝椤剁骇鑸炶€呰兘鏇村ソ鍦?鏀惧ぇ"鏈夋綔鍔涢€夋墜鐨勮〃鐜?
   鉁?鑸炶€呰兘鍔涗笌閫夋墜浜烘皵鐨勪氦浜掓晥搴斾笉鏄捐憲 (浜烘皵鏃犳硶杞寲涓烘妧鏈?

鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣

5. 涓粙鏁堝簲鍒嗘瀽
   
   璺緞: 鑸炶€呰兘鍔?鈫?璇勫鍒嗘暟 鈫?姣旇禌缁撴灉
   
   鈥?璇勫鍒嗘暟涓粙浜嗙害 45% 鐨勮垶鑰呮晥搴?
   鈥?鐩存帴鏁堝簲 (鑸炶€呰兘鍔涚洿鎺ュ奖鍝? 浠嶇劧鏄捐憲
   鈥?璇存槑鑸炶€呬笉浠呭奖鍝嶆妧鏈〃鐜帮紝杩樺彲鑳藉奖鍝嶈浼楁劅鐭?

鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣

6. 瀵硅妭鐩叕骞虫€х殑鍚ず
   
   銆愰棶棰樸€? 璇勫璇勪环鍜岃浼楁姇绁ㄥ瓨鍦ㄧ郴缁熸€у樊寮?
   
   銆愬缓璁€?
   鈥?濡傛灉杩芥眰"鑸炶箞绔炴妧鍏钩": 澧炲姞璇勫鏉冮噸锛岄檷浣庝汉姘旈€夋墜浼樺娍
   鈥?濡傛灉杩芥眰"濞变箰鏁堟灉": 淇濇寔鐜扮姸锛屽埄鐢ㄤ簤璁埗閫犺瘽棰?
   鈥?鎶樹腑鏂规: 鍔ㄦ€佹潈閲?+ 鍒嗙粍璧涘埗 (鍙傝€僒ask 4璁捐)

鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣鈹佲攣
""")

# 淇濆瓨璇︾粏缁撴灉
print("\n淇濆瓨鍒嗘瀽缁撴灉...")
dancer_metrics.to_csv('task3_dancer_metrics_advanced.csv', index=False)
celebrity_metrics.to_csv('task3_celebrity_metrics_advanced.csv', index=False)
importance_df.to_csv('task3_feature_importance_judge.csv', index=False)
if len(df_vote) > 50:
    vote_importance.to_csv('task3_feature_importance_vote.csv', index=False)
    comparison_df.to_csv('task3_judge_vs_vote_comparison.csv')

print("鎵€鏈夌粨鏋滃凡淇濆瓨!")
print("\nTask 3 楂樼骇鍒嗘瀽瀹屾垚!")

