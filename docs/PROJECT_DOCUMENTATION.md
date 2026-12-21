# Prompt Reliability Intelligence Engine

## Project Documentation

**Project:** Prompt Reliability Intelligence Engine  
**Repository:** `prompt-reliability-intelligence-engine`  
**Language:** Python  
**Testing:** pytest  
**Current implementation:** Mock-based evaluation and release governance

---

# 1. Project Overview

## 1.1 What problem does this project solve?

Large Language Model (LLM) applications use prompts to control how models respond.

When a developer changes a prompt, the new version might:

- Improve some responses.
- Make other responses worse.
- Introduce serious policy violations.
- Produce inconsistent behaviour.
- Appear better overall while hiding individual failures.

Simply comparing average scores is not sufficient to decide whether a prompt is safe to release.

The Prompt Reliability Intelligence Engine addresses this problem by evaluating prompt versions, identifying failures, detecting regressions, checking evaluator calibration, and producing evidence-based release decisions.

## 1.2 Project objective

Build an evaluation and release-governance platform that answers:

1. Is the new prompt better than the previous version?
2. Which test cases improved or regressed?
3. Which expected behaviours are repeatedly failing?
4. Can we trust the evaluation judge?
5. Should the new prompt be approved, blocked, or held because evidence is insufficient?

## 1.3 Main differentiator

The flagship capability is the **Evidence-Based Prompt Release Gate**.

Instead of approving a prompt merely because its average score increased, the engine considers:

- Critical failures.
- High-severity failures.
- Individual test-case regressions.
- Normal failure rates.
- Execution and evaluation failures.
- Judge calibration evidence.

It produces one of three decisions:

| Decision | Meaning |
|---|---|
| APPROVE | Evidence satisfies the release criteria. |
| BLOCK | A serious failure or regression makes release unacceptable. |
| INSUFFICIENT EVIDENCE | Available evaluation evidence is not trustworthy or complete enough. |

---

# 2. High-Level Architecture

The project is divided into independent modules.

Each module has one primary responsibility.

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
                 +------------+------------+
                 |                         |
                 v                         v
          PROMPT RENDERER           MOCK MODEL CLIENT
                 |                         |
                 +------------+------------+
                              |
                              v
                       MOCK EVALUATOR
                              |
                              v
                      EVALUATION RESULTS
                              |
                 +------------+------------+
                 |                         |
                 v                         v
          PROMPT COMPARATOR          FAILURE ANALYZER
                 |
                 v
          REGRESSION ANALYZER
                 |
                 +-------------------------+
                                           |
CALIBRATION DATASET                        |
        |                                  |
        v                                  |
  JUDGE CALIBRATOR                         |
        |                                  |
        +------------------+---------------+
                           |
                           v
                      RELEASE GATE
                           |
                           v
                APPROVE / BLOCK /
                INSUFFICIENT EVIDENCE
```

The diagram represents the conceptual architecture, not a strict execution sequence.

Calibration is an independent process. It uses its own calibration dataset and produces a report that is supplied to the release gate.

The experiment pipeline produces evaluation, comparison, regression, and failure-analysis evidence. The release gate combines the relevant evidence with the calibration report to make its decision.

The CLI provides an entry point for running experiments from the terminal.

---

# 3. Repository Structure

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
│   ├── refund_tests.yaml
│   ├── refund_experiment.yaml
│   ├── mock_responses.yaml
│   ├── mock_judgments.yaml
│   └── judge_calibration.yaml
│
├── policies/
│   └── refund_policy_v1.yaml
│
├── prompts/
│   ├── refund_prompt_v1.txt
│   └── refund_prompt_v2.txt
│
├── config/
│   └── regression_config.yaml
│
├── judgment_rules/
│   ├── global/
│   │   └── global_rules_v1.yaml
│   └── scenarios/
│       └── refund/
│           └── refund_rules_v1.yaml
│
├── tests/
│   ├── test_cli.py
│   ├── test_config_loader.py
│   ├── test_case_preparer.py
│   ├── test_prompt_renderer.py
│   ├── test_mock_model_client.py
│   ├── test_mock_evaluator.py
│   ├── test_prompt_comparator.py
│   ├── test_regression_analyzer.py
│   ├── test_failure_analyzer.py
│   ├── test_judgment_rulebook_loader.py
│   └── test_release_gate.py
│
├── docs/
│   ├── PROJECT_DOCUMENTATION.md
│   └── PROJECT_DEMONSTRATION_AND_INTERVIEW_ROADMAP.md
│
├── requirements.txt
├── .gitignore
├── README.md
└── test_loader.py
```

