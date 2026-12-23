import basic_list_comprehensions as basic

FRUITS = ["apple", "banana", "cherry", "kiwi", "mango"]


def test_filter_and_replace():
    assert basic.fruits_with_a(FRUITS) == ["apple", "banana", "mango"]
    assert basic.replace_banana_with_orange(FRUITS)[1] == "orange"


def test_square_includes_25():
    assert basic.square_up_to_25(range(10)) == [0, 1, 4, 9, 16, 25, 6, 7, 8, 9]


def test_consonants_skip_spaces():
    assert basic.consonants_only("a to b!") == ["t", "b"]


def test_numbers_are_paired_with_fruits():
    assert basic.pair_numbers_with_fruits([1, 2], FRUITS) == [(1, "apple"), (2, "banana")]


def test_matrix_exercises():
    matrix = [[1, 2], [3, 4]]
    assert basic.transpose(matrix) == [[1, 3], [2, 4]]
    assert basic.reverse_matrix(matrix) == [[4, 3], [2, 1]]


def test_script_prints_every_exercise(capsys):
    basic.main()
    assert len(capsys.readouterr().out.splitlines()) == 16
