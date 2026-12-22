from pathlib import Path
import subprocess
import sys
import urllib.request
import zipfile
import io

from filelock import FileLock

ROOT = Path(__file__).resolve().parent

RAW = ROOT / "data" / "raw"
OUTPUTS = ROOT / "outputs"

RAW.mkdir(parents=True, exist_ok=True)
OUTPUTS.mkdir(parents=True, exist_ok=True)

LOCK_FILE = OUTPUTS / "setup.lock"
COMPLETE_FILE = OUTPUTS / ".setup_complete"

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

REQUIRED_OUTPUTS = [
    "zippto.db",
    "business_answers.csv",
    "experiment_results.csv",
    "experiment_summary.json",
    "data_quality_audit.csv",
    "customer_behavior.csv",
    "night_demand_forecast.csv",
    "forecast_summary.json",
    "ai_validation.json"
]


def setup_project():

    # Allow only one process to prepare the database.

    with FileLock(str(LOCK_FILE), timeout=600):

        if COMPLETE_FILE.exists() and all(
            (OUTPUTS / name).exists()
            for name in REQUIRED_OUTPUTS
        ):

            print(
                "Project already initialized.",
                flush=True
            )

            return

        COMPLETE_FILE.unlink(missing_ok=True)

        if not all(
            (RAW / name).exists()
            for name in REQUIRED_FILES
        ):

            print(
                "Downloading dataset...",
                flush=True
            )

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

            print(
                "Dataset extracted successfully.",
                flush=True
            )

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

            print(
                f"\nExecuting {script}...",
                flush=True
            )

            subprocess.run(
                [
                    sys.executable,
                    "-u",
                    str(ROOT / "src" / script)
                ],
                cwd=ROOT,
                check=True
            )

        # Mark completion only after everything succeeds.

        COMPLETE_FILE.write_text(
            "Setup completed successfully",
            encoding="utf-8"
        )

        print(
            "\nPROJECT SETUP COMPLETED",
            flush=True
        )


if __name__ == "__main__":

    setup_project()