---

# 4. Development Stages and File Responsibilities

## Stage 1: Configuration and experiment loading

### File: `prompt_engine/config_loader.py`

**Purpose:** Load and validate YAML configuration files.

Important responsibilities:

- Locate project files.
- Read YAML data.
- Convert YAML into Python dictionaries.
- Detect missing files.
- Detect invalid YAML.
- Raise meaningful configuration errors.

Why it exists:

Configuration should be separate from Python implementation. This allows experiments to change without modifying the engine's source code.

### Files connected to it

- `examples/refund_experiment.yaml`
- `examples/refund_tests.yaml`
- `policies/refund_policy_v1.yaml`
- `config/regression_config.yaml`

---

## Stage 2: Test-case preparation

### File: `prompt_engine/test_case_preparer.py`

**Purpose:** Organize test cases before execution.

Important function:

`prepare_test_cases(suite)`

It:

1. Receives the loaded test suite.
2. Iterates through scenarios.
3. Extracts scenario-level expectations.
4. Extracts individual test cases.
5. Preserves additional expectations for each test case.
6. Returns structured test data.

### Important domain concepts

**Scenario:** A common customer intent.

**Test case:** One specific question or situation within a scenario.

**Scenario-level expectations:** Behaviours expected from every test case in that scenario.

**Additional expectations:** Behaviours required only for an individual test case.

Why keep them separate?

A common behaviour should not have to be duplicated across every test case. At the same time, individual cases can require additional behaviour.

---

## Stage 3: Prompt version management

### Files

- `prompts/refund_prompt_v1.txt`
- `prompts/refund_prompt_v2.txt`

**Purpose:** Store prompts separately from Python code.

This allows different prompt versions to be evaluated without changing the execution engine.

The experiment configuration explicitly selects prompt versions.

Important design decision:

Prompts are stored as text templates rather than hardcoded Python strings.

---

## Stage 4: Prompt rendering

### File: `prompt_engine/prompt_renderer.py`

Important function:

`render_prompt(prompt_id, policy, query)`

Responsibilities:

1. Locate the selected prompt template.
2. Validate the prompt identifier.
3. Read the prompt file.
4. Convert the policy dictionary into YAML text.
5. Check that required placeholders exist.
6. Replace `{policy}` and `{query}`.
7. Return the completed prompt.

### Why use `.replace()` instead of `.format()`?

The inserted policy and customer query might contain curly braces.

Using `.format()` could accidentally interpret those braces as formatting placeholders.

Using explicit replacement avoids that problem.

### Why validate the prompt identifier?

It helps prevent invalid identifiers and path traversal attempts when constructing the prompt file path.

---

## Stage 5: Mock model execution

### File: `prompt_engine/mock_model_client.py`

Important function:

`get_mock_response(test_case_id, prompt_id)`

Responsibilities:

1. Load predefined response fixtures.
2. Find the requested test case.
3. Find the requested prompt version.
4. Return its predefined response.
5. Raise an explicit error if the response is missing.

### File: `examples/mock_responses.yaml`

Contains predefined responses for each test case and prompt version.

Why use mock responses?

It allows us to test the execution pipeline without depending on a real LLM API, network availability, API cost, or unpredictable model output.

### Important implementation detail

The experiment runner renders the prompt, but the current mock model client does not consume the rendered prompt.

Instead, it retrieves a predefined response using the test-case ID and prompt ID.

Therefore:

- Prompt rendering is implemented and tested.
- Mock response retrieval is implemented and tested.
- The current implementation does not send rendered prompts to a real model.
- Changing prompt text alone does not automatically generate a different mock response.

