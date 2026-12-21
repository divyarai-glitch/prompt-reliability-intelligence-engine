# Prompt Reliability Intelligence Engine

An evaluation and release-governance platform for testing prompt reliability, detecting behavioural regressions, analyzing failures, and making evidence-based release decisions.

## Overview

Prompt changes can improve overall performance while introducing serious failures in individual scenarios.

The Prompt Reliability Intelligence Engine addresses this problem by evaluating multiple prompt versions against structured test cases and applying configurable release criteria.

Instead of relying only on average scores, the platform considers individual regressions, failure severity, incomplete evidence, and evaluator calibration before recommending a release decision.

## Key Features

- **Prompt Version Evaluation:** Execute multiple prompt versions against a shared evaluation dataset.
- **Policy Versioning:** Evaluate prompts against explicitly selected policy versions.
- **Behavioural Scoring:** Score responses based on expected behaviours.
- **Prompt Comparison:** Compare baseline and candidate prompt performance.
- **Regression Detection:** Identify significant individual and overall performance changes.
- **Failure Intelligence:** Identify recurring failed expectations.
- **Judgment Rulebooks:** Apply global and scenario-specific evaluation rules with severity levels.
- **Judge Calibration:** Compare evaluator judgments against trusted reference judgments.
- **Evidence-Based Release Gate:** Generate APPROVE, BLOCK, or INSUFFICIENT EVIDENCE decisions.

## Architecture

```text
Experiment Configuration
        |
        v
Configuration & Dataset Loading
        |
        v
Test Case Preparation
        |
        v
Prompt Rendering
        |
        v
Model Execution
        |
        v
Response Evaluation
        |
        v
Prompt Comparison
        |
        v
Regression & Failure Analysis
        |
        +----------------------+
        |                      |
        v                      v
Judge Calibration       Severity Analysis
        |                      |
        +----------+-----------+
                   |
                   v
          Evidence-Based
             Release Gate
                   |
                   v
       APPROVE / BLOCK /
       INSUFFICIENT EVIDENCE
```

## Release Governance

The release gate evaluates several dimensions before making a decision.

| Condition | Decision |
|---|---|
| Critical expectation failure | BLOCK |
| High-severity expectation failure | BLOCK |
| Significant individual regression | BLOCK |
| Normal failure rate above configured threshold | BLOCK |
| Missing or unreliable evidence | INSUFFICIENT EVIDENCE |
| Calibration has not passed | INSUFFICIENT EVIDENCE |
| All configured criteria satisfied | APPROVE |

The current normal failure threshold is 20%.

## Judge Calibration

The calibration component compares evaluator judgments with reference judgments.

Current configured criteria:

- Minimum agreement rate: 90%.
- Allowed critical false passes: 0.
- Critical false pass: Reference judgment is `fail`, while evaluator judgment is `pass`.

Calibration is mandatory for an APPROVE decision.

## Technology Stack

- Python
- PyYAML
- pytest
- YAML-based experiment and evaluation configuration

## Project Structure

```text
prompt-reliability-intelligence-engine/
|
├── prompt_engine/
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
|
├── examples/
├── policies/
├── prompts/
├── config/
├── judgment_rules/
├── tests/
├── docs/
├── requirements.txt
└── README.md
```

## Running the Project

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the complete test suite:

```bash
python -m pytest -v
```

The current test suite contains 55 passing tests.

## Current Implementation Status

This project currently uses mock model responses and predefined mock evaluator judgments to validate the evaluation and release-governance pipeline.

Judge calibration also uses predefined fixture judgments rather than a live AI evaluator.

A production integration with real LLM providers and an independently validated AI Judge is future work.

## Project Objective

Build a reliable engineering system that helps teams understand not only whether a prompt performs better, but whether the available evidence is trustworthy enough to release it.
