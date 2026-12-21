from collections import Counter

from prompt_engine.config_loader import load_yaml


class EvaluationError(Exception):
    """Raised when evaluation data is invalid or incomplete."""


def evaluate_response(
    test_case_id,
    prompt_id,
    scenario_expectations,
    additional_expectations,
    global_rulebook,
    scenario_rulebook,
):
    """Evaluate predefined judgments and attach rulebook metadata."""

    # 1. Load predefined judgments.
    fixtures = load_yaml("examples/mock_judgments.yaml")
    judgments = fixtures.get("judgments")

    if not isinstance(judgments, dict):
        raise EvaluationError(
            "Mock judgment file must contain a judgments dictionary."
        )

    # 2. Find the judgment for this test case and prompt.
    test_case_judgments = judgments.get(test_case_id)

    if not isinstance(test_case_judgments, dict):
        raise EvaluationError(
            f"No judgments found for test case: {test_case_id}"
        )

    prompt_judgment = test_case_judgments.get(prompt_id)

    if not isinstance(prompt_judgment, dict):
        raise EvaluationError(
            f"No judgment found for {test_case_id} using {prompt_id}"
        )

    passed = prompt_judgment.get("passed")
    failed = prompt_judgment.get("failed")

    if not isinstance(passed, list) or not isinstance(failed, list):
        raise EvaluationError(
            "Passed and failed judgments must both be lists."
        )

    if not all(
        isinstance(item, str) for item in passed + failed
    ):
        raise EvaluationError(
            "Every judgment must be a string."
        )

    # 3. Combine scenario and test-case expectations.
    expected = (
        scenario_expectations + additional_expectations
    )

    if not expected:
        raise EvaluationError(
            "At least one expectation is required."
        )

    if len(expected) != len(set(expected)):
        raise EvaluationError(
            "Duplicate expectations are not allowed."
        )

    # 4. Verify that every expectation has exactly one judgment.
    all_judgments = passed + failed

    if Counter(all_judgments) != Counter(expected):
        raise EvaluationError(
            "Judgments do not exactly match the expected behaviours."
        )

    # 5. Build a lookup from expectation text to its scenario rule.
    rules = scenario_rulebook.get("rules")

    if not isinstance(rules, list):
        raise EvaluationError(
            "Scenario rulebook must contain a rules list."
        )

    rules_by_expectation = {}

    for rule in rules:
        expectation = rule.get("expectation")

        if expectation in rules_by_expectation:
            raise EvaluationError(
                f"Multiple rules found for expectation: {expectation}"
            )

        rules_by_expectation[expectation] = rule

    # 6. Attach rule IDs and severity to each judgment.
    expectation_results = []

    for expectation in expected:

        rule = rules_by_expectation.get(expectation)

        if rule is None:
            raise EvaluationError(
                f"No scenario rule found for expectation: {expectation}"
            )

        status = (
            "passed" if expectation in passed else "failed"
        )

        expectation_results.append({
            "expectation": expectation,
            "status": status,
            "rule_id": rule["rule_id"],
            "severity": rule["severity"],
        })

    # 7. Calculate the score using the existing formula.
    score = (len(passed) / len(expected)) * 100

    # 8. Record the global rules that apply to this evaluation.
    global_rules = global_rulebook.get("rules")

    if not isinstance(global_rules, list):
        raise EvaluationError(
            "Global rulebook must contain a rules list."
        )

    applied_global_rule_ids = [
        rule["rule_id"] for rule in global_rules
    ]

    # 9. Return the evaluation result.
    return {
        "test_case_id": test_case_id,
        "prompt_id": prompt_id,
        "score": round(score, 2),
        "total_expectations": len(expected),
        "passed_count": len(passed),
        "failed_count": len(failed),
        "passed": passed,
        "failed": failed,
        "expectation_results": expectation_results,
        "applied_global_rule_ids": applied_global_rule_ids,
    }