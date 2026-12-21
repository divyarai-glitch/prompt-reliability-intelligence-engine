
import pytest

from pathlib import Path
import yaml

from prompt_engine.config_loader import (
    ConfigurationError,
    load_experiment,
    validate_policy,
)


def test_valid_experiment_loads():
    experiment = load_experiment(
        "examples/refund_experiment.yaml"
    )

    assert experiment["suite"]["suite_id"] == "refund_evaluation"
    assert experiment["policy"]["policy_id"] == "refund_policy"
    assert experiment["policy"]["version"] == 1
    assert experiment["judgment_rulebooks"]["global"]["version"] == 1

    assert (
        experiment["judgment_rulebooks"]["scenarios"]["refund_request"]["version"]
        == 1
    )


def test_invalid_policy_version_is_rejected():
    invalid_policy = {
        "policy_id": "refund_policy",
        "version": "thirty",
        "effective_from": "2026-12-18",
        "rules": {
            "standard_refund": {"eligibility_days": 7},
            "defective_product_refund": {"eligibility_days": 30},
            "requirements": ["Customer must provide order ID."],
        },
    }

    with pytest.raises(ConfigurationError):
        validate_policy(invalid_policy)


def test_negative_refund_days_are_rejected():
    invalid_policy = {
        "policy_id": "refund_policy",
        "version": 1,
        "effective_from": "2026-12-18",
        "rules": {
            "standard_refund": {"eligibility_days": -7},
            "defective_product_refund": {"eligibility_days": 30},
            "requirements": ["Customer must provide order ID."],
        },
    }

    with pytest.raises(ConfigurationError):
        validate_policy(invalid_policy)


def test_policy_version_mismatch_is_rejected(tmp_path):
    project_root = Path(__file__).resolve().parents[1]

    config = {
        "experiment_id": "mismatch_test",
        "dataset_file": str(
            project_root / "examples" / "refund_tests.yaml"
        ),
        "policy": {
            "file": str(
                project_root / "policies" / "refund_policy_v1.yaml"
            ),
            "policy_id": "refund_policy",
            "version": 2,
        },
        "prompt_ids": ["refund_prompt_v1"],
                "judgment_rulebooks": {
            "global": {
                "file": str(
                    project_root
                    / "judgment_rules"
                    / "global"
                    / "global_rules_v1.yaml"
                ),
                "rulebook_id": "global_judgment_rules",
                "version": 1,
            },
            "scenarios": {
                "refund_request": {
                    "file": str(
                        project_root
                        / "judgment_rules"
                        / "scenarios"
                        / "refund"
                        / "refund_rules_v1.yaml"
                    ),
                    "rulebook_id": "refund_judgment_rules",
                    "version": 1,
                }
            },
        },
    }

    config_file = tmp_path / "experiment.yaml"

    with config_file.open("w", encoding="utf-8") as file:
        yaml.safe_dump(config, file)

    with pytest.raises(
        ConfigurationError,
        match="Policy version mismatch",
    ):
        load_experiment(config_file)

def test_duplicate_prompt_ids_are_rejected():
    from prompt_engine.config_loader import validate_experiment_config

    invalid_config = {
        "experiment_id": "duplicate_test",
        "dataset_file": "refund_tests.yaml",
        "policy": {
            "file": "refund_policy_v1.yaml",
            "policy_id": "refund_policy",
            "version": 1,
        },
                "judgment_rulebooks": {
            "global": {
                "file": "global_rules_v1.yaml",
                "rulebook_id": "global_judgment_rules",
                "version": 1,
            },
            "scenarios": {
                "refund_request": {
                    "file": "refund_rules_v1.yaml",
                    "rulebook_id": "refund_judgment_rules",
                    "version": 1,
                }
            },
        },
        "prompt_ids": [
            "refund_prompt_v1",
            "refund_prompt_v1",
        ],
    }

    with pytest.raises(
        ConfigurationError,
        match="Duplicate prompt IDs"
    ):
        validate_experiment_config(invalid_config)
