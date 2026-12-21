
def compare_prompts(results):
    """
    Compare every prompt against the first prompt.

    Only test cases with successful execution and evaluation
    for both prompts are included in the comparison.
    """

    if not results:
        raise ValueError("No experiment results provided.")

    # Identify prompt versions in their original order.
    prompt_ids = list(dict.fromkeys(
        result["prompt_id"] for result in results
    ))

    if len(prompt_ids) < 2:
        raise ValueError("At least two prompts are required.")

    baseline_prompt = prompt_ids[0]
    comparison_prompts = prompt_ids[1:]

    # Organize results by scenario, test case and prompt.
    indexed_results = {}

    for result in results:
        key = (
            result["scenario_id"],
            result["test_case_id"],
            result["prompt_id"],
        )

        if key in indexed_results:
            raise ValueError(f"Duplicate result found: {key}")

        indexed_results[key] = result

    comparisons = {}

    for prompt_id in comparison_prompts:

        case_comparisons = []
        excluded_cases = []

        for key, baseline_result in indexed_results.items():

            scenario_id, test_case_id, current_prompt = key

            if current_prompt != baseline_prompt:
                continue

            comparison_key = (
                scenario_id,
                test_case_id,
                prompt_id,
            )

            candidate_result = indexed_results.get(comparison_key)

            # Check whether both results are available.
            if candidate_result is None:
                excluded_cases.append({
                    "test_case_id": test_case_id,
                    "reason": "Comparison prompt result is missing."
                })
                continue

            if baseline_result["execution_status"] != "success":
                excluded_cases.append({
                    "test_case_id": test_case_id,
                    "reason": "Baseline execution failed."
                })
                continue

            if baseline_result["evaluation_status"] != "success":
                excluded_cases.append({
                    "test_case_id": test_case_id,
                    "reason": "Baseline evaluation failed."
                })
                continue

            if candidate_result["execution_status"] != "success":
                excluded_cases.append({
                    "test_case_id": test_case_id,
                    "reason": "Comparison prompt execution failed."
                })
                continue

            if candidate_result["evaluation_status"] != "success":
                excluded_cases.append({
                    "test_case_id": test_case_id,
                    "reason": "Comparison prompt evaluation failed."
                })
                continue

            baseline_score = baseline_result["evaluation"]["score"]
            candidate_score = candidate_result["evaluation"]["score"]

            difference = candidate_score - baseline_score

            if baseline_score == 0:
                relative_change = None
            else:
                relative_change = (
                    difference / baseline_score
                ) * 100

            case_comparisons.append({
                "test_case_id": test_case_id,
                "baseline_score": baseline_score,
                "comparison_score": candidate_score,
                "difference_percentage_points": round(
                    difference, 2
                ),
                "relative_change_percent": (
                    round(relative_change, 2)
                    if relative_change is not None
                    else None
                ),
            })

        # Calculate overall averages using eligible cases only.
        if case_comparisons:
            baseline_average = sum(
                item["baseline_score"]
                for item in case_comparisons
            ) / len(case_comparisons)

            comparison_average = sum(
                item["comparison_score"]
                for item in case_comparisons
            ) / len(case_comparisons)

            overall_difference = (
                comparison_average - baseline_average
            )

            if baseline_average == 0:
                overall_relative_change = None
            else:
                overall_relative_change = (
                    overall_difference / baseline_average
                ) * 100

        else:
            baseline_average = None
            comparison_average = None
            overall_difference = None
            overall_relative_change = None

        comparisons[prompt_id] = {
            "baseline_prompt": baseline_prompt,
            "comparison_prompt": prompt_id,
            "eligible_test_cases": len(case_comparisons),
            "excluded_test_cases": excluded_cases,
            "case_comparisons": case_comparisons,
            "baseline_average_score": (
                round(baseline_average, 2)
                if baseline_average is not None
                else None
            ),
            "comparison_average_score": (
                round(comparison_average, 2)
                if comparison_average is not None
                else None
            ),
            "difference_percentage_points": (
                round(overall_difference, 2)
                if overall_difference is not None
                else None
            ),
            "relative_change_percent": (
                round(overall_relative_change, 2)
                if overall_relative_change is not None
                else None
            ),
        }

    return comparisons
