
from prompt_engine.config_loader import load_experiment
from prompt_engine.test_case_preparer import prepare_test_cases


def test_test_cases_are_grouped_by_scenario():

    experiment = load_experiment(
        "examples/refund_experiment.yaml"
    )

    prepared = prepare_test_cases(experiment["suite"])

    assert "refund_request" in prepared

    assert len(
        prepared["refund_request"]["test_cases"]
    ) == 3
