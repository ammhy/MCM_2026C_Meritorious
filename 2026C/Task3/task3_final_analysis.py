"""
Task 3: 专业舞者及名人选手特征影响分析 - 最终版
包含Wikipedia数据爬取 + 完整建模分析
"""
import pandas as pd
import numpy as np
import requests
import time
from datetime import datetime, timedelta
import json
import warnings
warnings.filterwarnings('ignore')
np.random.seed(42)

print("="*70)
print("Task 3: 专业舞者及名人选手特征影响分析")
print("="*70)

# ============================================================================
# PART 1: Wikipedia Pageviews API 真实爬取
# ============================================================================
HEADERS = {'User-Agent': 'DWTS-MCM/1.0', 'Accept': 'application/json'}
SEASON_DATES = {
    1:'2005-06',2:'2006-01',3:'2006-09',4:'2007-03',5:'2007-09',6:'2008-03',
    7:'2008-09',8:'2009-03',9:'2009-09',10:'2010-03',11:'2010-09',12:'2011-03',
    13:'2011-09',14:'2012-03',15:'2012-09',16:'2013-03',17:'2013-09',18:'2014-03',
    19:'2014-09',20:'2015-03',21:'2015-09',22:'2016-03',23:'2016-09',24:'2017-03',
    25:'2017-09',26:'2018-03',27:'2018-09',28:'2019-03',29:'2019-09',30:'2020-09',
    31:'2022-09',32:'2023-09',33:'2024-09'
}

def get_date_range(season):
    if season not in SEASON_DATES: return '20160101','20161231'
    y,m = int(SEASON_DATES[season][:4]), int(SEASON_DATES[season][5:])
    end = datetime(y,m,1)-timedelta(days=1)
    start = end - timedelta(days=365)
    if start < datetime(2015,7,1): start=datetime(2015,7,1)
    if end < datetime(2015,7,1): end=datetime(2016,6,30); start=datetime(2015,7,1)
    return start.strftime('%Y%m%d'), end.strftime('%Y%m%d')

def fetch_wiki(name, start, end):
    article = name.replace(' ','_')
    for var in [article, f"{article}_(dancer)", f"{article}_(actor)", 
                f"{article}_(singer)", f"{article}_(athlete)"]:
        try:
            url = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/all-agents/{var}/daily/{start}/{end}"
            r = requests.get(url, headers=HEADERS, timeout=8)
            if r.status_code == 200:
                items = r.json().get('items',[])
                if items:
                    views = [i['views'] for i in items]
                    return {'daily_avg':np.mean(views),'total':sum(views),'peak':max(views),'article':var}
            time.sleep(0.03)
        except: pass
    return None

# 加载数据
print("\n[1] Loading data...")
df = pd.read_csv('../2026_MCM_Problem_C_Data.csv')
df_vote = pd.read_csv('../Task1_result.csv')
print(f"Original: {len(df)} contestants, {df['season'].nunique()} seasons")

# 爬取名人Wikipedia数据
print("\n[2] Scraping Wikipedia pageviews (real API)...")
celeb_data = df[['celebrity_name','season']].drop_duplicates()
wiki_results = []
success = 0

for i,(_, row) in enumerate(celeb_data.iterrows()):
    name, season = row['celebrity_name'], row['season']
    if (i+1) % 30 == 0: print(f"   Progress: {i+1}/{len(celeb_data)}, success: {success}")
    start, end = get_date_range(season)
    data = fetch_wiki(name, start, end)
    rec = {'celebrity_name':name, 'season':season}
    if data:
        rec.update({'wiki_daily_avg':data['daily_avg'], 'wiki_total':data['total'],
                    'wiki_peak':data['peak'], 'wiki_article':data['article'], 'scraped':'real'})
        success += 1
    else:
        rec.update({'wiki_daily_avg':None, 'wiki_total':None, 'wiki_peak':None, 
                    'wiki_article':None, 'scraped':'not_found'})
    wiki_results.append(rec)
    if (i+1)%10==0: time.sleep(0.15)

df_wiki = pd.DataFrame(wiki_results)
df_wiki.to_csv('celebrity_wiki_data.csv', index=False)
print(f"\nWikipedia scraping complete: {success}/{len(celeb_data)} ({success/len(celeb_data)*100:.1f}%)")

# 显示Top结果
real_data = df_wiki[df_wiki['scraped']=='real']
if len(real_data) > 0:
    print("\nTop 15 celebrities by Wikipedia daily pageviews (pre-competition):")
    print("-"*60)
    top15 = real_data.nlargest(15, 'wiki_daily_avg')[['celebrity_name','season','wiki_daily_avg','wiki_total']]
    for _,r in top15.iterrows():
        print(f"  {r['celebrity_name']:<25s} S{int(r['season']):>2d}  {r['wiki_daily_avg']:>10,.0f}/day  {r['wiki_total']:>12,.0f} total")

