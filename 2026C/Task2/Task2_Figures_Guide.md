# Task 2 图表说明文档

本文档为第二问所有可视化图表提供详细说明，便于论文引用和解读。

---

## 图表清单

| 序号 | 文件名 | 图表类型 | 主要展示内容 |
|------|--------|----------|-------------|
| 1 | `discretization_loss.png` | 双柱状图 | 离散化损失原理对比 |
| 2 | `ci_comparison.png` | 柱状图 | 四位指定选手CI对比 |
| 3 | `ci_top10.png` | 水平条形图 | Top 10争议选手榜单 |
| 4 | `method_consistency.png` | 环形图 | 方法一致性对比 |
| 5 | `survival_comparison.png` | 分组柱状图 | 存活周数模拟对比 |
| 6 | `vote_vs_score_scatter.png` | 散点图 | 投票率vs评分关系 |
| 7 | `rule_evolution_timeline.png` | 时间线 | 规则演变历史 |
| 8 | `ci_radar_chart.png` | 雷达图 | CI因子贡献分析 |
| 9 | `controversy_heatmap.png` | 热力图 | 赛季争议程度分布 |

---

## 1. 离散化损失对比图 (`discretization_loss.png`)

**图表类型**：双柱状图对比

**核心信息**：
- **左图（百分比法）**：展示连续数值42%、47%、36%、21%，选手间差异精确保留
- **右图（排名法）**：展示离散排名分3、3、6、8，选手A与B的5%差异被压缩为相同排名

**论文引用建议**：
> Figure X demonstrates the discretization loss phenomenon. In the percentage method (left), the 5% difference between contestants A (42%) and B (47%) is preserved. However, in the ranking method (right), both contestants receive the same combined rank score of 3, resulting in information loss.

**关键发现**：排名法将连续数据离散化，丢失了投票意愿的强度信息。

---

## 2. 四位指定选手CI对比图 (`ci_comparison.png`)

**图表类型**：带标注柱状图

**核心信息**：
| 选手 | CI值 | 低分周数 | 颜色 |
|------|------|---------|------|
| Bristol Palin (S11, 季军) | 12.69 | 5周 | 红色 |
| Bobby Bones (S27, 冠军) | 11.78 | 2周 | 蓝色 |
| Jerry Rice (S2, 亚军) | 9.76 | 3周 | 绿色 |
| Billy Ray Cyrus (S4, 第5) | 4.42 | 3周 | 橙色 |

**设计亮点**：
- 柱内标注低分周数，直观展示"低分但高名次"的争议特征
- 顶部标注CI值，便于精确比较

**论文引用建议**：
> Figure X presents the Controversy Index comparison of four designated contestants. Bristol Palin leads with CI=12.69, driven by 5 low-score weeks (50% of her participation) combined with a 3rd place finish. Bobby Bones ranks second (CI=11.78), where his championship title significantly amplifies the controversy despite only 2 low-score weeks.

---

## 3. Top 10争议选手榜单 (`ci_top10.png`)

**图表类型**：水平条形图

**核心信息**：
- 蓝色：百分比法赛季（7席）
- 红色：排名法赛季（3席）
- 带*标记：题目指定选手

