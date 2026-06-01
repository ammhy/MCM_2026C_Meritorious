"""
Step 1: 爬取Wikipedia Pageviews数据
"""
import pandas as pd
import numpy as np
import requests
import time
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

HEADERS = {
    'User-Agent': 'DWTS-MCM-Research/1.0 (Academic Research; MCM 2026)',
    'Accept': 'application/json',
}

DWTS_SEASON_DATES = {
    1: '2005-06', 2: '2006-01', 3: '2006-09', 4: '2007-03', 5: '2007-09',
    6: '2008-03', 7: '2008-09', 8: '2009-03', 9: '2009-09', 10: '2010-03',
    11: '2010-09', 12: '2011-03', 13: '2011-09', 14: '2012-03', 15: '2012-09',
    16: '2013-03', 17: '2013-09', 18: '2014-03', 19: '2014-09', 20: '2015-03',
    21: '2015-09', 22: '2016-03', 23: '2016-09', 24: '2017-03', 25: '2017-09',
    26: '2018-03', 27: '2018-09', 28: '2019-03', 29: '2019-09', 30: '2020-09',
    31: '2022-09', 32: '2023-09', 33: '2024-09'
}

def get_date_range(season):
    if season not in DWTS_SEASON_DATES:
        return '20160101', '20161231'
    season_start = DWTS_SEASON_DATES[season]
    year, month = int(season_start[:4]), int(season_start[5:])
    end_date = datetime(year, month, 1) - timedelta(days=1)
    start_date = end_date - timedelta(days=365)
    api_start = datetime(2015, 7, 1)
    if start_date < api_start:
        start_date = api_start
    if end_date < api_start:
        end_date = datetime(2016, 6, 30)
        start_date = api_start
    return start_date.strftime('%Y%m%d'), end_date.strftime('%Y%m%d')

def fetch_wiki(name, start_date, end_date):
    article = name.replace(' ', '_')
    variants = [article, f"{article}_(dancer)", f"{article}_(actor)", 
                f"{article}_(actress)", f"{article}_(singer)", f"{article}_(athlete)"]
    for variant in variants:
        try:
            url = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/all-agents/{variant}/daily/{start_date}/{end_date}"
            resp = requests.get(url, headers=HEADERS, timeout=10)
            if resp.status_code == 200:
                items = resp.json().get('items', [])
                if items:
                    views = [it['views'] for it in items]
                    return {'total': sum(views), 'daily_avg': np.mean(views), 
                            'peak': max(views), 'article': variant, 'quality': 'real'}
            time.sleep(0.05)
        except:
            pass
    return None

print("Loading data...")
df = pd.read_csv('../2026_MCM_Problem_C_Data.csv')
print(f"Total celebrities: {len(df)}")

# 爬取名人数据
celeb_seasons = df[['celebrity_name', 'season']].drop_duplicates()
print(f"\nScraping {len(celeb_seasons)} celebrity-season combinations...")

results = []
success = 0
for i, (_, row) in enumerate(celeb_seasons.iterrows()):
    name, season = row['celebrity_name'], row['season']
    if (i+1) % 20 == 0:
        print(f"  Progress: {i+1}/{len(celeb_seasons)}, success: {success}")
    start, end = get_date_range(season)
    data = fetch_wiki(name, start, end)
    rec = {'celebrity_name': name, 'season': season, 'start': start, 'end': end}
    if data:
        rec.update({'wiki_total': data['total'], 'wiki_daily_avg': data['daily_avg'],
                    'wiki_peak': data['peak'], 'wiki_article': data['article'], 'quality': 'real'})
        success += 1
    else:
        rec.update({'wiki_total': None, 'wiki_daily_avg': None, 'wiki_peak': None, 
                    'wiki_article': None, 'quality': 'not_found'})
    results.append(rec)
    if (i+1) % 10 == 0:
        time.sleep(0.2)

df_wiki = pd.DataFrame(results)
df_wiki.to_csv('celebrity_wiki_scraped.csv', index=False)
print(f"\nCelebrity scraping done! Success: {success}/{len(celeb_seasons)} ({success/len(celeb_seasons)*100:.1f}%)")

# 爬取舞者数据
dancers = df['ballroom_partner'].dropna().unique()
print(f"\nScraping {len(dancers)} dancers...")

dancer_results = []
d_success = 0
for name in dancers:
    first_season = df[df['ballroom_partner']==name]['season'].min()
    start, end = get_date_range(first_season)
    data = fetch_wiki(name, start, end)
    rec = {'dancer_name': name, 'first_season': first_season}
    if data:
        rec.update({'wiki_daily_avg': data['daily_avg'], 'wiki_total': data['total'], 'quality': 'real'})
        d_success += 1
    else:
        rec.update({'wiki_daily_avg': None, 'wiki_total': None, 'quality': 'not_found'})
    dancer_results.append(rec)
    time.sleep(0.1)

df_dancers = pd.DataFrame(dancer_results)
df_dancers.to_csv('dancer_wiki_scraped.csv', index=False)
print(f"Dancer scraping done! Success: {d_success}/{len(dancers)}")

# 显示Top结果
print("\n" + "="*60)
print("Top 15 celebrities by Wikipedia daily views:")
real = df_wiki[df_wiki['quality']=='real'].nlargest(15, 'wiki_daily_avg')
print(real[['celebrity_name', 'season', 'wiki_daily_avg', 'wiki_total']].to_string(index=False))

print("\nTop 10 dancers by Wikipedia daily views:")
real_d = df_dancers[df_dancers['quality']=='real'].nlargest(10, 'wiki_daily_avg')
print(real_d[['dancer_name', 'wiki_daily_avg', 'wiki_total']].to_string(index=False))

print("\nStep 1 Complete! Files saved:")
print("  - celebrity_wiki_scraped.csv")
print("  - dancer_wiki_scraped.csv")
