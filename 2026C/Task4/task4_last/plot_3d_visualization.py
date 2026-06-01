import pandas as pd
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import numpy as np

# 设置中文字体（如果需要显示中文，可取消注释）
# plt.rcParams['font.sans-serif'] = ['SimHei']
# plt.rcParams['axes.unicode_minus'] = False

# 读取CSV数据
data = pd.read_csv('fig04_avi_comparison_data.csv')

# 定义Week变量
weeks = data['Week']

# 调整后的指标顺序
indicators = ['Ranking', 'Percentage', 'DWPIS', 'Pure_Audience']

# 创建3D图
fig = plt.figure(figsize=(12, 9))
ax = fig.add_subplot(111, projection='3d')

# 定义主颜色和对应的浅颜色（按新的指标顺序配置）
color_pairs = [
    ('green', (0, 1, 0, 0.2)),         # Ranking（第1）→ 绿色
    ('purple', (0.5, 0, 0.5, 0.2)),    # Percentage（第2）→ 紫色
    ('blue', (0, 0, 1, 0.2)),          # DWPIS（第3）→ 蓝色
    ('red', (1, 0, 0, 0.2))            # Pure_Audience（第4）→ 红色
]

# 为每个指标画折线+填充浅色平面+标注数值
for i, (indicator, (main_color, fill_color)) in enumerate(zip(indicators, color_pairs)):
    values = data[indicator].values
    x = np.full_like(weeks, i)  # X轴为调整后的指标索引
    y = weeks                   # Y轴为Week
    
    # 1. 绘制主折线
    ax.plot(x, y, values, color=main_color, label=indicator, linewidth=3, marker='o', markersize=6)
    
    # 2. 绘制从z=0到折线的浅色填充平面
    X_plane = np.vstack([x, x])          
    Y_plane = np.vstack([y, y])          
    Z_plane = np.vstack([np.zeros_like(values), values])  
    
    ax.plot_surface(X_plane, Y_plane, Z_plane, 
                    color=fill_color,       
                    edgecolor='none',       
                    shade=False)
    
    # 3. 为每个数据点添加数值标注（核心新增功能）
    for xi, yi, zi in zip(x, y, values):
        # 标注数值，调整偏移量避免遮挡（z轴向上偏移一点）
        ax.text(xi, yi, zi + (zi * 0.02 if zi != 0 else 0.1),  # z轴偏移2%（避免覆盖点）
                f'{zi:.2f}',  # 保留2位小数，可根据需求调整（如:.0f为整数）
                color=main_color,  # 标注颜色与折线一致
                fontsize=8,        # 字体大小
                ha='center',       # 水平居中
                va='bottom')       # 垂直靠下

# 添加连接线：同一周不同指标之间的灰色虚线
for week in weeks.unique():
    week_data = data[data['Week'] == week]
    if len(week_data) == 1:  
        x_vals = np.arange(len(indicators))  
        y_vals = np.full(len(indicators), week)  
        z_vals = [week_data[ind].values[0] for ind in indicators]
        ax.plot(x_vals, y_vals, z_vals, color='gray', linestyle='--', linewidth=1, alpha=0.7)

# 设置坐标轴
ax.set_xlabel('Indicator Index', fontsize=12, labelpad=10)  
ax.set_ylabel('Week', fontsize=12, labelpad=10)             
ax.set_zlabel('Value', fontsize=12, labelpad=10)

# 设置X轴刻度和标签
ax.set_xticks(range(len(indicators)))
ax.set_xticklabels(indicators, fontsize=10)

# 强制Z轴从0开始
ax.set_zlim(bottom=0)

# 添加图例
ax.legend(loc='upper right', fontsize=10)

# 调整视角
ax.view_init(elev=45, azim=45)

# 保存为SVG
plt.savefig('avi_3d_mountain_visualization.svg', format='svg', bbox_inches='tight', dpi=300)

# 显示图
plt.show()