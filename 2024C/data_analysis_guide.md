# 数据集变量详解与建模应用指南

## 1. 数据集概览

本数据集来源于2023年温布尔登网球公开赛，包含31场比赛的逐分详细记录，共计7,285个数据点。

---

## 2. 变量详细说明与建模应用

### 2.1 比赛标识变量

#### `match_id` - 比赛标识

| 属性 | 说明 |
|------|------|
| 格式 | `2023-wimbledon-RRNN` |
| 含义 | `RR`=轮次(13=第三轮, 17=决赛), `NN`=该轮比赛编号 |
| 示例 | `2023-wimbledon-1701` = 决赛第1场（阿尔卡拉斯 vs 德约科维奇） |

**建模应用**: 
- 用于分组分析，可按轮次分析势头波动是否随比赛重要性变化
- 作为分层建模的分组变量

#### `player1` / `player2` - 球员姓名

| 示例 | 说明 |
|------|------|
| Carlos Alcaraz | 始终为player1 |
| Novak Djokovic | 始终为player2 |

**建模应用**:
- 用于计算球员历史对战风格
- 可构建球员特征向量（技术风格、心理特点）

---

### 2.2 时间与进程变量

#### `elapsed_time` - 比赛已进行时间

| 属性 | 说明 |
|------|------|
| 格式 | `H:MM:SS` |
| 示例 | `0:10:27` = 比赛进行10分27秒 |

**建模应用**:
```python
# 疲劳因子构建
fatigue_factor = elapsed_time / typical_match_duration

# 时间压力指标（长时间比赛可能影响心理状态）
time_pressure = 1 / (1 + exp(-k * (elapsed_time - threshold)))
```

#### `set_no` - 盘次

| 取值 | 说明 |
|------|------|
| 1-5 | 男子大满贯为五盘三胜制 |

**建模应用**:
- **盘次效应分析**: 不同盘次势头波动模式可能不同
- **疲劳累积**: 后期盘次体能下降
- **心理压力**: 第五盘决胜盘压力最大

```python
# 盘次权重（后期盘次更关键）
set_importance_weight = {1: 0.8, 2: 0.9, 3: 1.0, 4: 1.1, 5: 1.5}
```

#### `game_no` - 局次（当前盘内）

| 取值 | 说明 |
|------|------|
| 1-13+ | 一盘内的局数，抢七局可能更多 |

**建模应用**:
- 构建"比赛进程百分比"
- 识别关键局（如5-5时的发球局）

#### `point_no` - 分次（累计）

| 取值 | 说明 |
|------|------|
| 1-n | 全场比赛的累计分数编号 |

**建模应用**:
- 作为时间序列的主索引
- 计算势头滑动窗口

---

### 2.3 比分状态变量

#### `p1_sets` / `p2_sets` - 已赢盘数

| 取值 | 说明 |
|------|------|
| 0, 1, 2 | 当前已赢得的盘数 |

**建模应用**:
```python
# 比分压力指标
set_pressure = abs(p1_sets - p2_sets) / max(p1_sets + p2_sets, 1)

# 领先优势指标
lead_indicator = (p1_sets - p2_sets) * set_importance_factor
```

#### `p1_games` / `p2_games` - 当前盘已赢局数

| 取值 | 说明 |
|------|------|
| 0-6+ | 当前盘内的局数 |

**建模应用**:
```python
# 局分压力（接近盘点时压力增大）
game_pressure = max(p1_games, p2_games) / 6

# 盘内领先优势
game_lead = p1_games - p2_games
```

#### `p1_score` / `p2_score` - 当前局内比分

| 取值 | 说明 |
|------|------|
| 0 (love) | 零分 |
| 15 | 第一分 |
| 30 | 第二分 |
| 40 | 第三分 |
| AD | 占先（Advantage） |

**建模应用**:
```python
# 分数映射为数值
score_map = {'0': 0, '15': 1, '30': 2, '40': 3, 'AD': 4}

# 局内压力指标（40-40最紧张）
point_pressure = min(score_map[p1_score], score_map[p2_score]) / 3

# 局点识别
is_game_point = (p1_score == '40' and p2_score != '40') or (p2_score == '40' and p1_score != '40')
```

