
from pathlib import Path

import yaml


class RulebookError(Exception):
    """Raised when a judgment rulebook is invalid."""


VALID_SEVERITIES = {"critical", "high", "normal"}


def load_rulebook(
    file_path,
    expected_rulebook_id,
    expected_version,
    expected_scenario_id=None,
):
    """
    Load and validate a global or scenario-specific judgment rulebook.
    """

    path = Path(file_path)

    if not path.exists():
        raise RulebookError(
            f"Rulebook file not found: {path}"
        )

    try:
        with path.open("r", encoding="utf-8") as file:
            rulebook = yaml.safe_load(file)
    except yaml.YAMLError as error:
        raise RulebookError(
            f"Invalid YAML in rulebook: {error}"
        ) from error

    if not isinstance(rulebook, dict):
        raise RulebookError(
            "Rulebook must contain a YAML dictionary."
        )

    if rulebook.get("rulebook_id") != expected_rulebook_id:
        raise RulebookError(
            "Rulebook ID does not match experiment configuration."
        )

    version = rulebook.get("version")

    if (
        isinstance(version, bool)
        or not isinstance(version, int)
        or version != expected_version
    ):
        raise RulebookError(
            "Rulebook version does not match experiment configuration."
        )

    if expected_scenario_id is not None:
        if rulebook.get("scenario_id") != expected_scenario_id:
            raise RulebookError(
                "Scenario ID does not match the selected scenario."
            )

    rules = rulebook.get("rules")

    if not isinstance(rules, list) or not rules:
        raise RulebookError(
            "Rulebook must contain a non-empty rules list."
        )

    rule_ids = set()

    for rule in rules:

        if not isinstance(rule, dict):
            raise RulebookError(
                "Every rule must be a dictionary."
            )

        rule_id = rule.get("rule_id")

        if not isinstance(rule_id, str) or not rule_id.strip():
            raise RulebookError(
                "Every rule must have a valid rule_id."
            )

        if rule_id in rule_ids:
            raise RulebookError(
                f"Duplicate rule ID: {rule_id}"
            )

        rule_ids.add(rule_id)

        severity = rule.get("severity")

        if severity not in VALID_SEVERITIES:
            raise RulebookError(
                f"Invalid severity in rule {rule_id}."
            )

        if expected_scenario_id is None:
            if not isinstance(rule.get("principle"), str):
                raise RulebookError(
                    f"Global rule {rule_id} needs a principle."
                )

            if not isinstance(rule.get("description"), str):
                raise RulebookError(
                    f"Global rule {rule_id} needs a description."
                )

        else:
            if not isinstance(rule.get("expectation"), str):
                raise RulebookError(
                    f"Scenario rule {rule_id} needs an expectation."
                )

            criteria = rule.get("evaluation_criteria")

            if (
                not isinstance(criteria, list)
                or not criteria
                or not all(
                    isinstance(item, str) and item.strip()
                    for item in criteria
                )
            ):
                raise RulebookError(
                    f"Scenario rule {rule_id} needs valid evaluation criteria."
                )

    return rulebook
