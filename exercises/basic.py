"""Basic list comprehensions, one function per exercise."""


def all_fruits(fruits: list[str]) -> list[str]:
    return [fruit for fruit in fruits]


def fruits_with_a(fruits: list[str]) -> list[str]:
    return [fruit for fruit in fruits if "a" in fruit]


def fruits_except_apple(fruits: list[str]) -> list[str]:
    return [fruit for fruit in fruits if fruit != "apple"]


def numbers_below_five(numbers: range) -> list[int]:
    return [number for number in numbers if number < 5]


def replace_banana_with_orange(fruits: list[str]) -> list[str]:
    return [fruit if fruit != "banana" else "orange" for fruit in fruits]


def hello_for_each_fruit(fruits: list[str]) -> list[str]:
    # _ is the usual name for a value that is not used
    return ["hello" for _ in fruits]


def is_apple_or_banana(fruits: list[str]) -> list[bool]:
    return [fruit in ("apple", "banana") for fruit in fruits]


def square_up_to_25(numbers: range) -> list[int]:
    return [number * number if number * number <= 25 else number for number in numbers]


def vowels_only(sentence: str) -> list[str]:
    return [char for char in sentence if char in "aeiou"]


def vowels_or_placeholder(sentence: str) -> list[str]:
    return [char if char in "aeiou" else "aeiou" for char in sentence]


def is_consonant(letter: str) -> bool:
    # isalpha() is needed because spaces and punctuation are not vowels either
    return letter.isalpha() and letter.lower() not in "aeiou"


def consonants_only(sentence: str) -> list[str]:
    return [char for char in sentence if is_consonant(char)]


def repeated_index_by_fruit(fruits: list[str]) -> dict[str, list[int]]:
    # Curly braces with "key: value" make this a dictionary comprehension
    return {fruit: [index for _ in range(5)] for index, fruit in enumerate(fruits)}


def digit_sum(number: int) -> int:
    return sum(int(digit) for digit in str(number))


def odd_digit_sums(numbers: list[int]) -> list[int]:
    return [digit_sum(number) for number in numbers if number % 2 == 1]


def pair_numbers_with_fruits(numbers: list[int], fruits: list[str]) -> list[tuple[int, str]]:
    # zip() stops at the end of the shorter list
    return [(number, fruit) for number, fruit in zip(numbers, fruits, strict=False)]


def transpose(matrix: list[list[int]]) -> list[list[int]]:
    return [[row[column] for row in matrix] for column in range(len(matrix[0]))]


def reverse_matrix(matrix: list[list[int]]) -> list[list[int]]:
    return [row[::-1] for row in matrix[::-1]]


def main() -> None:
    sentence = "the rocket came back from mars"
    fruits = ["apple", "banana", "cherry", "kiwi", "mango"]
    numbers = range(10)
    big_numbers = [367, 111, 562, 945, 6726, 873]
    matrix = [[10, 20, 30], [40, 50, 60], [70, 80, 90]]

    exercises = [
        ("zero", "return a list with all the fruits", all_fruits(fruits)),
        ("one", "return the fruits with the letter 'a'", fruits_with_a(fruits)),
        ("two", "return all the fruits except apple", fruits_except_apple(fruits)),
        ("three", "return the numbers lower than 5", numbers_below_five(numbers)),
        ("four", "replace banana with orange", replace_banana_with_orange(fruits)),
        ("five", "return 'hello' instead of each fruit name", hello_for_each_fruit(fruits)),
        ("six", "return whether each fruit is an apple or a banana", is_apple_or_banana(fruits)),
        (
            "seven",
            "return the square of the number if the square is 25 or lower, otherwise return the number",
            square_up_to_25(numbers),
        ),
        ("eight", "return only the vowels", vowels_only(sentence)),
        (
            "nine",
            "keep the vowels and replace every other character with 'aeiou'",
            vowels_or_placeholder(sentence),
        ),
        ("ten", "return only the consonants", consonants_only(sentence)),
        (
            "eleven",
            "return a dictionary where each key is a fruit and each value is "
            "a list with its index repeated 5 times",
            repeated_index_by_fruit(fruits),
        ),
        ("twelve", "return the digit sum of each odd number", odd_digit_sums(big_numbers)),
        (
            "thirteen",
            "return tuples with the number and the fruit at the same index",
            pair_numbers_with_fruits(big_numbers, fruits),
        ),
        ("fourteen", "return the transposed matrix", transpose(matrix)),
        (
            "fifteen",
            "return the matrix with rows and elements in reverse order",
            reverse_matrix(matrix),
        ),
    ]

    for number, description, result in exercises:
        print(f"Exercise {number}: {description}. The result is: {result}")


if __name__ == "__main__":
    main()
