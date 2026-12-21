from pathlib import Path

import yaml


class RegressionConfigurationError(Exception):
    """Raised when regression configuration is invalid."""


def load_regression_config():

    project_root = Path(__file__).resolve().parent.parent

    config_path = project_root / "config" / "regression_config.yaml"

    if not config_path.exists():
        raise RegressionConfigurationError(
            "Regression configuration file was not found."
        )

    with config_path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise RegressionConfigurationError(
            "Regression configuration must be a dictionary."
        )

    regression = config.get("regression")

    if not isinstance(regression, dict):
        raise RegressionConfigurationError(
            "Regression configuration section is missing."
        )

    threshold = regression.get("threshold_percentage_points")

    if (
        isinstance(threshold, bool)
        or not isinstance(threshold, (int, float))
        or threshold < 0
        or threshold > 100
    ):
        raise RegressionConfigurationError(
            "Threshold must be a number between 0 and 100."
        )

    return threshold

def classify_change(difference, threshold):
    """
    Classify a prompt score change using the configured threshold.
    """

    if difference > threshold:
        return "improvement"

    if difference < -threshold:
        return "regression"

    return "no_significant_change"

def analyze_comparison(comparison_report):
    """
    Classify individual test cases and overall prompt performance.
    """

    threshold = load_regression_config()

    analyzed = {}

    for prompt_id, report in comparison_report.items():

        case_results = []

        for case in report["case_comparisons"]:

            difference = case["difference_percentage_points"]

            classification = classify_change(
                difference,
                threshold,
            )

            case_results.append({
                **case,
                "classification": classification,
            })

        overall_difference = report["difference_percentage_points"]

        if overall_difference is None:
            overall_classification = "not_evaluated"
        else:
            overall_classification = classify_change(
                overall_difference,
                threshold,
            )

        analyzed[prompt_id] = {
            **report,
            "case_comparisons": case_results,
            "overall_classification": overall_classification,
            "regression_threshold": threshold,
        }

    return analyzed