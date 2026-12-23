"""Answer checker for the game, used both by the page (through Pyodide) and by pytest."""

import ast
import json
from pathlib import Path
from typing import Any

CHALLENGES = Path(__file__).with_name("challenges.json")
MAX_REPR = 600
KINDS = {"list": (ast.ListComp, "[... for ... in ...]"), "dict": (ast.DictComp, "{...: ... for ... in ...}")}


def load(path: Path = CHALLENGES) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def find(challenge_id: str) -> dict[str, Any]:
    return next(c for c in load()["challenges"] if c["id"] == challenge_id)


def build_inputs(case: dict[str, str]) -> dict[str, Any]:
    # Inputs are Python expressions, so range() and tuples work, and each run gets fresh objects
    return {name: eval(expression) for name, expression in case.items()}


def show_inputs(case: dict[str, str]) -> str:
    return "\n".join(f"{name} = {expression}" for name, expression in case.items())


def show(value: object) -> str:
    text = repr(value)
    return text if len(text) <= MAX_REPR else text[:MAX_REPR] + " ..."


def same(actual: object, expected: object) -> bool:
    """Compare values and types, because Python treats True == 1 and 1.0 == 1."""
    if type(actual) is not type(expected):
        return False
    if isinstance(expected, (list, tuple)):
        assert isinstance(actual, (list, tuple))
        return len(actual) == len(expected) and all(map(same, actual, expected))
    if isinstance(expected, dict):
        assert isinstance(actual, dict)
        return actual.keys() == expected.keys() and all(same(actual[k], expected[k]) for k in expected)
    return actual == expected


def difference(actual: object, expected: object) -> str:
    if type(actual) is not type(expected):
        return f"Expected a {type(expected).__name__}, got a {type(actual).__name__}."
    if isinstance(expected, list):
        assert isinstance(actual, list)
        if len(actual) != len(expected):
            return f"Expected {len(expected)} items, got {len(actual)}."
        for index, (got, want) in enumerate(zip(actual, expected, strict=True)):
            if not same(got, want):
                return f"First difference at index {index}: expected {show(want)}, got {show(got)}."
    if isinstance(expected, dict):
        assert isinstance(actual, dict)
        if actual.keys() != expected.keys():
            return "The keys are different."
        return "The keys match, but some values are different."
    return "The values are different."


def result(status: str, message: str, **extra: object) -> dict[str, Any]:
    return {"status": status, "message": message, **extra}


def syntax_message(source: str, error: SyntaxError) -> str:
    try:
        ast.parse(source)
    except SyntaxError:
        pass
    else:
        return "Write only the expression, without assignments or other statements."
    lines = source.splitlines() or [""]
    number = min(error.lineno or 1, len(lines))
    caret = " " * max((error.offset or 1) - 1, 0) + "^"
    return f"Syntax error on line {number}: {error.msg}\n{lines[number - 1]}\n{caret}"


def check(challenge: dict[str, Any], source: str) -> dict[str, Any]:
    """Return a status (correct, empty, syntax, rule, error or wrong) and a message for the player."""
    source = source.strip()
    if not source:
        return result("empty", "Type an expression first.")
    try:
        tree = ast.parse(source, mode="eval")
    except SyntaxError as error:
        return result("syntax", syntax_message(source, error))
    except (ValueError, RecursionError, MemoryError):
        return result("syntax", "Python could not read this expression.")

    node_type, shape = KINDS[challenge["kind"]]
    if not isinstance(tree.body, node_type):
        return result("rule", f"The answer has to be a {challenge['kind']} comprehension: {shape}")

    code = compile(tree, "<answer>", "eval")
    for number, case in enumerate(challenge["cases"]):
        expected = eval(challenge["solution"], build_inputs(case))
        where = "" if number == 0 else "Your answer works on the example, but not on another input. "
        context = {"inputs": show_inputs(case), "expected": show(expected)}
        try:
            # The inputs are globals, so that nested scopes inside the comprehension can see them
            actual = eval(code, build_inputs(case))
            matches = same(actual, expected)
        except BaseException as error:  # SystemExit and KeyboardInterrupt are answers too
            return result("error", f"{where}{type(error).__name__}: {error}", **context)
        if not matches:
            message = where + difference(actual, expected)
            return result("wrong", message, actual=show(actual), **context)
    return result(
        "correct", f"Correct on all {len(challenge['cases'])} inputs.", actual=example_output(challenge)
    )


def example_output(challenge: dict[str, Any]) -> str:
    return show(eval(challenge["solution"], build_inputs(challenge["cases"][0])))


def preview(challenge: dict[str, Any]) -> dict[str, str]:
    return {"inputs": show_inputs(challenge["cases"][0]), "expected": example_output(challenge)}


def previews_json() -> str:
    return json.dumps({c["id"]: preview(c) for c in load()["challenges"]})


def check_json(challenge_id: str, source: str) -> str:
    return json.dumps(check(find(challenge_id), source))
