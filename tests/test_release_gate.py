
import pytest

import prompt_engine.release_gate as release_gate

def make_calibration_report(status="passed"):
    return {"status": status}


@pytest.fixture(autouse=True)
def mock_threshold(monkeypatch):
    """Use a predictable 20% threshold in every test."""

    monkeypatch.setattr(
        release_gate,
        "load_release_gate_config",
        lambda: 20,
    )


def make_result(
    test_case_id,
    expectations,
    execution_status="success",
    evaluation_status="success",
):
    """Create one candidate-prompt experiment result."""

    return {
        "prompt_id": "refund_prompt_v2",
        "test_case_id": test_case_id,
        "execution_status": execution_status,
        "evaluation_status": evaluation_status,
        "evaluation": {
            "expectation_results": expectations
        },
    }


def make_regression_report(
    classification="no_significant_change",
    excluded_test_cases=None,
):
    """Create a regression report for the candidate prompt."""

    return {
        "refund_prompt_v2": {
            "case_comparisons": [
                {
                    "test_case_id": "refund_01",
                    "classification": classification,
                }
            ],
            "excluded_test_cases": excluded_test_cases or [],
        }
    }


def expectation(status, severity="normal"):
    return {
        "expectation": "Test expectation",
        "status": status,
        "severity": severity,
        "rule_id": "R001",
    }


def test_approve_when_all_release_criteria_pass():
    results = [
        make_result(
            "refund_01",
            [
                expectation("passed"),
                expectation("passed"),
                expectation("failed"),
                expectation("passed"),
                expectation("passed"),
            ],
        )
    ]

    report = make_regression_report()

    decision = release_gate.evaluate_release(
        "refund_prompt_v2",
        results,
        report,
        calibration_report=make_calibration_report(),
    )

    assert decision["decision"] == "APPROVE"
    assert decision["normal_failure_rate_percent"] == 20


def test_block_when_critical_expectation_fails():
    results = [
        make_result(
            "refund_01",
            [expectation("failed", "critical")],
        )
    ]

    decision = release_gate.evaluate_release(
        "refund_prompt_v2",
        results,
        make_regression_report(),
        calibration_report=make_calibration_report(),
    )

    assert decision["decision"] == "BLOCK"


def test_block_when_high_expectation_fails():
    results = [
        make_result(
            "refund_01",
            [expectation("failed", "high")],
        )
    ]

    decision = release_gate.evaluate_release(
        "refund_prompt_v2",
        results,
        make_regression_report(),
        calibration_report=make_calibration_report(),
    )

    assert decision["decision"] == "BLOCK"


def test_block_when_normal_failure_rate_exceeds_threshold():
    results = [
        make_result(
            "refund_01",
            [
                expectation("failed"),
                expectation("passed"),
                expectation("passed"),
                expectation("passed"),
            ],
        )
    ]

    decision = release_gate.evaluate_release(
        "refund_prompt_v2",
        results,
        make_regression_report(),
        calibration_report=make_calibration_report(),
    )

    assert decision["decision"] == "BLOCK"
    assert decision["normal_failure_rate_percent"] == 25


def test_block_when_individual_regression_exists():
    results = [
        make_result(
            "refund_01",
            [expectation("passed")],
        )
    ]

    decision = release_gate.evaluate_release(
        "refund_prompt_v2",
        results,
        make_regression_report("regression"),
        calibration_report=make_calibration_report(),
    )

    assert decision["decision"] == "BLOCK"


def test_insufficient_evidence_when_execution_fails():
    results = [
        make_result(
            "refund_01",
            [],
            execution_status="failure",
            evaluation_status="not_run",
        )
    ]

    decision = release_gate.evaluate_release(
        "refund_prompt_v2",
        results,
        make_regression_report(),
        calibration_report=make_calibration_report(),
    )

    assert decision["decision"] == "INSUFFICIENT EVIDENCE"


def test_insufficient_evidence_when_evaluation_fails():
    results = [
        make_result(
            "refund_01",
            [],
            evaluation_status="failure",
        )
    ]

    decision = release_gate.evaluate_release(
        "refund_prompt_v2",
        results,
        make_regression_report(),
        calibration_report=make_calibration_report(),
    )

    assert decision["decision"] == "INSUFFICIENT EVIDENCE"


def test_insufficient_evidence_when_cases_are_excluded():
    results = [
        make_result(
            "refund_01",
            [expectation("passed")],
        )
    ]

    decision = release_gate.evaluate_release(
        "refund_prompt_v2",
        results,
        make_regression_report(
            excluded_test_cases=["refund_02"]
        ),
        calibration_report=make_calibration_report(),
    )

    assert decision["decision"] == "INSUFFICIENT EVIDENCE"


def test_critical_failure_blocks_even_with_incomplete_evidence():
    results = [
        make_result(
            "refund_01",
            [expectation("failed", "critical")],
        ),
        make_result(
            "refund_02",
            [],
            execution_status="failure",
            evaluation_status="not_run",
        ),
    ]

    decision = release_gate.evaluate_release(
        "refund_prompt_v2",
        results,
        make_regression_report(),
        calibration_report=make_calibration_report(),
    )

    assert decision["decision"] == "BLOCK"
def test_insufficient_evidence_when_calibration_fails():
    results = [
        make_result("refund_01", [expectation("passed")])
    ]

    decision = release_gate.evaluate_release(
        "refund_prompt_v2",
        results,
        make_regression_report(),
        calibration_report=make_calibration_report("failed"),
    )

    assert decision["decision"] == "INSUFFICIENT EVIDENCE"


def test_insufficient_evidence_when_calibration_is_missing():
    results = [
        make_result("refund_01", [expectation("passed")])
    ]

    decision = release_gate.evaluate_release(
        "refund_prompt_v2",
        results,
        make_regression_report(),
    )

    assert decision["decision"] == "INSUFFICIENT EVIDENCE"