This is an intentional limitation of the current deterministic prototype.

A real model client that accepts the rendered prompt is a future extension.

---

## Stage 6: Mock evaluation

### File: `prompt_engine/mock_evaluator.py`

Important function:

`evaluate_response(...)`

Inputs include:

- Test-case ID.
- Prompt ID.
- Scenario expectations.
- Additional expectations.
- Global rulebook.
- Scenario rulebook.

Responsibilities:

1. Load predefined judgments.
2. Find the judgment for the requested case and prompt.
3. Validate passed and failed expectations.
4. Combine scenario-level and additional expectations.
5. Ensure every expectation has exactly one judgment.
6. Attach rule IDs and severity.
7. Calculate the score.
8. Return structured evaluation results.

### Scoring formula

Score is calculated as:

`(Passed expectations / Total expectations) × 100`

Every expectation has equal weight.

Example:

If 4 expectations exist and 3 pass:

`(3 / 4) × 100 = 75`

The score is 75 out of 100.

### Important implementation detail

The evaluator uses predefined judgment fixtures from `examples/mock_judgments.yaml`.

It does not inspect response text to independently determine whether an expectation passed.

The current evaluator also does not semantically enforce global rule descriptions against the response.

A real LLM judge is a future implementation stage.

---

## Stage 7: Experiment execution

### File: `prompt_engine/experiment_runner.py`

This is the orchestration module.

Its responsibility is to coordinate the other components.

Workflow:

1. Load experiment configuration.
2. Load the test suite.
3. Load the selected policy.
4. Load judgment rulebooks.
5. Prepare test cases.
6. Iterate through scenarios.
7. Iterate through test cases.
8. Iterate through prompt versions.
9. Render each prompt.
10. Retrieve its mock response.
11. Evaluate the response.
12. Record execution and evaluation status.
13. Return all results.

### Important engineering decision: Query-by-query execution

For each test case, all selected prompt versions are executed before moving to the next test case.

This makes it easier to compare different prompt versions on the same input.

### Error handling

Execution failures and evaluation failures are recorded separately.

A failed execution is not treated as a behavioural failure.

The engine can continue processing other prompt and test-case combinations.

---

## Stage 8: Prompt comparison

### File: `prompt_engine/prompt_comparator.py`

Purpose:

Compare prompt versions using their evaluation scores.

Important decisions:

- The first prompt ID in the experiment is the baseline.
- Other prompt versions are compared against that baseline.
- Test cases are compared individually.
- Overall scores use an arithmetic mean.
- Failed or unevaluated cases are excluded from score comparisons and reported.

### Percentage-point difference

`Comparison score - Baseline score`

Example:

Baseline = 60

New prompt = 80

Difference = +20 percentage points.

### Relative percentage change

`(Difference / Baseline score) × 100`

For the example:

`(20 / 60) × 100 = 33.33%`

If the baseline score is zero, relative change is undefined and represented as `None`.

### Why calculate both?

Percentage-point difference measures the direct score change.

Relative percentage change measures the size of that change compared with the baseline.

They answer different questions.

---

## Stage 9: Regression analysis

### File: `prompt_engine/regression_analyzer.py`

Purpose:

Determine whether a prompt change is a meaningful improvement or regression.

Important functions:

- `load_regression_config()`
- `classify_change()`
- `analyze_comparison()`

### Configuration

`config/regression_config.yaml`

Initial threshold:

5 percentage points.

Classification:

| Difference | Classification |
|---|---|
| Greater than +5 | Improvement |
| Less than -5 | Regression |
| Between -5 and +5, inclusive | No significant change |

The threshold is applied to individual cases and the overall average.

Execution and evaluation failures are handled separately rather than being misclassified as behavioural regressions.

---

## Stage 10: Failure analysis

### File: `prompt_engine/failure_analyzer.py`

Purpose:

Identify recurring behavioural failures.

The initial implementation uses exact expectation-text matching.

It:

1. Examines successfully evaluated results.
2. Groups failures by prompt version.
3. Groups them by failed expectation.
4. Counts distinct affected test cases.
5. Reports test-case IDs.

Why begin with exact matching?

