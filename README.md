# List comprehensions

Python list comprehension exercises, one function per exercise, with tests.

[![CI](https://github.com/Miguel-Pinto99/list-comprehensions/actions/workflows/ci.yml/badge.svg)](https://github.com/Miguel-Pinto99/list-comprehensions/actions/workflows/ci.yml) [![CodeQL](https://github.com/Miguel-Pinto99/list-comprehensions/actions/workflows/codeql.yml/badge.svg)](https://github.com/Miguel-Pinto99/list-comprehensions/actions/workflows/codeql.yml) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue?style=flat) ![uv](https://img.shields.io/badge/uv-managed-de5fe9?style=flat) ![Ruff](https://img.shields.io/badge/lint-Ruff-d7ff64?style=flat)

## ✨ Features
- Basic exercises (filter, replace, dictionary, nested lists) and a second set with harder conditions
- Each script prints every exercise and its result

## 🚀 Run
You need Git and Python 3.10 or later. The scripts use no extra packages. On macOS or Linux, type `python3` if `python` is not found.

```bash
git clone https://github.com/Miguel-Pinto99/list-comprehensions.git
cd list-comprehensions
python basic_list_comprehensions.py
python exercise1_list_comprehensions.py
```

## 🛠️ Development
These commands need [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
uv sync                              # install
uv run pytest --cov                  # tests and coverage
uv run ruff check .                  # lint
uv run ruff format --check .         # formatting
uv run mypy .                        # type check
uv run pre-commit install            # run the checks on each commit
```

## ⚙️ CI/CD
| Workflow | What it does |
|---|---|
| CI | Lint, types, tests with a coverage summary on Python 3.10 and 3.14, dependency audit |
| CodeQL | Security analysis on pushes to `master`, pull requests and weekly |
| Release | On a `v*` tag, runs CI and then creates a GitHub Release |
