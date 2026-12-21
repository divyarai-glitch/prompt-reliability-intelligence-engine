
import argparse

from prompt_engine.experiment_runner import run_experiment


def display_report(results):
    """Display a detailed report for every experiment run."""

    total_runs = len(results)

    execution_successes = sum(
        result["execution_status"] == "success"
        for result in results
    )

    evaluation_successes = sum(
        result["evaluation_status"] == "success"
        for result in results
    )

    print("\n========== EXPERIMENT SUMMARY ==========")
    print(f"Total runs: {total_runs}")
    print(f"Execution successes: {execution_successes}")
    print(f"Evaluation successes: {evaluation_successes}")

    print("\n========== INDIVIDUAL RESULTS ==========")

    for result in results:
        print("\n----------------------------------------")
        print(f"Test case: {result['test_case_id']}")
        print(f"Prompt: {result['prompt_id']}")
        print(f"Execution: {result['execution_status']}")
        print(f"Evaluation: {result['evaluation_status']}")

        if result["execution_error"]:
            print(f"Execution error: {result['execution_error']}")

        if result["evaluation_error"]:
            print(f"Evaluation error: {result['evaluation_error']}")

        evaluation = result["evaluation"]

        if evaluation is None:
            continue

        print(f"Score: {evaluation['score']}%")
        print(
            f"Expectations: {evaluation['passed_count']} passed, "
            f"{evaluation['failed_count']} failed"
        )

        for item in evaluation["expectation_results"]:
            print(
                f"\n[{item['status'].upper()}] "
                f"{item['expectation']}"
            )
            print(
                f"Rule: {item['rule_id']} | "
                f"Severity: {item['severity']}"
            )

    print("\n========== FINAL RESULT ==========")

    total_passed = sum(
        result["evaluation"]["passed_count"]
        for result in results
        if result["evaluation"] is not None
    )

    total_failed = sum(
        result["evaluation"]["failed_count"]
        for result in results
        if result["evaluation"] is not None
    )

    print(f"Passed expectations: {total_passed}")
    print(f"Failed expectations: {total_failed}")


def main():
    parser = argparse.ArgumentParser(
        description="Prompt Reliability Intelligence Engine"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    run_parser = subparsers.add_parser(
        "run",
        help="Run a prompt evaluation experiment",
    )

    run_parser.add_argument(
        "experiment_path",
        help="Path to the experiment YAML file",
    )

    args = parser.parse_args()

    if args.command == "run":
        try:
            results = run_experiment(args.experiment_path)
        except Exception as error:
            print(f"Experiment failed: {error}")
            return 1

        display_report(results)

        has_failures = any(
            result["execution_status"] != "success"
            or result["evaluation_status"] != "success"
            or (
                result["evaluation"] is not None
                and result["evaluation"]["failed_count"] > 0
            )
            for result in results
        )

        return 1 if has_failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