It provides deterministic and understandable failure grouping.

Semantic grouping using an AI model can be introduced later.

---

## Stage 11: Judgment rulebooks

### File: `prompt_engine/judgment_rulebook_loader.py`

Purpose:

Load and validate evaluation rules.

### Rulebook structure

There are two categories:

**Global rules**

Apply across all scenarios.

Location:

`judgment_rules/global/global_rules_v1.yaml`

**Scenario-specific rules**

Provide additional requirements for a particular scenario.

Location:

`judgment_rules/scenarios/refund/refund_rules_v1.yaml`

### Important engineering decisions

1. Global and scenario-specific rules are independently versioned.
2. Existing versions are not overwritten.
3. Global rules apply conceptually across scenarios.
4. Scenario-specific rules can add stricter domain requirements.
5. Scenario rules cannot override global rules.
6. Severity belongs to the rulebook, not the test dataset.

### Severity levels

- Critical
- High
- Normal

The current mock evaluator associates scenario rules with expectations and records global rule IDs.

It does not yet enforce global rule descriptions against response content.

---

## Stage 12: Judge calibration

### File: `prompt_engine/judge_calibrator.py`

Purpose:

Check whether the evaluation judge agrees with trusted reference judgments.

### Dataset

`examples/judge_calibration.yaml`

The calibration dataset is separate from the main refund evaluation dataset.

### Calibration metrics

**Agreement rate**

`(Agreements / Total calibration cases) × 100`

**False pass**

A false pass occurs when:

- Reference judgment = fail
- Judge judgment = pass

A critical false pass is especially dangerous because the judge may incorrectly approve a critical violation.

### Configured criteria

- Minimum agreement rate: 90%.
- Allowed critical false passes: 0.

### Current fixture result

- Total cases: 10
- Agreements: 9
- Disagreements: 1
- Agreement rate: 90%
- Critical false passes: 0
- Calibration status: Passed

Important limitation:

These figures validate the mock calibration pipeline only. They do not prove the reliability of a real AI judge.

---

## Stage 13: Evidence-Based Release Gate

### File: `prompt_engine/release_gate.py`

This is the final decision-making module.

Important functions:

- `load_release_gate_config()`
- `evaluate_release()`

The release gate receives:

- Candidate prompt ID.
- Experiment results.
- Regression reports.
- Calibration report.

### Severity-aware decision rules

**Critical failures**

Block release.

**High-severity failures**

Block release.

**Individual significant regressions**

Block release, even when the overall average improves.

**Normal failures**

Can be tolerated within the configured threshold.

**Calibration failure or missing calibration**

Cannot approve the prompt.

**Incomplete execution or evaluation evidence**

Cannot approve the prompt.

### Normal failure rate

`(Failed normal expectations / Total evaluated normal expectations) × 100`

Configured maximum:

20%.

### Decision precedence

1. Critical or high-severity failures, or individual regressions → BLOCK.
2. Missing or failed calibration → INSUFFICIENT EVIDENCE.
3. Execution/evaluation failures or excluded cases → INSUFFICIENT EVIDENCE.
4. Normal failure rate greater than 20% → BLOCK.
5. Otherwise → APPROVE.

This precedence ensures that confirmed serious problems are not hidden by incomplete evidence.

---

## Stage 14: Command-line interface

### Files

- `prompt_engine/cli.py`
- `prompt_engine/__main__.py`
- `tests/test_cli.py`

Purpose:

Provide a command-line entry point for running experiments without manually invoking Python functions.

### File: `prompt_engine/cli.py`

Important functions:

- `display_report(results)`
- `main()`

Responsibilities:

1. Define command-line arguments using `argparse`.
2. Accept an experiment configuration path.
3. Invoke the experiment runner.
4. Display detailed experiment results.
5. Report individual test-case evaluation outcomes.
6. Display passed and failed expectation counts.
7. Handle invalid experiment paths and execution errors.
8. Return an appropriate process exit code.

### File: `prompt_engine/__main__.py`

This file connects package execution to the CLI.

It imports `main()` from `prompt_engine.cli` and invokes it through `SystemExit`.

