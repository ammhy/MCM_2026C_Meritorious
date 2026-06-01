"""
Task 3: 鐖彇閫夋墜鍙傝禌鍓嶇殑鍘嗗彶鐑害鏁版嵁
====================================
浣跨敤Wikipedia Pageviews API鑾峰彇閫夋墜鍦ㄥ弬璧涘鑺備箣鍓嶇殑椤甸潰娴忚閲?
浣滀负褰撴椂鐪熷疄鍚嶄汉鏁堝簲鐨勬寚鏍?
"""

import pandas as pd
import numpy as np
import requests
import time
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple, List
import warnings
warnings.filterwarnings('ignore')

# Wikipedia API璇锋眰澶?
HEADERS = {
    'User-Agent': 'DWTS-Research/1.0 (Academic Research Project; Contact: replace-with-your-contact)',
    'Accept': 'application/json',
}

# DWTS姣忓鎾嚭鏃堕棿 (澶ц嚧寮€濮嬫湀浠?
DWTS_SEASON_DATES = {
    1: '2005-06', 2: '2006-01', 3: '2006-09', 4: '2007-03', 5: '2007-09',
    6: '2008-03', 7: '2008-09', 8: '2009-03', 9: '2009-09', 10: '2010-03',
    11: '2010-09', 12: '2011-03', 13: '2011-09', 14: '2012-03', 15: '2012-09',
    16: '2013-03', 17: '2013-09', 18: '2014-03', 19: '2014-09', 20: '2015-03',
    21: '2015-09', 22: '2016-03', 23: '2016-09', 24: '2017-03', 25: '2017-09',
    26: '2018-03', 27: '2018-09', 28: '2019-03', 29: '2019-09', 30: '2020-09',
    31: '2022-09', 32: '2023-09', 33: '2024-09'
}


def get_season_date_range(season: int) -> Tuple[str, str]:
    """
    鑾峰彇璇ュ鑺傚紑濮嬪墠6涓湀鐨勬椂闂磋寖鍥寸敤浜庢煡璇㈢儹搴?
    杩斿洖: (start_date, end_date) 鏍煎紡YYYYMMDD
    """
    if season not in DWTS_SEASON_DATES:
        # 榛樿浣跨敤2015骞寸殑鏁版嵁
        return '20150101', '20150601'
    
    season_start = DWTS_SEASON_DATES[season]
    year, month = int(season_start[:4]), int(season_start[5:])
    
    # 璁＄畻寮€濮嬪墠6涓湀
    end_date = datetime(year, month, 1) - timedelta(days=1)
    start_date = end_date - timedelta(days=180)  # 鍓?涓湀
    
    # Wikipedia pageviews API 浠?015骞?鏈堝紑濮嬫湁鏁版嵁
    if start_date < datetime(2015, 7, 1):
        start_date = datetime(2015, 7, 1)
        end_date = datetime(2015, 12, 31)
    
    return start_date.strftime('%Y%m%d'), end_date.strftime('%Y%m%d')


def get_wikipedia_pageviews(name: str, start_date: str, end_date: str) -> Optional[Dict]:
    """
    浠嶹ikipedia Pageviews API鑾峰彇椤甸潰娴忚閲?
    API鏂囨。: https://wikimedia.org/api/rest_v1/
    
    杩斿洖: {'total_views': int, 'daily_avg': float, 'peak_views': int}
    """
    # 灏嗗悕瀛楄浆鎹负Wikipedia椤甸潰鍚嶇О鏍煎紡
    article = name.replace(' ', '_')
    
    # 灏濊瘯涓嶅悓鐨勫悕绉板彉浣?
    variants = [
        article,
        f"{article}_(dancer)",
        f"{article}_(actor)",
        f"{article}_(singer)",
        f"{article}_(athlete)",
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
                        'article_found': variant
                    }
            
            # 绋嶅井绛夊緟閬垮厤rate limiting
            time.sleep(0.1)
            
        except Exception as e:
            continue
    
    return None


def get_google_trends_proxy(name: str) -> Optional[float]:
    """
    鐢变簬Google Trends API闇€瑕佽璇侊紝杩欓噷浣跨敤Wikipedia娴忚閲忎綔涓虹儹搴︿唬鐞?
    Wikipedia娴忚閲忓拰Google鎼滅储鐑害楂樺害鐩稿叧
    """
    # 杩欎釜鍑芥暟鍙互鍦ㄦ湭鏉ユ墿灞曚负鐪熷疄鐨凣oogle Trends鏁版嵁
    return None


