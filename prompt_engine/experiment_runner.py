

from prompt_engine.config_loader import load_experiment
from prompt_engine.test_case_preparer import prepare_test_cases
from prompt_engine.prompt_renderer import (
    render_prompt,
    PromptRenderingError,
)
from prompt_engine.mock_model_client import (
    get_mock_response,
    MockResponseError,
)
from prompt_engine.mock_evaluator import (
    evaluate_response,
    EvaluationError,
)


def run_experiment(experiment_path):
    """
    Execute every test case against every selected prompt version.
    Record execution and evaluation results separately.
    """
    # global_rulebook = experiment["judgment_rulebooks"]["global"]

    # scenario_rulebooks = experiment["judgment_rulebooks"]["scenarios"]

    # 1. Load the experiment configuration, dataset and policy.
    experiment = load_experiment(experiment_path)

    config = experiment["experiment"]
    suite = experiment["suite"]
    policy = experiment["policy"]
    global_rulebook = experiment["judgment_rulebooks"]["global"]

    scenario_rulebooks = experiment["judgment_rulebooks"]["scenarios"]

    # 2. Prepare test cases, grouped by scenario.
    prepared_cases = prepare_test_cases(suite)

    prompt_ids = config["prompt_ids"]

    results = []

    # 3. Process one scenario at a time.
    for scenario_id, scenario in prepared_cases.items():

        scenario_expectations = scenario["expected_behaviour"]
        scenario_rulebook = scenario_rulebooks[scenario_id]

        # 4. Process one customer question at a time.
        for test_case in scenario["test_cases"]:

            test_case_id = test_case["id"]
            query = test_case["query"]
            additional_expectations = test_case[
                "additional_expectations"
            ]

            # 5. Run all selected prompt versions for this question.
            for prompt_id in prompt_ids:

                result = {
                    "scenario_id": scenario_id,
                    "test_case_id": test_case_id,
                    "prompt_id": prompt_id,
                    "execution_status": "failure",
                    "evaluation_status": "not_run",
                    "response": None,
                    "execution_error": None,
                    "evaluation_error": None,
                    "evaluation": None,
                }

                # STAGE 1: Execute the prompt and retrieve its response.
                try:
                    render_prompt(
                        prompt_id,
                        policy,
                        query,
                    )

                    response = get_mock_response(
                        test_case_id,
                        prompt_id,
                    )

                    result["execution_status"] = "success"
                    result["response"] = response

                except (PromptRenderingError, MockResponseError) as error:
                    result["execution_error"] = str(error)


                # STAGE 2: Evaluate only if execution succeeded.
                if result["execution_status"] == "success":

                    try:
                        evaluation = evaluate_response(
                            test_case_id,
                            prompt_id,
                            scenario_expectations,
                            additional_expectations,
                            global_rulebook,
                            scenario_rulebook,
                        )

                        result["evaluation_status"] = "success"
                        result["evaluation"] = evaluation

                    except EvaluationError as error:
                        result["evaluation_status"] = "failure"
                        result["evaluation_error"] = str(error)

                results.append(result)
    return results