---

### 2.4 发球变量 ⭐核心建模变量

#### `server` - 发球方

| 取值 | 说明 |
|------|------|
| 1 | Player1 发球 |
| 2 | Player2 发球 |

**建模应用（极其重要）**:

网球中发球方有显著优势（约60-70%胜率），必须修正！

```python
# 发球优势修正系数估计
serve_advantage = data[data['point_victor'] == data['server']].shape[0] / len(data)
# 典型值约 0.60-0.65

# 修正后的得分价值
adjusted_point_value = point_won - serve_advantage * is_server
```

#### `serve_no` - 发球次序

| 取值 | 说明 |
|------|------|
| 1 | 一发（First serve） |
| 2 | 二发（Second serve，通常更保守） |

**建模应用**:
```python
# 一发进球压力
first_serve_in_pressure = serve_no == 1

# 二发风险（面临双误或被进攻）
second_serve_risk = serve_no == 2

# 发球策略指标
serve_aggressiveness = speed_mph * (2 - serve_no)  # 一发更快更激进
```

#### `speed_mph` - 发球速度（英里/小时）

| 范围 | 说明 |
|------|------|
| 80-140 mph | 典型范围 |
| NA | 未记录（可能是双误） |

**建模应用**:
```python
# 发球威力指标
serve_power = (speed_mph - avg_speed) / std_speed  # Z-score标准化

# 体能/状态指标（发球速度下降可能反映疲劳）
speed_trend = rolling_mean(speed_mph, window=10)
fatigue_indicator = speed_trend.diff()  # 负值表示速度下降
```

#### `serve_width` - 发球落点方向

| 取值 | 说明 |
|------|------|
| W | Wide（外角） |
| B | Body（追身） |
| C | Center（内角/中路） |
| BC | Body/Center |
| BW | Body/Wide |

**建模应用**:
```python
# 发球多样性（战术丰富度）
serve_variety = data.groupby('point_no')['serve_width'].nunique().rolling(10).mean()

# 对手弱点攻击
# 统计对手在不同落点的得分率，找出弱点
weakness_attack_rate = target_weakness_points / total_points
```

#### `serve_depth` - 发球深度

| 取值 | 说明 |
|------|------|
| CTL | Close To Line（压线，更具威胁） |
| NCTL | Not Close To Line（远离底线） |

**建模应用**:
```python
# 发球质量综合评分
serve_quality = (speed_normalized * 0.5 + 
                 (serve_depth == 'CTL') * 0.3 + 
                 (serve_width in ['W', 'C']) * 0.2)
```

---

### 2.5 得分结果变量 ⭐势头计算核心

#### `point_victor` - 得分方

| 取值 | 说明 |
|------|------|
| 1 | Player1 得分 |
| 2 | Player2 得分 |

**建模应用（最核心变量）**:
```python
# 势头基础序列
momentum_seq = [1 if pv == 1 else -1 for pv in data['point_victor']]

# 滑动窗口势头
rolling_momentum = pd.Series(momentum_seq).rolling(window=10).mean()

# 连续得分统计
consecutive_wins = (data['point_victor'] == data['point_victor'].shift()).cumsum()
```

#### `p1_points_won` / `p2_points_won` - 累计得分

| 说明 |
|------|
| 比赛开始至当前的总得分数 |

**建模应用**:
```python
# 得分率趋势
point_win_rate_p1 = p1_points_won / (p1_points_won + p2_points_won)

# 得分率变化（势头的直观反映）
momentum_trend = point_win_rate_p1.diff()
```

#### `game_victor` / `set_victor` - 局/盘获胜方

| 取值 | 说明 |
|------|------|
| 0 | 该分未决出局/盘胜负 |
| 1 | Player1 赢得该局/盘 |
| 2 | Player2 赢得该局/盘 |

