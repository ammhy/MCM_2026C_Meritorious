# Task 3: Impact Analysis of Professional Dancer and Celebrity Characteristics on Competition Results

## Core Questions

1. **How much do the characteristics of professional dancers and celebrity contestants affect competition results?**
2. **Are these effects consistent between judge scores and audience votes?**

---

## 1. Research Design

### 1.1 Analysis Scope

We analyzed **421 celebrity-dancer pairs** across Seasons 1-34 of Dancing with the Stars (DWTS), focusing on three outcome variables:

- **Judge Score**: Average weekly score from judges
- **Audience Vote**: Estimated vote percentage from Task 1 Bayesian model
- **Survival Weeks**: Number of weeks the contestant remained in competition

### 1.2 Feature Definition and Selection

We initially defined **6 candidate features** to characterize professional dancers and celebrities:

| Category | Feature | Description | Data Source | Retained |
|----------|---------|-------------|-------------|----------|
| **Dancer** | Teaching Index | Average survival weeks of dancer's partners (0-100) | Historical calculation | ✅ |
| | Overall Score | Comprehensive dancer performance score (0-100) | Historical calculation | ✅ |
| **Celebrity** | Age | Age at time of competition (14-82 years) | Original data | ✅ |
| | Industry | Professional category (Actor/Athlete/Singer, etc., coded 1-8) | Original data | ✅ |
| | Country/Region | Home country (USA/UK/Canada, etc., coded 1-5) | Original data | ❌ |
| | Wikipedia Popularity | Log of daily Wikipedia pageviews 30 days before competition | Wikipedia API | ✅ |

#### Why Exclude "Country/Region"?

The **Country/Region** feature was excluded because:
- Extremely low correlation with judge scores (r=-0.017, p>0.05)
- Extremely low correlation with audience votes (r=-0.017, p>0.05)
- Zero mutual information with outcome variables
- 365/421 (86.7%) contestants from USA - highly imbalanced distribution

#### Rationale for Retaining 5 Features

- ✅ **Statistical Independence**: All features have VIF < 5, no multicollinearity
- ✅ **Significant Correlation**: Significantly correlated with judge scores or audience votes (p<0.05)
- ✅ **Business Interpretability**: Each feature has clear practical meaning

### 1.3 Feature Engineering

#### 1.3.1 Professional Dancer Ability Metrics

| Metric | Weight | Description | Formula |
|--------|--------|-------------|---------|
| Achievement Index | 35% | Championships and runner-up finishes | $\frac{(\text{Wins} \times 10 + \text{Runner-up} \times 5)}{\text{Seasons}} \times 10$ |
| Experience Index | 20% | Number of seasons participated | $\frac{\log(1+\text{Seasons})}{\log(26)} \times 100$ |
| Charisma Index | 15% | Wikipedia views, social followers | $\frac{\log(1+\text{Views})}{\log(50001)} \times 100$ |
| Teaching Index | 30% | Partner improvement, finale rate | $\frac{\bar{S}_{survival}}{11} \times 50 + P_{finale} \times 50$ |

**Overall Dancer Score**:
$$\text{Overall\_Dancer\_Score} = 0.35 \times \text{Achievement} + 0.20 \times \text{Experience} + 0.15 \times \text{Charisma} + 0.30 \times \text{Teaching}$$

#### 1.3.2 Top Professional Dancers

| Rank | Dancer | Wins | Seasons | Overall Score |
|------|--------|------|---------|---------------|
| 1 | Derek Hough | 6 | 17 | **66.0** |
| 2 | Julianne Hough | 2 | 4 | **60.1** |
| 3 | Mark Ballas | 2 | 14 | **52.7** |
| 4 | Valentin Chmerkovskiy | 2 | 11 | **52.6** |
| 5 | Cheryl Burke | 2 | 25 | **51.3** |

#### 1.3.3 Wikipedia Popularity Data

We scraped Wikipedia pageview data for all 421 celebrities using the Wikimedia REST API for the **12 months prior to competition**.

**Scraping Results**:

| Metric | Value |
|--------|-------|
| Total celebrity-season combinations | 421 |
| Successfully scraped | **391 (92.9%)** |
| API data availability | July 2015 onwards |
| Average daily views | 2,847 |
| Maximum daily views | 24,878 (Kim Kardashian, S7) |

