# Prompt Reliability Intelligence Engine

A Python-based evaluation and release-governance engine designed to compare LLM prompt versions, detect behavioural regressions, analyze failures, assess judge calibration, and make evidence-based prompt release decisions.

## 1. Problem Statement

Changing an LLM prompt can improve certain responses while introducing failures in others.

A higher average evaluation score does not necessarily mean that a prompt is safe to release. Serious policy violations or individual test-case regressions can remain hidden behind an improved overall score.

The Prompt Reliability Intelligence Engine addresses this problem by evaluating prompt versions against structured test cases and combining multiple forms of evidence before making a release decision.

## 2. Key Features

- **Structured Prompt Experiments:** Evaluate multiple prompt versions against a common test suite.
- **Versioned Prompt and Policy Management:** Keep prompt templates and policy documents separate from application code.
- **Expectation-Level Evaluation:** Track individual expected behaviours rather than relying only on an overall score.
- **Prompt Comparison:** Compare candidate prompts against a baseline using individual test cases and aggregate scores.
- **Regression Detection:** Identify meaningful improvements and regressions using configurable percentage-point thresholds.
- **Failure Analysis:** Identify recurring failed expectations across test cases.
- **Hybrid Judgment Rulebooks:** Organize global and scenario-specific evaluation rules with severity levels.
- **Judge Calibration:** Measure agreement with reference judgments and identify critical false passes.
- **Evidence-Based Release Gate:** Produce APPROVE, BLOCK, or INSUFFICIENT EVIDENCE decisions.
- **Command-Line Interface:** Execute experiments and inspect detailed reports from the terminal.

## 3. Architecture

```text
             EXPERIMENT CONFIGURATION
                       |
                       v
                 CONFIG LOADER
                       |
                       v
                 TEST PREPARER
                       |
                       v
                EXPERIMENT RUNNER
                       |
             +---------+---------+
             |                   |
             v                   v
       PROMPT RENDERER     MOCK MODEL CLIENT
             |                   |
             +---------+---------+
                       |
                       v
                MOCK EVALUATOR
                       |
                       v
               EVALUATION RESULTS
                       |
             +---------+---------+
             |                   |
             v                   v
      PROMPT COMPARATOR    FAILURE ANALYZER
             |
             v
     REGRESSION ANALYZER
             |
             +-------------------+
                                 |
CALIBRATION DATASET              |
        |                        |
        v                        |
  JUDGE CALIBRATOR               |
        |                        |
        +-----------+------------+
                    |
                    v
               RELEASE GATE
                    |
                    v
          APPROVE / BLOCK /
          INSUFFICIENT EVIDENCE
```

Calibration runs independently using a separate dataset. Its report is supplied to the release gate alongside experiment and regression evidence.

## 4. Release Governance

The release gate considers:

| Evidence | Release consideration |
|---|---|
| Critical failures | Block release |
| High-severity failures | Block release |
| Individual significant regressions | Block release |
| Normal failures | Compare against configured tolerance |
| Failed or incomplete execution/evaluation | Insufficient evidence |
| Missing or failed calibration | Cannot approve |

### Release decisions

| Decision | Meaning |
|---|---|
| APPROVE | Available evidence satisfies the release criteria. |
| BLOCK | A serious failure or unacceptable regression exists. |
| INSUFFICIENT EVIDENCE | Evidence is incomplete or evaluation reliability is not established. |

The implementation uses configurable thresholds for regression detection, normal failure tolerance, and judge calibration.

## 5. Technology Stack

- **Language:** Python
- **Configuration:** YAML
- **Testing:** pytest
- **CLI:** argparse
- **Version Control:** Git and GitHub

## 6. Getting Started

### Clone the repository

```bash
git clone https://github.com/divyarai-glitch/prompt-reliability-intelligence-engine.git

cd prompt-reliability-intelligence-engine
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run automated tests

```bash
python -m pytest -v
```

### Run a prompt evaluation experiment

```bash
python -m prompt_engine run examples/refund_experiment.yaml
```

### Display CLI help

```bash
python -m prompt_engine --help
```

The CLI returns:

- Exit code `0` when the experiment completes without recorded execution errors, evaluation errors, or expectation failures.
- Exit code `1` when execution errors, evaluation errors, or failed expectations occur.

## 7. Current Implementation Results

The current refund evaluation experiment includes:

- 10 structured test cases.
- Multiple prompt versions.
- Scenario-level and test-case-level expectations.
- Global and scenario-specific judgment rules.
- Predefined model responses and evaluation judgments.
- Regression analysis and failure reports.
- Judge calibration using 10 synthetic calibration cases.
- Severity-aware release governance.

### Automated testing

**58 tests passed** in the latest verified test run.

### Calibration fixture

| Metric | Result |
|---|---:|
| Calibration cases | 10 |
| Agreements | 9 |
| Disagreements | 1 |
| Agreement rate | 90% |
| Critical false passes | 0 |

These results validate the current mock calibration pipeline, not a real-world AI judge.

## 8. Important Limitations

This is a working evaluation-pipeline prototype, not yet a production LLM evaluation service.

- Model responses are predefined mock fixtures.
- Evaluation judgments are predefined mock fixtures.
- The evaluator does not independently inspect response text.
- The mock model client retrieves responses using test-case and prompt identifiers; it does not consume the rendered prompt.
- Global rule descriptions are not yet semantically enforced against responses.
- Calibration currently validates mock judgments.
- Real model API integration, persistent experiment storage, and production APIs remain future work.

No real LLM API key is required to run the current implementation.

## 9. Future Improvements

1. Integrate real LLM model clients that consume rendered prompts.
2. Implement an LLM-as-a-Judge evaluation system.
3. Enforce global and scenario-specific rules against actual responses.
4. Add retries and robust API error handling.
5. Introduce calibration using trusted human-labeled judgments.
6. Implement semantic failure clustering.
7. Store experiment history in a database.
8. Build experiment and release-decision APIs.
9. Add dashboards and audit history.
10. Integrate automated release checks into CI pipelines.

## 10. Repository Structure

```text
prompt-reliability-intelligence-engine/
│
├── prompt_engine/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py
│   ├── config_loader.py
│   ├── test_case_preparer.py
│   ├── prompt_renderer.py
│   ├── mock_model_client.py
│   ├── mock_evaluator.py
│   ├── experiment_runner.py
│   ├── prompt_comparator.py
│   ├── regression_analyzer.py
│   ├── failure_analyzer.py
│   ├── judgment_rulebook_loader.py
│   ├── release_gate.py
│   └── judge_calibrator.py
│
├── examples/
├── policies/
├── prompts/
├── config/
├── judgment_rules/
├── tests/
├── docs/
│   ├── PROJECT_DOCUMENTATION.md
│   └── PROJECT_DEMONSTRATION_AND_INTERVIEW_ROADMAP.md
│
├── requirements.txt
├── .gitignore
├── README.md
└── test_loader.py
```

## 11. Detailed Documentation

For the complete technical explanation, including module responsibilities, data flow, engineering decisions, scoring, regression detection, calibration, release governance, Git workflow, and interview preparation, see:

- `docs/PROJECT_DOCUMENTATION.md`
- `docs/PROJECT_DEMONSTRATION_AND_INTERVIEW_ROADMAP.md`

---

**Core Engineering Principle:** A prompt should not be approved simply because its average score improves. It should be approved only when the available evidence supports its reliability.