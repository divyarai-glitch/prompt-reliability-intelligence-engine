
import sys

from prompt_engine import cli


def make_result(failed_count=0):
    """Create a sample experiment result for CLI testing."""

    passed_count = 1 - failed_count

    return {
        "test_case_id": "refund_01",
        "prompt_id": "refund_prompt_v1",
        "execution_status": "success",
        "evaluation_status": "success",
        "execution_error": None,
        "evaluation_error": None,
        "evaluation": {
            "score": passed_count * 100,
            "passed_count": passed_count,
            "failed_count": failed_count,
            "expectation_results": [
                {
                    "expectation": "Explain refund eligibility using the supplied policy.",
                    "status": "failed" if failed_count else "passed",
                    "rule_id": "R001",
                    "severity": "high",
                }
            ],
        },
    }


def test_cli_successful_execution(monkeypatch, capsys):
    monkeypatch.setattr(
        sys,
        "argv",
        ["prompt-engine", "run", "examples/refund_experiment.yaml"],
    )
    monkeypatch.setattr(
        cli,
        "run_experiment",
        lambda path: [make_result(failed_count=0)],
    )

    exit_code = cli.main()

    assert exit_code == 0
    assert "Passed expectations: 1" in capsys.readouterr().out


def test_cli_returns_nonzero_when_expectations_fail(monkeypatch):
    monkeypatch.setattr(
        sys,
        "argv",
        ["prompt-engine", "run", "examples/refund_experiment.yaml"],
    )
    monkeypatch.setattr(
        cli,
        "run_experiment",
        lambda path: [make_result(failed_count=1)],
    )

    exit_code = cli.main()

    assert exit_code == 1


def test_cli_handles_invalid_experiment(monkeypatch, capsys):
    monkeypatch.setattr(
        sys,
        "argv",
        ["prompt-engine", "run", "does-not-exist.yaml"],
    )

    def raise_error(path):
        raise Exception("File not found: does-not-exist.yaml")

    monkeypatch.setattr(cli, "run_experiment", raise_error)

    exit_code = cli.main()

    assert exit_code == 1
    assert "File not found: does-not-exist.yaml" in capsys.readouterr().out
