"""More list comprehension exercises, one function per exercise."""


def square_evens_ending_in_4_or_8(numbers: list[int]) -> list[int]:
    # number % 10 is the last digit
    return [number * number if number % 10 in (4, 8) else 0 for number in numbers if number % 2 == 0]


def fruits_without_a_nor_e(fruits: list[str]) -> list[str]:
    return [fruit for fruit in fruits if "a" not in fruit and "e" not in fruit]


def fruits_without_both_a_and_e(fruits: list[str]) -> list[str]:
    # ('a' and 'e') not in fruit would only test 'e': "and" returns its second string
    return [fruit for fruit in fruits if not ("a" in fruit and "e" in fruit)]


def fruits_without_a(fruits: list[str]) -> list[str]:
    # 'a' and 'a' not in fruit means the same: a non-empty string is always true
    return [fruit for fruit in fruits if "a" not in fruit]


def has_ap(fruits: list[str]) -> list[bool]:
    return ["ap" in fruit for fruit in fruits]


def has_p_l_k_or_r(fruits: list[str]) -> list[bool]:
    return [any(letter in fruit for letter in "plkr") for fruit in fruits]


def is_apple_or_orange(fruits: list[str]) -> list[bool]:
    return [fruit in ("apple", "orange") for fruit in fruits]


def words_with_a(sentence: str) -> list[bool]:
    return ["a" in word.lower() for word in sentence.split()]


def double_even_digits(number: int) -> int:
    doubled = [str(int(digit) * 2) for digit in str(number) if int(digit) % 2 == 0]
    # int("") raises ValueError, which happens when there are no even digits
    return int("".join(doubled) or "0")


def next_even_digit(digits: str, index: int) -> int:
    """Return the first even digit after position index, or 0 if there is none."""
    return next((int(digit) for digit in digits[index + 1 :] if int(digit) % 2 == 0), 0)


def add_next_even_digit(number: int) -> int:
    digits = str(number)
    sums = [
        str(int(digit) + next_even_digit(digits, index))
        for index, digit in enumerate(digits)
        if int(digit) % 2 == 0
    ]
    return int("".join(sums) or "0")


def main() -> None:
    sentence = "the rocket came back from mars"
    fruits = ["apple", "banana", "cherry", "kiwi", "mango"]
    numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 24, 30, 66]
    long_number = 12341929457172840919283417162749501029384

    exercises = [
        (
            "zero",
            "for each even number, return its square if it ends in 4 or 8, otherwise 0",
            square_evens_ending_in_4_or_8(numbers),
        ),
        (
            "one",
            "return the fruits with neither 'a' nor 'e'",
            fruits_without_a_nor_e(fruits),
        ),
        (
            "two",
            "return the fruits that do not have both 'a' and 'e'",
            fruits_without_both_a_and_e(fruits),
        ),
        ("three", "return the fruits without 'a'", fruits_without_a(fruits)),
        ("four", "return True or False if the fruit has 'ap'", has_ap(fruits)),
        ("five", "return True or False if the fruit has 'p', 'l', 'k' or 'r'", has_p_l_k_or_r(fruits)),
        ("six", "return True or False if the fruit is an apple or an orange", is_apple_or_orange(fruits)),
        ("seven", "return True or False if each word in the sentence has an 'a'", words_with_a(sentence)),
        (
            "eight",
            "keep the even digits, double each one and join them into a number",
            double_even_digits(long_number),
        ),
        (
            "nine",
            "add to each even digit the next even digit (0 if none) and join the sums",
            add_next_even_digit(long_number),
        ),
    ]

    for number, description, result in exercises:
        print(f"Exercise {number}: {description}. The result is: {result}")


if __name__ == "__main__":
    main()
