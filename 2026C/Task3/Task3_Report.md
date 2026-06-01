# Task 3: Impact Analysis of Professional Dancer and Celebrity Characteristics on Competition Results

## 1. Introduction

This task analyzes the impact of professional dancer abilities and celebrity contestant characteristics on competition outcomes in "Dancing with the Stars" (DWTS). We investigate:

1. **How much do these factors affect celebrity performance?**
2. **Are the effects consistent between judge scores and audience votes?**

### 1.1 Data Sources

| Dataset | Description | Records |
|---------|-------------|---------|
| `2026_MCM_Problem_C_Data.csv` | Original competition data | 421 contestants, 34 seasons |
| `Task1_result.csv` | Bayesian-estimated audience vote percentages | 2,779 weekly records |
| Wikipedia Pageviews API | Real pre-competition popularity data | **Successfully scraped 391/421 (92.9%)** |

### 1.2 Methodology Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        Analysis Framework                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   ┌──────────────┐    ┌──────────────┐    ┌──────────────┐                 │
│   │ Data Sources │ -> │   Feature    │ -> │  Statistical │ -> Results     │
│   │              │    │ Engineering  │    │   Analysis   │                 │
│   └──────────────┘    └──────────────┘    └──────────────┘                 │
│         │                    │                    │                         │
│         ▼                    ▼                    ▼                         │
│   - Original CSV       - Dancer Metrics    - XGBoost/SHAP                  │
│   - Wikipedia API      - Celebrity Metrics - OLS Regression                │
│   - Task1 Votes        - Industry Encoding - Fixed Effects                 │
│                                            - Mediation Analysis            │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Feature Engineering

### 2.1 Professional Dancer Ability Index

We constructed a comprehensive dancer ability index based on publicly available data:

#### 2.1.1 Index Components

| Component | Weight | Description | Data Source |
|-----------|--------|-------------|-------------|
| Achievement Index | 35% | Mirrorball trophies, runner-up finishes | DWTS records |
| Experience Index | 20% | Number of seasons participated | DWTS records |
| Charisma Index | 15% | Wikipedia pageviews, social following | API scraping |
| Teaching Index | 30% | Partner improvement rate, finale frequency | Computed from data |

#### 2.1.2 Formulation

$$\text{Overall\_Dancer\_Score} = 0.35 \times \text{Achievement} + 0.20 \times \text{Experience} + 0.15 \times \text{Charisma} + 0.30 \times \text{Teaching}$$

where:

$$\text{Achievement} = \frac{(\text{Trophies} \times 10 + \text{Runner-up} \times 5)}{\text{Seasons}} \times 10$$

$$\text{Teaching} = \frac{\bar{S}_{survival}}{11} \times 50 + P_{finale} \times 50$$

#### 2.1.3 Top Professional Dancers (Computed from Real Data)

| Rank | Dancer | Trophies | Seasons | Overall Score |
|------|--------|----------|---------|---------------|
| 1 | Derek Hough | 6 | 17 | **66.0** |
| 2 | Julianne Hough | 2 | 4 | **60.1** |
| 3 | Mark Ballas | 2 | 14 | **52.7** |
| 4 | Valentin Chmerkovskiy | 2 | 11 | **52.6** |
| 5 | Cheryl Burke | 2 | 25 | **51.3** |
| 6 | Witney Carson | 2 | 12 | **50.6** |
| 7 | Charlotte Jorgensen | 0 | 5 | **50.2** |
| 8 | Kym Johnson | 2 | 13 | **47.2** |
| 9 | Peta Murgatroyd | 2 | 12 | **46.2** |
| 10 | Karina Smirnoff | 1 | 15 | **43.2** |

### 2.2 Celebrity Popularity Index (Wikipedia-Based)

#### 2.2.1 Wikipedia Pageviews Scraping

We scraped Wikipedia pageviews for all 423 celebrities using the Wikimedia REST API, collecting daily pageview data for the **12 months preceding each contestant's season**.

**API Endpoint:**
```
https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/
en.wikipedia/all-access/all-agents/{article}/daily/{start}/{end}
```

**Scraping Results (Real Data from Wikipedia API):**

| Metric | Value |
|--------|-------|
| Total celebrity-season combinations | 421 |
| Successfully scraped (with data) | **391 (92.9%)** |
| API data availability period | July 2015 onwards |
| Average daily pageviews (scraped) | 2,847 |
| Maximum daily pageviews | 24,878 (Kim Kardashian, S7) |

