from pathlib import Path
import json
import html
import pandas as pd

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
REPORTS = ROOT / "reports"

REPORTS.mkdir(exist_ok=True)

# -----------------------------------
# 1. Load verified analytical outputs
# -----------------------------------

audit = pd.read_csv(
    OUTPUTS / "data_quality_audit.csv"
)

answers = pd.read_csv(
    OUTPUTS / "business_answers.csv"
)

economics = pd.read_csv(
    OUTPUTS / "financial_summary.csv"
)

city_economics = pd.read_csv(
    OUTPUTS / "city_unit_economics.csv"
)

experiment = pd.read_csv(
    OUTPUTS / "experiment_results.csv"
)

weekly = pd.read_csv(
    OUTPUTS / "weekly_experiment.csv"
)

behavior = pd.read_csv(
    OUTPUTS / "customer_behavior.csv"
)

balance = pd.read_csv(
    OUTPUTS / "experiment_balance.csv"
)

with open(
    OUTPUTS / "experiment_summary.json"
) as file:

    experiment_summary = json.load(file)

with open(
    OUTPUTS / "forecast_summary.json"
) as file:

    forecast = json.load(file)

with open(
    OUTPUTS / "ai_validation.json"
) as file:

    ai = json.load(file)

# -----------------------------------
# 2. Report styling
# -----------------------------------

styles = getSampleStyleSheet()

styles.add(
    ParagraphStyle(
        name="BodyCustom",
        fontName="Helvetica",
        fontSize=10,
        leading=15,
        spaceAfter=9
    )
)

styles.add(
    ParagraphStyle(
        name="TableCustom",
        fontName="Helvetica",
        fontSize=8,
        leading=11
    )
)

styles.add(
    ParagraphStyle(
        name="SQLCustom",
        fontName="Courier",
        fontSize=8,
        leading=11,
        wordWrap="CJK"
    )
)


def paragraph(text, style="BodyCustom"):

    return Paragraph(
        html.escape(str(text)).replace(
            "\n", "<br/>"
        ),
        styles[style]
    )


def heading(text):

    return paragraph(text, "Heading1")


def table_from_df(df, widths=None):

    rows = [list(df.columns)]

    for row in df.itertuples(
        index=False,
        name=None
    ):

        rows.append(list(row))

    rows = [
        [
            paragraph(value, "TableCustom")
            for value in row
        ]
        for row in rows
    ]

    table = Table(
        rows,
        colWidths=widths,
        repeatRows=1,
        hAlign="LEFT"
    )

    table.setStyle(TableStyle([

        (
            "BACKGROUND",
            (0, 0), (-1, 0),
            colors.HexColor("#BCE5DE")
        ),

        (
            "ROWBACKGROUNDS",
            (0, 1), (-1, -1),
            [
                colors.white,
                colors.HexColor("#F0F5F5")
            ]
        ),

        (
            "VALIGN",
            (0, 0), (-1, -1),
            "TOP"
        ),

        (
            "GRID",
            (0, 0), (-1, -1),
            0.4,
            colors.lightgrey
        ),

        (
            "BOTTOMPADDING",
            (0, 0), (-1, -1),
            7
        )

    ]))

    return table


def footer(canvas, doc):

    canvas.saveState()

    canvas.setFont("Helvetica", 8)

    canvas.setFillColor(
        colors.HexColor("#657786")
    )

    canvas.drawString(
        36, 25,
        "Zippto Night Owl | Data Analytics"
    )

    canvas.drawRightString(
        559, 25,
        f"Page {doc.page}"
    )

    canvas.restoreState()


def save_pdf(filename, content):

    doc = SimpleDocTemplate(
        str(REPORTS / filename),
        pagesize=A4,
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=42,
        title=filename,
        author="Venkata Datta Sai Krishna Kona"
    )

    doc.build(
        content,
        onFirstPage=footer,
        onLaterPages=footer
    )

# -----------------------------------
# 3. Calculate summary statistics
# -----------------------------------

night = economics[
    economics["hour_band"] == "Night"
].iloc[0]

day = economics[
    economics["hour_band"] == "Day"
].iloc[0]

night_loss = abs(night["total_margin"])

lift = experiment_summary[
    "frequency_lift_pct"
]

# -----------------------------------
# 4. Generate one-page CFO memo
# -----------------------------------

