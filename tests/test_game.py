import pytest

from game import checker

DATA = checker.load()
CHALLENGES = DATA["challenges"]
IDS = [challenge["id"] for challenge in CHALLENGES]


def status(challenge_id: str, source: str) -> str:
    return checker.check(checker.find(challenge_id), source)["status"]


def test_challenge_data_is_consistent():
    levels = [level["number"] for level in DATA["levels"]]
    assert len(set(IDS)) == len(IDS)
    assert [c["level"] for c in CHALLENGES] == sorted(c["level"] for c in CHALLENGES)
    assert {c["level"] for c in CHALLENGES} == set(levels)
    for challenge in CHALLENGES:
        assert challenge["kind"] in checker.KINDS
        assert len(challenge["cases"]) >= 3
        assert len(challenge["hints"]) == 2
        assert len({frozenset(case) for case in challenge["cases"]}) == 1


@pytest.mark.parametrize("challenge", CHALLENGES, ids=IDS)
def test_reference_solution_passes(challenge):
    assert checker.check(challenge, challenge["solution"])["status"] == "correct"


@pytest.mark.parametrize("challenge", CHALLENGES, ids=IDS)
def test_wrong_comprehension_fails(challenge):
    wrong = "{0: 0 for _ in [0]}" if challenge["kind"] == "dict" else "[None for _ in [0]]"
    assert checker.check(challenge, wrong)["status"] == "wrong"


@pytest.mark.parametrize("challenge", CHALLENGES, ids=IDS)
def test_typing_the_expected_output_fails(challenge):
    assert checker.check(challenge, checker.example_output(challenge))["status"] == "rule"


@pytest.mark.parametrize("challenge", CHALLENGES, ids=IDS)
def test_copying_the_expected_output_into_a_comprehension_fails(challenge):
    expected = checker.example_output(challenge)
    if challenge["kind"] == "dict":
        answer = f"{{key: value for key, value in {expected}.items()}}"
    else:
        answer = f"[x for x in {expected}]"
    assert checker.check(challenge, answer)["status"] == "wrong"


@pytest.mark.parametrize(
    "source",
    [
        "list(fruits)",
        "fruits",
        "fruits[:]",
        "list(x for x in fruits)",
        "(x for x in fruits)",
        "{x for x in fruits}",
    ],
)
def test_other_expressions_are_rejected(source):
    assert status("all-fruits", source) == "rule"


def test_syntax_error_shows_the_line_and_a_caret():
    outcome = checker.check(checker.find("all-fruits"), "[x for x fruits]")
    assert outcome["status"] == "syntax"
    assert "line 1" in outcome["message"]
    assert "[x for x fruits]\n" in outcome["message"]
    assert outcome["message"].endswith("^")


def test_statements_are_explained():
    outcome = checker.check(checker.find("all-fruits"), "result = [x for x in fruits]")
    assert outcome["status"] == "syntax"
    assert "only the expression" in outcome["message"]


@pytest.mark.parametrize("source", ["", "   \n "])
def test_empty_answer(source):
    assert status("all-fruits", source) == "empty"


def test_python_errors_are_reported():
    outcome = checker.check(checker.find("all-fruits"), "[x for x in fruit]")
    assert outcome["status"] == "error"
    assert "NameError" in outcome["message"]


def test_exiting_is_an_error_and_not_a_crash():
    assert status("all-fruits", "[exit() for x in fruits]") == "error"


def test_wrong_answer_shows_expected_and_actual():
    outcome = checker.check(checker.find("below-five"), "[x for x in numbers if x <= 5]")
    assert outcome["status"] == "wrong"
    assert outcome["expected"] == "[0, 1, 2, 3, 4]"
    assert outcome["actual"] == "[0, 1, 2, 3, 4, 5]"
    assert "Expected 5 items, got 6." in outcome["message"]


def test_answer_that_only_fits_the_example_fails():
    outcome = checker.check(checker.find("no-apple"), "[f for f in ['banana', 'cherry', 'kiwi', 'mango']]")
    assert outcome["status"] == "wrong"
    assert "another input" in outcome["message"]


def test_types_must_match():
    outcome = checker.check(
        checker.find("apple-or-banana"), "[int(f in ('apple', 'banana')) for f in fruits]"
    )
    assert outcome["status"] == "wrong"
    assert "expected True, got 1" in outcome["message"]


def test_nested_scopes_can_read_the_inputs():
    assert (
        status("transpose", "[[matrix[r][c] for r in range(len(matrix))] for c in range(len(matrix[0]))]")
        == "correct"
    )


def test_long_output_is_shortened():
    outcome = checker.check(checker.find("all-fruits"), "[x for x in range(10**4)]")
    assert len(outcome["actual"]) < checker.MAX_REPR + 10


def test_json_interface_used_by_the_page():
    assert '"status": "correct"' in checker.check_json("all-fruits", "[f for f in fruits]")
    assert all(identifier in checker.previews_json() for identifier in IDS)
