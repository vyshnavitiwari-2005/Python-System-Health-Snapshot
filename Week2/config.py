import json
import os

from checks import Check


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CONFIG_FILE = os.path.join(
    BASE_DIR,
    "config.json"
)


# Function to load configuration
def load_config():

    with open(
        CONFIG_FILE,
        "r",
        encoding="utf-8"
    ) as config_file:

        config = json.load(config_file)

    if not isinstance(config, dict):
        raise ValueError(
            "The top level of config.json must be a JSON object."
        )

    thresholds = config.get("thresholds")

    if not isinstance(thresholds, dict):
        raise ValueError(
            "config.json must contain a thresholds object."
        )

    required_thresholds = (
        "min_free_percent",
        "fail_free_percent",
        "max_folder_mb",
        "fail_folder_mb",
        "max_file_mb",
        "fail_file_mb"
    )

    for key in required_thresholds:

        if key not in thresholds:
            raise ValueError(
                f"Missing threshold: {key}"
            )

        if isinstance(thresholds[key], bool) or not isinstance(
            thresholds[key],
            (int, float)
        ):
            raise ValueError(
                f"Threshold {key} must be a number."
            )

    min_free = float(
        thresholds["min_free_percent"]
    )

    fail_free = float(
        thresholds["fail_free_percent"]
    )

    if not (0 <= fail_free <= min_free <= 100):
        raise ValueError(
            "Disk thresholds must satisfy "
            "0 <= fail_free_percent <= min_free_percent <= 100."
        )

    for warning_key, failure_key in (
        ("max_folder_mb", "fail_folder_mb"),
        ("max_file_mb", "fail_file_mb")
    ):

        warning_value = float(
            thresholds[warning_key]
        )

        failure_value = float(
            thresholds[failure_key]
        )

        if warning_value < 0 or failure_value < warning_value:
            raise ValueError(
                f"{warning_key} and {failure_key} must be non-negative, "
                "and the FAIL threshold must be at least the WARN threshold."
            )

    folders = config.get("folders_to_watch")

    if not isinstance(folders, list) or not all(
        isinstance(folder, str) and folder.strip()
        for folder in folders
    ):
        raise ValueError(
            "folders_to_watch must be a list of non-empty folder paths."
        )

    largest_files_count = config.get(
        "largest_files_count",
        5
    )

    if (
        isinstance(largest_files_count, bool)
        or not isinstance(largest_files_count, int)
        or largest_files_count < 1
    ):
        raise ValueError(
            "largest_files_count must be a positive integer."
        )

    checks = config.get("checks")

    if not isinstance(checks, list) or not checks:
        raise ValueError(
            "checks must be a non-empty list."
        )

    for check_setting in checks:

        if not isinstance(check_setting, dict):
            raise ValueError(
                "Each item in checks must be a JSON object."
            )

        if not isinstance(check_setting.get("type"), str):
            raise ValueError(
                "Every check must have a type matching a check class."
            )

        if not isinstance(check_setting.get("enabled", True), bool):
            raise ValueError(
                "The enabled value for each check must be true or false."
            )

    return config


# Function to create check objects from configuration
def build_checks(config):

    check_objects = []

    for check_setting in config.get("checks", []):

        if not check_setting.get("enabled", True):
            continue

        check_type = check_setting["type"]

        check_class = Check.registry.get(check_type)

        if check_class is None:
            raise ValueError(
                f"Unknown check type: {check_type}"
            )

        check_objects.append(
            check_class(config, check_setting)
        )

    return check_objects