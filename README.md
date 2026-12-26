
# 🌙 Zippto Night Owl Analytics

### Evaluating Late-Night Delivery Profitability and Free-Delivery Incentives

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)

## 1. Project Overview

Zippto Night Owl Analytics is an end-to-end business intelligence and data analytics project developed for the Data Analyst (Gen AI) hiring assessment.

Zippto, a quick-commerce grocery delivery platform, introduced midnight-to-4 AM delivery across four Indian cities and waived delivery charges for a randomly selected group of customers.

The project investigates whether late-night delivery creates sustainable business value or increases order volume at the expense of profitability.

The analysis combines data engineering, SQL, unit economics, statistical experimentation, demand forecasting, interactive visualization and AI-assisted analytics to support evidence-based business decisions.

## 2. Project Deliverables

| Deliverable | Link |
|---|---|
| Live Streamlit Dashboard | [Launch Dashboard](https://zippto-night-owl-analytics-ncjgmfzv46p7pgtdvqkyjq.streamlit.app/) |
| Final Analytical Report | [View Report](reports/Final_Report.pdf) |
| CFO Decision Memo | [View Memo](reports/CFO_Memo.pdf) |
| SQL Business Queries | [View SQL](sql/business_questions.sql) |
| Business Question Answers | [View Results](outputs/business_answers.csv) |
| AI Judgment and Validation | [View Documentation](reports/AI_Judgment.md) |

## 3. Business Objectives

- Evaluate the profitability of late-night grocery delivery.
- Compare daytime and nighttime operational performance.
- Identify profitable and underperforming cities.
- Measure the causal impact of free delivery through randomized A/B experimentation.
- Investigate customer retention and repeat ordering behaviour.
- Determine whether promotional effectiveness declines over time.
- Forecast short-term nighttime demand.
- Provide actionable recommendations for management.

## 4. Dataset Overview

The analysis uses the Zippto Night Owl v1.1 assessment dataset, covering 16 weeks of grocery delivery operations.

| Dataset | Records |
|---|---:|
| Raw order events | 340,249 |
| Customers | 42,000 |
| Stores | 28 |
| Riders | 240 |
| Experiment assignments | 42,000 |
| Hourly rider cost records | 24 |
| Cleaned delivered orders | 316,981 |

### Geographic Coverage

- Bengaluru
- Mumbai
- Gurugram
- Hyderabad

### Analytical Definitions

- Night delivery: 00:00 to 04:00 IST, excluding 04:00.
- Day delivery: All remaining hours.
- Launch date: 28 September 2026.
- Primary analysis population: Cleaned delivered orders.
- Experiment population: All assigned customers, including customers who placed no night orders.

## 5. Data Quality and Cleaning

The raw dataset contained realistic operational data quality issues that required systematic cleaning.

| Data Quality Issue | Affected Records | Resolution |
|---|---:|---|
| UTC timestamps | 102,224 | Converted into IST |
| Night/day classification changes | 17,710 | Reclassified using corrected timestamps |
| Inconsistent city names | 102,359 | Standardized city aliases |
| Duplicate order IDs | 3,702 | Normalized and deduplicated |
| Test events after deduplication | 900 | Excluded from analysis |
| Refund events | 10,005 | Linked to original delivered orders |
| Cancelled orders after cleaning | 8,661 | Excluded from delivered-order analysis |
| Missing promo codes in delivered orders | 259,991 | Treated as no promotion |

### Data Reconciliation

```text
Raw order events              340,249
Less: Duplicate rows           -3,702
Less: Test transactions          -900
Less: Refund events           -10,005
Less: Cancelled orders         -8,661
-------------------------------------
Cleaned delivered orders      316,981
```

Refund events were retained as financial adjustments to their original orders rather than counted as separate customer purchases.

Timestamp normalization was particularly important because incorrect timezone conversion directly affects the identification of midnight orders.

## 6. Key Business Findings

| Performance Indicator | Result |
|---|---:|
| Clean delivered orders | 316,981 |
| Post-launch delivered orders | 173,726 |
| Post-launch night orders | 29,343 |
| Post-launch day orders | 144,383 |
| Night order share | 16.89% |
| Night average order value | ₹475.08 |
| Day average order value | ₹575.30 |
| Night on-time delivery | 80.31% |
| Day on-time delivery | 66.58% |
| Night contribution margin per order | -₹21.52 |
| Day contribution margin per order | ₹97.17 |
| Night repeat rate | 85.72% |
| Night refund rate | 2.72% |
| Day refund rate | 1.81% |
| Free-delivery frequency lift | 14.85% |
| Four-week night demand forecast | 14,152 orders |

The results indicate that night delivery attracts repeat customers and achieves relatively strong delivery performance, but currently operates at a negative contribution margin.

## 7. Unit Economics

Contribution margin was calculated using the financial assumptions supplied in the assessment cost sheet.

### Revenue Calculation

```text
Net Revenue =
    0.22 × (GMV - Discount)
    + Delivery Fee
```

### Contribution Margin

```text
Contribution Margin =
    Net Revenue
    - Rider Cost
    - Packaging Cost
    - Allocated Night Store Cost
```

### Cost and Profitability Comparison

| Component per Order | Day | Night |
|---|---:|---:|
| Gross order value | ₹575.30 | ₹475.08 |
| Net revenue | ₹138.99 | ₹113.71 |
| Rider cost | ₹34.81 | ₹58.00 |
| Packaging cost | ₹7.00 | ₹7.00 |
| Night store cost | ₹0.00 | ₹70.23 |
| Contribution margin | ₹97.17 | -₹21.52 |

The fixed-cost ledger includes all 896 eligible store-nights.

Total night store operating cost: **₹20,60,800**

Total post-launch night contribution loss: **approximately ₹6.32 lakh**

### City-Level Night Profitability

| City | Contribution Margin per Night Order |
|---|---:|
| Bengaluru | -₹1.77 |
| Mumbai | -₹9.41 |
| Gurugram | -₹50.65 |
| Hyderabad | -₹52.14 |

Bengaluru is closest to break-even, while Hyderabad records the lowest contribution margin per night order.

The primary margin calculation follows the supplied cost sheet. Refund-adjusted profitability is evaluated separately as a sensitivity analysis.

## 8. A/B Experiment Analysis

The randomized experiment evaluates the effectiveness of free nighttime delivery.

### Experiment Groups

| Group | Assigned Customers |
|---|---:|
| Free Delivery | 21,098 |
| Control | 20,902 |
| Total | 42,000 |

The analysis uses an intent-to-treat approach to preserve the original randomization and avoid excluding inactive customers.

### Randomization Validation

- Sample ratio mismatch test: p = 0.3389
- City distribution balance test: p = 0.4925
- Pre-experiment order frequency and GMV balance checks
- Standardized mean difference analysis
- Delivery-fee compliance checks

Customer tenure showed a statistically significant but small imbalance, which was documented as an analytical limitation.

### Experiment Results

| Metric | Free Delivery | Control |
|---|---:|---:|
| Night orders per assigned user | 0.7467 | 0.6501 |
| Night conversion rate | 21.53% | 21.18% |
| Night AOV | ₹475.54 | ₹474.54 |
| Night contribution per assigned user | -₹24.58 | -₹5.41 |
| Night contribution per order | -₹32.91 | -₹8.31 |

**Relative frequency lift:** 14.85%

**95% confidence interval:** 10.09% to 19.83%

The frequency increase is statistically significant. However, the conversion-rate and average-order-value differences are not statistically significant.

Free delivery increased order frequency but reduced contribution margin, indicating that additional order volume did not translate into profitable growth.

## 9. Novelty Effect Analysis

The weekly experiment results were examined to determine whether the initial promotional effect persisted.

| Post-Launch Week | Frequency Lift |
|---|---:|
| Week 1 | 36.57% |
| Week 2 | 27.19% |
| Week 3 | 12.05% |
| Week 4 | 14.42% |
| Week 5 | 10.19% |
| Week 6 | 12.51% |
| Week 7 | 7.47% |
| Week 8 | -0.03% |

The declining treatment advantage is consistent with a novelty effect, although the analysis cannot establish the precise behavioural mechanism responsible for the decline.

## 10. Customer Behaviour Analysis

An additional analysis investigates whether nighttime customers also order more frequently during daytime hours.

| Customer Segment | Customers | Day Orders per User |
|---|---:|---:|
| Night customers | 8,968 | 3.439 |
| Non-night customers | 33,032 | 3.437 |

The observed difference is negligible.

Since these customer segments are defined using post-launch behaviour, this comparison is descriptive rather than causal.

## 11. Four-Week Demand Forecast

Two forecasting approaches were compared using historical nighttime demand.

| Forecasting Model | Holdout MAE |
|---|---:|
| Weekday average baseline | 23.40 |
| Seasonal naive | 19.36 |

The seasonal-naive model was selected because it achieved a lower out-of-sample forecasting error.

### Forecast Results

- Forecast horizon: 28 days
- Forecast period: 23 November – 20 December 2026
- Estimated total demand: 14,152 night orders
- Estimated average daily demand: 505.43 orders

Approximate prediction ranges are provided to communicate uncertainty.

The forecast assumes broadly similar operating conditions and should be recalculated if pricing policies, store availability or customer demand change.

## 12. Interactive Streamlit Dashboard

The application provides a multipage analytical interface for business stakeholders.

### Dashboard Modules

1. Executive Overview
2. Unit Economics
3. Experiment Analysis
4. Data Quality
5. Business Questions
6. Customer Analytics and Forecast
7. Ask AI

### Interactive Capabilities

- Key performance indicator cards
- City-wise performance comparisons
- Day versus night analysis
- Weekly demand and experiment trends
- Contribution margin analysis
- Customer repeat-rate analysis
- Interactive forecasting charts
- Detailed analytical drill-down
- Downloadable CSV results

### Dashboard Filters

- City
- Hour band
- Week
- Experiment group

**Live Application:**  
https://zippto-night-owl-analytics-ncjgmfzv46p7pgtdvqkyjq.streamlit.app/

## 13. AI-Assisted Analytics

The Ask AI module allows stakeholders to investigate business metrics through natural-language questions.

Example questions include:

- Which city has the lowest nighttime contribution margin?
- Are night orders profitable?
- What is the impact of free delivery?
- How do day and night order values differ?

The assistant uses calculated business aggregates and supporting analytical tables to reduce the risk of unsupported answers.

### Operating Modes

- Deterministic analytics fallback
- Optional external OpenAI API integration

The deterministic fallback has been tested successfully. External LLM-generated responses have not yet been independently verified.

## 14. Responsible AI and Validation

AI assistance was used for code development, SQL structuring, analytical documentation and dashboard implementation.

Suggestions were evaluated against:

- Original dataset definitions
- SQL query results
- Data reconciliation checks
- Statistical calculations
- Automated validation tests

### Example of a Corrected Analytical Approach

| Deduplication Approach | Delivered Orders |
|---|---:|
| Exact-row deduplication candidate | 319,394 |
| Validated order-ID deduplication | 316,981 |
| Overcount | 2,413 |

Exact-row deduplication failed to identify repeated order IDs with different timestamp representations or city spellings.

The corrected approach standardizes the relevant fields, checks duplicate consistency and deduplicates using order IDs.

This demonstrates why AI-assisted analytical suggestions must be validated against the underlying data.

## 15. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and analytical development |
| Pandas | Data cleaning and transformation |
| NumPy | Numerical computation |
| SQLite | Analytical database |
| SQL | Business queries and aggregation |
| SciPy | Statistical hypothesis testing |
| Streamlit | Interactive dashboard |
| Plotly | Data visualization |
| OpenAI API | Optional AI-generated explanations |
| ReportLab | PDF report generation |
| Pytest | Automated validation |
| Git and GitHub | Version control and project hosting |

## 16. Project Architecture

```mermaid
flowchart TD
    A[Raw Dataset] --> B[Data Cleaning]
    B --> C[SQLite Database]
    C --> D[SQL Business Questions]
    C --> E[Unit Economics]
    C --> F[A/B Experiment]
    C --> G[Customer Analytics and Forecast]
    D --> H[Validated Analytical Outputs]
    E --> H
    F --> H
    G --> H
    H --> I[Streamlit Dashboard]
    H --> J[Ask AI]
    H --> K[Business Report and CFO Memo]
    L[Automated Tests] --> H
```

## 17. Project Structure

```text
Zippto-Night-Owl-Analytics/
│
├── app.py
├── setup_project.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── .streamlit/       # Streamlit configuration
├── data/             # Dataset files
├── src/              # Analytical pipeline modules
├── sql/              # Executable business queries
├── outputs/          # Generated analytical results
├── reports/          # PDF reports and AI documentation
└── tests/            # Automated validation tests
```

## 18. Installation and Local Setup

### Clone the Repository

```bash
git clone https://github.com/Dattuking/Zippto-Night-Owl-Analytics.git
cd Zippto-Night-Owl-Analytics
```

### Create a Virtual Environment

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activate on Linux or macOS:

```bash
source .venv/bin/activate
```

### Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Prepare the Dataset

```bash
python setup_project.py
```

### Run the Dashboard

```bash
python -m streamlit run app.py
```

Open the local dashboard at:

```text
http://localhost:8501
```

### Optional AI Configuration

Configure the OpenAI API key through environment variables or Streamlit Secrets if external LLM functionality is required.

Never commit API keys or other credentials to GitHub.

The deterministic analytics fallback remains available without an API key.

## 19. Automated Testing

Run the validation suite using:

```bash
python -m pytest tests -v
```

The tests cover:

- Delivered-order counts
- Duplicate order IDs
- Test-order exclusion
- City standardization
- Refund validation
- Net GMV calculations
- Post-launch order counts
- Contribution margin
- Fixed store costs
- Business question results
- Experiment analysis
- Forecast generation
- AI validation
- Report availability

**Recorded local validation result: 17 tests passed.**

## 20. Business Recommendation

Based on the financial analysis and randomized experiment results:

1. Discontinue the blanket free-delivery incentive.
2. Evaluate a targeted paid-night pilot in Bengaluru and Mumbai.
3. Review nighttime store coverage in Gurugram and Hyderabad.
4. Monitor customer retention, contribution margin and delivery performance.
5. Conduct further controlled experiments before expanding nighttime operations.

Night delivery demonstrates customer demand, but the current operating model does not generate positive contribution margin.

## 21. Limitations

- The post-launch observation period covers only eight weeks.
- The experiment identifies the effect of free delivery, not the causal effect of launching night delivery itself.
- Allocated fixed store costs may not be entirely avoidable.
- Secondary experiment outcomes are exploratory.
- Customer cohort comparisons may contain selection bias.
- Forecast accuracy depends on future operating conditions.
- External LLM-generated responses have not yet been independently verified.

## 22. Future Enhancements

- Automated data quality monitoring
- City-level demand forecasting
- Dynamic delivery-fee optimization
- Store-level profitability optimization
- Longer-term customer retention analysis
- Additional controlled pricing experiments
- Expanded validation of external LLM responses

## 23. Author

**Venkata Datta Sai Krishna Kona**

B.Tech – Computer Science and Engineering  
Specialization: Artificial Intelligence and Machine Learning  
Amrita Vishwa Vidyapeetham, Amaravati Campus  
Batch: 2022–2026

Data Science and Analytics | Python | SQL | Machine Learning | Generative AI

- GitHub: [Dattuking](https://github.com/Dattuking)
- LinkedIn: [Venkata Datta Sai Krishna Kona](https://www.linkedin.com/in/dattu2004/)

---

*Developed as part of the Data Analyst (Gen AI) hiring assessment – December 2026.*

*All analytical findings are based on the supplied assessment dataset and documented financial assumptions.*
