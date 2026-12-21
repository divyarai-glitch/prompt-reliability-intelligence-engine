from prompt_engine.config_loader import load_experiment
from prompt_engine.test_case_preparer import prepare_test_cases


def test_test_cases_are_grouped_by_scenario():
    experiment = load_experiment(
        "examples/refund_experiment.yaml"
    )

    prepared = prepare_test_cases(experiment["suite"])

    assert "refund_request" in prepared

    scenario = prepared["refund_request"]

    assert len(scenario["test_cases"]) == 10

    assert "Never invent refund rules." in (
        scenario["expected_behaviour"]
    )

    first_test = scenario["test_cases"][0]

    assert "Ask when the product was purchased." in (
        first_test["additional_expectations"]
    )