memo = [

    paragraph(
        "Zippto Night Owl - CFO Decision Memo",
        "Title"
    ),

    paragraph(
        "Prepared by: Venkata Datta Sai Krishna Kona"
    ),

    heading("Recommendation"),

    paragraph(
        "Discontinue blanket free delivery and "
        "conduct a targeted paid-night pilot, "
        "prioritizing Bengaluru and Mumbai. "
        "Evaluate reduced operating coverage in "
        "Hyderabad and Gurugram before expansion."
    ),

    heading("Three Pieces of Evidence"),

    paragraph(
        f"1. Night delivery generated a contribution "
        f"loss of INR {night_loss:,.2f} across "
        f"{night['orders']:,.0f} orders. "
        f"Night margin was INR "
        f"{night['margin_per_order']:.2f} per order, "
        f"compared with INR "
        f"{day['margin_per_order']:.2f} for day orders."
    ),

    paragraph(
        f"2. Free delivery increased night order "
        f"frequency by {lift:.2f}%, but reduced "
        f"variable margin per assigned customer "
        f"by INR 12.48. Conversion and average "
        f"order value did not improve significantly."
    ),

    paragraph(
        "3. The frequency advantage declined from "
        "36.57% in week 9 to approximately zero "
        "in week 16. Night repeat was high, but "
        "the randomized experiment showed no "
        "significant daytime ordering improvement."
    ),

    heading("Risks and Next Steps"),

    paragraph(
        "Reducing night coverage may affect delivery "
        "speed and retention. Allocated fixed costs "
        "may not be fully avoidable. The experiment "
        "estimates the effect of the fee waiver, "
        "not the causal effect of launching night delivery."
    ),

    paragraph(
        "Run a further four-week paid-night pilot "
        "with predefined profitability, repeat rate "
        "and on-time delivery targets before scaling."
    )
]

save_pdf("CFO_Memo.pdf", memo)

# -----------------------------------
# 5. Generate final report
# -----------------------------------

report = [

    paragraph(
        "ZIPPTO NIGHT OWL",
        "Title"
    ),

    paragraph(
        "Data Analyst (Gen AI) Assessment",
        "Heading1"
    ),

    paragraph(
        "Prepared by: Venkata Datta Sai Krishna Kona"
    ),

    paragraph(
        "Python | SQLite | Streamlit | Statistical "
        "Analysis | Generative AI"
    ),

    Spacer(1, 20),

    heading("Executive Summary"),

    paragraph(
        "This analysis evaluates the operational "
        "profitability of night delivery and the "
        "effectiveness of randomized free delivery."
    ),

    paragraph(
        f"Night delivery loses INR "
        f"{abs(night['margin_per_order']):.2f} "
        f"per order, while day delivery generates "
        f"INR {day['margin_per_order']:.2f}. "
        f"Free delivery increases frequency by "
        f"{lift:.2f}% but reduces profitability."
    ),

    heading("Business Decision"),

    paragraph(
        "End the blanket waiver and evaluate "
        "a smaller paid-night operating model."
    ),

    PageBreak(),

    heading("1. Data Quality"),

    paragraph(
        "The raw dataset contains duplicates, "
        "mixed timestamps, inconsistent city names, "
        "test transactions and negative refund events."
    ),

    table_from_df(
        audit[
            ["issue", "before", "affected", "after"]
        ],
        [210, 95, 95, 95]
    ),

    paragraph(
        "Raw events: 340,249. After excluding "
        "3,702 duplicate IDs, 900 test events, "
        "10,005 refund events and 8,661 cancellations, "
        "316,981 delivered orders remain."
    ),

    paragraph(
        "Exact duplicates (1,133) are included "
        "within the ID duplicate count. All 102,224 "
        "UTC rows were converted to IST. The 17,710 "
        "timestamp classification changes demonstrate "
        "the importance of timezone normalization."
    ),

    paragraph(
        "For normalization rows, 'after' means "
        "unresolved issues rather than remaining rows. "
        "Missing delivery minutes were associated "
        "with non-delivered statuses; none remained "
        "in the delivered-order dataset."
    ),

    PageBreak(),

    heading("2. Unit Economics"),

    paragraph(
        "Net revenue = 22% of (GMV - discount) "
        "+ delivery fee."
    ),

    paragraph(
        "Contribution margin = net revenue - rider "
        "cost - packaging - allocated night store costs."
    ),

    paragraph(
        "All 896 eligible store-nights were included "
        "in the cost ledger. Total fixed night store "
        "cost was INR 2,060,800. The observed dataset "
        "contained zero empty store-nights."
    ),

    table_from_df(
        city_economics[[
            "city",
            "hour_band",
            "total_orders",
            "revenue_per_order",
            "cost_per_order",
            "margin_per_order"
        ]].round(2),
        [80, 65, 75, 90, 90, 95]
    ),

    paragraph(
        "Refunds are linked to original orders and "
        "used for net GMV and refund rates. The main "
        "margin follows the supplied cost definition; "
        "refund-adjusted margin is a sensitivity analysis."
    )
]