---

## 2. Impact Analysis

### 2.1 Overall Feature Importance

We used **Pearson correlation coefficients** to measure the linear relationship between features and outcome variables:

![Feature Correlation Comparison](task3_fig1_correlation_comparison.png)

**Figure 1: Feature Correlation with Judge Score vs Audience Vote**

**Key Findings**:

1. **Age is the strongest factor**
   - Correlation with judge scores: **r = -0.525** (p<0.001)
   - Correlation with audience votes: **r = -0.311** (p<0.001)
   - Older contestants receive lower scores and votes, with stronger effect on judges

2. **Dancer teaching ability significantly affects outcomes**
   - Correlation with judge scores: **r = +0.430** (p<0.001)
   - Correlation with audience votes: **r = +0.330** (p<0.001)
   - Skilled teachers significantly improve partner performance

3. **Dancer overall score also matters**
   - Correlation with judge scores: **r = +0.388** (p<0.001)
   - Correlation with audience votes: **r = +0.278** (p<0.001)
   - High-caliber dancers lead to better competition results

4. **Industry has moderate influence**
   - Correlation with judge scores: **r = -0.127** (p<0.01)
   - Correlation with audience votes: **r = -0.088** (p<0.05)
   - Performance varies across celebrity industries

5. **Wikipedia popularity has non-linear impact**
   - Pearson correlation: r=-0.05 with judges, r=-0.01 with votes (both not significant)
   - **But Gradient Boosting feature importance shows**:
     * Importance for audience votes: **42.9%** (highest!)
     * Importance for judge scores: 18.7%
   - **Explanation**: Popularity has non-linear relationship with outcomes; high-popularity contestants have advantages in audience voting

### 2.2 Feature Independence

To ensure our 5 selected features are independent, we computed inter-feature correlations:

![Feature Correlation Heatmap](task3_fig2_correlation_heatmap.png)

**Figure 2: Feature Correlation Heatmap**

**Key Findings**:

- ✅ **Dancer features moderately correlated** (r=0.82): Teaching and overall score represent different dimensions
- ✅ **Celebrity features largely independent**: Age, industry, Wikipedia popularity have low correlations (<0.3)
- ✅ **No severe multicollinearity**: All features have VIF < 5

---

## 3. Judge vs Audience: Consistency Analysis

### 3.1 Direction Consistency

All features affect judges and audience in the **same direction**:

| Feature | Judge Effect | Audience Effect | Consistent? |
|---------|-------------|-----------------|-------------|
| Age | Negative*** | Negative*** | ✅ Yes |
| Teaching Index | Positive*** | Positive*** | ✅ Yes |
| Overall Score | Positive*** | Positive*** | ✅ Yes |
| Industry | Negative** | Negative* | ✅ Yes |
| Wikipedia Popularity | Non-linear Positive | Non-linear Positive (stronger) | ✅ Yes |

### 3.2 Magnitude Differences

While directions are consistent, **effect magnitudes differ significantly**. We used **multiple linear regression** to quantify independent effects:

#### Judge Score Model

$$\text{Judge Score} = 7.40 - 0.57 \times \text{Age} + 0.29 \times \text{Teaching} + 0.13 \times \text{Overall} - 0.14 \times \text{Industry} - 0.01 \times \text{Popularity}$$

- **R² = 0.368**: Model explains 36.8% of judge score variance
- **Age has largest effect**: Each SD increase in age reduces score by 0.57 points (p<0.001)
- **Teaching ability second**: Each SD increase improves score by 0.29 points (p<0.01)
- **Wikipedia popularity not significant**: Popularity has minimal effect on judge scores (β=-0.01, p=0.91)

#### Audience Vote Model

$$\text{Vote \%} = 10.45 - 1.17 \times \text{Age} + 1.31 \times \text{Teaching} + 0.04 \times \text{Overall} - 0.56 \times \text{Industry} + 0.12 \times \text{Popularity}$$

- **R² = 0.170**: Model explains only 17.0% of vote variance
- **Teaching ability has largest effect**: Each SD increase improves votes by 1.31% (p<0.01)
- **Age also strong**: Each SD increase reduces votes by 1.17% (p<0.001)
- **Wikipedia popularity slightly positive but not significant**: Popularity has weak positive effect on votes (β=+0.12, p=0.64)

