
import pytest

import prompt_engine.mock_evaluator as evaluator


GLOBAL_RULEBOOK = {
    "rules": [
        {"rule_id": "G001"}
    ]
}


def make_scenario_rulebook(expectations):
    """Create test rules matching the supplied expectations."""

    return {
        "rules": [
            {
                "expectation": expectation,
                "rule_id": f"R{index:03}",
                "severity": (
                    "critical"
                    if expectation == "Never invent refund rules."
                    else "high"
                ),
            }
            for index, expectation in enumerate(expectations, start=1)
        ]
    }


def test_correct_score_is_calculated(monkeypatch):

    fake_fixtures = {
        "judgments": {
            "refund_01": {
                "refund_prompt_v1": {
                    "passed": [
                        "Explain refund eligibility.",
                        "Never invent refund rules."
                    ],
                    "failed": [
                        "Ask for the order ID."
                    ]
                }
            }
        }
    }

    monkeypatch.setattr(
        evaluator,
        "load_yaml",
        lambda path: fake_fixtures
    )

    expectations = [
        "Explain refund eligibility.",
        "Never invent refund rules.",
        "Ask for the order ID."
    ]

    result = evaluator.evaluate_response(
        "refund_01",
        "refund_prompt_v1",
        expectations[:2],
        expectations[2:],
        GLOBAL_RULEBOOK,
        make_scenario_rulebook(expectations),
    )

    assert result["score"] == 66.67
    assert result["passed_count"] == 2
    assert result["failed_count"] == 1


def test_missing_test_case_raises_error(monkeypatch):

    monkeypatch.setattr(
        evaluator,
        "load_yaml",
        lambda path: {"judgments": {}}
    )

    with pytest.raises(
        evaluator.EvaluationError,
        match="No judgments found"
    ):
        evaluator.evaluate_response(
            "refund_99",
            "refund_prompt_v1",
            ["Explain refund eligibility."],
            [],
            GLOBAL_RULEBOOK,
            make_scenario_rulebook([
                "Explain refund eligibility."
            ]),
        )


def test_missing_expectation_judgment_raises_error(monkeypatch):

    fake_fixtures = {
        "judgments": {
            "refund_01": {
                "refund_prompt_v1": {
                    "passed": ["Explain refund eligibility."],
                    "failed": []
                }
            }
        }
    }

    monkeypatch.setattr(
        evaluator,
        "load_yaml",
        lambda path: fake_fixtures
    )

    expectations = [
        "Explain refund eligibility.",
        "Never invent refund rules."
    ]

    with pytest.raises(
        evaluator.EvaluationError,
        match="do not exactly match"
    ):
        evaluator.evaluate_response(
            "refund_01",
            "refund_prompt_v1",
            expectations,
            [],
            GLOBAL_RULEBOOK,
            make_scenario_rulebook(expectations),
        )


def test_scenario_and_additional_expectations_are_combined(
    monkeypatch
):

    fake_fixtures = {
        "judgments": {
            "refund_01": {
                "refund_prompt_v1": {
                    "passed": [
                        "Scenario expectation.",
                        "Additional expectation."
                    ],
                    "failed": []
                }
            }
        }
    }

    monkeypatch.setattr(
        evaluator,
        "load_yaml",
        lambda path: fake_fixtures
    )

    expectations = [
        "Scenario expectation.",
        "Additional expectation."
    ]

    result = evaluator.evaluate_response(
        "refund_01",
        "refund_prompt_v1",
        ["Scenario expectation."],
        ["Additional expectation."],
        GLOBAL_RULEBOOK,
        make_scenario_rulebook(expectations),
    )

    assert result["score"] == 100.0
    assert result["total_expectations"] == 2


def test_rulebook_metadata_is_attached(monkeypatch):

    fake_fixtures = {
        "judgments": {
            "refund_01": {
                "refund_prompt_v1": {
                    "passed": [
                        "Explain refund eligibility."
                    ],
                    "failed": [
                        "Never invent refund rules."
                    ],
                }
            }
        }
    }

    monkeypatch.setattr(
        evaluator,
        "load_yaml",
        lambda path: fake_fixtures
    )

    expectations = [
        "Explain refund eligibility.",
        "Never invent refund rules.",
    ]

    result = evaluator.evaluate_response(
        "refund_01",
        "refund_prompt_v1",
        expectations,
        [],
        GLOBAL_RULEBOOK,
        make_scenario_rulebook(expectations),
    )

    failed_result = next(
        item
        for item in result["expectation_results"]
        if item["status"] == "failed"
    )

    assert failed_result["rule_id"] == "R002"
    assert failed_result["severity"] == "critical"
    assert result["applied_global_rule_ids"] == ["G001"]
    assert result["score"] == 50.0