class HistoricalPopularityScraper:
    """鍘嗗彶鐑害鐖彇鍣?""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.results = []
        self.dancer_results = []
        
    def scrape_celebrity_historical_popularity(self) -> pd.DataFrame:
        """鐖彇鎵€鏈夊悕浜哄湪鍙傝禌鍓嶇殑鍘嗗彶鐑害"""
        print("=" * 70)
        print("鐖彇鍚嶄汉鍘嗗彶鐑害鏁版嵁 (Wikipedia Pageviews)")
        print("=" * 70)
        
        # 鑾峰彇鍞竴鐨勫悕浜?瀛ｈ妭缁勫悎
        celebrity_seasons = self.df[['celebrity_name', 'season']].drop_duplicates()
        print(f"鍏?{len(celebrity_seasons)} 涓悕浜?瀛ｈ妭缁勫悎\n")
        
        success_count = 0
        
        for i, (_, row) in enumerate(celebrity_seasons.iterrows()):
            name = row['celebrity_name']
            season = row['season']
            
            if i % 50 == 0:
                print(f"杩涘害: {i}/{len(celebrity_seasons)} (鎴愬姛: {success_count})")
            
            # 鑾峰彇璇ュ鑺傚墠6涓湀鐨勬椂闂磋寖鍥?
            start_date, end_date = get_season_date_range(season)
            
            # 鑾峰彇Wikipedia娴忚閲?
            wiki_data = get_wikipedia_pageviews(name, start_date, end_date)
            
            result = {
                'celebrity_name': name,
                'season': season,
                'query_start': start_date,
                'query_end': end_date,
            }
            
            if wiki_data:
                result.update({
                    'wiki_total_views': wiki_data['total_views'],
                    'wiki_daily_avg': wiki_data['daily_avg'],
                    'wiki_peak_views': wiki_data['peak_views'],
                    'wiki_article': wiki_data['article_found'],
                    'data_quality': 'real'
                })
                success_count += 1
            else:
                result.update({
                    'wiki_total_views': None,
                    'wiki_daily_avg': None,
                    'wiki_peak_views': None,
                    'wiki_article': None,
                    'data_quality': 'not_found'
                })
            
            self.results.append(result)
            
            # 閬垮厤璇锋眰杩囧揩
            if i % 10 == 0:
                time.sleep(0.5)
        
        df_results = pd.DataFrame(self.results)
        
        print(f"\n瀹屾垚! 鎴愬姛鑾峰彇: {success_count}/{len(celebrity_seasons)}")
        print(f"鎴愬姛鐜? {success_count/len(celebrity_seasons)*100:.1f}%")
        
        return df_results
    
    def scrape_dancer_historical_data(self) -> pd.DataFrame:
        """鐖彇涓撲笟鑸炶€呯殑鍘嗗彶鏁版嵁"""
        print("\n" + "=" * 70)
        print("鐖彇涓撲笟鑸炶€呭巻鍙茬儹搴︽暟鎹?)
        print("=" * 70)
        
        dancers = self.df['ballroom_partner'].dropna().unique()
        print(f"鍏?{len(dancers)} 浣嶈垶鑰匼n")
        
        success_count = 0
        
        for i, name in enumerate(dancers):
            # 瀵规瘡涓垶鑰咃紝鑾峰彇浠栦滑绗竴娆″弬璧涘墠鐨勭儹搴?
            dancer_data = self.df[self.df['ballroom_partner'] == name]
            first_season = dancer_data['season'].min()
            
            start_date, end_date = get_season_date_range(first_season)
            wiki_data = get_wikipedia_pageviews(name, start_date, end_date)
            
            result = {
                'dancer_name': name,
                'first_season': first_season,
                'total_seasons': dancer_data['season'].nunique(),
                'query_start': start_date,
                'query_end': end_date,
            }
            
            if wiki_data:
                result.update({
                    'wiki_total_views': wiki_data['total_views'],
                    'wiki_daily_avg': wiki_data['daily_avg'],
                    'wiki_peak_views': wiki_data['peak_views'],
                    'wiki_article': wiki_data['article_found'],
                    'data_quality': 'real'
                })
                success_count += 1
            else:
                result.update({
                    'wiki_total_views': None,
                    'wiki_daily_avg': None,
                    'wiki_peak_views': None,
                    'wiki_article': None,
                    'data_quality': 'not_found'
                })
            
            self.dancer_results.append(result)
            
            if i % 10 == 0:
                time.sleep(0.3)
        
        df_results = pd.DataFrame(self.dancer_results)
        print(f"瀹屾垚! 鎴愬姛鑾峰彇: {success_count}/{len(dancers)}")
        
        return df_results


def calculate_popularity_score(wiki_daily_avg: float, industry: str = 'Other') -> float:
    """
    鍩轰簬Wikipedia鏃ュ潎娴忚閲忚绠楁爣鍑嗗寲鐑害璇勫垎 (0-100)
    
    鍙傝€冨熀鍑?(2020骞存暟鎹?:
    - 椤剁骇鍚嶄汉 (Kim Kardashian): ~50,000+ 鏃ュ潎
    - 鐭ュ悕鍚嶄汉: ~10,000-50,000 鏃ュ潎
    - 涓瓑鐭ュ悕搴? ~1,000-10,000 鏃ュ潎
    - 杈冧綆鐭ュ悕搴? <1,000 鏃ュ潎
    """
    if pd.isna(wiki_daily_avg) or wiki_daily_avg <= 0:
        # 鍩轰簬琛屼笟鐨勯粯璁や及璁?
        industry_defaults = {
            'Actor/Actress': 35, 'Singer/Rapper': 40, 'Athlete': 30,
            'TV Personality': 25, 'Model': 20, 'Comedian': 25,
            'Social Media Personality': 30, 'Other': 15
        }
        return industry_defaults.get(industry, 15)
    
    # 浣跨敤瀵规暟鍙樻崲灏嗘祻瑙堥噺鏄犲皠鍒?-100鍒?
    # log10(100) = 2, log10(100000) = 5
    score = (np.log10(wiki_daily_avg + 1) - 2) / (5 - 2) * 100
    return max(0, min(100, score))


def main():
    """涓诲嚱鏁?""
    print("=" * 70)
    print("Task 3: 鐖彇鍘嗗彶鐑害鏁版嵁 (鍙傝禌鍓峎ikipedia娴忚閲?")
    print("=" * 70)
    print("鏁版嵁鏉ユ簮: Wikimedia Pageviews API")
    print("鏃堕棿鑼冨洿: 姣忎綅閫夋墜鍙傝禌鍓?涓湀鐨勬暟鎹?)
    print("=" * 70)
    
    # 鍔犺浇鍘熷鏁版嵁
    df = pd.read_csv('../2026_MCM_Problem_C_Data.csv')
    print(f"\n鍔犺浇鏁版嵁: {len(df)} 浣嶉€夋墜")
    
    # 鍒涘缓鐖彇鍣?
    scraper = HistoricalPopularityScraper(df)
    
    # 鐖彇鍚嶄汉鍘嗗彶鐑害
    celebrity_hist = scraper.scrape_celebrity_historical_popularity()
    
    # 璁＄畻鐑害璇勫垎
    celebrity_hist['historical_popularity_score'] = celebrity_hist.apply(
        lambda r: calculate_popularity_score(
            r['wiki_daily_avg'],
            df[df['celebrity_name'] == r['celebrity_name']]['celebrity_industry'].iloc[0] 
            if len(df[df['celebrity_name'] == r['celebrity_name']]) > 0 else 'Other'
        ), axis=1
    )
    
    celebrity_hist.to_csv('celebrity_historical_popularity.csv', index=False)
    print("\n宸蹭繚瀛? celebrity_historical_popularity.csv")
    
    # 鐖彇鑸炶€呭巻鍙茬儹搴?
    dancer_hist = scraper.scrape_dancer_historical_data()
    dancer_hist['historical_popularity_score'] = dancer_hist['wiki_daily_avg'].apply(
        lambda x: calculate_popularity_score(x, 'Dancer')
    )
    dancer_hist.to_csv('dancer_historical_popularity.csv', index=False)
    print("宸蹭繚瀛? dancer_historical_popularity.csv")
    
    # 鎵撳嵃缁熻鎽樿
    print("\n" + "=" * 70)
    print("鏁版嵁缁熻鎽樿")
    print("=" * 70)
    
    real_data = celebrity_hist[celebrity_hist['data_quality'] == 'real']
    print(f"\n鍚嶄汉鏁版嵁:")
    print(f"  - 鎬昏褰? {len(celebrity_hist)}")
    print(f"  - 鎴愬姛鑾峰彇Wiki鏁版嵁: {len(real_data)} ({len(real_data)/len(celebrity_hist)*100:.1f}%)")
    print(f"  - 骞冲潎鏃ユ祻瑙堥噺: {real_data['wiki_daily_avg'].mean():,.0f}")
    print(f"  - 鏈€楂樻棩娴忚閲? {real_data['wiki_daily_avg'].max():,.0f}")
    
    print(f"\n鍚嶄汉鐑害Top 15 (鎸夊弬璧涘墠Wikipedia娴忚閲?:")
    top_celebs = real_data.nlargest(15, 'wiki_daily_avg')[
        ['celebrity_name', 'season', 'wiki_daily_avg', 'wiki_total_views', 'historical_popularity_score']
    ]
    print(top_celebs.to_string())
    
    real_dancer = dancer_hist[dancer_hist['data_quality'] == 'real']
    print(f"\n鑸炶€呮暟鎹?")
    print(f"  - 鎬昏褰? {len(dancer_hist)}")
    print(f"  - 鎴愬姛鑾峰彇Wiki鏁版嵁: {len(real_dancer)} ({len(real_dancer)/len(dancer_hist)*100:.1f}%)")
    
    if len(real_dancer) > 0:
        print(f"\n鑸炶€呯儹搴op 10:")
        top_dancers = real_dancer.nlargest(10, 'wiki_daily_avg')[
            ['dancer_name', 'wiki_daily_avg', 'total_seasons', 'historical_popularity_score']
        ]
        print(top_dancers.to_string())
    
    return celebrity_hist, dancer_hist


if __name__ == "__main__":
    celebrity_hist, dancer_hist = main()