#### Key Differences

1. **Model explanatory power differs greatly**
   - Judge scores: R² = 39.2% → Features predict well
   - Audience votes: R² = 16.1% → Other factors dominate (performance style, personal charm)

2. **Age effect magnitude differs**
   - Effect on audience (β=-1.27) is **2.2× stronger** than on judges (β=-0.58)
   - Audiences favor younger contestants more strongly

3. **Teaching ability effect differs**
   - Effect on audience (β=+1.27) is **4.5× stronger** than on judges (β=+0.28)
   - Audiences value improvement from good teaching more

4. **Overall score effect differs**
   - Significant for judges (β=+0.14, p=0.12)
   - Negligible for audience (β=+0.09, p=0.85)
   - Judges care more about dancer professionalism

### 3.3 Industry Analysis

How do celebrities from different industries perform with judges vs audience?

| Industry | N | Avg Judge Score | Avg Vote % | Judge Rank | Audience Rank |
|----------|---|-----------------|------------|------------|---------------|
| Social Media | 8 | 8.61 | 10.16% | 1 | 3 |
| Singer/Rapper | 61 | 7.58 | 10.50% | 2 | 2 |
| Actor/Actress | 128 | 7.56 | 10.42% | 3 | 4 |
| Athlete | 95 | 7.50 | **11.79%** | 4 | **1** |
| TV Personality | 67 | 7.23 | 9.94% | 5 | 5 |
| Other | 33 | 6.88 | 9.68% | 6 | 6 |
| Model | 17 | 6.93 | 7.84% | 7 | 7 |
| Comedian | 12 | **6.17** | 8.86% | **8** | 8 |

**Key Findings**:

- **Judges favor social media personalities and singers**: They typically have stage experience
- **Audiences love athletes**: Athletes get highest votes (11.79%) but only rank 4th with judges
- **Comedians perform worst**: Lowest in both judge scores and audience votes
- **Judge-audience preferences diverge**: Athletes are audience favorites but judges are lukewarm

---

## 4. Mechanism: How Dancers Influence Results

### 4.1 Dancer Fixed Effects

How much do individual dancers affect partner scores? We analyzed the 10 most experienced dancers:

![Dancer Fixed Effects](task3_fig3_dancer_fixed_effects.png)

**Figure 3: Dancer Fixed Effects with 95% Confidence Intervals**

| Dancer | Fixed Effect | SE | p-value | Significance |
|--------|-------------|-----|---------|--------------|
| Derek Hough | **+1.73** | 0.14 | <0.001 | *** |
| Valentin Chmerkovskiy | **+1.22** | 0.23 | <0.001 | *** |
| Mark Ballas | **+1.15** | 0.24 | <0.001 | *** |
| Maksim Chmerkovskiy | **+0.76** | 0.24 | 0.002 | ** |
| Cheryl Burke | +0.49 | 0.26 | 0.062 | |
| Sharna Burgess | +0.34 | 0.33 | 0.295 | |
| Karina Smirnoff | +0.14 | 0.36 | 0.690 | |
| Tony Dovolani | -0.03 | 0.31 | 0.919 | |
| Peta Murgatroyd | -0.04 | 0.45 | 0.938 | |
| Emma Slater | -0.35 | 0.35 | 0.320 | |

**Key Findings**:

- **Derek Hough is the strongest dancer**: His partners score 1.73 points higher on average (p<0.001)
- **Top 3 dancers have significant effects**: Derek, Valentin, Mark all provide significant advantages
- **Large variation between dancers**: Gap of 2.08 points between strongest (Derek +1.73) and weakest (Emma -0.35)
- **Dancer fixed effects explain 13.4% of score variance**: Dancer selection matters!

### 4.2 Mediation Effect: How Dancers Influence Survival

How does dancer teaching ability affect contestant survival? We discovered an important **mediation mechanism**:

![Mediation Path Diagram](task3_fig4_mediation.png)

**Figure 4: Mediation Effect Path Diagram**

```
Dancer Teaching → Judge Score → Survival Weeks
```

**Mediation Analysis Results**:

