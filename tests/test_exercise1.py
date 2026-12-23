import exercise1_list_comprehensions as exercise1

FRUITS = ["apple", "banana", "cherry", "kiwi", "mango"]


def test_without_a_and_e_at_the_same_time():
    assert exercise1.fruits_without_both_a_and_e(FRUITS) == ["banana", "cherry", "kiwi", "mango"]


def test_even_squares():
    assert exercise1.square_evens_ending_in_4_or_8([3, 4, 6, 8]) == [16, 0, 64]


def test_digit_exercises():
    assert exercise1.double_even_digits(1234) == 48
    assert exercise1.add_next_even_digit(1234) == 64


def test_number_without_even_digits():
    assert exercise1.double_even_digits(135) == 0
    assert exercise1.add_next_even_digit(135) == 0


def test_script_prints_every_exercise(capsys):
    exercise1.main()
    assert len(capsys.readouterr().out.splitlines()) == 10