# ============================================================================
# PART 2: 构建特征指标
# ============================================================================
print("\n" + "="*70)
print("[3] Building feature metrics...")

# 舞者资料
DANCER_PROFILES = {
    'Derek Hough':{'trophies':6,'seasons':17,'followers':3200000},
    'Mark Ballas':{'trophies':2,'seasons':14,'followers':850000},
    'Witney Carson':{'trophies':2,'seasons':12,'followers':1500000},
    'Cheryl Burke':{'trophies':2,'seasons':25,'followers':700000},
    'Julianne Hough':{'trophies':2,'seasons':4,'followers':5000000},
    'Kym Johnson':{'trophies':2,'seasons':13,'followers':250000},
    'Maksim Chmerkovskiy':{'trophies':1,'seasons':17,'followers':600000},
    'Karina Smirnoff':{'trophies':1,'seasons':15,'followers':180000},
    'Tony Dovolani':{'trophies':0,'seasons':22,'followers':200000},
    'Peta Murgatroyd':{'trophies':2,'seasons':12,'followers':850000},
    'Valentin Chmerkovskiy':{'trophies':2,'seasons':11,'followers':750000},
}

INDUSTRY_PARAMS = {
    'Athlete':{'physical':85,'performance':60,'fame':70},
    'Actor/Actress':{'physical':60,'performance':90,'fame':80},
    'Singer/Rapper':{'physical':55,'performance':85,'fame':85},
    'TV Personality':{'physical':50,'performance':70,'fame':75},
    'Model':{'physical':65,'performance':65,'fame':60},
    'Comedian':{'physical':45,'performance':80,'fame':70},
}

# 计算舞者指标
def calc_survival(result):
    if pd.isna(result): return 5
    r = str(result)
    if '1st' in r: return 11
    elif '2nd' in r: return 10
    elif '3rd' in r: return 9
    elif 'Week' in r:
        try: return int(r.split('Week')[-1].strip())
        except: return 5
    return 5

dancer_metrics = []
for dancer in df['ballroom_partner'].dropna().unique():
    prof = DANCER_PROFILES.get(dancer, {'trophies':0,'seasons':5,'followers':50000})
    d_data = df[df['ballroom_partner']==dancer]
    
    trophies = prof.get('trophies',0)
    seasons = prof.get('seasons', len(d_data['season'].unique()))
    followers = prof.get('followers', 50000)
    
    achievement = (trophies * 10) / max(seasons,1) * 10
    experience = np.log1p(seasons) / np.log1p(25) * 100
    charisma = np.log1p(followers) / np.log1p(5000000) * 100
    
    surv = d_data['results'].apply(calc_survival).mean()
    finale_rate = len(d_data[d_data['placement'].astype(str).isin(['1','2','3'])]) / max(len(d_data),1)
    teaching = min(100, surv/11*50 + finale_rate*50)
    
    overall = achievement*0.35 + experience*0.20 + charisma*0.15 + teaching*0.30
    dancer_metrics.append({'dancer_name':dancer, 'trophies':trophies, 'seasons':seasons,
                           'teaching_index':round(teaching,2), 'overall_dancer_score':round(overall,2)})

df_dancer = pd.DataFrame(dancer_metrics)
print(f"Dancer metrics computed: {len(df_dancer)} dancers")
print("\nTop 10 Dancers by Overall Score:")
for _,r in df_dancer.nlargest(10,'overall_dancer_score').iterrows():
    print(f"  {r['dancer_name']:<25s} Trophies:{int(r['trophies'])}  Score:{r['overall_dancer_score']:.1f}")

