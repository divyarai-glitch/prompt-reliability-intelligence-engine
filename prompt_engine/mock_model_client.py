
from prompt_engine.config_loader import load_yaml


class MockResponseError(Exception):
    """Raised when a mock response cannot be found."""


def get_mock_response(test_case_id, prompt_id):
    """
    Retrieve a predefined response for a test case
    and a particular prompt version.
    """

    fixtures = load_yaml("examples/mock_responses.yaml")

    responses = fixtures.get("responses")

    if not isinstance(responses, dict):
        raise MockResponseError(
            "Mock response file must contain a responses dictionary."
        )

    test_case_responses = responses.get(test_case_id)

    if not isinstance(test_case_responses, dict):
        raise MockResponseError(
            f"No mock responses found for test case: {test_case_id}"
        )

    if prompt_id not in test_case_responses:
        raise MockResponseError(
            f"No response found for {test_case_id} "
            f"using {prompt_id}"
        )

    return test_case_responses[prompt_id]