# -----------------------------------
# 6. Include all 12 SQL answers
# -----------------------------------

for _, row in answers.iterrows():

    report.append(PageBreak())

    report.append(
        heading(
            f"3. Question {row['question_number']}"
        )
    )

    report.append(
        paragraph(row["question"])
    )

    report.append(
        paragraph("Verified Result", "Heading2")
    )

    result = pd.DataFrame(
        json.loads(row["answer"])
    )

    report.append(
        table_from_df(result)
    )

    report.append(Spacer(1, 12))

    report.append(
        paragraph("SQL Query", "Heading2")
    )

    report.append(
        paragraph(
            row["sql_query"],
            "SQLCustom"
        )
    )

# -----------------------------------
# 7. Experiment analysis
# -----------------------------------

report.extend([

    PageBreak(),

    heading("4. A/B Experiment"),

    paragraph(
        "All 42,000 assigned customers were included, "
        "including those who placed zero night orders. "
        "Sample ratio mismatch p-value: 0.339. "
        "City balance p-value: 0.492."
    ),

    table_from_df(
        balance.round(4),
        [100, 85, 85, 120, 105]
    ),

    paragraph(
        "Tenure shows a statistically significant "
        "but small imbalance (SMD -0.026)."
    ),

    table_from_df(
        experiment[[
            "metric",
            "free_delivery",
            "control",
            "difference",
            "p_value"
        ]].round({
            "free_delivery": 4,
            "control": 4,
            "difference": 4
        }),
        [155, 85, 85, 85, 85]
    ),

    paragraph(
        f"Night frequency lift: {lift:.2f}%. "
        f"95% CI: "
        f"{experiment_summary['lift_ci_lower']:.2f}% "
        f"to "
        f"{experiment_summary['lift_ci_upper']:.2f}%."
    ),

    paragraph(
        "Primary frequency effects are significant. "
        "Secondary outcome p-values are exploratory "
        "and unadjusted for multiple testing."
    ),

    PageBreak(),

    heading("5. Novelty Effect"),

    table_from_df(
        weekly[[
            "week",
            "free_delivery_frequency",
            "control_frequency",
            "lift_pct"
        ]].round(4),
        [70, 155, 155, 115]
    ),

    paragraph(
        "The weekly treatment advantage declines. "
        "The decline is consistent with a novelty "
        "effect but does not establish the mechanism."
    )
])

# -----------------------------------
# 8. Bonus analyses
# -----------------------------------

report.extend([

    PageBreak(),

    heading("6. Customer Behavior and Forecast"),

    table_from_df(
        behavior.round(3),
        [100, 65, 85, 85, 85, 75]
    ),

    paragraph(
        "Night customer status is determined after "
        "treatment. Consequently, its relationship "
        "with daytime ordering is descriptive, "
        "not causal."
    ),

    paragraph(
        f"Forecast model: {forecast['best_model']}. "
        f"Forecast total: "
        f"{forecast['forecast_total_orders']:,.0f} "
        f"night orders over 28 days."
    ),

    paragraph(
        f"Weekday average MAE: "
        f"{forecast['weekday_average_mae']:.2f}. "
        f"Seasonal naive MAE: "
        f"{forecast['seasonal_naive_mae']:.2f}."
    ),

    paragraph(
        "A six-week training period and two-week "
        "holdout were used. Prediction ranges are "
        "approximate and assume unchanged policy."
    ),

    heading("7. Streamlit Dashboard"),

    paragraph(
        "The dashboard includes executive KPIs, "
        "unit economics, experiment statistics, "
        "data quality, business SQL answers, "
        "customer analytics, forecasting and Ask AI."
    ),

    heading("8. AI Judgment"),

    paragraph(
        f"The tested naive AI candidate returned "
        f"{ai['candidate_result']:,} delivered orders, "
        f"compared with the validated "
        f"{ai['validated_result']:,}. "
        f"The overcount was {ai['overcount']:,}."
    ),

    paragraph(
        "AI suggestions were validated using source "
        "definitions, SQL results, row reconciliation "
        "and statistical testing. The chatbot uses "
        "verified aggregates rather than exposing raw "
        "customer records."
    ),

    paragraph(
        "The optional external LLM requires an "
        "API key. Generated interpretations must "
        "be verified against the supporting data."
    )
])

save_pdf("Final_Report.pdf", report)

print("\nREPORTS GENERATED SUCCESSFULLY")

print("reports/CFO_Memo.pdf")

print("reports/Final_Report.pdf")