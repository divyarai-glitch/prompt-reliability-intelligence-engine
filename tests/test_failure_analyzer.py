from prompt_engine.failure_analyzer import analyze_failures


def create_result(
    test_case_id,
    prompt_id,
    failed,
    execution_status="success",
    evaluation_status="success",
):
    return {
        "test_case_id": test_case_id,
        "prompt_id": prompt_id,
        "execution_status": execution_status,
        "evaluation_status": evaluation_status,
        "evaluation": {
            "failed": failed,
        },
    }


def test_identical_failures_are_grouped():
    results = [
        create_result(
            "refund_01",
            "prompt_v1",
            ["Never invent refund rules."],
        ),
        create_result(
            "refund_02",
            "prompt_v1",
            ["Never invent refund rules."],
        ),
    ]

    report = analyze_failures(results)

    failure = report["prompt_v1"]["Never invent refund rules."]

    assert failure["occurrences"] == 2
    assert failure["test_case_ids"] == [
        "refund_01",
        "refund_02",
    ]


def test_duplicate_failure_in_same_test_case_counts_once():
    results = [
        create_result(
            "refund_01",
            "prompt_v1",
            [
                "Never invent refund rules.",
                "Never invent refund rules.",
            ],
        ),
    ]

    report = analyze_failures(results)

    failure = report["prompt_v1"]["Never invent refund rules."]

    assert failure["occurrences"] == 1


def test_prompt_versions_are_analyzed_separately():
    results = [
        create_result(
            "refund_01",
            "prompt_v1",
            ["Never invent refund rules."],
        ),
        create_result(
            "refund_01",
            "prompt_v2",
            [],
        ),
    ]

    report = analyze_failures(results)

    assert "Never invent refund rules." in report["prompt_v1"]
    assert "prompt_v2" not in report


def test_failed_execution_is_excluded():
    results = [
        create_result(
            "refund_01",
            "prompt_v1",
            ["Never invent refund rules."],
            execution_status="failure",
            evaluation_status="not_run",
        ),
    ]

    report = analyze_failures(results)

    assert report == {}


def test_failed_evaluation_is_excluded():
    results = [
        create_result(
            "refund_01",
            "prompt_v1",
            ["Never invent refund rules."],
            evaluation_status="failure",
        ),
    ]

    report = analyze_failures(results)

    assert report == {}