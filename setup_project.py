from pathlib import Path
import subprocess
import sys
import urllib.request
import zipfile
import io

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"

RAW.mkdir(parents=True, exist_ok=True)

DATASET_URL = (
    "https://d2ufls9ug2ki79.cloudfront.net/uploaded/"
    "1797833337810-zippto_night_owl_v1.1.zip"
)

REQUIRED_FILES = [
    "orders.csv",
    "customers.csv",
    "stores.csv",
    "riders.csv",
    "experiment_assignment.csv",
    "cost_rider_by_hour.csv",
    "cost_sheet.json",
    "questions.md",
    "README.md"
]


def setup_project():

    if not all(
        (RAW / name).exists()
        for name in REQUIRED_FILES
    ):

        print("Downloading dataset...")

        with urllib.request.urlopen(
            DATASET_URL,
            timeout=120
        ) as response:

            content = response.read()

        with zipfile.ZipFile(
            io.BytesIO(content)
        ) as archive:

            for filename in REQUIRED_FILES:

                (RAW / filename).write_bytes(
                    archive.read(filename)
                )

        print("Dataset extracted successfully.")

    scripts = [
        "data_cleaning.py",
        "database.py",
        "business_questions.py",
        "unit_economics.py",
        "experiment_analysis.py",
        "customer_forecast.py",
        "ai_validation.py"
    ]

    for script in scripts:

        print(f"\nExecuting {script}...")

        subprocess.run(
            [
                sys.executable,
                str(ROOT / "src" / script)
            ],
            cwd=ROOT,
            check=True
        )

    print("\nPROJECT SETUP COMPLETED")


if __name__ == "__main__":

    setup_project()