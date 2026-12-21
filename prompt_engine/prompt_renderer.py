
from pathlib import Path

import yaml


class PromptRenderingError(Exception):
    """Raised when a prompt cannot be rendered."""


def render_prompt(prompt_id, policy, query):
    """
    Load a versioned prompt template and insert
    the supplied policy and customer question.
    """

    # Locate the prompts directory.
    prompts_directory = (
        Path(__file__).resolve().parent.parent / "prompts"
    )

    # Prevent invalid identifiers and directory traversal.
    if not isinstance(prompt_id, str) or not prompt_id.strip():
        raise PromptRenderingError(
            "Prompt ID must be a non-empty string."
        )

    if not all(
        character.isalnum() or character in "_-"
        for character in prompt_id
    ):
        raise PromptRenderingError(
            "Invalid prompt ID."
        )
    if not isinstance(query, str) or not query.strip():
        raise PromptRenderingError(
        "Customer query must be a non-empty string."
    )

    # Construct the prompt file path.
    prompt_path = prompts_directory / f"{prompt_id}.txt"

    if not prompt_path.is_file():
        raise PromptRenderingError(
            f"Prompt file not found: {prompt_id}"
        )

    # Read the prompt template.
    template = prompt_path.read_text(encoding="utf-8")

    # Convert the policy dictionary into readable YAML.
    policy_text = yaml.safe_dump(
        policy,
        sort_keys=False,
        allow_unicode=True
    )

    # Replace the placeholders.
    if "{policy}" not in template or "{query}" not in template:
        raise PromptRenderingError(
            "Prompt template must contain {policy} and {query}."
        )

    rendered_prompt = template.replace(
        "{policy}", policy_text
    ).replace(
        "{query}", query
    )

    return rendered_prompt