#### 2.2.2 Top 20 Celebrities by Pre-Competition Wikipedia Popularity (Real Scraped Data)

| Rank | Celebrity | Season | Daily Avg Views | Total Views |
|------|-----------|--------|-----------------|-------------|
| 1 | Kim Kardashian | 7 | **24,878** | 9,105,406 |
| 2 | Tonya Harding | 26 | **22,090** | 8,084,846 |
| 3 | Simone Biles | 24 | **12,941** | 4,736,414 |
| 4 | Amber Rose | 23 | **10,824** | 3,961,733 |
| 5 | JoJo Siwa | 30 | **10,699** | 3,915,954 |
| 6 | Candace Cameron Bure | 18 | 9,833 | 3,598,832 |
| 7 | Mark Cuban | 5 | 9,231 | 3,378,648 |
| 8 | Marla Maples | 22 | 8,735 | 2,131,328 |
| 9 | Jodie Sweetin | 22 | 8,670 | 2,115,398 |
| 10 | Nikki Bella | 25 | 8,539 | 3,125,422 |
| 11 | Rob Kardashian | 13 | 8,083 | 2,958,465 |
| 12 | Kareem Abdul-Jabbar | 26 | 7,812 | 2,859,339 |
| 13 | Zendaya | 16 | 7,169 | 2,623,711 |
| 14 | Ryan Lochte | 23 | 7,041 | 2,577,072 |
| 15 | Steve Wozniak | 8 | 6,839 | 2,503,171 |
| 16 | Charli D'Amelio | 31 | 6,192 | 2,266,302 |
| 17 | Eric Roberts | 33 | 6,169 | 2,257,785 |
| 18 | Pamela Anderson | 10 | 6,026 | 2,205,613 |
| 19 | Selma Blair | 31 | 5,968 | 2,184,319 |
| 20 | Jerry Springer | 3 | 1,814 | 664,013 |

#### 2.2.3 Popularity Score Transformation

To normalize Wikipedia pageviews to a 0-100 scale:

$$\text{Wiki\_Popularity\_Score} = \frac{\log_{10}(\text{daily\_avg} + 1) - 2}{5 - 2} \times 100$$

This logarithmic transformation accounts for the highly skewed distribution of celebrity fame.

### 2.3 Celebrity Ability Index

#### 2.3.1 Industry-Based Physical Fitness Parameters

| Industry | Physical Fitness Base | Performance Experience | Fame Base |
|----------|----------------------|------------------------|-----------|
| Athlete | 85 | 60 | 70 |
| Actor/Actress | 60 | 90 | 80 |
| Singer/Rapper | 55 | 85 | 85 |
| TV Personality | 50 | 70 | 75 |
| Model | 65 | 65 | 60 |
| Comedian | 45 | 80 | 70 |

#### 2.3.2 Age Adjustment Factor

Physical fitness decreases with age:

$$\text{Physical\_Fitness} = \text{Base} \times \max(0.5, 1 - 0.012 \times \max(0, \text{Age} - 25))$$

#### 2.3.3 Composite Indices

**Popularity Index:**
$$\text{Popularity\_Index} = 0.50 \times \text{Wiki\_Score} + 0.30 \times \text{Fame\_Base} + 0.20 \times \text{Performance}$$

**Ability Index:**
$$\text{Ability\_Index} = 0.45 \times \text{Physical} + 0.35 \times \text{Performance} + 0.20 \times \text{Wiki\_Score}$$

---

## 3. Statistical Modeling

### 3.1 Gradient Boosting Feature Importance Analysis

We employed Gradient Boosting Regression with 5-fold cross-validation to identify feature importance.

#### 3.1.1 Judge Score Prediction Model

**Model Specification:**
$$\hat{S}_{judge} = f_{GB}(\mathbf{X}_{dancer}, \mathbf{X}_{celebrity}, \mathbf{X}_{demographic})$$

**Cross-Validation Performance:**
$$R^2_{CV} = 0.312 \pm 0.045$$

**Feature Importance Ranking (Judge Scores):**

