
def prepare_test_cases(suite):
    """
    Organize test cases by scenario ID.

    Keep scenario-level and test-case-level
    expectations separate.
    """

    prepared = {}

    for scenario in suite["scenarios"]:

        scenario_id = scenario["id"]

        prepared[scenario_id] = {
            "expected_behaviour": list(
                scenario["expected_behaviour"]
            ),

            "test_cases": []
        }

        for test_case in scenario["test_cases"]:

            prepared[scenario_id]["test_cases"].append({
                "id": test_case["id"],
                "query": test_case["query"],
                "additional_expectations": list(
                    test_case.get("additional_expectations", [])
                )
            })

    return prepared
