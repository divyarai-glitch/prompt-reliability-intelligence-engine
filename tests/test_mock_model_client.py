
import pytest

import prompt_engine.mock_model_client as mock_client


def test_correct_response_is_returned(monkeypatch):

    fake_fixtures = {
        "responses": {
            "refund_01": {
                "refund_prompt_v1": "Please provide your order ID."
            }
        }
    }

    monkeypatch.setattr(
        mock_client,
        "load_yaml",
        lambda path: fake_fixtures
    )

    response = mock_client.get_mock_response(
        "refund_01",
        "refund_prompt_v1"
    )

    assert response == "Please provide your order ID."


def test_missing_test_case_raises_error(monkeypatch):

    monkeypatch.setattr(
        mock_client,
        "load_yaml",
        lambda path: {"responses": {}}
    )

    with pytest.raises(
        mock_client.MockResponseError,
        match="No mock responses found"
    ):
        mock_client.get_mock_response(
            "refund_99",
            "refund_prompt_v1"
        )


def test_missing_prompt_version_raises_error(monkeypatch):

    fake_fixtures = {
        "responses": {
            "refund_01": {
                "refund_prompt_v1": "Please provide your order ID."
            }
        }
    }

    monkeypatch.setattr(
        mock_client,
        "load_yaml",
        lambda path: fake_fixtures
    )

    with pytest.raises(
        mock_client.MockResponseError,
        match="No response found"
    ):
        mock_client.get_mock_response(
            "refund_01",
            "refund_prompt_v2"
        )
