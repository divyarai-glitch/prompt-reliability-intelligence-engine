from collections import defaultdict


def analyze_failures(results):
    """
    Group failed expectations separately for each prompt version.
    Count each failed expectation at most once per test case.
    """

    failure_patterns = defaultdict(lambda: defaultdict(set))

    for result in results:

        if result["execution_status"] != "success":
            continue

        if result["evaluation_status"] != "success":
            continue

        prompt_id = result["prompt_id"]
        test_case_id = result["test_case_id"]

        failed_expectations = result["evaluation"]["failed"]

        for expectation in set(failed_expectations):
            failure_patterns[prompt_id][expectation].add(
                test_case_id
            )

    return {
        prompt_id: {
            expectation: {
                "occurrences": len(test_cases),
                "test_case_ids": sorted(test_cases),
            }
            for expectation, test_cases in patterns.items()
        }
        for prompt_id, patterns in failure_patterns.items()
    }