This makes the package executable using Python's `-m` option.

### Running an experiment

```bash
python -m prompt_engine run examples/refund_experiment.yaml
```

### Displaying CLI help

```bash
python -m prompt_engine --help
```

### Exit codes

| Exit code | Meaning |
|---|---|
| 0 | Experiment execution completed without recorded execution/evaluation errors or expectation failures. |
| 1 | Execution errors, evaluation errors, or failed expectations occurred. |

A nonzero exit code allows automated systems and CI pipelines to detect an unsuccessful experiment.

### CLI tests

`tests/test_cli.py` verifies:

- Successful execution.
- Nonzero exit code when expectations fail.
- Handling of an invalid experiment configuration path.

The CLI currently runs and reports experiments. The release gate remains a separate decision-making component.

---

# 5. End-to-End Workflow

The complete system works as follows:

1. An experiment selects a dataset, policy version, prompt versions, and rulebook versions.
2. Configuration loaders validate the supplied files.
3. The test preparer organizes test cases.
4. The prompt renderer creates a complete prompt for each query.
5. The mock model client retrieves the corresponding predefined response using the test-case ID and prompt ID.
6. The evaluator retrieves predefined judgments and produces expectation-level results and scores.
7. The comparator calculates prompt-version differences.
8. The regression analyzer identifies meaningful changes.
9. The failure analyzer identifies recurring failures.
10. The calibrator independently checks judge agreement with reference judgments.
11. The release gate combines experiment evidence and calibration evidence to produce a decision.

The CLI provides a convenient way to execute the experiment pipeline and inspect its results.

---

# 6. Important Engineering Decisions

| Decision | Reason |
|---|---|
| Separate Python modules | Clear responsibilities and easier testing |
| YAML configuration | Experiments can change without changing Python code |
| Versioned prompts | Historical prompt comparisons remain reproducible |
| Versioned policies | Experiments remain linked to the policy used |
| Separate calibration dataset | Avoids using ordinary evaluation cases as calibration evidence |
| Mock model client | Enables deterministic testing without API costs |
| Mock evaluator | Enables pipeline development before integrating a real judge |
| Equal expectation weights | Simple, transparent initial scoring |
| First prompt as baseline | Avoids hardcoding a particular prompt version |
| Separate execution and evaluation statuses | Prevents technical failures from becoming behavioural failures |
| Severity-aware release gate | Prevents serious violations from being hidden by averages |
| Explicit release decisions | Makes approval evidence-based and auditable |
| Independent CLI entry point | Allows experiments to run from the terminal without changing the engine's core logic |

---

# 7. Testing Strategy

The project uses pytest.

Tests are organized around individual modules.

Test files include:

- `test_cli.py`
- `test_config_loader.py`
- `test_case_preparer.py`
- `test_prompt_renderer.py`
- `test_mock_model_client.py`
- `test_mock_evaluator.py`
- `test_prompt_comparator.py`
- `test_regression_analyzer.py`
- `test_failure_analyzer.py`
- `test_judgment_rulebook_loader.py`
- `test_release_gate.py`

### Why test modules independently?

If a failure occurs, isolated tests help identify the responsible component.

For example:

- A missing YAML file is a configuration problem.
- An invalid placeholder is a rendering problem.
- A missing fixture is an execution problem.
- An incorrect score is an evaluation problem.
- An incorrect decision is a release-gate problem.
- An incorrect CLI exit code is a command-line interface problem.

### Latest verified test result

**58 tests passed.**

To run the complete test suite:

```bash
python -m pytest -v
```

The `python -m pytest` form runs pytest through the active Python interpreter in the Codespace.

---

# 8. Git and GitHub Workflow

Git tracks changes in the local repository.

GitHub hosts the remote repository.

### Check current changes

```bash
git status
```

### Stage changes

```bash
git add -A
```

Staging means selecting changes for the next commit.

### Review staged changes

```bash
git diff --cached --stat
git diff --cached --check
```

### Run tests

```bash
python -m pytest -v
```

### Commit changes

```bash
git commit -m "Describe the changes"
```

A commit is a saved snapshot in Git history.

### Push changes