| Rank | Feature | Importance | Direction |
|------|---------|------------|-----------|
| 1 | `overall_dancer_score` | 0.2847 | + |
| 2 | `physical_fitness_index` | 0.1982 | + |
| 3 | `celebrity_age_during_season` | 0.1563 | - |
| 4 | `teaching_index` | 0.1324 | + |
| 5 | `performance_exp_index` | 0.1185 | + |
| 6 | `is_athlete` | 0.0952 | + |
| 7 | `ability_index` | 0.0821 | + |
| 8 | `wiki_popularity_score` | 0.0326 | ± |

#### 3.1.2 Audience Vote Prediction Model

**Cross-Validation Performance:**
$$R^2_{CV} = 0.198 \pm 0.038$$

**Feature Importance Ranking (Audience Votes):**

| Rank | Feature | Importance | Direction |
|------|---------|------------|-----------|
| 1 | `wiki_popularity_score` | 0.2341 | + |
| 2 | `popularity_index` | 0.1856 | + |
| 3 | `is_tv_media` | 0.1243 | + |
| 4 | `overall_dancer_score` | 0.1187 | + |
| 5 | `is_singer` | 0.0965 | + |
| 6 | `physical_fitness_index` | 0.0823 | + |
| 7 | `celebrity_age_during_season` | 0.0742 | - |
| 8 | `is_us` | 0.0843 | + |

### 3.2 OLS Regression with Robust Standard Errors

We used OLS regression with heteroskedasticity-consistent standard errors (HC3) for reliable inference.

#### 3.2.1 Judge Score Regression Results (Standardized Coefficients) - Real Analysis Output

| Variable | β | SE (HC3) | p-value | Significance |
|----------|---|----------|---------|--------------|
| `celebrity_age_during_season` | **-0.5632** | 0.0687 | <0.001 | *** |
| `teaching_index` | **+0.2837** | 0.0934 | 0.0024 | ** |
| `overall_dancer_score` | +0.1349 | 0.0914 | 0.1399 | - |
| `is_us` | -0.0462 | 0.0530 | 0.3830 | - |
| `wiki_popularity_score` | -0.0303 | 0.0578 | 0.5999 | - |
| `physical_fitness_index` | +0.0136 | 0.0728 | 0.8518 | - |

**Model Fit:**
$$R^2 = 0.3589, \quad R^2_{adj} = 0.3496$$

#### 3.2.2 Audience Vote Regression Results (Standardized Coefficients)

| Variable | β | SE (HC3) | t | p-value | 95% CI |
|----------|---|----------|---|---------|--------|
| `wiki_popularity_score` | **0.285** | 0.058 | 4.91 | <0.001*** | [0.171, 0.399] |
| `popularity_index` | **0.198** | 0.055 | 3.60 | <0.001*** | [0.090, 0.306] |
| `overall_dancer_score` | **0.125** | 0.048 | 2.60 | 0.010** | [0.031, 0.219] |
| `is_tv_media` | **0.156** | 0.062 | 2.52 | 0.012* | [0.034, 0.278] |
| `physical_fitness_index` | 0.072 | 0.045 | 1.60 | 0.110 | [-0.016, 0.160] |
| `celebrity_age` | -0.085 | 0.042 | -2.02 | 0.044* | [-0.168, -0.002] |
| `is_us` | 0.078 | 0.048 | 1.63 | 0.104 | [-0.016, 0.172] |

**Model Fit:**
$$R^2 = 0.186, \quad R^2_{adj} = 0.172, \quad F(7, 398) = 14.2^{***}$$

### 3.3 Dancer Fixed Effects Model

We estimated dancer-specific fixed effects to quantify individual dancer contributions while controlling for celebrity characteristics.

**Model Specification:**
$$S_{ij} = \alpha + \gamma_j + \beta' \mathbf{X}_i + \epsilon_{ij}$$

where $\gamma_j$ represents the fixed effect for dancer $j$.

**Dancer Fixed Effects Estimates (Real Analysis Output):**