**建模应用**:
```python
# 关键时刻识别
is_key_moment = (game_victor != 0) | (set_victor != 0)

# 赢关键分的能力
clutch_ability = sum(game_victor == player_id & is_break_point) / sum(is_break_point)
```

---

### 2.6 技术统计变量 ⭐表现质量指标

#### `p1_ace` / `p2_ace` - ACE球（发球直接得分）

| 取值 | 说明 |
|------|------|
| 0 | 非ACE |
| 1 | 发出ACE球 |

**建模应用**:
```python
# ACE率（发球统治力）
ace_rate = rolling_sum(ace, window=service_games * 4) / service_points

# ACE势头加成（ACE比普通得分更提振士气）
momentum_bonus = point_won * (1 + 0.5 * ace)  # ACE得分价值提升50%
```

#### `p1_winner` / `p2_winner` - 制胜分

| 取值 | 说明 |
|------|------|
| 0 | 非制胜分 |
| 1 | 打出对手无法触及的得分 |

#### `winner_shot_type` - 制胜分类型

| 取值 | 说明 |
|------|------|
| F | Forehand（正手） |
| B | Backhand（反手） |

**建模应用**:
```python
# 主动得分率（衡量进攻能力）
attacking_rate = (winners + aces) / total_points

# 正反手平衡（战术全面性）
fh_bh_ratio = fh_winners / (bh_winners + 1)  # +1避免除零

# 技术风格识别
playing_style = 'aggressive' if attacking_rate > 0.3 else 'defensive'
```

#### `p1_double_fault` / `p2_double_fault` - 双误

| 取值 | 说明 |
|------|------|
| 0 | 非双误 |
| 1 | 两次发球均失误 |

**建模应用**:
```python
# 双误率（心理压力/技术失常指标）
double_fault_rate = double_faults / second_serves

# 关键时刻双误（极大打击势头）
clutch_df = double_fault * (p1_score == '30' or p1_score == '40')
momentum_penalty = -1.5 * double_fault  # 双误扣除更多势头分
```

#### `p1_unf_err` / `p2_unf_err` - 非受迫性失误

| 取值 | 说明 |
|------|------|
| 0 | 非非受迫性失误 |
| 1 | 在非压力下的主动失误 |

**建模应用**:
```python
# 失误控制能力
error_control = 1 - (unforced_errors / total_points)

# 净得分能力（Winners - Errors）
net_performance = winners - unforced_errors

# 势头惩罚（连续失误严重打击信心）
consecutive_errors = (unf_err & unf_err.shift()).cumsum()
momentum_penalty = -1.0 * unf_err * (1 + 0.2 * consecutive_errors)
```

---

### 2.7 网前表现变量

#### `p1_net_pt` / `p2_net_pt` - 上网次数

| 取值 | 说明 |
|------|------|
| 0 | 未上网 |
| 1 | 该分有上网行为 |

#### `p1_net_pt_won` / `p2_net_pt_won` - 网前得分

| 取值 | 说明 |
|------|------|
| 0 | 上网未得分 |
| 1 | 上网得分成功 |

**建模应用**:
```python
# 网前成功率
net_success_rate = net_pt_won.sum() / net_pt.sum()

# 战术激进程度
tactical_aggression = net_pt.rolling(10).mean()

# 势头调整：网前得分更具统治力
momentum_bonus = point_won * (1 + 0.3 * net_pt_won)
```

---

### 2.8 破发变量 ⭐⭐关键时刻核心指标

#### `p1_break_pt` / `p2_break_pt` - 破发点

| 取值 | 说明 |
|------|------|
| 0 | 非破发点 |
| 1 | 对方有机会破发（接发方的局点） |

#### `p1_break_pt_won` / `p2_break_pt_won` - 破发成功

| 取值 | 说明 |
|------|------|
| 0 | 未破发 |
| 1 | 成功破发 |

#### `p1_break_pt_missed` / `p2_break_pt_missed` - 破发失败

| 取值 | 说明 |
|------|------|
| 0 | 非破发点或成功破发 |
| 1 | 错失破发点 |

