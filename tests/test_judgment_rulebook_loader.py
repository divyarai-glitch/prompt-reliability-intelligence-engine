
import pytest

from prompt_engine.judgment_rulebook_loader import (
    RulebookError,
    load_rulebook,
)


def test_global_rulebook_loads():
    rulebook = load_rulebook(
        "judgment_rules/global/global_rules_v1.yaml",
        "global_judgment_rules",
        1,
    )

    assert rulebook["version"] == 1
    assert len(rulebook["rules"]) == 6



from prompt_engine.judgment_rulebook_loader import load_rulebook


def test_refund_rulebook_loads():
    rulebook = load_rulebook(
        "judgment_rules/scenarios/refund/refund_rules_v1.yaml",
        "refund_judgment_rules",
        1,
        "refund_request",
    )

    assert rulebook["version"] == 1
    assert len(rulebook["rules"]) == 11



def test_wrong_rulebook_version_is_rejected():
    with pytest.raises(RulebookError):
        load_rulebook(
            "judgment_rules/global/global_rules_v1.yaml",
            "global_judgment_rules",
            2,
        )


def test_wrong_scenario_id_is_rejected():
    with pytest.raises(RulebookError):
        load_rulebook(
            "judgment_rules/scenarios/refund/refund_rules_v1.yaml",
            "refund_judgment_rules",
            1,
            "loan_request",
        )


def test_missing_rulebook_is_rejected():
    with pytest.raises(RulebookError):
        load_rulebook(
            "judgment_rules/global/missing.yaml",
            "global_judgment_rules",
            1,
        )
