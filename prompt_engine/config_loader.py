
from pathlib import Path

import yaml

from prompt_engine.judgment_rulebook_loader import (
    load_rulebook,
    RulebookError,
)


class ConfigurationError(Exception):
    """Raised when a project configuration is invalid."""


def load_yaml(file_path):
    """Read a YAML file and return its Python representation."""

    path = Path(file_path)

    if not path.exists():
        raise ConfigurationError(f"File not found: {path}")

    if not path.is_file():
        raise ConfigurationError(f"Expected a file, received: {path}")

    try:
        with path.open("r", encoding="utf-8") as file:
            data = yaml.safe_load(file)

    except yaml.YAMLError as error:
        raise ConfigurationError(
            f"Invalid YAML syntax in {path}: {error}"
        ) from error

    if not isinstance(data, dict):
        raise ConfigurationError(
            f"{path}: Expected a YAML object at the root."
        )

    return data


def validate_policy(policy):
    """Validate the structure and values of a refund policy."""

    required_fields = [
        "policy_id",
        "version",
        "effective_from",
        "rules",
    ]

    for field in required_fields:
        if field not in policy:
            raise ConfigurationError(
                f"Policy is missing required field: {field}"
            )

    if not isinstance(policy["policy_id"], str) or not policy["policy_id"].strip():
        raise ConfigurationError("policy_id must be a non-empty string.")

    if type(policy["version"]) is not int or policy["version"] <= 0:
        raise ConfigurationError("version must be a positive integer.")

    if not isinstance(policy["effective_from"], str) or not policy["effective_from"].strip():
        raise ConfigurationError("effective_from must be a non-empty string.")

    rules = policy["rules"]

    if not isinstance(rules, dict):
        raise ConfigurationError("rules must be a dictionary.")

    for rule_name in ("standard_refund", "defective_product_refund"):
        if rule_name not in rules:
            raise ConfigurationError(f"Missing policy rule: {rule_name}")

        rule = rules[rule_name]

        if not isinstance(rule, dict):
            raise ConfigurationError(f"{rule_name} must be a dictionary.")

        days = rule.get("eligibility_days")

        if type(days) is not int or days <= 0:
            raise ConfigurationError(
                f"{rule_name}.eligibility_days must be a positive integer."
            )

    requirements = rules.get("requirements")

    if not isinstance(requirements, list) or not requirements:
        raise ConfigurationError("rules.requirements must be a non-empty list.")

    if not all(
        isinstance(item, str) and item.strip()
        for item in requirements
    ):
        raise ConfigurationError(
            "Every policy requirement must be a non-empty string."
        )


def validate_suite(suite):
    """Validate the evaluation dataset and its test cases."""

    if not isinstance(suite.get("suite_id"), str) or not suite["suite_id"].strip():
        raise ConfigurationError("suite_id must be a non-empty string.")

    scenarios = suite.get("scenarios")

    if not isinstance(scenarios, list) or not scenarios:
        raise ConfigurationError("scenarios must be a non-empty list.")

    seen_scenario_ids = set()
    seen_test_ids = set()

    for scenario in scenarios:

        if not isinstance(scenario, dict):
            raise ConfigurationError("Every scenario must be a dictionary.")

        scenario_id = scenario.get("id")

        if not isinstance(scenario_id, str) or not scenario_id.strip():
            raise ConfigurationError("Every scenario needs a valid id.")

        if scenario_id in seen_scenario_ids:
            raise ConfigurationError(
                f"Duplicate scenario ID: {scenario_id}"
            )

        seen_scenario_ids.add(scenario_id)

        expected = scenario.get("expected_behaviour")

        if not isinstance(expected, list) or not expected:
            raise ConfigurationError(
                f"{scenario_id}: expected_behaviour must be a non-empty list."
            )

        if not all(
            isinstance(item, str) and item.strip()
            for item in expected
        ):
            raise ConfigurationError(
                f"{scenario_id}: Every expected behaviour must be a non-empty string."
            )

        test_cases = scenario.get("test_cases")

        if not isinstance(test_cases, list) or not test_cases:
            raise ConfigurationError(
                f"{scenario_id}: test_cases must be a non-empty list."
            )

        for test_case in test_cases:

            if not isinstance(test_case, dict):
                raise ConfigurationError(
                    f"{scenario_id}: Every test case must be a dictionary."
                )

            test_id = test_case.get("id")
            query = test_case.get("query")

            if not isinstance(test_id, str) or not test_id.strip():
                raise ConfigurationError(
                    f"{scenario_id}: Every test case needs a valid id."
                )

            if test_id in seen_test_ids:
                raise ConfigurationError(
                    f"Duplicate test case ID: {test_id}"
                )

            seen_test_ids.add(test_id)

            if not isinstance(query, str) or not query.strip():
                raise ConfigurationError(
                    f"{test_id}: query must be a non-empty string."
                )

            additional = test_case.get("additional_expectations", [])

            if not isinstance(additional, list):
                raise ConfigurationError(
                    f"{test_id}: additional_expectations must be a list."
                )

            if not all(
                isinstance(item, str) and item.strip()
                for item in additional
            ):
                raise ConfigurationError(
                    f"{test_id}: Every additional expectation must be a non-empty string."
                )