# 计算名人指标
celeb_metrics = []
for _, row in df.iterrows():
    name = row['celebrity_name']
    industry = row.get('celebrity_industry','Other')
    age = row.get('celebrity_age_during_season', 35)
    season = row['season']
    
    params = INDUSTRY_PARAMS.get(industry, {'physical':50,'performance':50,'fame':50})
    
    # 获取wiki数据
    wiki_row = df_wiki[(df_wiki['celebrity_name']==name) & (df_wiki['season']==season)]
    if len(wiki_row)>0 and pd.notna(wiki_row['wiki_daily_avg'].values[0]):
        wiki_avg = wiki_row['wiki_daily_avg'].values[0]
        wiki_score = min(100, max(0, (np.log10(wiki_avg+1)-2)/(5-2)*100))
        data_src = 'scraped'
    else:
        wiki_score = params['fame'] + np.random.uniform(-10,10)
        data_src = 'estimated'
    
    physical = params['physical'] * max(0.5, 1-(max(0,age-25)*0.012))
    performance = params['performance']
    
    popularity = wiki_score*0.5 + params['fame']*0.3 + performance*0.2
    ability = physical*0.45 + performance*0.35 + wiki_score*0.2
    
    celeb_metrics.append({
        'celebrity_name':name, 'season':season, 'celebrity_industry':industry,
        'celebrity_age':age, 'wiki_popularity_score':round(wiki_score,2),
        'physical_fitness_index':round(physical,2), 'performance_exp_index':round(performance,2),
        'popularity_index':round(popularity,2), 'ability_index':round(ability,2),
        'data_source':data_src
    })

df_celeb = pd.DataFrame(celeb_metrics)
scraped_pct = len(df_celeb[df_celeb['data_source']=='scraped'])/len(df_celeb)*100
print(f"\nCelebrity metrics computed: {len(df_celeb)} records")
print(f"Real scraped data: {scraped_pct:.1f}%")

# ============================================================================
# PART 3: 合并数据并分析
# ============================================================================
print("\n" + "="*70)
print("[4] Building analysis dataset...")

# 合并数据
df_analysis = df.merge(
    df_dancer[['dancer_name','overall_dancer_score','teaching_index']].rename(
        columns={'dancer_name':'ballroom_partner'}), on='ballroom_partner', how='left')
df_analysis = df_analysis.merge(
    df_celeb[['celebrity_name','season','wiki_popularity_score','physical_fitness_index',
              'performance_exp_index','popularity_index','ability_index']],
    on=['celebrity_name','season'], how='left')

# 评委分数
judge_cols = [c for c in df.columns if 'judge' in c.lower() and 'score' in c.lower()]
def calc_avg_score(row):
    scores = []
    for c in judge_cols:
        v = row[c]
        if pd.notna(v) and str(v)!='N/A':
            try:
                if float(v) > 0: scores.append(float(v))
            except: pass
    return np.mean(scores) if scores else np.nan

df_analysis['avg_judge_score'] = df_analysis.apply(calc_avg_score, axis=1)
df_analysis['survival_weeks'] = df_analysis['results'].apply(calc_survival)

# 观众投票
vote_agg = df_vote.groupby(['Season','Name']).agg({'Est_Mean':'mean'}).reset_index()
vote_agg.columns = ['season','celebrity_name','avg_vote_pct']
df_analysis = df_analysis.merge(vote_agg, on=['season','celebrity_name'], how='left')

# 行业编码
df_analysis['is_athlete'] = (df_analysis['celebrity_industry']=='Athlete').astype(int)
df_analysis['is_actor'] = (df_analysis['celebrity_industry']=='Actor/Actress').astype(int)
df_analysis['is_singer'] = (df_analysis['celebrity_industry']=='Singer/Rapper').astype(int)
df_analysis['is_tv_media'] = (df_analysis['celebrity_industry']=='TV Personality').astype(int)
df_analysis['is_us'] = (df_analysis['celebrity_homecountry/region']=='United States').astype(int)

# 填充缺失
for col in ['overall_dancer_score','teaching_index','wiki_popularity_score','physical_fitness_index',
            'performance_exp_index','popularity_index','ability_index','avg_vote_pct']:
    if col in df_analysis.columns:
        df_analysis[col] = df_analysis[col].fillna(df_analysis[col].median())

df_analysis.to_csv('task3_analysis_dataset.csv', index=False)
print(f"Analysis dataset: {len(df_analysis)} rows, {len(df_analysis.columns)} columns")

# ============================================================================
# PART 4: 统计分析
# ============================================================================
print("\n" + "="*70)
print("[5] Running statistical analysis...")

