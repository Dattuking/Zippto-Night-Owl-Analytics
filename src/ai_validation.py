from pathlib import Path
import pandas as pd
import json

ROOT = Path(__file__).resolve().parents[1]

raw = pd.read_csv(
    ROOT / "data/raw/orders.csv"
)

cleaned = pd.read_csv(
    ROOT / "data/processed/cleaned_orders.csv"
)

# Test a naive AI-generated cleaning approach.

candidate = raw.drop_duplicates()

candidate = candidate[
    (candidate["status"] == "DELIVERED")
    & (~candidate["is_test"])
]

incorrect_count = len(candidate)

correct_count = len(cleaned)

overcount = incorrect_count - correct_count

result = {
    "ai_candidate": "Exact-row deduplication",
    "candidate_result": incorrect_count,
    "validated_result": correct_count,
    "overcount": overcount,
    "reason": (
        "Exact-row deduplication misses duplicate "
        "order IDs with different timestamp "
        "representations or city spellings."
    ),
    "correct_approach": (
        "Normalize timestamps and cities, "
        "validate duplicate consistency, "
        "then deduplicate by order_id."
    )
}

with open(
    ROOT / "outputs/ai_validation.json",
    "w"
) as file:

    json.dump(result, file, indent=4)

print(json.dumps(result, indent=4))

print("\nAI VALIDATION COMPLETED")