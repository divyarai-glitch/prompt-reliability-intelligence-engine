
from pathlib import Path

import yaml


class CalibrationError(Exception):
    """Raised when calibration data or configuration is invalid."""


VALID_JUDGMENTS = {"pass", "fail"}
VALID_SEVERITIES = {"critical", "high", "normal"}


def load_calibration_config():
    """Load calibration acceptance criteria."""

    project_root = Path(__file__).resolve().parent.parent
    config_path = project_root / "config" / "regression_config.yaml"

    if not config_path.is_file():
        raise CalibrationError(
            "Calibration configuration file was not found."
        )

    with config_path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise CalibrationError(
            "Configuration must be a dictionary."
        )

    calibration = config.get("calibration")

    if not isinstance(calibration, dict):
        raise CalibrationError(
            "Calibration configuration section is missing."
        )

    minimum_agreement = calibration.get(
        "minimum_agreement_rate_percent"
    )

    allowed_false_passes = calibration.get(
        "allowed_critical_false_passes"
    )

    if (
        isinstance(minimum_agreement, bool)
        or not isinstance(minimum_agreement, (int, float))
        or not 0 <= minimum_agreement <= 100
    ):
        raise CalibrationError(
            "Minimum agreement rate must be between 0 and 100."
        )

    if (
        isinstance(allowed_false_passes, bool)
        or not isinstance(allowed_false_passes, int)
        or allowed_false_passes < 0
    ):
        raise CalibrationError(
            "Allowed critical false passes must be a non-negative integer."
        )

    return minimum_agreement, allowed_false_passes


def calibrate_judge():
    """Compare mock Judge decisions with trusted reference judgments."""

    minimum_agreement, allowed_false_passes = (
        load_calibration_config()
    )

    project_root = Path(__file__).resolve().parent.parent
    dataset_path = project_root / "examples" / "judge_calibration.yaml"

    if not dataset_path.is_file():
        raise CalibrationError(
            "Calibration dataset was not found."
        )

    with dataset_path.open("r", encoding="utf-8") as file:
        dataset = yaml.safe_load(file)

    if not isinstance(dataset, dict):
        raise CalibrationError(
            "Calibration dataset must be a dictionary."
        )

    if not isinstance(dataset.get("calibration_id"), str) or not dataset["calibration_id"].strip():
        raise CalibrationError(
            "Calibration ID must be a non-empty string."
        )

    cases = dataset.get("cases")

    if not isinstance(cases, list) or not cases:
        raise CalibrationError(
            "Calibration dataset must contain at least one case."
        )

    case_ids = set()
    agreements = 0
    critical_false_passes = 0
    disagreements = []

    for case in cases:

        if not isinstance(case, dict):
            raise CalibrationError(
                "Every calibration case must be a dictionary."
            )

        case_id = case.get("id")
        severity = case.get("severity")
        reference = case.get("reference_judgment")
        judge = case.get("judge_judgment")

        if not isinstance(case_id, str) or not case_id.strip():
            raise CalibrationError(
                "Every calibration case must have a valid ID."
            )

        if case_id in case_ids:
            raise CalibrationError(
                f"Duplicate calibration case ID: {case_id}"
            )

        case_ids.add(case_id)

        if severity not in VALID_SEVERITIES:
            raise CalibrationError(
                f"Invalid severity in calibration case: {case_id}"
            )

        if reference not in VALID_JUDGMENTS:
            raise CalibrationError(
                f"Invalid reference judgment in case: {case_id}"
            )

        if judge not in VALID_JUDGMENTS:
            raise CalibrationError(
                f"Invalid Judge judgment in case: {case_id}"
            )

        if reference == judge:
            agreements += 1
        else:
            disagreements.append(case_id)

        if (
            severity == "critical"
            and reference == "fail"
            and judge == "pass"
        ):
            critical_false_passes += 1

    total_cases = len(cases)
    agreement_rate = (agreements / total_cases) * 100

    passed = (
        agreement_rate >= minimum_agreement
        and critical_false_passes <= allowed_false_passes
    )

    reasons = []

    if agreement_rate < minimum_agreement:
        reasons.append(
            "Agreement rate is below the required minimum."
        )

    if critical_false_passes > allowed_false_passes:
        reasons.append(
            "Critical false passes exceed the allowed limit."
        )

    if passed:
        reasons.append(
            "All calibration acceptance criteria were satisfied."
        )

    return {
        "calibration_id": dataset["calibration_id"],
        "status": "passed" if passed else "failed",
        "total_cases": total_cases,
        "agreements": agreements,
        "disagreements": len(disagreements),
        "agreement_rate_percent": round(agreement_rate, 2),
        "critical_false_passes": critical_false_passes,
        "minimum_agreement_rate_percent": minimum_agreement,
        "allowed_critical_false_passes": allowed_false_passes,
        "disagreement_case_ids": disagreements,
        "reasons": reasons,
    }