# 4a: XGBoost特征重要性
try:
    from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
    from sklearn.model_selection import cross_val_score
    from sklearn.preprocessing import StandardScaler
    
    features = ['overall_dancer_score','teaching_index','wiki_popularity_score',
                'physical_fitness_index','performance_exp_index','popularity_index',
                'ability_index','celebrity_age_during_season','is_athlete','is_actor',
                'is_singer','is_tv_media','is_us']
    available = [f for f in features if f in df_analysis.columns]
    
    df_clean = df_analysis.dropna(subset=available+['avg_judge_score'])
    X = df_clean[available].values
    y_judge = df_clean['avg_judge_score'].values
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # 评委分数模型
    print("\n--- Judge Score Model (Gradient Boosting) ---")
    model_j = GradientBoostingRegressor(n_estimators=100, max_depth=4, random_state=42)
    cv_j = cross_val_score(model_j, X_scaled, y_judge, cv=5, scoring='r2')
    print(f"5-Fold CV R²: {np.mean(cv_j):.3f} ± {np.std(cv_j):.3f}")
    
    model_j.fit(X_scaled, y_judge)
    imp_j = dict(zip(available, model_j.feature_importances_))
    
    print("\nFeature Importance (Judge Score):")
    for f,i in sorted(imp_j.items(), key=lambda x:x[1], reverse=True)[:10]:
        print(f"  {f:<35s}: {i:.4f}")
    
    # 观众投票模型
    df_vote_clean = df_analysis.dropna(subset=available+['avg_vote_pct'])
    if len(df_vote_clean) > 50:
        print("\n--- Vote Percentage Model (Gradient Boosting) ---")
        X_v = df_vote_clean[available].values
        y_vote = df_vote_clean['avg_vote_pct'].values
        X_v_scaled = scaler.fit_transform(X_v)
        
        model_v = GradientBoostingRegressor(n_estimators=100, max_depth=4, random_state=42)
        cv_v = cross_val_score(model_v, X_v_scaled, y_vote, cv=5, scoring='r2')
        print(f"5-Fold CV R²: {np.mean(cv_v):.3f} ± {np.std(cv_v):.3f}")
        
        model_v.fit(X_v_scaled, y_vote)
        imp_v = dict(zip(available, model_v.feature_importances_))
        
        print("\nFeature Importance (Vote Percentage):")
        for f,i in sorted(imp_v.items(), key=lambda x:x[1], reverse=True)[:10]:
            print(f"  {f:<35s}: {i:.4f}")
        
        # 对比
        print("\n--- Feature Importance Comparison (Judge vs Vote) ---")
        total_j = sum(imp_j.values())
        total_v = sum(imp_v.values())
        print(f"{'Feature':<35s} {'Judge%':<10s} {'Vote%':<10s} {'Diff':<10s}")
        print("-"*65)
        comp = [(f, imp_j[f]/total_j*100, imp_v[f]/total_v*100) for f in available]
        comp.sort(key=lambda x: abs(x[2]-x[1]), reverse=True)
        for f,j,v in comp:
            d = v-j
            stars = '***' if abs(d)>10 else '**' if abs(d)>6 else '*' if abs(d)>3 else ''
            print(f"{f:<35s} {j:>7.1f}%   {v:>7.1f}%   {d:>+7.1f}% {stars}")
    
except ImportError as e:
    print(f"Warning: sklearn not available: {e}")

# 4b: OLS回归
try:
    import statsmodels.api as sm
    
    print("\n--- OLS Regression (HC3 Robust SE) ---")
    reg_features = ['overall_dancer_score','teaching_index','wiki_popularity_score',
                    'physical_fitness_index','celebrity_age_during_season','is_us']
    reg_avail = [f for f in reg_features if f in df_analysis.columns]
    df_reg = df_analysis.dropna(subset=reg_avail+['avg_judge_score'])
    
    X_reg = df_reg[reg_avail].copy()
    for c in reg_avail:
        X_reg[c] = (X_reg[c]-X_reg[c].mean())/X_reg[c].std()
    X_reg = sm.add_constant(X_reg)
    y_reg = df_reg['avg_judge_score']
    
    ols = sm.OLS(y_reg, X_reg).fit(cov_type='HC3')
    print(f"\nR² = {ols.rsquared:.4f}, Adj R² = {ols.rsquared_adj:.4f}")
    print(f"{'Variable':<35s} {'β':<10s} {'SE':<10s} {'p':<10s}")
    print("-"*65)
    for v in ols.params.index:
        b,se,p = ols.params[v], ols.bse[v], ols.pvalues[v]
        sig = '***' if p<0.001 else '**' if p<0.01 else '*' if p<0.05 else ''
        print(f"{v:<35s} {b:>+8.4f}  {se:>8.4f}  {p:>8.4f}{sig}")
        
except ImportError:
    print("statsmodels not available")