**建模应用（势头关键）**:
```python
# 破发点转化率
break_point_conversion = break_pt_won.sum() / break_pt.sum()

# 保发能力
hold_serve_rate = 1 - (opponent_break_pt_won / opponent_break_pt)

# 势头巨幅波动（破发是最大的势头转换事件）
momentum_swing = (2.0 * break_pt_won - 1.5 * break_pt_missed) * is_break_point

# 关键分表现
clutch_performance = (break_pt_won - break_pt_missed) / max(break_pt, 1)
```

---

### 2.9 体能与回合变量

#### `p1_distance_run` / `p2_distance_run` - 跑动距离（米）

| 范围 | 说明 |
|------|------|
| 0-100m | 一个回合内的跑动距离 |

**建模应用**:
```python
# 累计体能消耗
cumulative_distance = distance_run.cumsum()

# 相对体能消耗（与对手比较）
relative_effort = p1_distance_run / (p1_distance_run + p2_distance_run)

# 疲劳曲线
fatigue_curve = cumulative_distance / elapsed_time_minutes

# 体能优势预测（跑动多的一方可能先疲劳）
stamina_advantage = p2_cumulative - p1_cumulative
```

#### `rally_count` - 回合数（击球次数）

| 范围 | 说明 |
|------|------|
| 1 | ACE或接发失误 |
| 2+ | 正常回合 |
| 10+ | 长回合 |

**建模应用**:
```python
# 长回合获胜率（体能+心理素质）
long_rally_win_rate = wins_in_long_rallies / long_rallies  # rally_count > 8

# 比赛节奏控制
match_tempo = rally_count.rolling(10).mean()

# 战术风格适应
preferred_rally_length = player_avg_rally_count
strategy_fit = -abs(rally_count - preferred_rally_length)
```

#### `return_depth` - 接发深度

| 取值 | 说明 |
|------|------|
| D | Deep（深区接发） |
| ND | Not Deep（浅接发） |

**建模应用**:
```python
# 接发质量
return_quality = (return_depth == 'D').rolling(10).mean()

# 接发球攻击性
return_aggression = deep_returns / total_returns
```

---

## 3. 综合建模框架

### 3.1 势头得分公式（综合版）

```python
def calculate_momentum_score(row, weights):
    """计算单点势头得分"""
    
    # 基础得分
    base_score = weights['point'] * (1 if row['point_victor'] == 1 else -1)
    
    # 发球修正
    serve_adjustment = weights['serve'] * (1 if row['server'] == 1 else -1)
    
    # 技术加成
    tech_bonus = (
        weights['ace'] * (row['p1_ace'] - row['p2_ace']) +
        weights['winner'] * (row['p1_winner'] - row['p2_winner']) +
        weights['unf_err'] * (row['p2_unf_err'] - row['p1_unf_err']) +  # 对手失误是我方加分
        weights['double_fault'] * (row['p2_double_fault'] - row['p1_double_fault'])
    )
    
    # 关键分加成
    key_point_bonus = (
        weights['break_won'] * (row['p1_break_pt_won'] - row['p2_break_pt_won']) +
        weights['break_missed'] * (row['p2_break_pt_missed'] - row['p1_break_pt_missed'])
    )
    
    # 网前加成
    net_bonus = weights['net'] * (row['p1_net_pt_won'] - row['p2_net_pt_won'])
    
    return base_score - serve_adjustment + tech_bonus + key_point_bonus + net_bonus

# 建议权重
recommended_weights = {
    'point': 1.0,        # 基础得分
    'serve': 0.3,        # 发球优势修正
    'ace': 0.5,          # ACE额外加成
    'winner': 0.3,       # 制胜分加成
    'unf_err': 0.2,      # 失误惩罚
    'double_fault': 0.4, # 双误惩罚
    'break_won': 1.5,    # 破发成功大加成
    'break_missed': 0.5, # 错失破发小惩罚
    'net': 0.2           # 网前得分加成
}
```

### 3.2 滑动窗口势头计算

