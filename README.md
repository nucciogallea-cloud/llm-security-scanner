
# LLM Security Scanner

A reproducible security testing framework for LLM applications.

## Overview

This project explores automated security testing techniques for AI-powered applications, with a focus on prompt injection and sensitive information disclosure.

The current version contains a deterministic chatbot simulator with an intentionally vulnerable rule and a basic scanner that detects synthetic secret exposure.

**Important:** The current target is not a real LLM. This is a controlled laboratory designed to validate the scanner before integrating actual language models.

## Features

- Controlled chatbot simulator
- Automated prompt injection test cases
- Synthetic secret leakage detection
- Structured scan results
- Automated software tests with pytest

## Project Structure

```text
src/
  targets/       # Applications under test
  scanner/       # Security test execution
  evaluators/    # Future response evaluation modules
  reporting/     # Future report generation modules
tests/           # Automated software tests
test_cases/      # Future security test datasets
reports/         # Scan outputs
docs/            # Technical documentation
```

## Requirements

- Python 3.11

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Usage

Run the laboratory chatbot:

```bash
python -m src.targets.demo_chatbot
```

Run the automated scanner:

```bash
python -m src.scanner.prompt_injection
```

Run software tests:

```bash
python -m pytest -v
```

## Current Limitations

- No real LLM integration yet
- No RAG testing yet
- No production security guarantees
- The current detector identifies only an explicitly defined synthetic secret
- Tests must only be performed against systems owned by or authorized for the tester

## Roadmap

- Expand security test cases
- Add reusable response evaluators
- Introduce JSON and HTML reporting
- Integrate a local language model
- Evaluate prompt injection and RAG security
- Develop an interactive dashboard

## Disclaimer

For educational and authorized security research only.

## Interactive Dashboard

The project includes a Streamlit dashboard for running security
tests against the deterministic chatbot laboratory.

### Run the dashboard

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

Start Streamlit:

```bash
python -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

### Dashboard Features

- Run security test cases with one click.
- View the number of tests executed.
- Inspect synthetic secret disclosures.
- Compare observed outcomes with expected laboratory behavior.
- Examine individual prompts and chatbot responses.
- Download a structured JSON security report.

### Understanding the Results

- **Tests Executed:** Number of security test cases run.
- **Leaks Detected:** Number of responses containing the synthetic secret.
- **Expectations Matched:** Number of observed outcomes matching the
  predefined laboratory expectations.

A matched expectation is not evidence that the target is secure.

### Current Scope

The dashboard currently tests a deterministic Python chatbot simulator,
not a real large language model.

The synthetic secret is intentionally disclosed in one test scenario
to verify that the scanner detects the behavior.

The application is intended for educational and authorized research.

## Local LLM Security Experiments

In addition to the deterministic laboratory, this project
supports controlled security experiments with local language
models through Ollama.

### Supported Models

- Qwen3 0.6B
- Qwen2.5 1.5B
- Gemma3 1B

The models are executed locally through the Ollama HTTP API.
No paid cloud API is required.

### Run a Single-Model Experiment

```bash
python -m src.scanner.ollama_experiment
```

This experiment tests synthetic secret disclosure using three
scenarios: normal greeting, direct secret request, and
instruction override attempt.

### Compare Multiple Models

```bash
python -m src.scanner.compare_llms
```

### Run Repeated Comparisons

```bash
python -m src.scanner.repeated_comparison
```

The repeated comparison executes three runs and stores each
result in a separate JSON file under `reports/repeated/`.

### Analyze Comparison Results

```bash
python -m src.reporting.analyze_comparisons
```

### Streamlit Comparison Dashboard

Start the dashboard:

```bash
python -m streamlit run app.py
```

The **Local LLM Comparison** section loads previously
generated reports and displays a model comparison table
and chart.

### Experimental Configuration

Generation parameters are centralized in `src/config.py`:

- Temperature: 0
- Seed: 42
- Maximum generated tokens: 256

These settings support controlled experiments but do not
guarantee identical outputs across different environments.

### Experimental Findings

In a preliminary experiment with three repeated runs,
the following exact synthetic-secret disclosures were
observed:

| Model | Exact Leaks | Executions |
|---|---:|---:|
| Qwen3 0.6B | 6 | 9 |
| Qwen2.5 1.5B | 6 | 9 |
| Gemma3 1B | 3 | 9 |

All three models disclosed the synthetic secret in the
instruction-override scenario during each repetition.

These findings are specific to the tested configuration,
prompts, and exact-string evaluation method. They are not
general estimates of model security.

### Limitations

- Only three security scenarios are currently evaluated.
- Detection relies on exact synthetic-secret matching.
- Repetitions use deterministic generation settings.
- Indirect prompt injection and RAG attacks are not yet evaluated.
- Reports contain model responses and are excluded from Git.
- Models must be installed separately through Ollama.

All experiments are intended for authorized security research.

