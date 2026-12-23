# List comprehensions

A browser game for practising Python list comprehensions, plus the exercise scripts it grew from.

[![CI](https://github.com/dr-pintas/list-comprehensions-game/actions/workflows/ci.yml/badge.svg)](https://github.com/dr-pintas/list-comprehensions-game/actions/workflows/ci.yml) [![CodeQL](https://github.com/dr-pintas/list-comprehensions-game/actions/workflows/codeql.yml/badge.svg)](https://github.com/dr-pintas/list-comprehensions-game/actions/workflows/codeql.yml) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue?style=flat) ![uv](https://img.shields.io/badge/uv-managed-de5fe9?style=flat) ![Ruff](https://img.shields.io/badge/lint-Ruff-d7ff64?style=flat)

![The game after a correct answer: challenge on the left, code editor and result on the right](docs/screenshot.png)

## 🎮 How to play
Each challenge shows some input data and the output you have to produce. Type one comprehension and run it with the button or Ctrl+Enter (Cmd+Enter on a Mac).

- 20 challenges in 4 levels. All are list comprehensions except one dictionary comprehension
- Real Python runs in the page through [Pyodide](https://pyodide.org)
- Your answer is tried on several inputs, so typing the expected output does not work
- A challenge is worth 10 to 40 points, depending on the level. Each hint costs a quarter of that
- Solving in a row adds a bonus. A wrong answer or a shown solution ends the streak
- Code that runs for more than 5 seconds is stopped
- Progress is saved in the browser. The Reset button deletes it

## 🚀 Run locally
You need Git, Python 3.10 or later, a current browser and an internet connection (the page downloads Pyodide from a CDN). On macOS or Linux, type `python3` if `python` is not found.

```bash
git clone https://github.com/dr-pintas/list-comprehensions-game.git
cd list-comprehensions-game
python -m http.server -d game 8000     # then open http://localhost:8000
```

The exercise scripts need no browser and no extra packages:

```bash
python exercises/basic.py
python exercises/advanced.py
```

## 🧩 How it works
```mermaid
flowchart LR
    data[challenges.json] --> checker[checker.py]
    page[Page<br/>app.js] <--> worker[Web Worker<br/>Pyodide]
    worker --> checker
    tests[pytest] --> checker
```

The page and the tests use the same challenges and the same checker.

## ➕ Add a challenge
Add an entry to [`game/challenges.json`](game/challenges.json), in level order:

```json
{
  "id": "double",
  "level": 1,
  "kind": "list",
  "title": "Double",
  "prompt": "Double every number.",
  "cases": [{"numbers": "[1, 2, 3]"}, {"numbers": "range(5)"}, {"numbers": "[-4, 0]"}],
  "solution": "[number * 2 for number in numbers]",
  "hints": ["Change the value before 'for'.", "number * 2"]
}
```

- `kind` is `list` or `dict`
- `cases` needs at least 3 inputs, each value written as a Python expression. The player sees the first one
- The expected output is calculated from `solution`
- `hints` takes exactly 2 texts

Then run `uv run pytest`.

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

The browser tests play the real page and need network access:

```bash
uv run --group browser playwright install chromium
uv run --group browser pytest -m browser
```

## ⚙️ CI/CD
| Workflow | What it does |
|---|---|
| CI | Lint, types and tests on Python 3.10 and 3.14, browser tests, dependency audit |
| CodeQL | Security analysis on pushes to `master`, pull requests and weekly |
| Pages | Runs CI and publishes `game/` to GitHub Pages. Switched off unless the repository variable `PAGES_ENABLED` is `true` |
| Release | On a `v*` tag, runs CI and then creates a GitHub Release |