# def load_experiment(experiment_path):
#     """
#     Load an experiment and verify that its selected policy
#     matches the experiment configuration.
#     """

#     # Find the directory containing the experiment configuration.
#     experiment_directory = Path(experiment_path).resolve().parent

#     # Load the experiment configuration.
#     config = load_yaml(experiment_path)

#     validate_experiment_config(config)

#     # Resolve dataset and policy paths relative to the config file.
#     dataset_path = experiment_directory / config["dataset_file"]
#     policy_path = experiment_directory / config["policy"]["file"]

#     # Load dataset and policy.
#     suite = load_yaml(dataset_path)
#     policy = load_yaml(policy_path)

#     # Validate their structures.
#     validate_suite(suite)
#     validate_policy(policy)

#     # Verify that the loaded policy is the one selected.
#     expected_policy = config["policy"]

#     if policy["policy_id"] != expected_policy["policy_id"]:
#         raise ConfigurationError(
#             "Policy ID mismatch: "
#             f"Expected {expected_policy['policy_id']}, "
#             f"received {policy['policy_id']}."
#         )

#     if policy["version"] != expected_policy["version"]:
#         raise ConfigurationError(
#             "Policy version mismatch: "
#             f"Expected {expected_policy['version']}, "
#             f"received {policy['version']}."
#         )

#     return {
#         "experiment": config,
#         "suite": suite,
#         "policy": policy,
#     }
def validate_rulebook_selection(selection, label):
    """Validate the configuration for one selected rulebook."""

    if not isinstance(selection, dict):
        raise ConfigurationError(
            f"{label} must be a dictionary."
        )

    for field in ("file", "rulebook_id"):
        value = selection.get(field)

        if not isinstance(value, str) or not value.strip():
            raise ConfigurationError(
                f"{label}.{field} must be a non-empty string."
            )

    version = selection.get("version")

    if type(version) is not int or version <= 0:
        raise ConfigurationError(
            f"{label}.version must be a positive integer."
        )
def validate_experiment_config(config):
    """Validate the experiment configuration."""

    experiment_id = config.get("experiment_id")

    if not isinstance(experiment_id, str) or not experiment_id.strip():
        raise ConfigurationError(
            "experiment_id must be a non-empty string."
        )

    dataset_file = config.get("dataset_file")

    if not isinstance(dataset_file, str) or not dataset_file.strip():
        raise ConfigurationError(
            "dataset_file must be a non-empty string."
        )

    policy = config.get("policy")

    if not isinstance(policy, dict):
        raise ConfigurationError(
            "policy must be a dictionary."
        )

    policy_file = policy.get("file")
    policy_id = policy.get("policy_id")
    policy_version = policy.get("version")

    if not isinstance(policy_file, str) or not policy_file.strip():
        raise ConfigurationError(
            "policy.file must be a non-empty string."
        )

    if not isinstance(policy_id, str) or not policy_id.strip():
        raise ConfigurationError(
            "policy.policy_id must be a non-empty string."
        )

    if type(policy_version) is not int or policy_version <= 0:
        raise ConfigurationError(
            "policy.version must be a positive integer."
        )

    # Validate prompt IDs
    prompt_ids = config.get("prompt_ids")

    if not isinstance(prompt_ids, list) or not prompt_ids:
        raise ConfigurationError(
            "prompt_ids must be a non-empty list."
        )

    if not all(
        isinstance(prompt_id, str) and prompt_id.strip()
        for prompt_id in prompt_ids
    ):
        raise ConfigurationError(
            "Every prompt ID must be a non-empty string."
        )

    if len(prompt_ids) != len(set(prompt_ids)):
        raise ConfigurationError(
            "Duplicate prompt IDs are not allowed."
        )
            # Validate judgment rulebook selections.
    judgment_rulebooks = config.get("judgment_rulebooks")

    if not isinstance(judgment_rulebooks, dict):
        raise ConfigurationError(
            "judgment_rulebooks must be a dictionary."
        )

    global_selection = judgment_rulebooks.get("global")

    if not isinstance(global_selection, dict):
        raise ConfigurationError(
            "judgment_rulebooks.global must be a dictionary."
        )

    for field in ("file", "rulebook_id"):
        value = global_selection.get(field)

        if not isinstance(value, str) or not value.strip():
            raise ConfigurationError(
                f"judgment_rulebooks.global.{field} "
                "must be a non-empty string."
            )

    global_version = global_selection.get("version")

    if type(global_version) is not int or global_version <= 0:
        raise ConfigurationError(
            "judgment_rulebooks.global.version "
            "must be a positive integer."
        )

    scenario_selections = judgment_rulebooks.get("scenarios")

    if not isinstance(scenario_selections, dict) or not scenario_selections:
        raise ConfigurationError(
            "judgment_rulebooks.scenarios must be a non-empty dictionary."
        )

    for scenario_id, selection in scenario_selections.items():

        if not isinstance(scenario_id, str) or not scenario_id.strip():
            raise ConfigurationError(
                "Every scenario rulebook selection needs a valid scenario ID."
            )

        if not isinstance(selection, dict):
            raise ConfigurationError(
                f"Rulebook selection for {scenario_id} must be a dictionary."
            )

        for field in ("file", "rulebook_id"):
            value = selection.get(field)

            if not isinstance(value, str) or not value.strip():
                raise ConfigurationError(
                    f"Scenario {scenario_id}: {field} "
                    "must be a non-empty string."
                )

        version = selection.get("version")

        if type(version) is not int or version <= 0:
            raise ConfigurationError(
                f"Scenario {scenario_id}: version "
                "must be a positive integer."
            )
                # Validate judgment rulebook selections.
    judgment_rulebooks = config.get("judgment_rulebooks")

    if not isinstance(judgment_rulebooks, dict):
        raise ConfigurationError(
            "judgment_rulebooks must be a dictionary."
        )

    global_selection = judgment_rulebooks.get("global")

    validate_rulebook_selection(
        global_selection,
        "judgment_rulebooks.global",
    )

    scenario_selections = judgment_rulebooks.get("scenarios")

    if not isinstance(scenario_selections, dict):
        raise ConfigurationError(
            "judgment_rulebooks.scenarios must be a dictionary."
        )

    for scenario_id, selection in scenario_selections.items():

        if not isinstance(scenario_id, str) or not scenario_id.strip():
            raise ConfigurationError(
                "Every scenario rulebook selection needs a valid scenario ID."
            )

        validate_rulebook_selection(
            selection,
            f"judgment_rulebooks.scenarios.{scenario_id}",
        )
