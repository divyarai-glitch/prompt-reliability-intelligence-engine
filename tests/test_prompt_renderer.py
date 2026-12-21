
from prompt_engine.config_loader import load_experiment
from prompt_engine.prompt_renderer import render_prompt


def test_prompt_is_rendered_correctly():

    experiment = load_experiment(
        "examples/refund_experiment.yaml"
    )

    policy = experiment["policy"]

    query = "My product is defective. Can I get a refund?"

    rendered = render_prompt(
        "refund_prompt_v1",
        policy,
        query
    )

    assert "{policy}" not in rendered
    assert "{query}" not in rendered

    assert "refund_policy" in rendered
    assert "eligibility_days: 30" in rendered

    assert query in rendered

import pytest

from prompt_engine.prompt_renderer import PromptRenderingError


def test_empty_query_is_rejected():

    experiment = load_experiment(
        "examples/refund_experiment.yaml"
    )

    with pytest.raises(
        PromptRenderingError,
        match="Customer query must be a non-empty string"
    ):
        render_prompt(
            "refund_prompt_v1",
            experiment["policy"],
            ""
        )


def test_unknown_prompt_id_is_rejected():

    experiment = load_experiment(
        "examples/refund_experiment.yaml"
    )

    with pytest.raises(
        PromptRenderingError,
        match="Prompt file not found"
    ):
        render_prompt(
            "refund_prompt_v99",
            experiment["policy"],
            "I want a refund."
        )

from pathlib import Path



def test_missing_placeholder_is_rejected(tmp_path, monkeypatch):
    import prompt_engine.prompt_renderer as renderer

    prompts_directory = tmp_path / "prompts"
    prompts_directory.mkdir()

    broken_prompt = prompts_directory / "broken_prompt.txt"
    broken_prompt.write_text(
        "POLICY:\n{policy}\n",
        encoding="utf-8"
    )

    monkeypatch.setattr(
        renderer,
        "__file__",
        str(tmp_path / "prompt_engine" / "prompt_renderer.py")
    )

    with pytest.raises(
        renderer.PromptRenderingError,
        match="must contain"
    ):
        renderer.render_prompt(
            "broken_prompt",
            {"policy_id": "refund_policy"},
            "I want a refund."
        )