**关键发现**：
1. 百分比法赛季占Top 10的70%，说明该方法对"粉丝动员能力"更宽容
2. 三位指定选手全部进入Top 10：Bristol(#4)、Bobby(#6)、Jerry(#10)
3. Emmitt Smith (S3) 以CI=15.90位居榜首

**论文引用建议**：
> Figure X displays the Top 10 most controversial contestants across 34 seasons. Notably, 7 out of 10 appeared during percentage method seasons (blue bars), suggesting this method is more tolerant of popularity-driven contestants. Three designated contestants (marked with *) rank within the top 10.

---

## 4. 方法一致性环形图 (`method_consistency.png`)

**图表类型**：双环形对比图

**核心数据**：
- **排名法**：68.8%与纯观众投票一致，31.2%不一致
- **百分比法**：98.2%与纯观众投票一致，仅1.8%不一致

**视觉特点**：
- 中心数字突出显示一致率
- 颜色对比鲜明（绿色=一致，红色=不一致）

**论文引用建议**：
> Figure X compares consistency rates between each method and pure audience voting. The percentage method achieves 98.2% consistency (right), while the ranking method only reaches 68.8% (left). This 1.4× difference indicates that the percentage method better reflects audience preferences.

---

## 5. 存活周数模拟对比图 (`survival_comparison.png`)

**图表类型**：分组柱状图

**核心数据**：
| 选手 | 实际存活 | 排名法模拟 | 百分比法模拟 | 差异 |
|------|---------|-----------|-------------|------|
| Bristol Palin | 10周 | 5周 | 10周 | Δ5周 |
| Bobby Bones | 9周 | 5周 | 9周 | Δ4周 |
| Jerry Rice | 8周 | 8周 | 8周 | 无 |
| Billy Ray Cyrus | 8周 | 1周 | 8周 | Δ7周 |

**设计亮点**：红色箭头标注"Δ周数差异"，直观展示方法影响

**论文引用建议**：
> Figure X simulates survival weeks under different methods. Billy Ray Cyrus shows the largest gap (Δ7 weeks): he survived 8 weeks under the actual percentage method but would have been eliminated in week 1 under ranking. Bristol Palin and Bobby Bones also show significant gaps (Δ5 and Δ4 weeks respectively), indicating their success was highly dependent on the percentage method.

---

## 6. 投票率vs评分散点图 (`vote_vs_score_scatter.png`)

**图表类型**：带标注散点图（气泡图）

**核心信息**：
- **X轴**：平均评委分数
- **Y轴**：平均投票百分比
- **气泡大小**：与CI值成正比
- **背景区域**：红色=低分区（<24分），绿色=高投票区（>8%）

**关键发现**：
- 争议选手集中在"低分+高投票"象限（左上区域）
- Jerry Rice投票率最高(17%)，位于图表顶部
- Billy Ray Cyrus位于边缘区域（低分+低投票），CI值最小

**论文引用建议**：
> Figure X visualizes the "low score + high vote" pattern characteristic of controversial contestants. Bubble sizes are proportional to CI values. Controversial contestants cluster in the upper-left quadrant (low score zone shaded in red, high vote zone in green), demonstrating their common trait: strong fan mobilization despite weak judge scores.

---

## 7. 规则演变时间线 (`rule_evolution_timeline.png`)

**图表类型**：时间线图

**核心信息**：
- **S1-S2**：排名法（红色）
- **S3-S27**：百分比法（蓝色）
- **S28-S34**：排名法+评委拯救（红色）

**关键事件标注**：
1. **S2 (Jerry Rice Controversy)**：NFL传奇引发争议
2. **S3 (Switch to Percentage)**：规则改革，切换至百分比法
3. **S11 (Bristol Palin Controversy)**：政治身份引发"组织性投票"质疑
4. **S27 (Bobby Bones Wins)**：电台DJ夺冠，引发最新争议
5. **S28 (Return to Ranking + Rescue)**：恢复排名法并引入评委拯救机制

**论文引用建议**：
> Figure X illustrates the evolution of DWTS voting rules over 34 seasons. Key events driving rule changes are annotated: Jerry Rice's controversial run (S2) prompted the switch to percentage method (S3), while Bristol Palin's (S11) and Bobby Bones' (S27) controversies eventually led to the return of ranking method with judge rescue mechanism (S28).

---

## 8. CI因子贡献雷达图 (`ci_radar_chart.png`)

**图表类型**：多系列雷达图

**四个维度**：
1. **Placement Surprise (P)**：名次惊喜度，冠军=1.0
2. **Low Score Factor (L)**：低分周因子，5周低分≈0.9
3. **Vote Stability (1/V)**：投票稳定性，CV越低越高
4. **Survival Ratio (S)**：存活比例，10/10周=0.92

**关键发现**：
- **Bristol Palin**：低分因子最高(0.9)，反映其5周低分记录
- **Bobby Bones**：名次惊喜度最高(1.0)，反映其冠军身份
- **Billy Ray Cyrus**：整体轮廓最小，反映其相对较低的CI值

**论文引用建议**：
> Figure X decomposes CI contributions across four factors. Bristol Palin's radar shape shows the highest Low Score Factor (L=0.9) due to 5 low-score weeks. Bobby Bones leads in Placement Surprise (P=1.0) as a champion. Billy Ray Cyrus has the smallest overall footprint, explaining his relatively low CI value.

---

## 9. 赛季争议热力图 (`controversy_heatmap.png`)

**图表类型**：单行热力图

**核心信息**：
- 颜色越深（红色）=该赛季争议程度越高
- 颜色越浅（蓝色）=该赛季争议程度越低

**关键赛季标注**：
- **S3**：Emmitt Smith夺冠，CI=15.90（深红色）
- **S11**：Bristol Palin季军，CI=12.69（橙红色）
- **S27**：Bobby Bones夺冠，CI=11.78（橙色）

**论文引用建议**：
> Figure X presents a controversy heatmap across 34 seasons. Darker colors indicate higher maximum CI values. Season 3 (Emmitt Smith), Season 11 (Bristol Palin), and Season 27 (Bobby Bones) show notably elevated controversy levels, corresponding to the three most discussed cases in DWTS history.

---

## 论文图表使用建议

### 必选图表（核心论证）
1. **`discretization_loss.png`** - 解释百分比法优势的数学原理
2. **`ci_comparison.png`** - 展示四位指定选手的CI对比
3. **`survival_comparison.png`** - 方法对存活结果的影响

### 可选图表（增强论证）
4. **`method_consistency.png`** - 一致性数据可视化
5. **`ci_top10.png`** - 扩展分析Top 10选手
6. **`vote_vs_score_scatter.png`** - 展示争议选手的共性特征

### 补充图表（全景展示）
7. **`rule_evolution_timeline.png`** - 历史背景介绍
8. **`ci_radar_chart.png`** - CI公式各因子分解
9. **`controversy_heatmap.png`** - 宏观趋势展示

---

## 图表命名规范

论文中建议使用以下Figure编号：
- Figure 2.1: `discretization_loss.png`
- Figure 3.1: `ci_comparison.png`
- Figure 3.2: `ci_top10.png`
- Figure 3.3: `survival_comparison.png`
- Figure 3.4: `vote_vs_score_scatter.png`
- Figure 3.5: `ci_radar_chart.png`
- Figure 4.1: `method_consistency.png`
- Figure 5.1: `rule_evolution_timeline.png`
- Figure 5.2: `controversy_heatmap.png`
