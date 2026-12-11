import re
from collections import deque
from collections.abc import Generator
from functools import cache
from itertools import islice, count
from math import sqrt, ceil

from advent.registry import register_solver


def validate_and_parse_input(puzzle_input: list[str]) -> tuple[str, int, int]:
    if len(puzzle_input) < 3:
        raise ValueError(f"Need at least 3 lines of input, got invalid input: {puzzle_input}")
    if matched := re.compile(r"Seed: (\w+)").fullmatch(puzzle_input[0]):
        seed = matched.group(1)
    else:
        raise ValueError(f"Invalid seed definition: {puzzle_input[0]}")
    if matched := re.compile(r"Password start: (\d+)").fullmatch(puzzle_input[1]):
        password_start = int(matched.group(1))
    else:
        raise ValueError(f"Invalid password start definition: {puzzle_input[1]}")
    if matched := re.compile(r"Password length: (\d+)").fullmatch(puzzle_input[2]):
        password_length = int(matched.group(1))
    else:
        raise ValueError(f"Invalid password length definition: {puzzle_input[2]}")
    return seed, password_start, password_length


def construct_password_iterator(seed: str, ends_at: int) -> Generator[chr, None, None]:
    password = deque(seed)
    # Doesn't need to be exact as long as the calculated values is >= actual steps_needed (and not too much higher)
    steps_needed = ceil(sqrt(2 * (ends_at - len(seed))))
    print(f"{steps_needed=}")
    for pattern_length in range(1, steps_needed):
        for c in reversed(list(islice(password, 0, pattern_length))):
            password.append(c)
        yield password.popleft()
    yield from password


@register_solver(year="2026", key="8", variation="a")
def solve_a(puzzle_input: list[str], example: bool) -> None:
    seed, password_start, password_length = validate_and_parse_input(puzzle_input)

    password_start -= 1  # Switch to 0 based
    password_end = password_start + password_length
    password_iterator = construct_password_iterator(seed, password_end)

    solution = "".join(islice(password_iterator, password_start, password_end))
    print(f"Solution is {solution}")


def solve_b_naive(puzzle_input: list[str], example: bool) -> None:
    """ Goes out of memory, needs about 14M steps """
    seed, password_start, password_length = validate_and_parse_input(puzzle_input)
    # Tweak for B:
    password_start += 100000000000000

    password_start -= 1  # Switch to 0 based
    password_end = password_start + password_length
    password_iterator = construct_password_iterator(seed, password_end)

    solution = "".join(islice(password_iterator, password_start - 1, password_start + password_length - 1))
    print(f"Solution is {solution}")


@cache
def calculate_indices_for_step(seed: str, step: int) -> tuple[int, int]:
    if step < 1:
        raise ValueError(f"Step needs to be 1 or higher, got {step}")
    if step == 1:
        return len(seed), len(seed) + 1

    result = len(seed) + ((step * (step - 1)) // 2)
    return result, result + step


def find_char_at_index(seed: str, i: int) -> chr:
    seed_length = len(seed)
    while i >= seed_length:
        # Guaranteed to be too high
        steps_needed = int(sqrt(2 * (i - seed_length))) + 1
        start_point, end_point = calculate_indices_for_step(seed, steps_needed)
        while start_point > i:
            steps_needed -= 1
            start_point, end_point = calculate_indices_for_step(seed, steps_needed)
        i = (steps_needed - 1) + (end_point - i - 1)
    return seed[i]


@register_solver(year="2026", key="8", variation="b")
def solve_b(puzzle_input: list[str], example: bool) -> None:
    seed, password_start, password_length = validate_and_parse_input(puzzle_input)
    # Tweak for B:
    password_start += 100000000000000
    password_start -= 1  # Switch to 0 based

    # New idea is to maintain an array with the indices of the answer, and repeatedly do the reverse calculation step,
    # bringing the indices back to the original seed.
    solution = "".join(find_char_at_index(seed, i) for i in range(password_start, password_start + password_length))
    print(f"Solution is {solution}")