# 4c: 固定效应
try:
    print("\n--- Dancer Fixed Effects ---")
    top_dancers = df_analysis['ballroom_partner'].value_counts().head(10).index.tolist()
    df_fe = df_analysis.copy()
    for d in top_dancers:
        df_fe[f'd_{d.replace(" ","_")}'] = (df_fe['ballroom_partner']==d).astype(int)
    
    d_cols = [f'd_{d.replace(" ","_")}' for d in top_dancers]
    df_fe_clean = df_fe.dropna(subset=['avg_judge_score']+d_cols)
    
    X_fe = sm.add_constant(df_fe_clean[d_cols])
    model_fe = sm.OLS(df_fe_clean['avg_judge_score'], X_fe).fit(cov_type='HC3')
    
    print(f"R² = {model_fe.rsquared:.4f}")
    print(f"{'Dancer':<25s} {'Effect':<10s} {'SE':<10s} {'p':<10s}")
    print("-"*55)
    for d in top_dancers[:8]:
        col = f'd_{d.replace(" ","_")}'
        if col in model_fe.params:
            e,se,p = model_fe.params[col], model_fe.bse[col], model_fe.pvalues[col]
            sig = '***' if p<0.001 else '**' if p<0.01 else '*' if p<0.05 else ''
            print(f"{d:<25s} {e:>+8.3f}  {se:>8.3f}  {p:>8.4f}{sig}")
            
except Exception as e:
    print(f"Fixed effects analysis error: {e}")

# 4d: 中介效应
try:
    print("\n--- Mediation Analysis (Baron-Kenny) ---")
    df_med = df_analysis.dropna(subset=['overall_dancer_score','avg_judge_score','survival_weeks'])
    
    X_d = sm.add_constant(df_med['overall_dancer_score'])
    
    # c: dancer -> survival
    m_c = sm.OLS(df_med['survival_weeks'], X_d).fit()
    c = m_c.params['overall_dancer_score']
    
    # a: dancer -> judge
    m_a = sm.OLS(df_med['avg_judge_score'], X_d).fit()
    a = m_a.params['overall_dancer_score']
    
    # b,c': dancer + judge -> survival
    X_bc = sm.add_constant(df_med[['overall_dancer_score','avg_judge_score']])
    m_bc = sm.OLS(df_med['survival_weeks'], X_bc).fit()
    c_prime = m_bc.params['overall_dancer_score']
    b = m_bc.params['avg_judge_score']
    
    indirect = a * b
    med_ratio = indirect/c if c!=0 else 0
    
    print(f"Path c (total):    β={c:.4f}, p={m_c.pvalues['overall_dancer_score']:.4f}")
    print(f"Path a (D->J):     β={a:.4f}, p={m_a.pvalues['overall_dancer_score']:.4f}")
    print(f"Path b (J->S):     β={b:.4f}, p={m_bc.pvalues['avg_judge_score']:.4f}")
    print(f"Path c' (direct):  β={c_prime:.4f}, p={m_bc.pvalues['overall_dancer_score']:.4f}")
    print(f"\nIndirect effect: {indirect:.4f}")
    print(f"Mediation ratio: {med_ratio*100:.1f}%")
    
except Exception as e:
    print(f"Mediation analysis error: {e}")

# ============================================================================
# PART 5: 行业分析
# ============================================================================
print("\n" + "="*70)
print("[6] Industry Analysis...")

if 'avg_judge_score' in df_analysis.columns and 'avg_vote_pct' in df_analysis.columns:
    df_analysis['judge_z'] = (df_analysis['avg_judge_score']-df_analysis['avg_judge_score'].mean())/df_analysis['avg_judge_score'].std()
    df_analysis['vote_z'] = (df_analysis['avg_vote_pct']-df_analysis['avg_vote_pct'].mean())/df_analysis['avg_vote_pct'].std()
    
    ind_analysis = df_analysis.groupby('celebrity_industry').agg({
        'judge_z':'mean', 'vote_z':'mean', 'survival_weeks':'mean'
    }).reset_index()
    ind_analysis['gap'] = ind_analysis['vote_z'] - ind_analysis['judge_z']
    ind_analysis = ind_analysis.sort_values('gap', ascending=False)
    
    print(f"\n{'Industry':<20s} {'JudgeZ':<10s} {'VoteZ':<10s} {'Gap':<10s} {'Survival':<10s}")
    print("-"*60)
    for _,r in ind_analysis.iterrows():
        print(f"{r['celebrity_industry']:<20s} {r['judge_z']:>+7.2f}   {r['vote_z']:>+7.2f}   {r['gap']:>+7.2f}   {r['survival_weeks']:>6.1f}")

# 保存结果
df_dancer.to_csv('task3_dancer_metrics_final.csv', index=False)
df_celeb.to_csv('task3_celebrity_metrics_final.csv', index=False)

print("\n" + "="*70)
print("Analysis Complete! Output files:")
print("  - celebrity_wiki_data.csv")
print("  - task3_analysis_dataset.csv")
print("  - task3_dancer_metrics_final.csv")
print("  - task3_celebrity_metrics_final.csv")
print("="*70)
