import pytest

from prompt_engine.regression_analyzer import (
    load_regression_config,
    classify_change,
    analyze_comparison,
)


def test_regression_config_loads():
    threshold = load_regression_config()

    assert threshold == 5


@pytest.mark.parametrize(
    "difference, expected",
    [
        (10, "improvement"),
        (5.01, "improvement"),
        (-10, "regression"),
        (-5.01, "regression"),
        (5, "no_significant_change"),
        (-5, "no_significant_change"),
        (2, "no_significant_change"),
        (0, "no_significant_change"),
    ],
)
def test_classify_change(difference, expected):
    assert classify_change(difference, 5) == expected


def test_analyze_comparison_classifies_cases_and_overall():
    comparison_report = {
        "refund_prompt_v2": {
            "baseline_prompt": "refund_prompt_v1",
            "comparison_prompt": "refund_prompt_v2",
            "eligible_test_cases": 2,
            "excluded_test_cases": [],
            "case_comparisons": [
                {
                    "test_case_id": "refund_01",
                    "baseline_score": 60,
                    "comparison_score": 80,
                    "difference_percentage_points": 20,
                    "relative_change_percent": 33.33,
                },
                {
                    "test_case_id": "refund_02",
                    "baseline_score": 80,
                    "comparison_score": 60,
                    "difference_percentage_points": -20,
                    "relative_change_percent": -25,
                },
            ],
            "baseline_average_score": 70,
            "comparison_average_score": 70,
            "difference_percentage_points": 0,
            "relative_change_percent": 0,
        }
    }

    analyzed = analyze_comparison(comparison_report)

    report = analyzed["refund_prompt_v2"]

    assert report["case_comparisons"][0]["classification"] == (
        "improvement"
    )

    assert report["case_comparisons"][1]["classification"] == (
        "regression"
    )

    assert report["overall_classification"] == (
        "no_significant_change"
    )

    assert report["regression_threshold"] == 5


def test_missing_overall_difference_is_not_evaluated():
    comparison_report = {
        "refund_prompt_v2": {
            "case_comparisons": [],
            "difference_percentage_points": None,
        }
    }

    analyzed = analyze_comparison(comparison_report)

    assert analyzed["refund_prompt_v2"]["overall_classification"] == (
        "not_evaluated"
    )