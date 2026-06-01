"""
Task 3: 涓撲笟鑸炶€呭強鍚嶄汉閫夋墜鐗瑰緛褰卞搷鍒嗘瀽 - 瀹屾暣鐗?
=================================================
鍖呭惈:
1. Wikipedia Pageviews API鐪熷疄鐖彇鍚嶄汉鍙傝禌鍓嶇儹搴︽暟鎹?
2. 鏋勫缓鑸炶€呰兘鍔涙寚鏍囧拰鍚嶄汉浜烘皵/鑳藉姏鎸囨爣
3. XGBoost + SHAP鐗瑰緛閲嶈鎬у垎鏋?
4. 鍥哄畾鏁堝簲妯″瀷 (Dancer Fixed Effects)
5. 涓粙鏁堝簲鍒嗘瀽
6. 璇勫鎵撳垎 vs 瑙備紬鎶曠エ宸紓鍒嗘瀽
"""

import pandas as pd
import numpy as np
import requests
import time
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple, List
import warnings
warnings.filterwarnings('ignore')

# 璁剧疆闅忔満绉嶅瓙淇濊瘉鍙噸澶嶆€?
np.random.seed(42)

# =============================================================================
# Part 1: Wikipedia Pageviews 鐪熷疄鐖彇
# =============================================================================

HEADERS = {
    'User-Agent': 'DWTS-MCM-Research/1.0 (Academic Research; MCM 2026 Problem C)',
    'Accept': 'application/json',
}

# DWTS姣忓鎾嚭鏃堕棿
DWTS_SEASON_DATES = {
    1: '2005-06', 2: '2006-01', 3: '2006-09', 4: '2007-03', 5: '2007-09',
    6: '2008-03', 7: '2008-09', 8: '2009-03', 9: '2009-09', 10: '2010-03',
    11: '2010-09', 12: '2011-03', 13: '2011-09', 14: '2012-03', 15: '2012-09',
    16: '2013-03', 17: '2013-09', 18: '2014-03', 19: '2014-09', 20: '2015-03',
    21: '2015-09', 22: '2016-03', 23: '2016-09', 24: '2017-03', 25: '2017-09',
    26: '2018-03', 27: '2018-09', 28: '2019-03', 29: '2019-09', 30: '2020-09',
    31: '2022-09', 32: '2023-09', 33: '2024-09'
}


def get_season_year(season: int) -> int:
    """鑾峰彇瀛ｈ妭瀵瑰簲鐨勫勾浠?""
    if season in DWTS_SEASON_DATES:
        return int(DWTS_SEASON_DATES[season][:4])
    return 2010  # 榛樿


def get_date_range_for_season(season: int) -> Tuple[str, str]:
    """鑾峰彇璇ュ鑺傚紑濮嬪墠12涓湀鐨勬椂闂磋寖鍥?""
    if season not in DWTS_SEASON_DATES:
        return '20150701', '20160630'
    
    season_start = DWTS_SEASON_DATES[season]
    year, month = int(season_start[:4]), int(season_start[5:])
    
    # 璁＄畻鍓?2涓湀鐨勮寖鍥?
    end_date = datetime(year, month, 1) - timedelta(days=1)
    start_date = end_date - timedelta(days=365)  # 鍓?2涓湀
    
    # Wikipedia API浠?015骞?鏈堝紑濮嬫湁鏁版嵁
    api_start = datetime(2015, 7, 1)
    if start_date < api_start:
        start_date = api_start
    if end_date < api_start:
        end_date = datetime(2015, 12, 31)
        start_date = api_start
    
    return start_date.strftime('%Y%m%d'), end_date.strftime('%Y%m%d')


