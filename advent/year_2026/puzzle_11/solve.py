from collections.abc import Iterable

from advent.registry import register_solver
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


@register_solver(year="2026", key="11", variation="b")
def solve_b_smart(puzzle_input: list[str], example: bool) -> None:
    print(f"Solution is TBD")