def load_experiment(experiment_path):
    """
    Load an experiment and verify its dataset, policy,
    and selected judgment rulebooks.
    """

    # Find the directory containing the experiment configuration.
    experiment_directory = Path(experiment_path).resolve().parent

    # Load and validate the experiment configuration.
    config = load_yaml(experiment_path)
    validate_experiment_config(config)

    # Resolve dataset and policy paths relative to the config file.
    dataset_path = experiment_directory / config["dataset_file"]
    policy_path = experiment_directory / config["policy"]["file"]

    # Load dataset and policy.
    suite = load_yaml(dataset_path)
    policy = load_yaml(policy_path)

    # Validate their structures.
    validate_suite(suite)
    validate_policy(policy)

    # Verify that the loaded policy is the one selected.
    expected_policy = config["policy"]

    if policy["policy_id"] != expected_policy["policy_id"]:
        raise ConfigurationError(
            "Policy ID mismatch: "
            f"Expected {expected_policy['policy_id']}, "
            f"received {policy['policy_id']}."
        )

    if policy["version"] != expected_policy["version"]:
        raise ConfigurationError(
            "Policy version mismatch: "
            f"Expected {expected_policy['version']}, "
            f"received {policy['version']}."
        )

    # Identify all scenarios in the dataset.
    dataset_scenario_ids = {
        scenario["id"]
        for scenario in suite["scenarios"]
    }

    # Identify all scenarios with selected rulebooks.
    rulebook_config = config["judgment_rulebooks"]
    scenario_selections = rulebook_config["scenarios"]

    selected_scenario_ids = set(scenario_selections)

    # Every dataset scenario must have exactly one selected rulebook.
    missing_rulebooks = dataset_scenario_ids - selected_scenario_ids
    unknown_scenarios = selected_scenario_ids - dataset_scenario_ids

    if missing_rulebooks:
        raise ConfigurationError(
            f"Missing scenario rulebooks for: {sorted(missing_rulebooks)}"
        )

    if unknown_scenarios:
        raise ConfigurationError(
            f"Rulebooks selected for unknown scenarios: "
            f"{sorted(unknown_scenarios)}"
        )

    # Load the global judgment rulebook.
    global_selection = rulebook_config["global"]
    global_path = experiment_directory / global_selection["file"]

    try:
        global_rulebook = load_rulebook(
            global_path,
            global_selection["rulebook_id"],
            global_selection["version"],
        )
    except RulebookError as error:
        raise ConfigurationError(
            f"Invalid global judgment rulebook: {error}"
        ) from error

    # Load the scenario-specific judgment rulebooks.
    scenario_rulebooks = {}

    for scenario_id, selection in scenario_selections.items():

        scenario_path = experiment_directory / selection["file"]

        try:
            scenario_rulebooks[scenario_id] = load_rulebook(
                scenario_path,
                selection["rulebook_id"],
                selection["version"],
                expected_scenario_id=scenario_id,
            )
        except RulebookError as error:
            raise ConfigurationError(
                f"Invalid judgment rulebook for scenario "
                f"'{scenario_id}': {error}"
            ) from error

    return {
        "experiment": config,
        "suite": suite,
        "policy": policy,
        "judgment_rulebooks": {
            "global": global_rulebook,
            "scenarios": scenario_rulebooks,
        },
    }