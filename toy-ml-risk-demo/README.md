# Toy ML Risk Demo

A minimal machine learning project that demonstrates the **Decision Action** in a GitHub workflow.

## Overview

This is a toy ML example with:

- Simple linear regression model trained on sample data.
- Unit tests.
- Deterministic decision checking via the Decision Action.

The CI/CD pipeline runs tests, then evaluates risk using a decision policy before allowing deployment.

## Project Structure

```
toy-ml-risk-demo/
  src/
    model.py          — Model implementation
    train.py          — Training script
  data/
    sample.csv        — Sample dataset
  tests/
    test_model.py     — Unit tests
  .github/
    workflows/
      ci.yml          — GitHub Actions workflow with Decision Action
  requirements.txt    — Dependencies
  README.md           — This file
```

## Running Locally

### Install dependencies

```bash
pip install -r requirements.txt
```

### Train the model

```bash
python src/train.py
```

### Run tests

```bash
python -m pytest tests/
```

## GitHub Workflow

The `.github/workflows/ci.yml` workflow:

1. Checks out the repository.
2. Installs dependencies.
3. Runs tests.
4. Installs `pyyaml`.
5. Runs the Decision Action with `examples/release-risk.yml`.

If the decision is blocked in `check` mode, the workflow fails and prevents merging.

### Decision Logic

The example decision file checks:

- **Sources**: `src/**`, `tests/**`, `*.md`
- **Risk Policy**: Files in migrations, auth, billing, infra, or with secrets are high-risk.

For this toy project, typical PRs should get `low` or `mid` risk (safe to proceed).

## Sample Data

The `data/sample.csv` includes synthetic numeric features and targets for a simple regression task.

## Limitations

- The model is intentionally simple (linear regression).
- The data is synthetic.
- This is a demonstration; not meant for production.
