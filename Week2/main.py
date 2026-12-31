import argparse
import json
import os
import sys

from datetime import datetime
from pathlib import Path

from config import build_checks, load_config


BASE_DIR = Path(__file__).resolve().parent

HISTORY_FILE = BASE_DIR / "history.json"

MAX_HISTORY_RUNS = 50


# ANSI colours for different statuses
COLORS = {
    "OK": "\033[92m",
    "WARN": "\033[93m",
    "FAIL": "\033[91m"
}

RESET_COLOR = "\033[0m"


# Function to load previous history
def load_history():

    if not HISTORY_FILE.exists():
        return []

    try:

        with HISTORY_FILE.open(
            "r",
            encoding="utf-8"
        ) as history_file:

            history = json.load(history_file)

        if not isinstance(history, list):

            print(
                "Warning: history.json is not a list. "
                "Starting a new history."
            )

            return []

        return history[-MAX_HISTORY_RUNS:]

    except (json.JSONDecodeError, OSError) as error:

        print(
            f"Warning: Could not read history.json "
            f"({error}). Starting a new history."
        )

        return []


# Function to save every monitoring run
def save_history(results):

    history = load_history()

    new_run = {
        "timestamp": datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
        "results": results
    }

    history.append(new_run)

    # Keep only the last 50 runs
    history = history[-MAX_HISTORY_RUNS:]

    with HISTORY_FILE.open(
        "w",
        encoding="utf-8"
    ) as history_file:

        json.dump(
            history,
            history_file,
            indent=2
        )


# Function to print coloured results
def print_result(result):

    status = result["status"]

    color = COLORS.get(status, "")

    print(
        f"{color}[{status}]{RESET_COLOR} "
        f"{result['name']}: {result['detail']}"
    )


# Function to run all monitoring checks
def run_checks():

    try:

        config = load_config()

        checks = build_checks(config)

    except (OSError, json.JSONDecodeError, ValueError, KeyError) as error:

        print(f"Configuration error: {error}")

        return 1

    print("\nPYSENTINEL - CONFIGURABLE SYSTEM MONITOR")

    print("=" * 55)

    results = []

    # Run every enabled check
    for check in checks:

        try:

            result = check.run()

        except Exception as error:

            result = {
                "name": check.name,
                "status": "FAIL",
                "detail": f"Unexpected check error: {error}"
            }

        print_result(result)

        results.append(result)

    # Save the results
    try:

        save_history(results)

    except OSError as error:

        print(f"Could not save history.json: {error}")

        return 1

    print("=" * 55)

    print(
        f"Run saved to history.json "
        f"(maximum {MAX_HISTORY_RUNS} runs retained)."
    )

    return 0


# Function to show failure summary
def show_summary():

    history = load_history()

    if not history:

        print(
            "No monitoring history is available yet. "
            "Run 'py main.py' first."
        )

        return 0

    failure_counts = {}

    for run in history:

        for result in run.get("results", []):

            check_name = result.get(
                "name",
                "Unknown check"
            )

            failure_counts.setdefault(
                check_name,
                0
            )

            if result.get("status") == "FAIL":

                failure_counts[check_name] += 1

    print("\nPYSENTINEL - FAILURE SUMMARY")

    print("=" * 40)

    for check_name, failure_count in failure_counts.items():

        print(
            f"{check_name}: {failure_count} failure(s)"
        )

    print("=" * 40)

    print(f"Runs included: {len(history)}")

    return 0


# Main program
def main():

    # Enable ANSI colours on Windows
    if os.name == "nt":
        os.system("")

    parser = argparse.ArgumentParser(
        description="PySentinel configurable system monitoring tool"
    )

    parser.add_argument(
        "--summary",
        action="store_true",
        help="Show how many times each check failed"
    )

    args = parser.parse_args()

    if args.summary:
        return show_summary()

    return run_checks()


if __name__ == "__main__":
    sys.exit(main())