
from pathlib import Path

import yaml


class ReleaseGateError(Exception):
    """Raised when release-gate evidence or configuration is invalid."""


def load_release_gate_config():
    """Load the normal-failure threshold from central configuration."""

    project_root = Path(__file__).resolve().parent.parent
    config_path = project_root / "config" / "regression_config.yaml"

    if not config_path.is_file():
        raise ReleaseGateError(
            "Release-gate configuration file was not found."
        )

    with config_path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ReleaseGateError(
            "Configuration must be a dictionary."
        )

    release_gate = config.get("release_gate")

    if not isinstance(release_gate, dict):
        raise ReleaseGateError(
            "Release-gate configuration section is missing."
        )

    threshold = release_gate.get(
        "normal_failure_threshold_percent"
    )

    if (
        isinstance(threshold, bool)
        or not isinstance(threshold, (int, float))
        or threshold < 0
        or threshold > 100
    ):
        raise ReleaseGateError(
            "Normal-failure threshold must be between 0 and 100."
        )

    return threshold


def evaluate_release(
    prompt_id,
    experiment_results,
    regression_reports,
    calibration_report=None,
):
    """
    Decide whether a candidate prompt should be approved or blocked.
    """

    threshold = load_release_gate_config()

    if not isinstance(experiment_results, list):
        raise ReleaseGateError(
            "Experiment results must be a list."
        )

    if not isinstance(regression_reports, dict):
        raise ReleaseGateError(
            "Regression reports must be a dictionary."
        )

    report = regression_reports.get(prompt_id)

    if not isinstance(report, dict):
        raise ReleaseGateError(
            f"No regression report found for {prompt_id}."
        )

    candidate_results = [
        result
        for result in experiment_results
        if result.get("prompt_id") == prompt_id
    ]

    reasons = []

    if not candidate_results:
        return {
            "prompt_id": prompt_id,
            "decision": "INSUFFICIENT EVIDENCE",
            "reasons": [
                "No experiment results were found for the candidate prompt."
            ],
        }

    # Separate successfully evaluated results from incomplete ones.
    successful_results = []
    execution_failures = []
    evaluation_failures = []

    for result in candidate_results:

        test_case_id = result.get("test_case_id")

        if result.get("execution_status") != "success":
            execution_failures.append(test_case_id)
            continue

        if result.get("evaluation_status") != "success":
            evaluation_failures.append(test_case_id)
            continue

        evaluation = result.get("evaluation")

        if not isinstance(evaluation, dict):
            evaluation_failures.append(test_case_id)
            continue

        successful_results.append(result)

    # Count failures by severity using successful evaluations only.
    severity_counts = {
        "critical_failures": 0,
        "high_failures": 0,
        "normal_failures": 0,
        "normal_expectations": 0,
    }

    for result in successful_results:

        evaluation = result["evaluation"]
        expectation_results = evaluation.get("expectation_results")

        if not isinstance(expectation_results, list):
            evaluation_failures.append(result.get("test_case_id"))
            continue

        for expectation in expectation_results:

            if not isinstance(expectation, dict):
                raise ReleaseGateError(
                    "Invalid expectation result found."
                )

            status = expectation.get("status")
            severity = expectation.get("severity")

            if status not in ("passed", "failed"):
                raise ReleaseGateError(
                    "Expectation status must be passed or failed."
                )

            if severity not in ("critical", "high", "normal"):
                raise ReleaseGateError(
                    "Expectation has an invalid severity."
                )

            if severity == "normal":
                severity_counts["normal_expectations"] += 1

            if status == "failed":
                if severity == "critical":
                    severity_counts["critical_failures"] += 1
                elif severity == "high":
                    severity_counts["high_failures"] += 1
                else:
                    severity_counts["normal_failures"] += 1

    normal_total = severity_counts["normal_expectations"]
    normal_failed = severity_counts["normal_failures"]

    normal_failure_rate = (
        (normal_failed / normal_total) * 100
        if normal_total
        else 0
    )

    # Identify significant individual regressions.
    case_regressions = [
        case["test_case_id"]
        for case in report.get("case_comparisons", [])
        if case.get("classification") == "regression"
    ]

    excluded_cases = report.get("excluded_test_cases", [])

    # Confirmed serious failures establish a BLOCK decision.

    # Confirmed serious failures establish a BLOCK decision.
    if severity_counts["critical_failures"] > 0:
        reasons.append(
            "At least one critical-severity expectation failed."
        )

    if severity_counts["high_failures"] > 0:
        reasons.append(
            "At least one high-severity expectation failed."
        )

    if case_regressions:
        reasons.append(
            "Significant individual regressions found: "
            + ", ".join(case_regressions)
        )

    if (
        severity_counts["critical_failures"] > 0
        or severity_counts["high_failures"] > 0
        or case_regressions
    ):
        decision = "BLOCK"

    else:
        # Calibration must pass before approval is possible.
        if (
            not isinstance(calibration_report, dict)
            or calibration_report.get("status") != "passed"
        ):
            decision = "INSUFFICIENT EVIDENCE"
            reasons.append(
                "Judge calibration has not passed."
            )

        # Incomplete experiment evidence cannot produce approval.
        elif (
            execution_failures
            or evaluation_failures
            or excluded_cases
        ):
            decision = "INSUFFICIENT EVIDENCE"

            if execution_failures:
                reasons.append(
                    "Execution failed for: "
                    + ", ".join(execution_failures)
                )

            if evaluation_failures:
                reasons.append(
                    "Evaluation failed for: "
                    + ", ".join(evaluation_failures)
                )

            if excluded_cases:
                reasons.append(
                    "Some test cases were excluded from comparison."
                )

        elif normal_failure_rate > threshold:
            decision = "BLOCK"
            reasons.append(
                "Normal-severity failure rate exceeds the configured limit."
            )

        else:
            decision = "APPROVE"
            reasons.append(
                "All release criteria were satisfied."
            )

    return {
        "prompt_id": prompt_id,
        "decision": decision,
        "normal_failure_rate_percent": round(
            normal_failure_rate, 2
        ),
        "normal_failure_threshold_percent": threshold,
        "severity_counts": severity_counts,
        "calibration_status": (
            calibration_report.get("status")
            if isinstance(calibration_report, dict)
            else "not_run"
        ),
        "evidence": {
            "successfully_evaluated_cases": len(successful_results),
            "execution_failures": execution_failures,
            "evaluation_failures": evaluation_failures,
            "excluded_test_cases": excluded_cases,
            "individual_regressions": case_regressions,
        },
        "reasons": reasons,
    }