```bash
git push origin main
```

This sends committed changes from the local main branch to GitHub.

### Verify synchronization

```bash
git status
```

A clean working tree and an up-to-date branch indicate that there are no uncommitted changes and the local branch matches its remote tracking branch.

---

# 9. Important Git Concepts

**Repository:** The project tracked by Git.

**Working tree:** The files currently present in the project.

**Staging area:** The selected changes waiting to be committed.

**Commit:** A saved snapshot of staged changes.

**Branch:** An independent line of development.

**Remote:** A repository hosted elsewhere, such as GitHub.

**Push:** Sending local commits to the remote repository.

**Pull:** Retrieving and integrating remote changes.

**`.gitignore`:** Specifies files that Git should ignore.

The project's `.gitignore` excludes Python cache files, test cache, virtual environments, environment secrets, and editor-specific files.

---

# 10. Current Limitations

The current implementation is a working evaluation-pipeline prototype, not yet a production LLM evaluation service.

Important limitations:

1. Model responses are predefined mock fixtures.
2. Evaluation judgments are predefined fixtures.
3. The evaluator does not semantically inspect response text.
4. Global rule descriptions are not yet enforced against responses.
5. Judge calibration currently validates mock judgments rather than a real LLM judge.
6. The mock model client does not consume the rendered prompt.
7. Retry logic and real model API integration remain future work.
8. Failure grouping currently uses exact text matching.
9. Persistent experiment storage and a production interface are not yet implemented.

These limitations should be stated honestly when presenting the project.

---

# 11. Potential Future Improvements

A sensible extension sequence is:

1. Integrate a real LLM model client that consumes rendered prompts.
2. Implement a real LLM-as-a-Judge evaluator.
3. Enforce global and scenario-specific rules semantically.
4. Add retries and robust API error handling.
5. Add judge calibration using trusted human-labeled examples.
6. Add semantic failure clustering.
7. Store experiment history in a database.
8. Build experiment and release-decision APIs.
9. Add dashboards and audit history.
10. Add CI integration for automated prompt release checks.

---

# 12. Interview Explanation

## Short project explanation

"I built a Prompt Reliability Intelligence Engine to evaluate different versions of LLM prompts and determine whether a new prompt is safe to release.

The system executes selected prompt versions against a structured test suite, evaluates expected behaviours, compares scores, identifies regressions, analyzes recurring failures, and checks judge calibration.

Its main feature is an evidence-based release gate. It considers severity, individual regressions, normal failure thresholds, and evaluation reliability before returning APPROVE, BLOCK, or INSUFFICIENT EVIDENCE.

I designed the system as modular Python components so that configuration loading, prompt rendering, execution, evaluation, comparison, regression analysis, calibration, and release governance have separate responsibilities.

The current implementation uses deterministic mock fixtures to validate the pipeline. Real model and judge integration are planned extensions."

## Questions to prepare

1. Why is average prompt score insufficient for release decisions?
2. What is the difference between a scenario and a test case?
3. Why are scenario-level and additional expectations separate?
4. Why did you use mock responses?
5. How is the evaluation score calculated?
6. What is the difference between percentage-point difference and relative percentage change?
7. Why can an overall improvement still result in BLOCK?
8. What is judge calibration?
9. What is a false pass?
10. Why are global and scenario-specific rulebooks separate?
11. Why are execution failures different from evaluation failures?
12. How would you integrate a real LLM judge?
13. How would you make the system production-ready?
14. Why does the mock model client not consume the rendered prompt?
15. How does the CLI communicate experiment failures to automated systems?

---

# 13. Final Project Summary

The Prompt Reliability Intelligence Engine brings together:

- Structured prompt experiments.
- Versioned prompt and policy management.
- Test-case preparation.
- Prompt rendering.
- Mock model execution.
- Expectation-level evaluation.
- Prompt comparison.
- Regression detection.
- Failure intelligence.
- Versioned judgment rulebooks.
- Judge calibration.
- Severity-aware release governance.
- Command-line experiment execution.

The core engineering idea is that **a prompt should not be approved simply because its average score improves. It should be approved only when the available evidence supports its reliability.**