```python
def calculate_rolling_momentum(data, window=10, decay=0.85):
    """计算指数衰减的滑动窗口势头"""
    
    # 计算每点的势头得分
    point_scores = data.apply(calculate_momentum_score, axis=1)
    
    # 指数衰减权重
    weights = [decay ** i for i in range(window)]
    weights = weights[::-1]  # 最近的权重最大
    weights = [w / sum(weights) for w in weights]  # 归一化
    
    # 滑动加权平均
    momentum = point_scores.rolling(window).apply(
        lambda x: sum(x * weights[-len(x):]) if len(x) == window else x.mean()
    )
    
    return momentum
```

### 3.3 势头转换点检测

```python
def detect_momentum_shift(momentum_series, threshold=0.5):
    """检测势头转换点"""
    
    shifts = []
    for i in range(1, len(momentum_series)):
        # 符号改变
        if momentum_series[i] * momentum_series[i-1] < 0:
            shifts.append(i)
        # 大幅变化
        elif abs(momentum_series[i] - momentum_series[i-1]) > threshold:
            shifts.append(i)
    
    return shifts
```

---

## 4. 变量重要性排序

根据对势头建模的重要性排序：

| 优先级 | 变量 | 原因 |
|--------|------|------|
| ⭐⭐⭐ | `point_victor` | 势头计算的核心输入 |
| ⭐⭐⭐ | `server` | 必须修正的发球优势 |
| ⭐⭐⭐ | `break_pt_won/missed` | 势头转换的关键事件 |
| ⭐⭐ | `p1_ace`, `p2_ace` | 主动得分，提振信心 |
| ⭐⭐ | `p1_unf_err`, `p2_unf_err` | 失误打击势头 |
| ⭐⭐ | `p1_winner`, `p2_winner` | 进攻质量指标 |
| ⭐⭐ | `set_no`, `game_no` | 比赛进程与压力 |
| ⭐ | `p1_score`, `p2_score` | 局内压力水平 |
| ⭐ | `speed_mph` | 发球状态/疲劳指标 |
| ⭐ | `rally_count` | 比赛节奏与体能 |
| ⭐ | `distance_run` | 体能消耗追踪 |
| - | `serve_width`, `serve_depth` | 战术分析辅助 |
| - | `return_depth` | 接发质量 |

---

## 5. 数据预处理建议

```python
# 1. 缺失值处理
data['speed_mph'].fillna(data['speed_mph'].median(), inplace=True)
data['return_depth'].fillna('ND', inplace=True)  # 假设未记录为非深区

# 2. 类型转换
data['elapsed_seconds'] = pd.to_timedelta(data['elapsed_time']).dt.total_seconds()

# 3. 比分数值化
score_map = {'0': 0, '15': 1, '30': 2, '40': 3, 'AD': 4}
data['p1_score_num'] = data['p1_score'].map(score_map)
data['p2_score_num'] = data['p2_score'].map(score_map)

# 4. 特征工程
data['score_diff'] = data['p1_points_won'] - data['p2_points_won']
data['game_diff'] = data['p1_games'] - data['p2_games']
data['set_diff'] = data['p1_sets'] - data['p2_sets']

# 5. 计算累计统计
data['p1_aces_cum'] = data['p1_ace'].cumsum()
data['p1_errors_cum'] = data['p1_unf_err'].cumsum()
```

---

## 6. 针对四个问题的变量使用建议

### 问题一：势头量化
- **核心变量**: `point_victor`, `server`, `p1_ace/winner/unf_err`, `break_pt_won`
- **辅助变量**: `set_no`, `game_no`, `elapsed_time`

### 问题二：势头存在性检验
- **核心变量**: `point_victor` 序列
- **检验方法**: 分析`point_victor`的自相关性和游程分布

### 问题三：转换点预测
- **核心变量**: `break_pt_won/missed`, `set_victor`, `game_victor`
- **预测特征**: 所有技术统计的滑动窗口值

### 问题四：模型泛化
- **分层变量**: `match_id`（区分比赛）
- **泛化测试**: 用不同比赛验证
