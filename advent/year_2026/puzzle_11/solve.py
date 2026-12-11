from collections import defaultdict
from collections.abc import Iterable, Generator

from advent.registry import register_solver
from advent.utils.range import Range
from advent.year_2026.puzzle_11.instructions import Instruction, parse_instructions


def run_program(start_value: int, instructions: Iterable[Instruction]) -> int:
    value = start_value
    for instruction in instructions:
        value = instruction.calculate(value)
    return value


@register_solver(year="2026", key="11", variation="a")
def solve_a(puzzle_input: list[str], example: bool) -> None:
    instructions_iterator = parse_instructions(puzzle_input)
    solution = run_program(2026, instructions_iterator)
    print(f"Solution is {solution}")


def process_possible_range(start: int, ranges: list[Range]) -> tuple[int, int]:
    return start, max(r.stop for r in ranges)


def consolidate(possible_ranges: dict[int, list[Range]]) -> Generator[Range, None, None]:
    while possible_ranges:
        start, stop = process_possible_range(*possible_ranges.popitem())
        while stop in possible_ranges:
            stop = max(r.stop for r in possible_ranges.pop(stop))
        yield Range(start, stop)


@register_solver(year="2026", key="11", variation="b")
def solve_b_smart(puzzle_input: list[str], example: bool) -> None:
    instructions = list(reversed(list(parse_instructions(puzzle_input))))
    start_range = Range(2026, 2027)
    possible_ranges = [start_range]
    for instruction in instructions:
        print(f"Processing {instruction}")
        new_possible_ranges: dict[int, list[Range]] = defaultdict(list)
        for r in possible_ranges:
            for new_range in instruction.reverse_calculate(r):
                new_possible_ranges[new_range.start].append(new_range)

        possible_ranges = list(consolidate(new_possible_ranges))

    print(f"Solution is {sum(r1.size for r1 in possible_ranges)}")
