from collections import Counter
from collections.abc import Generator
from math import prod

from advent.registry import register_solver


def convert_input(puzzle_input: list[str]) -> Generator[int, None, None]:
    for line in puzzle_input:
        yield int(line)


@register_solver(year="2026", key="1", variation="a")
def solve_a(puzzle_input: list[str], example: bool) -> None:
    counted_input = Counter(convert_input(puzzle_input))
    most_common = counted_input.most_common(3)
    solution = prod(map(lambda x: x[0], most_common))

    print(f"Solution is {solution}, for {most_common=}")


@register_solver(year="2026", key="1", variation="b")
def solve_b(puzzle_input: list[str], example: bool) -> None:
    counted_input = Counter(convert_input(puzzle_input))
    all_entries = list(counted_input.most_common())
    solution = prod(map(lambda x: x[0], all_entries[-3:]))

    print(f"Solution is {solution}, for {all_entries[-3:]=}")