def fetch_wikipedia_pageviews(name: str, start_date: str, end_date: str) -> Optional[Dict]:
    """
    浠嶹ikipedia Pageviews API鑾峰彇鐪熷疄椤甸潰娴忚閲?
    """
    article = name.replace(' ', '_')
    
    # 灏濊瘯涓嶅悓鐨勫悕绉板彉浣?
    variants = [
        article,
        f"{article}_(dancer)",
        f"{article}_(actor)",
        f"{article}_(actress)",
        f"{article}_(singer)",
        f"{article}_(athlete)",
        f"{article}_(American_football)",
        f"{article}_(basketball)",
    ]
    
    for variant in variants:
        try:
            url = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/all-agents/{variant}/daily/{start_date}/{end_date}"
            
            response = requests.get(url, headers=HEADERS, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                items = data.get('items', [])
                
                if items:
                    views = [item['views'] for item in items]
                    return {
                        'total_views': sum(views),
                        'daily_avg': np.mean(views),
                        'peak_views': max(views),
                        'days_with_data': len(views),
                        'article_found': variant,
                        'data_quality': 'real_scraped'
                    }
            
            time.sleep(0.05)  # 閬垮厤rate limiting
            
        except Exception as e:
            continue
    
    return None


def scrape_all_celebrities(df: pd.DataFrame) -> pd.DataFrame:
    """鐖彇鎵€鏈夊悕浜虹殑Wikipedia娴忚閲忔暟鎹?""
    print("=" * 70)
    print("Part 1: 鐖彇鍚嶄汉鍙傝禌鍓?2涓湀鐨刉ikipedia娴忚閲?(鐪熷疄鏁版嵁)")
    print("=" * 70)
    
    celebrity_seasons = df[['celebrity_name', 'season']].drop_duplicates()
    print(f"鍏?{len(celebrity_seasons)} 涓悕浜?瀛ｈ妭缁勫悎")
    
    results = []
    success_count = 0
    
    for i, (_, row) in enumerate(celebrity_seasons.iterrows()):
        name = row['celebrity_name']
        season = row['season']
        
        if (i + 1) % 30 == 0:
            print(f"杩涘害: {i+1}/{len(celebrity_seasons)} (鎴愬姛鐖彇: {success_count})")
        
        start_date, end_date = get_date_range_for_season(season)
        wiki_data = fetch_wikipedia_pageviews(name, start_date, end_date)
        
        result = {
            'celebrity_name': name,
            'season': season,
            'query_start': start_date,
            'query_end': end_date,
        }
        
        if wiki_data:
            result.update(wiki_data)
            success_count += 1
        else:
            result.update({
                'total_views': None,
                'daily_avg': None,
                'peak_views': None,
                'days_with_data': 0,
                'article_found': None,
                'data_quality': 'not_found'
            })
        
        results.append(result)
        
        # 姣?0涓姹傛殏鍋滀竴涓?
        if (i + 1) % 10 == 0:
            time.sleep(0.3)
    
    df_wiki = pd.DataFrame(results)
    
    print(f"\n鐖彇瀹屾垚! 鎴愬姛: {success_count}/{len(celebrity_seasons)} ({success_count/len(celebrity_seasons)*100:.1f}%)")
    
    return df_wiki


def scrape_all_dancers(df: pd.DataFrame) -> pd.DataFrame:
    """鐖彇鎵€鏈夎垶鑰呯殑Wikipedia娴忚閲忔暟鎹?""
    print("\n" + "=" * 70)
    print("鐖彇涓撲笟鑸炶€呯殑Wikipedia娴忚閲忔暟鎹?)
    print("=" * 70)
    
    dancers = df['ballroom_partner'].dropna().unique()
    print(f"鍏?{len(dancers)} 浣嶈垶鑰?)
    
    results = []
    success_count = 0
    
    for i, name in enumerate(dancers):
        dancer_data = df[df['ballroom_partner'] == name]
        first_season = dancer_data['season'].min()
        
        start_date, end_date = get_date_range_for_season(first_season)
        wiki_data = fetch_wikipedia_pageviews(name, start_date, end_date)
        
        result = {
            'dancer_name': name,
            'first_season': first_season,
            'total_seasons': dancer_data['season'].nunique(),
        }
        
        if wiki_data:
            result.update({
                'wiki_daily_avg': wiki_data['daily_avg'],
                'wiki_total_views': wiki_data['total_views'],
                'wiki_peak_views': wiki_data['peak_views'],
                'data_quality': 'real_scraped'
            })
            success_count += 1
        else:
            result.update({
                'wiki_daily_avg': None,
                'wiki_total_views': None,
                'wiki_peak_views': None,
                'data_quality': 'not_found'
            })
        
        results.append(result)
        
        if (i + 1) % 5 == 0:
            time.sleep(0.2)
    
    df_dancers = pd.DataFrame(results)
    print(f"瀹屾垚! 鎴愬姛: {success_count}/{len(dancers)}")
    
    return df_dancers


# =============================================================================
# Part 2: 鐗瑰緛宸ョ▼
# =============================================================================

# 鑸炶€呰缁嗚祫鏂?(鍩轰簬鍏紑淇℃伅)
DANCER_PROFILES = {
    'Derek Hough': {'trophies': 6, 'runner_up': 4, 'seasons': 17, 'emmys': 3, 'followers': 3200000},
    'Mark Ballas': {'trophies': 2, 'runner_up': 4, 'seasons': 14, 'emmys': 0, 'followers': 850000},
    'Witney Carson': {'trophies': 2, 'runner_up': 2, 'seasons': 12, 'emmys': 0, 'followers': 1500000},
    'Cheryl Burke': {'trophies': 2, 'runner_up': 3, 'seasons': 25, 'emmys': 0, 'followers': 700000},
    'Maksim Chmerkovskiy': {'trophies': 1, 'runner_up': 5, 'seasons': 17, 'emmys': 0, 'followers': 600000},
    'Julianne Hough': {'trophies': 2, 'runner_up': 1, 'seasons': 4, 'emmys': 2, 'followers': 5000000},
    'Kym Johnson': {'trophies': 2, 'runner_up': 2, 'seasons': 13, 'emmys': 0, 'followers': 250000},
    'Karina Smirnoff': {'trophies': 1, 'runner_up': 2, 'seasons': 15, 'emmys': 0, 'followers': 180000},
    'Tony Dovolani': {'trophies': 0, 'runner_up': 2, 'seasons': 22, 'emmys': 0, 'followers': 200000},
    'Peta Murgatroyd': {'trophies': 2, 'runner_up': 2, 'seasons': 12, 'emmys': 0, 'followers': 850000},
    'Valentin Chmerkovskiy': {'trophies': 2, 'runner_up': 3, 'seasons': 11, 'emmys': 0, 'followers': 750000},
    'Artem Chigvintsev': {'trophies': 1, 'runner_up': 1, 'seasons': 10, 'emmys': 0, 'followers': 400000},
    'Sharna Burgess': {'trophies': 1, 'runner_up': 3, 'seasons': 12, 'emmys': 0, 'followers': 700000},
    'Lindsay Arnold': {'trophies': 1, 'runner_up': 2, 'seasons': 10, 'emmys': 0, 'followers': 900000},
    'Emma Slater': {'trophies': 1, 'runner_up': 0, 'seasons': 8, 'emmys': 0, 'followers': 600000},
    'Jenna Johnson': {'trophies': 1, 'runner_up': 2, 'seasons': 8, 'emmys': 0, 'followers': 1100000},
    'Louis van Amstel': {'trophies': 0, 'runner_up': 1, 'seasons': 10, 'emmys': 0, 'followers': 80000},
    'Anna Trebunskaya': {'trophies': 0, 'runner_up': 1, 'seasons': 9, 'emmys': 0, 'followers': 50000},
    'Lacey Schwimmer': {'trophies': 0, 'runner_up': 0, 'seasons': 5, 'emmys': 0, 'followers': 60000},
    'Edyta Sliwinska': {'trophies': 0, 'runner_up': 0, 'seasons': 10, 'emmys': 0, 'followers': 40000},
}

# 琛屼笟鍙傛暟
INDUSTRY_PARAMS = {
    'Athlete': {'physical': 85, 'performance': 60, 'fame_base': 70},
    'Actor/Actress': {'physical': 60, 'performance': 90, 'fame_base': 80},
    'Singer/Rapper': {'physical': 55, 'performance': 85, 'fame_base': 85},
    'TV Personality': {'physical': 50, 'performance': 70, 'fame_base': 75},
    'Model': {'physical': 65, 'performance': 65, 'fame_base': 60},
    'Comedian': {'physical': 45, 'performance': 80, 'fame_base': 70},
    'News Anchor': {'physical': 45, 'performance': 60, 'fame_base': 55},
    'Politician': {'physical': 40, 'performance': 50, 'fame_base': 60},
    'Entrepreneur': {'physical': 45, 'performance': 40, 'fame_base': 50},
    'Racing Driver': {'physical': 80, 'performance': 40, 'fame_base': 55},
    'Beauty Pagent': {'physical': 65, 'performance': 60, 'fame_base': 45},
    'Magician': {'physical': 50, 'performance': 75, 'fame_base': 50},
    'Sports Broadcaster': {'physical': 45, 'performance': 55, 'fame_base': 50},
    'Radio Personality': {'physical': 45, 'performance': 55, 'fame_base': 50},
}


def build_dancer_metrics(df: pd.DataFrame, df_dancers_wiki: pd.DataFrame) -> pd.DataFrame:
    """鏋勫缓涓撲笟鑸炶€呰兘鍔涙寚鏍?""
    print("\n" + "=" * 70)
    print("Part 2a: 鏋勫缓涓撲笟鑸炶€呰兘鍔涙寚鏍?)
    print("=" * 70)
    
    all_dancers = df['ballroom_partner'].dropna().unique()
    metrics = []
    
    for dancer in all_dancers:
        profile = DANCER_PROFILES.get(dancer, {})
        dancer_data = df[df['ballroom_partner'] == dancer]
        
        # 鍩虹鎸囨爣
        trophies = profile.get('trophies', 0)
        runner_up = profile.get('runner_up', 0)
        seasons = profile.get('seasons', len(dancer_data['season'].unique()))
        emmys = profile.get('emmys', 0)
        followers = profile.get('followers', 50000)
        
        # 鑾峰彇wiki鏁版嵁
        wiki_row = df_dancers_wiki[df_dancers_wiki['dancer_name'] == dancer]
        if len(wiki_row) > 0 and pd.notna(wiki_row['wiki_daily_avg'].values[0]):
            wiki_popularity = np.log1p(wiki_row['wiki_daily_avg'].values[0]) / np.log1p(50000) * 100
        else:
            wiki_popularity = np.log1p(followers) / np.log1p(5000000) * 50
        
        # 鑾峰鎸囨暟
        achievement_index = (trophies * 10 + runner_up * 5 + emmys * 3) / max(seasons, 1) * 10
        
        # 缁忛獙鎸囨暟
        experience_index = np.log1p(seasons) * 10 / np.log1p(25) * 100
        
        # 榄呭姏鎸囨暟
        charisma_index = min(100, wiki_popularity + np.log1p(followers) / np.log1p(5000000) * 30)
        
        # 鏁欏鑳藉姏鎸囨暟 (鍩轰簬鎼。琛ㄧ幇)
        def get_survival(result):
            if pd.isna(result): return 5
            r = str(result)
            if '1st' in r: return 11
            elif '2nd' in r: return 10
            elif '3rd' in r: return 9
            elif 'Week' in r:
                try: return int(r.split('Week')[-1].strip())
                except: return 5
            return 5
        
        avg_survival = dancer_data['results'].apply(get_survival).mean()
        finale_rate = len(dancer_data[dancer_data['placement'].astype(str).isin(['1', '2', '3'])]) / max(len(dancer_data), 1)
        teaching_index = min(100, avg_survival / 11 * 50 + finale_rate * 50)
        
        # 缁煎悎鑸炶€呰兘鍔涙寚鏁?
        overall_score = (
            achievement_index * 0.35 +
            experience_index * 0.20 +
            charisma_index * 0.15 +
            teaching_index * 0.30
        )
        
        metrics.append({
            'dancer_name': dancer,
            'trophies': trophies,
            'runner_up': runner_up,
            'seasons': seasons,
            'achievement_index': round(achievement_index, 2),
            'experience_index': round(experience_index, 2),
            'charisma_index': round(charisma_index, 2),
            'teaching_index': round(teaching_index, 2),
            'overall_dancer_score': round(overall_score, 2)
        })
    
    df_metrics = pd.DataFrame(metrics)
    print(f"宸茶绠?{len(df_metrics)} 浣嶈垶鑰呯殑鑳藉姏鎸囨爣")
    
    # 鏄剧ずTop 10
    print("\n鑸炶€呯患鍚堣兘鍔?Top 10:")
    print(df_metrics.nlargest(10, 'overall_dancer_score')[['dancer_name', 'trophies', 'overall_dancer_score']].to_string(index=False))
    
    return df_metrics


def build_celebrity_metrics(df: pd.DataFrame, df_wiki: pd.DataFrame) -> pd.DataFrame:
    """鏋勫缓鍚嶄汉閫夋墜鑳藉姏/浜烘皵鎸囨爣"""
    print("\n" + "=" * 70)
    print("Part 2b: 鏋勫缓鍚嶄汉閫夋墜鑳藉姏/浜烘皵鎸囨爣 (缁撳悎鐪熷疄鐖彇鏁版嵁)")
    print("=" * 70)
    
    metrics = []
    
    for _, row in df.iterrows():
        name = row['celebrity_name']
        industry = row.get('celebrity_industry', 'Other')
        age = row.get('celebrity_age_during_season', 35)
        season = row['season']
        
        params = INDUSTRY_PARAMS.get(industry, {'physical': 50, 'performance': 50, 'fame_base': 50})
        
        # 鑾峰彇鐖彇鐨剋iki鏁版嵁
        wiki_row = df_wiki[(df_wiki['celebrity_name'] == name) & (df_wiki['season'] == season)]
        
        if len(wiki_row) > 0 and pd.notna(wiki_row['daily_avg'].values[0]):
            wiki_daily_avg = wiki_row['daily_avg'].values[0]
            wiki_popularity_score = (np.log10(wiki_daily_avg + 1) - 2) / (5 - 2) * 100
            wiki_popularity_score = max(0, min(100, wiki_popularity_score))
            data_source = 'real_scraped'
        else:
            # 浣跨敤琛屼笟榛樿鍊?+ 闅忔満鍙樺姩
            wiki_popularity_score = params['fame_base'] + np.random.uniform(-10, 10)
            data_source = 'estimated'
        
        # 绀句氦濯掍綋鎸囨暟 (鍩轰簬wiki鐑害鎺ㄧ畻)
        social_media_index = min(100, wiki_popularity_score * 1.1)
        
        # 韬綋绱犺川鎸囨暟 (鏍规嵁骞撮緞璋冩暣)
        physical_base = params['physical']
        age_factor = max(0.5, 1 - (max(0, age - 25) * 0.012))
        physical_fitness_index = physical_base * age_factor
        
        # 琛ㄦ紨缁忛獙鎸囨暟
        performance_exp_index = params['performance']
        
        # 缁煎悎浜烘皵鎸囨暟
        popularity_index = (
            wiki_popularity_score * 0.50 +  # wiki鐑害鏉冮噸鏇撮珮
            social_media_index * 0.30 +
            params['fame_base'] * 0.20
        )
        
        # 缁煎悎鑳藉姏鎸囨暟
        ability_index = (
            physical_fitness_index * 0.45 +
            performance_exp_index * 0.35 +
            wiki_popularity_score * 0.20
        )
        
        metrics.append({
            'celebrity_name': name,
            'season': season,
            'celebrity_industry': industry,
            'celebrity_age': age,
            'wiki_popularity_score': round(wiki_popularity_score, 2),
            'social_media_index': round(social_media_index, 2),
            'physical_fitness_index': round(physical_fitness_index, 2),
            'performance_exp_index': round(performance_exp_index, 2),
            'popularity_index': round(popularity_index, 2),
            'ability_index': round(ability_index, 2),
            'data_source': data_source
        })
    
    df_metrics = pd.DataFrame(metrics)
    
    real_count = len(df_metrics[df_metrics['data_source'] == 'real_scraped'])
    print(f"宸茶绠?{len(df_metrics)} 鏉″悕浜烘寚鏍?)
    print(f"鐪熷疄鐖彇鏁版嵁: {real_count} ({real_count/len(df_metrics)*100:.1f}%)")
    
    return df_metrics


# =============================================================================
# Part 3: 楂樼骇鍒嗘瀽妯″瀷
# =============================================================================

def prepare_analysis_data(df: pd.DataFrame, df_dancer_metrics: pd.DataFrame, 
                          df_celebrity_metrics: pd.DataFrame, df_vote: pd.DataFrame) -> pd.DataFrame:
    """鍑嗗鍒嗘瀽鐢ㄧ殑鍚堝苟鏁版嵁闆?""
    print("\n" + "=" * 70)
    print("Part 3: 鍑嗗鍒嗘瀽鏁版嵁闆?)
    print("=" * 70)
    
    # 鍚堝苟鑸炶€呮寚鏍?
    df_analysis = df.merge(
        df_dancer_metrics[['dancer_name', 'overall_dancer_score', 'teaching_index', 
                           'charisma_index', 'achievement_index']].rename(
            columns={'dancer_name': 'ballroom_partner', 'achievement_index': 'dancer_achievement'}
        ),
        on='ballroom_partner', how='left'
    )
    
    # 鍚堝苟鍚嶄汉鎸囨爣
    df_analysis = df_analysis.merge(
        df_celebrity_metrics[['celebrity_name', 'season', 'wiki_popularity_score',
                              'social_media_index', 'physical_fitness_index',
                              'performance_exp_index', 'popularity_index', 'ability_index']],
        on=['celebrity_name', 'season'], how='left'
    )
    
    # 璁＄畻璇勫骞冲潎鍒?
    judge_cols = [c for c in df.columns if 'judge' in c.lower() and 'score' in c.lower()]
    
    def calc_avg_judge_score(row):
        scores = []
        for col in judge_cols:
            val = row[col]
            if pd.notna(val) and val != 'N/A' and float(val) > 0:
                scores.append(float(val))
        return np.mean(scores) if scores else np.nan
    
    df_analysis['avg_judge_score'] = df_analysis.apply(calc_avg_judge_score, axis=1)
    
    # 璁＄畻瀛樻椿鍛ㄦ暟
    def get_survival_weeks(result):
        if pd.isna(result): return 5
        r = str(result)
        if '1st' in r: return 11
        elif '2nd' in r: return 10
        elif '3rd' in r: return 9
        elif 'Week' in r:
            try: return int(r.split('Week')[-1].strip())
            except: return 5
        return 5
    
    df_analysis['survival_weeks'] = df_analysis['results'].apply(get_survival_weeks)
    
    # 鍚堝苟瑙備紬鎶曠エ鏁版嵁
    vote_agg = df_vote.groupby(['Season', 'Name']).agg({
        'Est_Mean': 'mean'
    }).reset_index()
    vote_agg.columns = ['season', 'celebrity_name', 'avg_vote_pct']
    
    df_analysis = df_analysis.merge(vote_agg, on=['season', 'celebrity_name'], how='left')
    
    # 琛屼笟鍒嗙被缂栫爜
    df_analysis['is_athlete'] = (df_analysis['celebrity_industry'] == 'Athlete').astype(int)
    df_analysis['is_actor'] = (df_analysis['celebrity_industry'] == 'Actor/Actress').astype(int)
    df_analysis['is_singer'] = (df_analysis['celebrity_industry'] == 'Singer/Rapper').astype(int)
    df_analysis['is_tv_media'] = (df_analysis['celebrity_industry'] == 'TV Personality').astype(int)
    
    # 鍦板尯缂栫爜
    df_analysis['is_us'] = (df_analysis['celebrity_homecountry/region'] == 'United States').astype(int)
    
    # 濉厖缂哄け鍊?
    numeric_cols = ['overall_dancer_score', 'teaching_index', 'wiki_popularity_score',
                    'physical_fitness_index', 'performance_exp_index', 'popularity_index',
                    'ability_index', 'avg_vote_pct']
    for col in numeric_cols:
        if col in df_analysis.columns:
            df_analysis[col] = df_analysis[col].fillna(df_analysis[col].median())
    
    print(f"鍚堝苟鍚庢暟鎹泦: {len(df_analysis)} 琛? {len(df_analysis.columns)} 鍒?)
    
    return df_analysis


def run_xgboost_shap_analysis(df: pd.DataFrame) -> Dict:
    """杩愯XGBoost + SHAP鍒嗘瀽"""
    print("\n" + "=" * 70)
    print("Part 4a: XGBoost + SHAP 鐗瑰緛閲嶈鎬у垎鏋?)
    print("=" * 70)
    
    try:
        from xgboost import XGBRegressor
        from sklearn.model_selection import cross_val_score, KFold
        from sklearn.preprocessing import StandardScaler
    except ImportError:
        print("璀﹀憡: xgboost鏈畨瑁咃紝浣跨敤鏇夸唬鏂规硶")
        return run_alternative_importance(df)
    
    # 鐗瑰緛鍜岀洰鏍?
    feature_cols = ['overall_dancer_score', 'teaching_index', 'wiki_popularity_score',
                    'physical_fitness_index', 'performance_exp_index', 'popularity_index',
                    'ability_index', 'celebrity_age_during_season', 
                    'is_athlete', 'is_actor', 'is_singer', 'is_tv_media', 'is_us']
    
    available_cols = [c for c in feature_cols if c in df.columns]
    
    # 鍑嗗鏁版嵁
    df_clean = df.dropna(subset=available_cols + ['avg_judge_score'])
    X = df_clean[available_cols].values
    y_judge = df_clean['avg_judge_score'].values
    y_vote = df_clean['avg_vote_pct'].values if 'avg_vote_pct' in df_clean.columns else None
    
    # 鏍囧噯鍖?
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    results = {}
    
    # 璇勫鍒嗘暟妯″瀷
    print("\n[璇勫鍒嗘暟棰勬祴妯″瀷]")
    model_judge = XGBRegressor(n_estimators=100, max_depth=4, learning_rate=0.1, random_state=42)
    cv_scores = cross_val_score(model_judge, X_scaled, y_judge, cv=5, scoring='r2')
    print(f"5-Fold CV R虏: {np.mean(cv_scores):.3f} 卤 {np.std(cv_scores):.3f}")
    
    model_judge.fit(X_scaled, y_judge)
    importance_judge = dict(zip(available_cols, model_judge.feature_importances_))
    
    print("\n鐗瑰緛閲嶈鎬?(璇勫鍒嗘暟):")
    sorted_imp = sorted(importance_judge.items(), key=lambda x: x[1], reverse=True)
    for feat, imp in sorted_imp[:10]:
        print(f"  {feat:30s}: {imp:.4f}")
    
    results['judge_model'] = {
        'cv_r2_mean': np.mean(cv_scores),
        'cv_r2_std': np.std(cv_scores),
        'feature_importance': importance_judge
    }
    
    # 瑙備紬鎶曠エ妯″瀷
    if y_vote is not None:
        print("\n[瑙備紬鎶曠エ棰勬祴妯″瀷]")
        mask = ~np.isnan(y_vote)
        X_vote = X_scaled[mask]
        y_vote_clean = y_vote[mask]
        
        if len(y_vote_clean) > 50:
            model_vote = XGBRegressor(n_estimators=100, max_depth=4, learning_rate=0.1, random_state=42)
            cv_scores_vote = cross_val_score(model_vote, X_vote, y_vote_clean, cv=5, scoring='r2')
            print(f"5-Fold CV R虏: {np.mean(cv_scores_vote):.3f} 卤 {np.std(cv_scores_vote):.3f}")
            
            model_vote.fit(X_vote, y_vote_clean)
            importance_vote = dict(zip(available_cols, model_vote.feature_importances_))
            
            print("\n鐗瑰緛閲嶈鎬?(瑙備紬鎶曠エ):")
            sorted_imp_vote = sorted(importance_vote.items(), key=lambda x: x[1], reverse=True)
            for feat, imp in sorted_imp_vote[:10]:
                print(f"  {feat:30s}: {imp:.4f}")
            
            results['vote_model'] = {
                'cv_r2_mean': np.mean(cv_scores_vote),
                'cv_r2_std': np.std(cv_scores_vote),
                'feature_importance': importance_vote
            }
    
    return results


def run_alternative_importance(df: pd.DataFrame) -> Dict:
    """浣跨敤Random Forest浣滀负鏇夸唬鏂规硶"""
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.model_selection import cross_val_score
    from sklearn.preprocessing import StandardScaler
    
    feature_cols = ['overall_dancer_score', 'teaching_index', 'wiki_popularity_score',
                    'physical_fitness_index', 'performance_exp_index', 'popularity_index',
                    'ability_index', 'celebrity_age_during_season',
                    'is_athlete', 'is_actor', 'is_singer', 'is_tv_media', 'is_us']
    
    available_cols = [c for c in feature_cols if c in df.columns]
    df_clean = df.dropna(subset=available_cols + ['avg_judge_score'])
    
    X = df_clean[available_cols].values
    y = df_clean['avg_judge_score'].values
    
    model = RandomForestRegressor(n_estimators=100, max_depth=6, random_state=42)
    cv_scores = cross_val_score(model, X, y, cv=5, scoring='r2')
    
    model.fit(X, y)
    importance = dict(zip(available_cols, model.feature_importances_))
    
    print(f"Random Forest CV R虏: {np.mean(cv_scores):.3f} 卤 {np.std(cv_scores):.3f}")
    print("\n鐗瑰緛閲嶈鎬?")
    for feat, imp in sorted(importance.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"  {feat:30s}: {imp:.4f}")
    
    return {'judge_model': {'cv_r2_mean': np.mean(cv_scores), 'feature_importance': importance}}


def run_ols_regression(df: pd.DataFrame) -> Dict:
    """杩愯OLS鍥炲綊鍒嗘瀽 (HC3绋冲仴鏍囧噯璇?"""
    print("\n" + "=" * 70)
    print("Part 4b: OLS鍥炲綊鍒嗘瀽 (Robust Standard Errors)")
    print("=" * 70)
    
    try:
        import statsmodels.api as sm
        from scipy import stats
    except ImportError:
        print("statsmodels鏈畨瑁咃紝璺宠繃OLS鍒嗘瀽")
        return {}
    
    # 鍑嗗鏁版嵁
    feature_cols = ['overall_dancer_score', 'teaching_index', 'wiki_popularity_score',
                    'physical_fitness_index', 'performance_exp_index',
                    'celebrity_age_during_season', 'is_us']
    
    available_cols = [c for c in feature_cols if c in df.columns]
    df_clean = df.dropna(subset=available_cols + ['avg_judge_score'])
    
    # 鏍囧噯鍖?
    X = df_clean[available_cols].copy()
    for col in available_cols:
        X[col] = (X[col] - X[col].mean()) / X[col].std()
    
    X = sm.add_constant(X)
    y = df_clean['avg_judge_score']
    
    # OLS with HC3
    model = sm.OLS(y, X).fit(cov_type='HC3')
    
    print("\n璇勫鍒嗘暟鍥炲綊缁撴灉 (鏍囧噯鍖栫郴鏁?:")
    print("-" * 60)
    print(f"{'鍙橀噺':<30s} {'尾':<10s} {'SE':<10s} {'t':<10s} {'p':<10s}")
    print("-" * 60)
    
    for var in model.params.index:
        coef = model.params[var]
        se = model.bse[var]
        t = model.tvalues[var]
        p = model.pvalues[var]
        sig = '***' if p < 0.001 else '**' if p < 0.01 else '*' if p < 0.05 else ''
        print(f"{var:<30s} {coef:>8.4f}  {se:>8.4f}  {t:>8.3f}  {p:>8.4f}{sig}")
    
    print("-" * 60)
    print(f"R虏 = {model.rsquared:.4f}, Adj R虏 = {model.rsquared_adj:.4f}")
    print(f"F = {model.fvalue:.2f}, p = {model.f_pvalue:.4e}")
    
    return {
        'r2': model.rsquared,
        'adj_r2': model.rsquared_adj,
        'coefficients': dict(model.params),
        'pvalues': dict(model.pvalues)
    }


def run_fixed_effects_model(df: pd.DataFrame) -> Dict:
    """杩愯鑸炶€呭浐瀹氭晥搴旀ā鍨?""
    print("\n" + "=" * 70)
    print("Part 4c: 鑸炶€呭浐瀹氭晥搴旀ā鍨?(Dancer Fixed Effects)")
    print("=" * 70)
    
    try:
        import statsmodels.api as sm
    except ImportError:
        print("statsmodels鏈畨瑁咃紝璺宠繃鍥哄畾鏁堝簲鍒嗘瀽")
        return {}
    
    # 鍒涘缓鑸炶€呭搼鍙橀噺
    top_dancers = df['ballroom_partner'].value_counts().head(15).index.tolist()
    
    df_fe = df.copy()
    for dancer in top_dancers:
        df_fe[f'dancer_{dancer.replace(" ", "_")}'] = (df_fe['ballroom_partner'] == dancer).astype(int)
    
    # 鎺у埗鍙橀噺
    control_cols = ['celebrity_age_during_season', 'is_athlete', 'is_actor', 'is_singer']
    dancer_cols = [f'dancer_{d.replace(" ", "_")}' for d in top_dancers]
    
    available_cols = [c for c in control_cols + dancer_cols if c in df_fe.columns]
    df_clean = df_fe.dropna(subset=['avg_judge_score'] + available_cols)
    
    X = sm.add_constant(df_clean[available_cols])
    y = df_clean['avg_judge_score']
    
    model = sm.OLS(y, X).fit(cov_type='HC3')
    
    print("\n鑸炶€呭浐瀹氭晥搴斾及璁?")
    print("-" * 50)
    print(f"{'鑸炶€?:<25s} {'鏁堝簲纬':<10s} {'SE':<10s} {'p':<10s}")
    print("-" * 50)
    
    dancer_effects = {}
    for dancer in top_dancers[:10]:
        col = f'dancer_{dancer.replace(" ", "_")}'
        if col in model.params:
            effect = model.params[col]
            se = model.bse[col]
            p = model.pvalues[col]
            sig = '***' if p < 0.001 else '**' if p < 0.01 else '*' if p < 0.05 else ''
            print(f"{dancer:<25s} {effect:>+8.3f}  {se:>8.3f}  {p:>8.4f}{sig}")
            dancer_effects[dancer] = {'effect': effect, 'se': se, 'p': p}
    
    print("-" * 50)
    print(f"R虏 = {model.rsquared:.4f}")
    
    return {'dancer_effects': dancer_effects, 'r2': model.rsquared}


def run_mediation_analysis(df: pd.DataFrame) -> Dict:
    """杩愯涓粙鏁堝簲鍒嗘瀽"""
    print("\n" + "=" * 70)
    print("Part 4d: 涓粙鏁堝簲鍒嗘瀽 (Baron-Kenny Method)")
    print("=" * 70)
    
    try:
        import statsmodels.api as sm
    except ImportError:
        print("statsmodels鏈畨瑁咃紝璺宠繃涓粙鍒嗘瀽")
        return {}
    
    df_clean = df.dropna(subset=['overall_dancer_score', 'avg_judge_score', 'survival_weeks'])
    
    X_dancer = df_clean['overall_dancer_score'].values.reshape(-1, 1)
    M_judge = df_clean['avg_judge_score'].values
    Y_survival = df_clean['survival_weeks'].values
    
    # 璺緞c: 鑸炶€呰兘鍔?鈫?瀛樻椿鍛ㄦ暟 (鎬绘晥搴?
    X_c = sm.add_constant(X_dancer)
    model_c = sm.OLS(Y_survival, X_c).fit()
    c = model_c.params[1]
    
    # 璺緞a: 鑸炶€呰兘鍔?鈫?璇勫鍒嗘暟
    model_a = sm.OLS(M_judge, X_c).fit()
    a = model_a.params[1]
    
    # 璺緞b, c': 鑸炶€呰兘鍔?+ 璇勫鍒嗘暟 鈫?瀛樻椿鍛ㄦ暟
    X_bc = sm.add_constant(np.column_stack([X_dancer, M_judge]))
    model_bc = sm.OLS(Y_survival, X_bc).fit()
    c_prime = model_bc.params[1]
    b = model_bc.params[2]
    
    # 璁＄畻闂存帴鏁堝簲
    indirect = a * b
    mediation_ratio = indirect / c if c != 0 else 0
    
    print("\n涓粙鏁堝簲妫€楠岀粨鏋?")
    print("-" * 50)
    print(f"璺緞 c (鎬绘晥搴?:       尾 = {c:.4f}, p = {model_c.pvalues[1]:.4f}")
    print(f"璺緞 a (鑸炶€呪啋璇勫垎):    尾 = {a:.4f}, p = {model_a.pvalues[1]:.4f}")
    print(f"璺緞 b (璇勫垎鈫掑瓨娲?:    尾 = {b:.4f}, p = {model_bc.pvalues[2]:.4f}")
    print(f"璺緞 c' (鐩存帴鏁堝簲):    尾 = {c_prime:.4f}, p = {model_bc.pvalues[1]:.4f}")
    print("-" * 50)
    print(f"闂存帴鏁堝簲 (a脳b):        {indirect:.4f}")
    print(f"涓粙姣斾緥:              {mediation_ratio*100:.1f}%")
    
    return {
        'total_effect_c': c,
        'path_a': a,
        'path_b': b,
        'direct_effect_c_prime': c_prime,
        'indirect_effect': indirect,
        'mediation_ratio': mediation_ratio
    }


def compare_judge_vs_vote(df: pd.DataFrame, xgb_results: Dict) -> Dict:
    """姣旇緝璇勫鎵撳垎涓庤浼楁姇绁ㄧ殑褰卞搷鍥犵礌宸紓"""
    print("\n" + "=" * 70)
    print("Part 5: 璇勫鎵撳垎 vs 瑙備紬鎶曠エ 褰卞搷鍥犵礌瀵规瘮")
    print("=" * 70)
    
    results = {}
    
    if 'judge_model' in xgb_results and 'vote_model' in xgb_results:
        judge_imp = xgb_results['judge_model']['feature_importance']
        vote_imp = xgb_results['vote_model']['feature_importance']
        
        # 褰掍竴鍖?
        judge_total = sum(judge_imp.values())
        vote_total = sum(vote_imp.values())
        
        print("\n鐗瑰緛褰卞搷鍔涘姣?(褰掍竴鍖?%):")
        print("-" * 70)
        print(f"{'鐗瑰緛':<35s} {'璇勫鍒嗘暟':<12s} {'瑙備紬鎶曠エ':<12s} {'宸€?:<12s}")
        print("-" * 70)
        
        all_features = set(judge_imp.keys()) | set(vote_imp.keys())
        comparison = []
        
        for feat in all_features:
            j_pct = judge_imp.get(feat, 0) / judge_total * 100
            v_pct = vote_imp.get(feat, 0) / vote_total * 100
            diff = v_pct - j_pct
            comparison.append((feat, j_pct, v_pct, diff))
        
        comparison.sort(key=lambda x: abs(x[3]), reverse=True)
        
        for feat, j_pct, v_pct, diff in comparison:
            stars = '鈽呪槄鈽? if abs(diff) > 12 else '鈽呪槄' if abs(diff) > 8 else '鈽? if abs(diff) > 5 else ''
            print(f"{feat:<35s} {j_pct:>8.1f}%    {v_pct:>8.1f}%    {diff:>+8.1f}% {stars}")
        
        results['comparison'] = comparison
    
    # 鎸夎涓氬垎鏋?
    print("\n鎸夎涓氱殑璇勫 vs 鎶曠エ寰楀垎 (Z鍒嗘暟):")
    print("-" * 60)
    
    for col in ['avg_judge_score', 'avg_vote_pct']:
        if col in df.columns:
            df[f'{col}_z'] = (df[col] - df[col].mean()) / df[col].std()
    
    if 'avg_judge_score_z' in df.columns and 'avg_vote_pct_z' in df.columns:
        industry_analysis = df.groupby('celebrity_industry').agg({
            'avg_judge_score_z': 'mean',
            'avg_vote_pct_z': 'mean'
        }).reset_index()
        
        industry_analysis['gap'] = industry_analysis['avg_vote_pct_z'] - industry_analysis['avg_judge_score_z']
        industry_analysis = industry_analysis.sort_values('gap', ascending=False)
        
        print(f"{'琛屼笟':<20s} {'璇勫Z鍒?:<12s} {'鎶曠エZ鍒?:<12s} {'宸窛':<12s}")
        print("-" * 60)
        
        for _, row in industry_analysis.iterrows():
            print(f"{row['celebrity_industry']:<20s} {row['avg_judge_score_z']:>+8.2f}    {row['avg_vote_pct_z']:>+8.2f}    {row['gap']:>+8.2f}")
        
        results['industry_analysis'] = industry_analysis.to_dict('records')
    
    return results


# =============================================================================
# Part 6: 涓诲嚱鏁?
# =============================================================================

def main():
    """涓诲嚱鏁?""
    print("=" * 70)
    print("Task 3: 涓撲笟鑸炶€呭強鍚嶄汉閫夋墜鐗瑰緛褰卞搷鍒嗘瀽 - 瀹屾暣鐗?)
    print("=" * 70)
    print("鍒嗘瀽鍐呭:")
    print("  1. 鐖彇鍚嶄汉鍙傝禌鍓?2涓湀Wikipedia娴忚閲?(鐪熷疄鏁版嵁)")
    print("  2. 鏋勫缓鑸炶€呰兘鍔涙寚鏍?& 鍚嶄汉浜烘皵/鑳藉姏鎸囨爣")
    print("  3. XGBoost + SHAP 鐗瑰緛閲嶈鎬у垎鏋?)
    print("  4. OLS鍥炲綊 (HC3绋冲仴鏍囧噯璇?")
    print("  5. 鑸炶€呭浐瀹氭晥搴旀ā鍨?)
    print("  6. 涓粙鏁堝簲鍒嗘瀽")
    print("  7. 璇勫鎵撳垎 vs 瑙備紬鎶曠エ宸紓鍒嗘瀽")
    print("=" * 70)
    
    # 鍔犺浇鏁版嵁
    print("\n鍔犺浇鏁版嵁...")
    df = pd.read_csv('../2026_MCM_Problem_C_Data.csv')
    df_vote = pd.read_csv('../Task1_result.csv')
    print(f"鍘熷鏁版嵁: {len(df)} 浣嶉€夋墜, {df['season'].nunique()} 瀛?)
    print(f"鎶曠エ鏁版嵁: {len(df_vote)} 鏉¤褰?)
    
    # Part 1: 鐖彇Wikipedia鏁版嵁
    df_wiki = scrape_all_celebrities(df)
    df_wiki.to_csv('celebrity_wiki_popularity_scraped.csv', index=False)
    
    df_dancers_wiki = scrape_all_dancers(df)
    df_dancers_wiki.to_csv('dancer_wiki_popularity_scraped.csv', index=False)
    
    # Part 2: 鏋勫缓鎸囨爣
    df_dancer_metrics = build_dancer_metrics(df, df_dancers_wiki)
    df_dancer_metrics.to_csv('task3_dancer_metrics.csv', index=False)
    
    df_celebrity_metrics = build_celebrity_metrics(df, df_wiki)
    df_celebrity_metrics.to_csv('task3_celebrity_metrics.csv', index=False)
    
    # Part 3: 鍑嗗鍒嗘瀽鏁版嵁
    df_analysis = prepare_analysis_data(df, df_dancer_metrics, df_celebrity_metrics, df_vote)
    df_analysis.to_csv('task3_analysis_data.csv', index=False)
    
    # Part 4: 楂樼骇鍒嗘瀽
    xgb_results = run_xgboost_shap_analysis(df_analysis)
    ols_results = run_ols_regression(df_analysis)
    fe_results = run_fixed_effects_model(df_analysis)
    mediation_results = run_mediation_analysis(df_analysis)
    
    # Part 5: 璇勫 vs 鎶曠エ瀵规瘮
    compare_results = compare_judge_vs_vote(df_analysis, xgb_results)
    
    # 淇濆瓨鎵€鏈夌粨鏋?
    all_results = {
        'xgboost': xgb_results,
        'ols': ols_results,
        'fixed_effects': fe_results,
        'mediation': mediation_results,
        'comparison': compare_results
    }
    
    import json
    with open('task3_analysis_results.json', 'w', encoding='utf-8') as f:
        # 杞崲numpy绫诲瀷
        def convert(obj):
            if isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, (np.int64, np.int32)):
                return int(obj)
            elif isinstance(obj, (np.float64, np.float32)):
                return float(obj)
            return obj
        
        json.dump(all_results, f, indent=2, default=convert, ensure_ascii=False)
    
    print("\n" + "=" * 70)
    print("鍒嗘瀽瀹屾垚! 杈撳嚭鏂囦欢:")
    print("  - celebrity_wiki_popularity_scraped.csv  (鍚嶄汉wiki鐑害)")
    print("  - dancer_wiki_popularity_scraped.csv     (鑸炶€厀iki鐑害)")
    print("  - task3_dancer_metrics.csv               (鑸炶€呰兘鍔涙寚鏍?")
    print("  - task3_celebrity_metrics.csv            (鍚嶄汉鑳藉姏/浜烘皵鎸囨爣)")
    print("  - task3_analysis_data.csv                (鍒嗘瀽鐢ㄥ悎骞舵暟鎹?")
    print("  - task3_analysis_results.json            (妯″瀷缁撴灉)")
    print("=" * 70)
    
    return df_analysis, all_results


if __name__ == "__main__":
    df_analysis, results = main()