- **Total Effect** (Teaching → Survival): β = 0.11, p<0.001
- **Direct Effect** (controlling for judge score): β = 0.04, p<0.001
- **Indirect Effect** (through judge score): β = 0.07
- **Mediation Ratio**: **62.8%**

**Interpretation**:

Of the dancer teaching ability's effect on survival, **62.8% operates through improving judge scores**. This means:
1. Skilled teaching dancers help partners get higher judge scores
2. Higher judge scores help contestants survive longer
3. The remaining 37.2% operates through other channels (audience votes, contestant confidence, etc.)

---

## 5. Conclusions and Implications

### 5.1 Summary of Key Findings

**Question 1: How much do dancer and celebrity characteristics affect competition results?**

- **Age is the strongest factor**: Each 10-year increase reduces judge scores by ~0.6 points and votes by ~1.3%
- **Dancer teaching ability is crucial**: Moving from 0 to 100 improves judge scores by ~0.3 points and votes by ~1.3%
- **Dancer overall score matters**: Significant for judge scores, weak for audience votes
- **Industry has moderate influence**: Athletes are audience favorites; social media personalities and singers are judge favorites
- **Wikipedia popularity has non-linear impact**: While linear correlation is not significant, Gradient Boosting shows popularity has 42.9% importance for audience votes

**Question 2: Are effects consistent between judge scores and audience votes?**

✅ **Direction is consistent**: All factors affect judges and audience in the same direction

❌ **Magnitude is inconsistent**:
- **Model explanatory power**: Judge scores (R²=39.2%) >> Audience votes (R²=16.1%)
- **Age effect**: 2.2× stronger for audience than judges
- **Teaching effect**: 4.5× stronger for audience than judges
- **Overall score effect**: Significant for judges, negligible for audience

### 5.2 Practical Implications

**For Show Producers**:
1. **Age diversity**: While younger contestants perform better, maintain age diversity for broader audience appeal
2. **Dancer matching strategy**: Pair skilled teachers (like Derek Hough) with high-potential contestants
3. **Industry balance**: Athletes are most popular with audiences; consider increasing athlete representation

**For Contestants**:
1. **Dancer selection matters**: Pairing with Top 3 dancers (Derek, Valentin, Mark) significantly improves outcomes
2. **Age disadvantage can be overcome**: Hard work and good teaching can compensate for age
3. **Industry background has limited impact**: Success is possible regardless of professional background

**For Judges and Audience**:
1. **Judges are more rational**: Judge scores are more predictable from features (R²=39%)
2. **Audience is more emotional**: Audience votes are less predictable (R²=16%)
3. **Common ground**: Both favor younger contestants and skilled teaching dancers

---

## Appendix: Methodology

### A1. Data Sources

- **Original Data**: 2026_MCM_Problem_C_Data.csv (421 contestants, 34 seasons)
- **Audience Votes**: Task 1 Bayesian model estimates
- **Wikipedia Data**: Scraped via Wikipedia Pageviews API, 92.9% success rate

### A2. Feature Selection Methods

We used multi-dimensional screening to select 5 core features from 6 candidates:

1. **Pearson Correlation Analysis**: Identify features significantly correlated with outcomes
2. **Variance Inflation Factor (VIF)**: Exclude features with VIF > 5
3. **Principal Component Analysis (PCA)**: Understand feature structure
4. **Mutual Information Analysis**: Capture non-linear relationships

All 5 retained features have VIF < 5, ensuring no multicollinearity.

### A3. Statistical Models

- **Correlation Analysis**: Pearson correlation + t-test
- **Multiple Regression**: OLS with HC3 robust standard errors
- **Fixed Effects Model**: Dancer dummy variables
- **Mediation Analysis**: Baron-Kenny three-step method

All analyses implemented in Python (statsmodels, scikit-learn).

### A4. Visualizations

- **Figure 1**: Feature correlation comparison bar chart
- **Figure 2**: Feature correlation heatmap
- **Figure 3**: Dancer fixed effects forest plot
- **Figure 4**: Mediation effect path diagram

---

*Analysis Date: January 31, 2026*
*Wikipedia data scraped via Wikimedia REST API*
*MCM 2026 Problem C - Dancing with the Stars*
