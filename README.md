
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
