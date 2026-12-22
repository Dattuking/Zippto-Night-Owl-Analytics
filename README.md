# Zippto Night Owl Analytics

An end-to-end Data Analyst (Gen AI) project evaluating the profitability of midnight grocery delivery and the effectiveness of free-delivery incentives.

## Business Objective

Determine whether night delivery generates profitable growth and whether the free-delivery experiment should continue.

## Technology Stack

- Python
- Pandas and NumPy
- SQLite and SQL
- SciPy
- Streamlit
- Plotly
- OpenAI API (optional)
- ReportLab
- Pytest

## Key Findings

- Clean delivered orders: 316,981
- Post-launch night orders: 29,343
- Night order share: 16.89%
- Night contribution margin: -INR 21.52 per order
- Day contribution margin: INR 97.17 per order
- Night repeat rate: 85.72%
- Free-delivery frequency lift: 14.85%
- Forecasted four-week night demand: 14,152 orders

## Business Recommendation

Discontinue blanket free delivery and evaluate a targeted paid-night operating model before further expansion.

## Project Features

- Data quality audit
- Twelve business questions with executable SQL
- City-wise and hourly unit economics
- Randomized A/B experiment analysis
- Statistical significance and confidence intervals
- Novelty effect analysis
- Customer daytime behavior analysis
- Four-week demand forecast
- Interactive Streamlit dashboard
- Gen AI assistant with aggregate-data grounding
- CFO decision memo
- Automated validation tests

## Project Structure

```text
Zippto-Night-Owl-Analytics/
├── app.py
├── setup_project.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
├── data/
├── src/
├── sql/
├── outputs/
├── reports/
└── tests/
```

## Installation

```bash
python -m venv .venv
pip install -r requirements.txt
```

## Prepare the Data

```bash
python setup_project.py
```

Generate the reports:

```bash
python src/generate_reports.py
```

## Run the Dashboard

```bash
python -m streamlit run app.py
```

## Run Automated Tests

```bash
python -m pytest tests -v
```

Validation result: 17 tests passed on the local dataset.

## Reports

- [Final Analytical Report](reports/Final_Report.pdf)
- [CFO Decision Memo](reports/CFO_Memo.pdf)
- [AI Judgment](reports/AI_Judgment.md)
- [Business Question Answers](outputs/business_answers.csv)

## Responsible AI

AI-assisted code and analytical suggestions were verified using the original dataset, SQL queries, reconciliation checks, and statistical tests.

An incorrect exact-row deduplication candidate overcounted delivered orders by 2,413. The issue was identified and corrected through validation.

The optional chatbot requires an OpenAI API key for generated explanations. Deterministic analytics is available without an API key.

## Author

**Venkata Datta Sai Krishna Kona**

B.Tech Computer Science and Engineering (AI & ML)

Amrita Vishwa Vidyapeetham

GitHub: https://github.com/Dattuking

LinkedIn: https://www.linkedin.com/in/dattu2004/