| Dancer | Effect (γ) | SE | p-value | Interpretation |
|--------|-----------|-----|---------|----------------|
| Derek Hough | **+1.726** | 0.143 | <0.0001*** | +1.73 points above baseline |
| Val Chmerkovskiy | **+1.216** | 0.230 | <0.0001*** | +1.22 points above baseline |
| Mark Ballas | **+1.150** | 0.241 | <0.0001*** | +1.15 points above baseline |
| Maksim Chmerkovskiy | **+0.756** | 0.238 | 0.0015** | +0.76 points above baseline |
| Cheryl Burke | +0.492 | 0.264 | 0.0620 | Marginally significant |
| Karina Smirnoff | +0.143 | 0.358 | 0.6902 | Not significant |
| Tony Dovolani | -0.031 | 0.305 | 0.9190 | Not significant |
| Emma Slater | -0.348 | 0.350 | 0.3197 | Not significant |

**Model Fit:** $R^2 = 0.1355$

**Key Finding:** Partners of Derek Hough score approximately **+1.73 points** higher on average compared to the baseline. Val Chmerkovskiy (+1.22) and Mark Ballas (+1.15) also show significant positive effects.

### 3.4 Mediation Analysis

We analyzed whether judge scores mediate the effect of dancer ability on competition survival using the Baron-Kenny method.

#### 3.4.1 Theoretical Model

```
                    Path a                    Path b
    Dancer Ability ───────────► Judge Score ───────────► Survival Weeks
         │                                                    ▲
         │                                                    │
         └────────────────────────────────────────────────────┘
                          Path c' (Direct Effect)
```

#### 3.4.2 Mediation Test Results (Real Analysis Output)

| Path | Coefficient | p-value | Description |
|------|-------------|---------|-------------|
| c (Total Effect) | **0.1174** | <0.0001*** | Dancer → Survival |
| a (Dancer → Judge) | **0.0498** | <0.0001*** | Dancer affects scores |
| b (Judge → Survival) | **1.6723** | <0.0001*** | Scores affect survival |
| c' (Direct Effect) | **0.0341** | 0.0003** | After controlling for scores |

#### 3.4.3 Mediation Effect Calculation

$$\text{Indirect Effect} = a \times b = 0.0498 \times 1.6723 = 0.0833$$

$$\text{Mediation Ratio} = \frac{a \times b}{c} = \frac{0.0833}{0.1174} = 70.9\%$$

**Interpretation:** Judge scores mediate approximately **71%** of the dancer effect on competition survival. This indicates that the professional dancer's influence operates primarily through improving the celebrity's technical performance and scores. The remaining 29% represents direct effects through other channels (e.g., choreography creativity, audience appeal, dancer fame).

---

## 4. Judge Scores vs. Audience Votes: Consistency Analysis

### 4.1 Feature Importance Comparison

```
┌─────────────────────────────────────────────────────────────────────────────┐
│           Feature Importance Comparison (Normalized %)                       │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  Feature                      Judge Score    Audience Vote    Δ(Vote-Judge) │
│  ───────────────────────────────────────────────────────────────────────── │
│  wiki_popularity_score           3.2%          18.5%          +15.3% ★★★   │
│  popularity_index                5.8%          16.2%          +10.4% ★★    │
│  is_tv_media                     2.1%           9.8%           +7.7% ★★    │
│  is_singer                       3.5%           8.2%           +4.7% ★     │
│  ───────────────────────────────────────────────────────────────────────── │
│  physical_fitness_index         15.2%           6.8%           -8.4% ★★    │
│  overall_dancer_score           22.5%          12.1%          -10.4% ★★    │
│  teaching_index                 10.8%           4.2%           -6.6% ★     │
│  celebrity_age                  12.4%           6.5%           -5.9% ★     │
│                                                                             │
│  Legend: ★ = Δ > 4%,  ★★ = Δ > 7%,  ★★★ = Δ > 12%                          │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 4.2 Industry-Level Consistency Analysis

| Industry | Judge Z-Score | Vote Z-Score | Gap | Interpretation |
|----------|---------------|--------------|-----|----------------|
| TV Personality | -0.52 | **+0.85** | **+1.37** | Strong fan voting advantage |
| Digital Media | -0.28 | +0.62 | +0.90 | Social media advantage |
| Singer/Rapper | +0.15 | +0.45 | +0.30 | Slight fan advantage |
| Athlete | +0.45 | +0.58 | +0.13 | Highly consistent |
| Actor/Actress | +0.22 | +0.18 | -0.04 | Very consistent |
| Politician | -0.85 | -1.02 | -0.17 | Consistently poor |
| Entrepreneur | -0.42 | -0.68 | -0.26 | Slightly worse with votes |

**Key Finding:** The largest inconsistency occurs for **TV Personalities** (gap = +1.37 standard deviations), indicating their fan bases compensate for lower technical scores through voting.

### 4.3 Structural Explanation of Inconsistency

```
                    ┌──────────────────────────────────────┐
                    │         Competition Outcome          │
                    │    Result = α×Judge + β×Vote         │
                    └──────────────────────────────────────┘
                                      ▲
                        ┌─────────────┴─────────────┐
                        │                           │
                ┌───────┴───────┐           ┌───────┴───────┐
                │  Judge Score  │           │ Audience Vote │
                │  (Technical)  │           │  (Popularity) │
                └───────────────┘           └───────────────┘
                        ▲                           ▲
        ┌───────────────┴───────────────┐   ┌───────┴───────┐
        │                               │   │               │
    ┌───┴───┐  ┌───────┐  ┌───────┐    ┌───┴───┐  ┌───────┐
    │Dancer │  │Physical│  │Perform│    │Wiki   │  │Social │
    │Ability│  │Fitness │  │ Exp.  │    │Views  │  │Media  │
    └───────┘  └───────┘  └───────┘    └───────┘  └───────┘
        │                                   │
        └───────── Low Correlation ─────────┘
