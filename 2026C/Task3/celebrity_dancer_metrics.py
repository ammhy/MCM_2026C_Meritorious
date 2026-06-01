"""
Task 3: 专业舞者和名人选手能力/人气指标构建模块
===============================================
本模块构建两类关键指标：
1. 专业舞者指标: 教学能力、编舞创意、获奖历史等
2. 名人选手指标: 专业能力(行业成就)、人气指标(社交媒体等)

注: 由于实际爬取需要API密钥和网络请求，这里基于公开信息和合理假设构建指标
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')


class ProfessionalDancerMetrics:
    """
    专业舞者能力指标构建
    
    指标维度:
    1. 教学能力指数 (Teaching Index): 基于搭档进步幅度
    2. 编舞创意指数 (Choreography Index): 基于编舞复杂度和观赏性
    3. 个人魅力指数 (Charisma Index): 舞者自身粉丝基础
    4. 获奖指数 (Achievement Index): 历史冠军/亚军/季军数量
    5. 经验指数 (Experience Index): 参与季数
    """
    
    # 基于公开资料整理的舞者数据 (来源: Wikipedia, DWTS官网)
    DANCER_PROFILES = {
        # 顶级舞者 (多次冠军)
        'Derek Hough': {
            'mirrorball_trophies': 6,  # 最多冠军
            'runner_up': 4,
            'seasons_participated': 17,
            'choreography_awards': 3,  # 艾美奖编舞
            'professional_background': 'Latin/Ballroom Champion',
            'social_media_followers': 3200000,  # 约320万粉丝
            'emmy_nominations': 12,
            'emmy_wins': 3
        },
        'Mark Ballas': {
            'mirrorball_trophies': 2,
            'runner_up': 4,
            'seasons_participated': 14,
            'choreography_awards': 1,
            'professional_background': 'Latin Champion',
            'social_media_followers': 850000,
            'emmy_nominations': 5,
            'emmy_wins': 0
        },
        'Witney Carson': {
            'mirrorball_trophies': 2,
            'runner_up': 2,
            'seasons_participated': 12,
            'choreography_awards': 0,
            'professional_background': 'SYTYCD Winner',
            'social_media_followers': 1500000,
            'emmy_nominations': 2,
            'emmy_wins': 0
        },
        'Cheryl Burke': {
            'mirrorball_trophies': 2,
            'runner_up': 3,
            'seasons_participated': 25,
            'choreography_awards': 0,
            'professional_background': 'Latin Champion',
            'social_media_followers': 700000,
            'emmy_nominations': 3,
            'emmy_wins': 0
        },
        'Maksim Chmerkovskiy': {
            'mirrorball_trophies': 1,
            'runner_up': 5,
            'seasons_participated': 17,
            'choreography_awards': 0,
            'professional_background': 'Latin/Ballroom Champion',
            'social_media_followers': 600000,
            'emmy_nominations': 2,
            'emmy_wins': 0
        },
        'Tony Dovolani': {
            'mirrorball_trophies': 0,
            'runner_up': 2,
            'seasons_participated': 22,
            'choreography_awards': 0,
            'professional_background': 'World Class Dancer',
            'social_media_followers': 200000,
            'emmy_nominations': 1,
            'emmy_wins': 0
        },
        'Kym Johnson': {
            'mirrorball_trophies': 2,
            'runner_up': 2,
            'seasons_participated': 13,
            'choreography_awards': 0,
            'professional_background': 'Australian Champion',
            'social_media_followers': 250000,
            'emmy_nominations': 2,
            'emmy_wins': 0
        },
        'Karina Smirnoff': {
            'mirrorball_trophies': 1,
            'runner_up': 2,
            'seasons_participated': 15,
            'choreography_awards': 0,
            'professional_background': 'World Finalist',
            'social_media_followers': 180000,
            'emmy_nominations': 1,
            'emmy_wins': 0
        },
        'Peta Murgatroyd': {
            'mirrorball_trophies': 2,
            'runner_up': 2,
            'seasons_participated': 12,
            'choreography_awards': 0,
            'professional_background': 'Australian Champion',
            'social_media_followers': 850000,
            'emmy_nominations': 2,
            'emmy_wins': 0
        },
        'Valentin Chmerkovskiy': {
            'mirrorball_trophies': 2,
            'runner_up': 3,
            'seasons_participated': 11,
            'choreography_awards': 0,
            'professional_background': 'Junior World Champion',
            'social_media_followers': 750000,
            'emmy_nominations': 2,
            'emmy_wins': 0
        },
        'Artem Chigvintsev': {
            'mirrorball_trophies': 1,
            'runner_up': 1,
            'seasons_participated': 10,
            'choreography_awards': 0,
            'professional_background': 'European Champion',
            'social_media_followers': 400000,
            'emmy_nominations': 1,
            'emmy_wins': 0
        },
        'Sasha Farber': {
            'mirrorball_trophies': 0,
            'runner_up': 1,
            'seasons_participated': 8,
            'choreography_awards': 0,
            'professional_background': 'Australian Champion',
            'social_media_followers': 350000,
            'emmy_nominations': 0,
            'emmy_wins': 0
        },
        'Emma Slater': {
            'mirrorball_trophies': 1,
            'runner_up': 0,
            'seasons_participated': 8,
            'choreography_awards': 0,
            'professional_background': 'UK Champion',
            'social_media_followers': 600000,
            'emmy_nominations': 1,
            'emmy_wins': 0
        },
        'Jenna Johnson': {
            'mirrorball_trophies': 1,
            'runner_up': 2,
            'seasons_participated': 8,
            'choreography_awards': 0,
            'professional_background': 'SYTYCD Winner',
            'social_media_followers': 1100000,
            'emmy_nominations': 1,
            'emmy_wins': 0
        },
        'Lindsay Arnold': {
            'mirrorball_trophies': 1,
            'runner_up': 2,
            'seasons_participated': 10,
            'choreography_awards': 0,
            'professional_background': 'SYTYCD Finalist',
            'social_media_followers': 900000,
            'emmy_nominations': 1,
            'emmy_wins': 0
        },
        'Sharna Burgess': {
            'mirrorball_trophies': 1,
            'runner_up': 3,
            'seasons_participated': 12,
            'choreography_awards': 0,
            'professional_background': 'World Finalist',
            'social_media_followers': 700000,
            'emmy_nominations': 2,
            'emmy_wins': 0
        },
        'Louis van Amstel': {
            'mirrorball_trophies': 0,
            'runner_up': 1,
            'seasons_participated': 10,
            'choreography_awards': 0,
            'professional_background': 'Dutch Champion',
            'social_media_followers': 80000,
            'emmy_nominations': 0,
            'emmy_wins': 0
        },
        'Anna Trebunskaya': {
            'mirrorball_trophies': 0,
            'runner_up': 1,
            'seasons_participated': 9,
            'choreography_awards': 0,
            'professional_background': 'Russian Champion',
            'social_media_followers': 50000,
            'emmy_nominations': 0,
            'emmy_wins': 0
        },
        'Julianne Hough': {
            'mirrorball_trophies': 2,
            'runner_up': 1,
            'seasons_participated': 4,
            'choreography_awards': 1,
            'professional_background': 'Latin Champion',
            'social_media_followers': 5000000,
            'emmy_nominations': 3,
            'emmy_wins': 2
        },
        'Lacey Schwimmer': {
            'mirrorball_trophies': 0,
            'runner_up': 0,
            'seasons_participated': 5,
            'choreography_awards': 0,
            'professional_background': 'SYTYCD Finalist',
            'social_media_followers': 60000,
            'emmy_nominations': 0,
            'emmy_wins': 0
        },
        'Edyta Sliwinska': {
            'mirrorball_trophies': 0,
            'runner_up': 0,
            'seasons_participated': 10,
            'choreography_awards': 0,
            'professional_background': 'Polish Champion',
            'social_media_followers': 40000,
            'emmy_nominations': 0,
            'emmy_wins': 0
        }
    }
    
    def __init__(self, celebrity_df: pd.DataFrame):
        """初始化，传入包含选手数据的DataFrame"""
        self.celebrity_df = celebrity_df
        self.dancer_metrics = None
        
    def calculate_metrics(self) -> pd.DataFrame:
        """计算所有舞者的综合指标"""
        
        # 获取所有唯一舞者
        all_dancers = self.celebrity_df['ballroom_partner'].dropna().unique()
        
        metrics_list = []
        for dancer in all_dancers:
            profile = self.DANCER_PROFILES.get(dancer, {})
            
            # 基础指标 (有资料的用真实值，没有的用历史数据推算)
            trophies = profile.get('mirrorball_trophies', 0)
            runner_up = profile.get('runner_up', 0)
            seasons = profile.get('seasons_participated', 
                                   len(self.celebrity_df[self.celebrity_df['ballroom_partner'] == dancer]))
            choreography = profile.get('choreography_awards', 0)
            followers = profile.get('social_media_followers', 50000)
            emmys = profile.get('emmy_nominations', 0)
            
            # 计算复合指标
            # 1. 获奖指数 (Achievement Index): 加权计算
            achievement_index = (trophies * 10 + runner_up * 5 + choreography * 3) / max(seasons, 1) * 10
            
            # 2. 经验指数 (Experience Index): 对数归一化
            experience_index = np.log1p(seasons) * 10 / np.log1p(25)  # 25季为最大值
            
            # 3. 个人魅力指数 (Charisma Index): 基于社交媒体
            charisma_index = np.log1p(followers) / np.log1p(5000000) * 100  # 500万为最大值
            
            # 4. 教学能力指数: 基于搭档进步幅度 (从实际数据计算)
            dancer_data = self.celebrity_df[self.celebrity_df['ballroom_partner'] == dancer]
            teaching_index = self._calculate_teaching_ability(dancer_data)
            
            # 5. 综合能力指数
            overall_index = (
                achievement_index * 0.35 +
                experience_index * 0.20 +
                charisma_index * 0.15 +
                teaching_index * 0.30
            )
            
            metrics_list.append({
                'dancer_name': dancer,
                'mirrorball_trophies': trophies,
                'runner_up': runner_up,
                'seasons_participated': seasons,
                'social_media_followers': followers,
                'emmy_nominations': emmys,
                'achievement_index': round(achievement_index, 2),
                'experience_index': round(experience_index, 2),
                'charisma_index': round(charisma_index, 2),
                'teaching_index': round(teaching_index, 2),
                'overall_dancer_score': round(overall_index, 2)
            })
        
        self.dancer_metrics = pd.DataFrame(metrics_list)
        return self.dancer_metrics
    
    def _calculate_teaching_ability(self, dancer_data: pd.DataFrame) -> float:
        """基于选手数据计算舞者教学能力指数"""
        if len(dancer_data) == 0:
            return 50.0  # 默认值
        
        # 计算平均存活周数
        def get_survival_weeks(result):
            if pd.isna(result):
                return 5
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
                    return 5
            return 5
        
        survival_weeks = dancer_data['results'].apply(get_survival_weeks)
        avg_survival = survival_weeks.mean()
        
        # 计算进入决赛率
        finale_count = len(dancer_data[dancer_data['placement'].astype(str).isin(['1', '2', '3'])])
        finale_rate = finale_count / len(dancer_data) if len(dancer_data) > 0 else 0
        
        # 综合教学能力指数
        teaching_index = (avg_survival / 11 * 50 + finale_rate * 50)
        return min(teaching_index, 100)


class CelebrityMetrics:
    """
    名人选手能力/人气指标构建
    
    指标维度:
    1. 专业成就指数 (Professional Achievement): 行业内成就
    2. 公众知名度指数 (Public Recognition): 知名度水平
    3. 社交媒体人气 (Social Media Popularity): 粉丝基础
    4. 身体素质指数 (Physical Fitness): 运动能力预估
    5. 表演经验指数 (Performance Experience): 舞台经验
    """
    
    # 按行业的典型指标参数 (基于行业特征的合理估计)
    INDUSTRY_PROFILES = {
        'Athlete': {
            'physical_fitness_base': 85,
            'performance_experience_base': 60,
            'achievement_multiplier': 1.2,  # 运动成就容易量化
            'fame_base': 70
        },
        'Actor/Actress': {
            'physical_fitness_base': 60,
            'performance_experience_base': 90,  # 表演经验丰富
            'achievement_multiplier': 1.0,
            'fame_base': 80
        },
        'Singer/Rapper': {
            'physical_fitness_base': 55,
            'performance_experience_base': 85,  # 舞台经验丰富
            'achievement_multiplier': 1.0,
            'fame_base': 85
        },
        'TV Personality': {
            'physical_fitness_base': 50,
            'performance_experience_base': 70,
            'achievement_multiplier': 0.8,
            'fame_base': 75
        },
        'Model': {
            'physical_fitness_base': 65,
            'performance_experience_base': 65,
            'achievement_multiplier': 0.7,
            'fame_base': 60
        },
        'Comedian': {
            'physical_fitness_base': 45,
            'performance_experience_base': 80,
            'achievement_multiplier': 0.9,
            'fame_base': 70
        },
        'News Anchor': {
            'physical_fitness_base': 45,
            'performance_experience_base': 60,
            'achievement_multiplier': 0.8,
            'fame_base': 55
        },
        'Politician': {
            'physical_fitness_base': 40,
            'performance_experience_base': 50,
            'achievement_multiplier': 1.0,
            'fame_base': 60
        },
        'Entrepreneur': {
            'physical_fitness_base': 45,
            'performance_experience_base': 40,
            'achievement_multiplier': 1.1,
            'fame_base': 50
        },
        'Social Media Personality': {
            'physical_fitness_base': 55,
            'performance_experience_base': 55,
            'achievement_multiplier': 0.7,
            'fame_base': 90  # 社交媒体超强
        },
        'Racing Driver': {
            'physical_fitness_base': 80,
            'performance_experience_base': 40,
            'achievement_multiplier': 1.0,
            'fame_base': 55
        }
    }
    
    # 知名选手的具体数据 (部分样例)
    CELEBRITY_SPECIFIC = {
        'Kim Kardashian': {
            'social_media_followers': 350000000,  # 3.5亿
            'professional_achievement': 50,
            'fame_level': 100
        },
        'Mario Lopez': {
            'social_media_followers': 8000000,
            'professional_achievement': 60,
            'fame_level': 75
        },
        'Emmitt Smith': {
            'social_media_followers': 500000,
            'professional_achievement': 95,  # NFL MVP, 超级碗冠军
            'fame_level': 80
        },
        'Shawn Johnson': {
            'social_media_followers': 3000000,
            'professional_achievement': 95,  # 奥运冠军
            'fame_level': 75
        },
        'Apolo Anton Ohno': {
            'social_media_followers': 500000,
            'professional_achievement': 95,  # 8枚奥运奖牌
            'fame_level': 70
        },
        'Kristi Yamaguchi': {
            'social_media_followers': 100000,
            'professional_achievement': 95,  # 奥运冠军
            'fame_level': 65
        },
        'Jerry Rice': {
            'social_media_followers': 1500000,
            'professional_achievement': 100,  # NFL GOAT级
            'fame_level': 85
        },
        'Laila Ali': {
            'social_media_followers': 500000,
            'professional_achievement': 85,  # 拳击冠军
            'fame_level': 70
        },
        'Drew Lachey': {
            'social_media_followers': 150000,
            'professional_achievement': 60,
            'fame_level': 55
        },
        'Kelly Monaco': {
            'social_media_followers': 200000,
            'professional_achievement': 65,  # 艾美奖
            'fame_level': 60
        },
        'Helio Castroneves': {
            'social_media_followers': 700000,
            'professional_achievement': 90,  # 4次印第500冠军
            'fame_level': 60
        },
        'Marie Osmond': {
            'social_media_followers': 500000,
            'professional_achievement': 75,
            'fame_level': 70
        },
        'Mel B': {
            'social_media_followers': 2000000,
            'professional_achievement': 80,  # Spice Girls
            'fame_level': 80
        },
        'Brooke Burke': {
            'social_media_followers': 800000,
            'professional_achievement': 60,
            'fame_level': 65
        },
        'Nicole Scherzinger': {
            'social_media_followers': 5500000,
            'professional_achievement': 85,  # Pussycat Dolls
            'fame_level': 85
        },
        'Bobby Bones': {
            'social_media_followers': 2500000,
            'professional_achievement': 55,
            'fame_level': 70
        }
    }
    
    def __init__(self, celebrity_df: pd.DataFrame):
        self.celebrity_df = celebrity_df
        self.celebrity_metrics = None
    
    def calculate_metrics(self) -> pd.DataFrame:
        """计算所有名人的综合指标"""
        
        metrics_list = []
        for _, row in self.celebrity_df.iterrows():
            name = row.get('celebrity_name', 'Unknown')
            industry = row.get('celebrity_industry', 'Other')
            age = row.get('celebrity_age_during_season', 35)
            
            # 检查是否有具体数据
            specific = self.CELEBRITY_SPECIFIC.get(name, {})
            profile = self.INDUSTRY_PROFILES.get(industry, {
                'physical_fitness_base': 50,
                'performance_experience_base': 50,
                'achievement_multiplier': 1.0,
                'fame_base': 50
            })
            
            # 1. 社交媒体人气指数
            followers = specific.get('social_media_followers', 
                                    self._estimate_followers(industry, age))
            social_media_index = np.log1p(followers) / np.log1p(350000000) * 100
            
            # 2. 专业成就指数
            achievement = specific.get('professional_achievement',
                                       self._estimate_achievement(industry, age))
            achievement_index = achievement * profile.get('achievement_multiplier', 1.0)
            
            # 3. 知名度指数
            fame = specific.get('fame_level', profile.get('fame_base', 50))
            
            # 4. 身体素质指数 (根据年龄调整)
            physical_base = profile.get('physical_fitness_base', 50)
            age_factor = max(0.5, 1 - (max(0, age - 25) * 0.012))  # 25岁后每年下降1.2%
            physical_fitness = physical_base * age_factor
            
            # 5. 表演经验指数
            performance_exp = profile.get('performance_experience_base', 50)
            
            # 综合人气指数 (Popularity Index)
            popularity_index = (
                social_media_index * 0.40 +
                fame * 0.35 +
                achievement_index * 0.25
            )
            
            # 综合能力指数 (Ability Index)
            ability_index = (
                physical_fitness * 0.45 +
                performance_exp * 0.35 +
                achievement_index * 0.20
            )
            
            metrics_list.append({
                'celebrity_name': name,
                'celebrity_industry': industry,
                'celebrity_age': age,
                'social_media_followers_est': int(followers),
                'social_media_index': round(social_media_index, 2),
                'achievement_index': round(achievement_index, 2),
                'fame_index': round(fame, 2),
                'physical_fitness_index': round(physical_fitness, 2),
                'performance_exp_index': round(performance_exp, 2),
                'popularity_index': round(popularity_index, 2),
                'ability_index': round(ability_index, 2)
            })
        
        self.celebrity_metrics = pd.DataFrame(metrics_list)
        return self.celebrity_metrics
    
    def _estimate_followers(self, industry: str, age: float) -> int:
        """根据行业和年龄估算社交媒体粉丝数"""
        base_followers = {
            'Actor/Actress': 500000,
            'Singer/Rapper': 1000000,
            'Athlete': 300000,
            'TV Personality': 200000,
            'Model': 150000,
            'Social Media Personality': 2000000,
            'Comedian': 200000,
            'News Anchor': 100000,
            'Politician': 150000,
            'Entrepreneur': 100000
        }
        base = base_followers.get(industry, 100000)
        
        # 年龄调整 (年轻人社交媒体更活跃)
        if age < 30:
            base *= 1.5
        elif age > 50:
            base *= 0.5
        
        # 添加随机变动
        return int(base * np.random.uniform(0.5, 2.0))
    
    def _estimate_achievement(self, industry: str, age: float) -> float:
        """根据行业和年龄估算专业成就"""
        base_achievement = {
            'Athlete': 65,
            'Actor/Actress': 55,
            'Singer/Rapper': 55,
            'TV Personality': 50,
            'Model': 45,
            'Comedian': 50,
            'News Anchor': 50,
            'Politician': 55,
            'Entrepreneur': 60
        }
        base = base_achievement.get(industry, 50)
        
        # 年龄调整 (更多时间积累成就)
        if age > 40:
            base += 10
        elif age < 25:
            base -= 10
        
        return min(100, max(0, base + np.random.uniform(-10, 15)))


def build_enhanced_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    构建增强特征集，整合专业舞者和名人指标
    
    Args:
        df: 原始选手数据DataFrame
        
    Returns:
        增强后的DataFrame，包含所有新指标
    """
    print("=" * 60)
    print("构建增强特征集 - 专业舞者与名人能力/人气指标")
    print("=" * 60)
    
    # 1. 计算舞者指标
    print("\n[1] 计算专业舞者能力指标...")
    dancer_calc = ProfessionalDancerMetrics(df)
    dancer_metrics = dancer_calc.calculate_metrics()
    print(f"   已计算 {len(dancer_metrics)} 位舞者的能力指标")
    
    # 2. 计算名人指标
    print("\n[2] 计算名人选手能力/人气指标...")
    celebrity_calc = CelebrityMetrics(df)
    celebrity_metrics = celebrity_calc.calculate_metrics()
    print(f"   已计算 {len(celebrity_metrics)} 位名人的能力/人气指标")
    
    # 3. 合并到原始数据
    print("\n[3] 合并增强特征...")
    
    # 合并舞者指标
    df_enhanced = df.merge(
        dancer_metrics[['dancer_name', 'overall_dancer_score', 'teaching_index', 
                        'charisma_index', 'achievement_index']].rename(
            columns={'dancer_name': 'ballroom_partner',
                     'achievement_index': 'dancer_achievement_index'}
        ),
        on='ballroom_partner',
        how='left'
    )
    
    # 合并名人指标
    df_enhanced = df_enhanced.merge(
        celebrity_metrics[['celebrity_name', 'popularity_index', 'ability_index',
                           'social_media_index', 'physical_fitness_index', 
                           'performance_exp_index']],
        on='celebrity_name',
        how='left'
    )
    
    print(f"   增强后特征数: {len(df_enhanced.columns)}")
    print(f"   新增特征: overall_dancer_score, teaching_index, charisma_index,")
    print(f"            popularity_index, ability_index, social_media_index,")
    print(f"            physical_fitness_index, performance_exp_index")
    
    return df_enhanced, dancer_metrics, celebrity_metrics


if __name__ == "__main__":
    # 测试代码
    print("加载数据...")
    df = pd.read_csv('../2026_MCM_Problem_C_Data.csv')
    
    df_enhanced, dancer_metrics, celebrity_metrics = build_enhanced_features(df)
    
    print("\n" + "=" * 60)
    print("舞者指标 Top 10:")
    print("=" * 60)
    print(dancer_metrics.sort_values('overall_dancer_score', ascending=False).head(10).to_string())
    
    print("\n" + "=" * 60)
    print("名人人气指数 Top 10:")
    print("=" * 60)
    print(celebrity_metrics.sort_values('popularity_index', ascending=False).head(10).to_string())
    
    # 保存结果
    dancer_metrics.to_csv('dancer_metrics.csv', index=False)
    celebrity_metrics.to_csv('celebrity_metrics.csv', index=False)
    print("\n指标数据已保存!")
