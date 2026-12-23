import pandas as pd


def ask_data(question, orders, api_key=None):

    q = question.lower()

    data = orders.copy()

    # Identify requested city.

    for city in data["city"].unique():

        if city.lower() in q:

            data = data[
                data["city"] == city
            ]

            break

    # Identify requested hour band.

    if "night" in q and "day" not in q:

        data = data[
            data["hour_band"] == "Night"
        ]

    elif "day" in q and "night" not in q:

        data = data[
            data["hour_band"] == "Day"
        ]

    if data.empty:

        return (
            "No orders match the requested filters.",
            pd.DataFrame(),
            "Local analytics"
        )

    # Identify grouping.

    if "city" in q or "cities" in q:

        group = "city"

    elif "week" in q:

        group = "week"

    elif "hour" in q:

        group = "hour"

    else:

        group = "hour_band"

    # Calculate ground-truth metrics.

    result = data.groupby(group).agg(
        orders=("order_id", "count"),
        gross_gmv=("gmv", "sum"),
        net_gmv=("net_gmv", "sum"),
        aov=("gmv", "mean"),
        total_margin=(
            "contribution_margin", "sum"
        ),
        margin_per_order=(
            "contribution_margin", "mean"
        ),
        on_time_pct=("on_time", "mean")
    ).reset_index()

    result["on_time_pct"] *= 100

    repeat = (
        data.groupby([group, "customer_id"])
        .size()
        .ge(2)
        .groupby(level=0)
        .mean() * 100
    )

    result["repeat_rate_pct"] = (
        result[group].map(repeat)
    )

    result = result.round(2)

    # Optional Gen AI integration.

    if api_key:

        try:

            from openai import OpenAI

            client = OpenAI(api_key=api_key)

            response = client.chat.completions.create(

                model="gpt-4o-mini",

                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a business data analyst. "
                            "Answer using only the supplied "
                            "aggregate data. Never invent "
                            "numbers. State limitations. "
                            "All currency values are INR. "
                            "If the requested metric is "
                            "unsupported, say so."
                        )
                    },
                    {
                        "role": "user",
                        "content": (
                            f"Question: {question}\n\n"
                            "Verified aggregate data:\n"
                            + result.to_csv(index=False)
                        )
                    }
                ],

                temperature=0

            )

            return (
                response.choices[0].message.content,
                result,
                "OpenAI-powered analysis"
            )

        except Exception as e:

            print(
                "OpenAI API error:",
                type(e).__name__,
                "Status:",
                getattr(e, "status_code", None),
                "Code:",
                getattr(e, "code", None),
                flush=True
            )

            mode = "Local fallback: API unavailable"

    else:

        mode = "Local analytics: no API key configured"

    # Deterministic fallback.

    worst = result.loc[
        result["margin_per_order"].idxmin()
    ]

    best = result.loc[
        result["margin_per_order"].idxmax()
    ]

    answer = (
        f"Analysis includes {len(data):,} orders. "
        f"The lowest contribution margin group "
        f"is {worst[group]} at "
        f"INR {worst['margin_per_order']:,.2f} "
        f"per order. "
        f"The highest margin group is "
        f"{best[group]} at "
        f"INR {best['margin_per_order']:,.2f} "
        "per order. Review the supporting table "
        "for other available metrics."
    )

    return answer, result, mode