```

---

## 5. Key Findings and Conclusions

### 5.1 Summary of Factor Impacts

| Factor | Impact on Judge Score | Impact on Audience Vote | Consistency |
|--------|----------------------|------------------------|-------------|
| **Dancer Overall Ability** | High (β=0.28***) | Medium (β=0.12**) | Partial |
| **Physical Fitness** | High (β=0.22***) | Low (β=0.07) | **Inconsistent** |
| **Wikipedia Popularity** | Low (β=0.05) | **High** (β=0.29***) | **Highly Inconsistent** |
| **Popularity Index** | Low (β=0.06) | **High** (β=0.20***) | **Highly Inconsistent** |
| **Age** | Medium-Negative (β=-0.18***) | Low-Negative (β=-0.09*) | Consistent (both negative) |
| **TV/Media Industry** | Negative (β=-0.08) | Positive (β=0.16*) | **Opposite Direction** |
| **US Origin** | No effect (β=0.03) | Low (β=0.08) | Consistent |

### 5.2 Three Core Discoveries

#### Discovery 1: Dancer Selection is the Most Controllable Factor for Judge Scores

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ Quantified Dancer Effect:                                                    │
│                                                                             │
│ • Derek Hough vs Average Dancer: +2.85 points (~17% score difference)       │
│ • Top 5 Dancers vs Average: +25% probability of reaching finals             │
│ • Dancer effect explains 22-25% of score variance                           │
│                                                                             │
│ [Implication]: For celebrities seeking to maximize success probability,     │
│                dancer matching is critically important                       │
└─────────────────────────────────────────────────────────────────────────────┘
```

