# -*- coding: utf-8 -*-
"""
创建最终版争议散点图 - 高对比度SVG格式
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')

# 高对比度配色
BLACK = '#000000'
BLUE = '#0066CC'      # 深蓝
ORANGE = '#FF6600'    # 亮橙
GREEN = '#009900'     # 深绿
RED = '#CC0000'       # 深红
PINK = '#FF0099'      # 亮粉
CYAN = '#00CCCC'      # 青色
PURPLE = '#6600CC'    # 深紫
GOLD = '#FFD700'      # 金色

plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 13
plt.rcParams['axes.unicode_minus'] = False

# 加载CI结果
ci_df = pd.read_csv('controversy_index_all.csv')

print("生成最终版争议散点图...")

# 定义选手身份类型
def categorize_contestant(name, season):
    political = ['Bristol Palin', 'Tom DeLay', 'Rick Perry', 'Sean Spicer', 'Palin']
    
    sports_keywords = ['Rice', 'Smith', 'Apolo', 'Kristi', 'Jason', 'Laila', 
                      'Floyd', 'Warren', 'Michael', 'Helio', 'Cody', 'David Ross',
                      'Calvin', 'Shawn Johnson', 'Misty', 'Nastia', 'Evan Lysacek',
                      'Hines Ward', 'Donald Driver', 'J.R. Martinez', 'Jacoby Jones',
                      'Charlie White', 'Meryl Davis', 'Antonio Brown', 'Von Miller',
                      'Kareem', 'Iman', 'Rashad Jennings', 'Simone Biles']
    
    music_keywords = ['Bobby Bones', 'Billy Ray', 'Marie Osmond', 'Donny Osmond',
                     'Joey Fatone', 'Drew Lachey', 'Lance Bass', 'Mel B', 'Mya',
                     'Willa Ford', 'Master P', 'Lil Kim', 'Nelly', 'Chaka Khan',
                     'Gladys Knight', 'Brandy', 'Roshon Fegan', 'Zendaya',
                     'Amber Riley', 'Tamar Braxton', 'Nick Carter', 'Normani']
    
    actors_keywords = ['Candace', 'Alyson', 'Melissa', 'Jennie', 'Shannon',
                      'Marissa', 'Bill Engvall', 'Andy Richter', 'Joe Amabile',
                      'Kate Gosselin', 'Vinny', 'Kirstie Alley', 'Wendy Williams',
                      'Leah Remini', 'Alfonso Ribeiro', 'Suzanne Somers',
                      'Valerie Harper', 'Pamela Anderson', 'Vivica', 'Kim Fields',
                      'Marla Maples', 'Erika Jayne', 'Vanessa Lachey', 'Frankie Muniz',
                      'Milo Manheim', 'Skai Jackson', 'Justina Machado', 'Nev Schulman',
                      'Anne Heche', 'Selma Blair', 'Teresa Giudice', 'Shangela',
                      'Jordin Sparks', 'Gabby Windey', 'Charli D Amelio']
    
    influencer_keywords = ['Heather Morris', 'Kim Zolciak', 'NeNe Leakes',
                          'Olivia Jade', 'Chrishell Stause', 'Kaitlyn Bristowe',
                          'Hannah Brown', 'Jojo Siwa', 'Kenya Moore', 'Lisa Vanderpump']
    
    business_keywords = ['Barbara Corcoran', 'Mark Cuban', 'Daymond John']
    
    if any(p in name for p in political):
        return 'Political'
    elif any(s in name for s in sports_keywords):
        return 'Sports'
    elif any(m in name for m in music_keywords):
        return 'Music'
    elif any(a in name for a in actors_keywords):
        return 'Actor/TV'
    elif any(i in name for i in influencer_keywords):
        return 'Model/Influencer'
    elif any(b in name for b in business_keywords):
        return 'Business'
    else:
        return 'Entertainment'

# 添加身份类型列
ci_df['Category'] = ci_df.apply(lambda row: categorize_contestant(row['Name'], row['Season']), axis=1)

# 创建图表 - 白色背景
fig, ax = plt.subplots(figsize=(14, 8))
fig.patch.set_facecolor('white')
ax.set_facecolor('white')

# 高对比度颜色映射
category_colors = {
    'Sports': BLUE,
    'Music': ORANGE,
    'Actor/TV': GREEN,
    'Political': RED,
    'Model/Influencer': PINK,
    'Business': CYAN,
    'Entertainment': PURPLE
}

# 按类别绘制散点
for category, color in category_colors.items():
    cat_data = ci_df[ci_df['Category'] == category]
    ax.scatter(cat_data['Season'], cat_data['CI'], 
               c=color, s=100, alpha=0.7, edgecolors=BLACK, linewidth=1.2,
               label=f'{category} (n={len(cat_data)})', zorder=3)

# 标注四位指定选手（只标记，不加名字框）
designated = ci_df[ci_df['Is_Designated'] == True]
for _, row in designated.iterrows():
    ax.scatter(row['Season'], row['CI'], 
               marker='*', s=700, c=GOLD, edgecolors=BLACK, linewidth=3,
               zorder=5)

ax.set_xlabel('Season', fontsize=16, fontweight='bold', color=BLACK)
ax.set_ylabel('Controversy Index (CI)', fontsize=16, fontweight='bold', color=BLACK)

# 图例 - 左上角内部
ax.legend(loc='upper left', fontsize=11, frameon=True, 
          facecolor='white', edgecolor=BLACK, ncol=2, 
          framealpha=1, borderpad=1)

# 网格
ax.grid(True, alpha=0.3, linestyle=':', color='gray', linewidth=1)

# 坐标轴范围
ax.set_xlim(0, 35)
ax.set_ylim(0, max(ci_df['CI']) * 1.12)

# 边框
for spine in ax.spines.values():
    spine.set_edgecolor(BLACK)
    spine.set_linewidth(1.5)

# 刻度
ax.tick_params(labelsize=12, colors=BLACK, width=1.5, length=6)

plt.tight_layout()

# 保存为SVG格式
plt.savefig('controversy_scatter_final.svg', format='svg', bbox_inches='tight', 
            facecolor='white', edgecolor='none')
print("已保存: controversy_scatter_final.svg")

# 同时保存PNG版本
plt.savefig('controversy_scatter_final.png', dpi=300, bbox_inches='tight', 
            facecolor='white', edgecolor='none')
print("已保存: controversy_scatter_final.png (高分辨率)")

plt.close()

print("\n最终版争议散点图生成完成！")
print(f"- SVG矢量格式: controversy_scatter_final.svg")
print(f"- PNG高清格式: controversy_scatter_final.png (300 DPI)")
