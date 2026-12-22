# AI Judgment and Validation (M7)

## 1. Objective

Generative AI was used as a technical assistant during the development of the Zippto Night Owl Analytics project. All important business findings were verified against the original dataset, business definitions, and cost sheet.

## 2. Where AI Helped

AI assisted in the following areas:

- Dataset inspection and identification of data quality issues.
- Python code generation for data cleaning and feature engineering.
- SQLite database creation and SQL query optimization.
- Contribution margin and unit economics calculations.
- A/B experiment design and statistical analysis.
- Confidence interval and hypothesis testing implementation.
- Streamlit dashboard development.
- Demand forecasting model selection.
- CFO memo and business report preparation.

## 3. How AI Outputs Were Validated

AI-generated code and recommendations were validated through:

- Raw and cleaned order count reconciliation.
- Verification of unique order IDs.
- UTC-to-IST timestamp conversion checks.
- Standardization of inconsistent city names.
- Validation of refund-to-parent-order relationships.
- Reconciliation of rider, packaging, and night store costs.
- Execution and verification of all 12 SQL business questions.
- Randomization balance and hypothesis testing.
- Forecast evaluation using held-out data.
- Comparison of dashboard KPIs with SQL results.

## 4. Example of an Incorrect AI-Generated Approach

A naive AI-generated approach using exact-row deduplication was deliberately tested.

### Incorrect approach

```python
candidate = raw.drop_duplicates()

candidate = candidate[
    (candidate["status"] == "DELIVERED")
    & (~candidate["is_test"])
]
```

This approach failed because duplicate order records sometimes contained different city spellings or timestamp representations.

### Validation results

| Metric | Result |
|---|---:|
| Incorrect delivered order count | 319,394 |
| Validated delivered order count | 316,981 |
| Overcount | 2,413 |
| Actual duplicate order rows removed | 3,702 |

### Corrected approach

The appropriate cleaning process was:

1. Convert UTC timestamps to IST.
2. Standardize city aliases.
3. Verify consistency between duplicate business records.
4. Remove duplicate records using order_id.
5. Exclude test and cancelled orders.
6. Link refund events to their original delivered orders.

The incorrect candidate was executed, measured, and rejected. The results are reproducible through `src/ai_validation.py` and `outputs/ai_validation.json`.

## 5. Responsible Gen AI Chatbot

The Ask AI feature uses a data-grounded approach.

- Business metrics are calculated from the cleaned dataset.
- Only aggregated analytical results are supplied to the optional language model.
- The model is instructed not to fabricate numerical results.
- Supporting data tables are displayed alongside generated explanations.
- A deterministic analytics fallback is available when the API is unavailable.
- API credentials are not hardcoded or committed to GitHub.
- AI responses should be verified against the displayed analytical results.

## 6. Limitations

- AI-generated code may contain logical or statistical errors.
- Generated business interpretations may overlook important assumptions.
- The demand forecast is based on limited historical observations.
- The A/B experiment estimates the effect of free delivery, not the causal effect of launching night delivery.
- High customer repeat rates alone do not establish habit formation.
- Optional external LLM responses require independent verification.

## 7. Conclusion

Generative AI accelerated project development, but it was not treated as an authoritative source of numerical results. Dataset inspection, reproducible SQL queries, statistical validation, and reconciliation checks formed the foundation of the final business conclusions.

The project demonstrates responsible AI-assisted analytics, with emphasis on accuracy, transparency, reproducibility, and human judgment.