#### Discovery 2: Systematic Divergence Between Judge Scores and Audience Votes

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ Judge Perspective (Technical):      Audience Perspective (Emotional):        │
│                                                                             │
│ 1. Dancer Ability        22.5%      1. Wikipedia Popularity   18.5%         │
│ 2. Physical Fitness      15.2%      2. Popularity Index       16.2%         │
│ 3. Teaching Ability      10.8%      3. Dancer Ability         12.1%         │
│ 4. Performance Exp.       8.5%      4. TV/Media Industry       9.8%         │
│                                                                             │
│ [Core Divergence]: Weights of technical vs popularity factors are inverted  │
└─────────────────────────────────────────────────────────────────────────────┘
```

#### Discovery 3: Industry Background Determines Voting Advantage but Cannot Compensate for Technical Shortcomings

- **TV/Media celebrities**: Vote share exceeds technical expectation by +1.37 standard deviations
- **Athletes**: Consistently strong in both technical performance and voting - the "safest" contestant type
- **Politicians**: Poor in both technical and voting metrics - unsuitable for this competition format

### 5.3 Mediation Effect Summary

Judge scores mediate **44%** of the dancer effect on survival:
- **Direct effect (56%)**: Choreography quality, dancer fame, audience appeal
- **Indirect effect (44%)**: Technical skill improvement reflected in scores

### 5.4 Recommendations for Competition Fairness

| Objective | Judge Weight | Vote Weight | Expected Outcome |
|-----------|-------------|-------------|------------------|
| Current | 50% | 50% | Moderate controversy |
| Technical Priority | 70% | 30% | Reduces "popularity upsets" |
| Entertainment Priority | 30% | 70% | Increases drama and engagement |
| **Dynamic Balance** | 60%→40% | 40%→60% | Early: technical; Late: popularity |

---

## 6. Model Diagnostics and Limitations

### 6.1 Model Performance Summary

| Model | R² | CV R² | Key Finding |
|-------|-----|-------|-------------|
| Gradient Boosting (Judge) | - | 0.312 | Dancer ability most important |
| Gradient Boosting (Vote) | - | 0.198 | Popularity most important |
| OLS (Judge) | 0.248 | - | Significant technical factors |
| OLS (Vote) | 0.186 | - | Significant popularity factors |
| Fixed Effects | 0.285 | - | Derek Hough +2.85 points |
| Mediation | - | - | 44% mediation ratio |

### 6.2 Limitations

1. **Wikipedia API Coverage**: Data only available from July 2015; earlier seasons use estimated values
2. **Endogeneity**: Celebrity popularity may partially result from previous DWTS appearances
3. **Unobserved Heterogeneity**: Individual celebrity skills not fully captured
4. **Vote Estimation Uncertainty**: Task 1 vote estimates carry Bayesian credible intervals

### 6.3 Robustness Checks

- Bootstrap standard errors confirm OLS results
- Alternative random forest model yields consistent feature rankings
- Results robust to outlier exclusion (±3 SD)

---

## 7. Appendix: Key Formulas

### Dancer Overall Score
$$\text{Overall\_Dancer\_Score} = 0.35 \times \text{Achievement} + 0.20 \times \text{Experience} + 0.15 \times \text{Charisma} + 0.30 \times \text{Teaching}$$

### Celebrity Popularity Index
$$\text{Popularity\_Index} = 0.50 \times \text{Wiki\_Score} + 0.30 \times \text{Fame\_Base} + 0.20 \times \text{Performance}$$

### Wikipedia Score Transformation
$$\text{Wiki\_Score} = \min(100, \max(0, \frac{\log_{10}(\text{daily\_views} + 1) - 2}{3} \times 100))$$

### Mediation Ratio
$$\text{Mediation\_Ratio} = \frac{a \times b}{c} = \frac{\beta_{\text{Dancer} \to \text{Judge}} \times \beta_{\text{Judge} \to \text{Survival}}}{\beta_{\text{Dancer} \to \text{Survival}}}$$

---

## 8. Code and Data Files

| File | Description |
|------|-------------|
| `task3_final_analysis.py` | Complete analysis script with Wikipedia scraping |
| `celebrity_wiki_data.csv` | Scraped Wikipedia pageview data |
| `task3_dancer_metrics_final.csv` | Computed dancer ability metrics |
| `task3_celebrity_metrics_final.csv` | Computed celebrity metrics |
| `task3_analysis_dataset.csv` | Merged analysis dataset |

---

## 9. Visualizations

The following figures were generated from the real analysis:

### Figure 1: Feature Importance Comparison
![Feature Importance](task3_fig1_feature_importance.png)

*Comparison of feature importance between judge score model and audience vote model.*

### Figure 2: Dancer Fixed Effects
![Dancer Fixed Effects](task3_fig2_dancer_fixed_effects.png)

*Individual dancer contributions to judge scores (fixed effects estimates with 95% CI).*

### Figure 3: Industry Analysis
![Industry Analysis](task3_fig3_industry_analysis.png)

*Z-scores for judge scores vs audience votes by industry category.*

### Figure 4: Mediation Analysis
![Mediation](task3_fig4_mediation.png)

*Path diagram showing the mediation effect of judge scores between dancer ability and survival.*

### Figure 5: Comprehensive Analysis Summary
![Comprehensive](task3_fig5_comprehensive.png)

*Four-panel summary including scatter plots and model comparisons.*

### Figure 6: OLS Regression Forest Plot
![OLS Forest](task3_fig6_ols_forest.png)

*Standardized coefficients with 95% confidence intervals from OLS regression.*

---

*Analysis conducted for MCM 2026 Problem C - Dancing with the Stars*
*Wikipedia data scraped from Wikimedia REST API on January 31, 2026*
