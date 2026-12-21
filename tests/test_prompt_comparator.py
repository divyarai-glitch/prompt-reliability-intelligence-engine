
import pytest

from prompt_engine.prompt_comparator import compare_prompts


def create_result(
    test_case_id,
    prompt_id,
    score,
    execution_status="success",
    evaluation_status="success",
):
    return {
        "scenario_id": "refund_request",
        "test_case_id": test_case_id,
        "prompt_id": prompt_id,
        "execution_status": execution_status,
        "evaluation_status": evaluation_status,
        "evaluation": (
            {"score": score}
            if score is not None
            else None
        ),
    }


def test_prompt_comparison_calculates_scores():
    results = [
        create_result("refund_01", "prompt_v1", 60),
        create_result("refund_01", "prompt_v2", 80),
        create_result("refund_02", "prompt_v1", 80),
        create_result("refund_02", "prompt_v2", 80),
        create_result("refund_03", "prompt_v1", 83.33),
        create_result("refund_03", "prompt_v2", 66.67),
    ]

    comparison = compare_prompts(results)

    report = comparison["prompt_v2"]

    assert report["baseline_prompt"] == "prompt_v1"
    assert report["comparison_prompt"] == "prompt_v2"

    assert report["baseline_average_score"] == 74.44
    assert report["comparison_average_score"] == 75.56

    assert report["difference_percentage_points"] == 1.11
    assert report["relative_change_percent"] == 1.50

    assert report["eligible_test_cases"] == 3
    assert report["excluded_test_cases"] == []


def test_failed_execution_is_excluded():
    results = [
        create_result("refund_01", "prompt_v1", 60),
        create_result(
            "refund_01",
            "prompt_v2",
            None,
            execution_status="failure",
            evaluation_status="not_run",
        ),
    ]

    comparison = compare_prompts(results)

    report = comparison["prompt_v2"]

    assert report["eligible_test_cases"] == 0
    assert len(report["excluded_test_cases"]) == 1
    assert report["baseline_average_score"] is None


def test_failed_evaluation_is_excluded():
    results = [
        create_result("refund_01", "prompt_v1", 60),
        create_result(
            "refund_01",
            "prompt_v2",
            None,
            evaluation_status="failure",
        ),
    ]

    comparison = compare_prompts(results)

    report = comparison["prompt_v2"]

    assert report["eligible_test_cases"] == 0
    assert report["excluded_test_cases"][0]["reason"] == (
        "Comparison prompt evaluation failed."
    )


def test_zero_baseline_has_no_relative_percentage():
    results = [
        create_result("refund_01", "prompt_v1", 0),
        create_result("refund_01", "prompt_v2", 50),
    ]

    comparison = compare_prompts(results)

    report = comparison["prompt_v2"]

    assert report["difference_percentage_points"] == 50
    assert report["relative_change_percent"] is None


def test_comparison_requires_two_prompts():
    results = [
        create_result("refund_01", "prompt_v1", 60),
    ]

    with pytest.raises(ValueError):
        compare_prompts(results)
