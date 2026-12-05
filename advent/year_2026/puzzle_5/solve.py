from itertools import product

from advent.registry import register_solver
from advent.year_2026.puzzle_5.operations import Operation, parse_operation, Ident


def parse_operations(puzzle_input: list[str]) -> list[Operation]:
    if len(puzzle_input) != 1:
        raise ValueError("Can only take a single line as puzzle input")
    return list(map(parse_operation, puzzle_input[0].split(" ")))


@register_solver(year="2026", key="5", variation="a")
def solve_a(puzzle_input: list[str], example: bool) -> None:
    operations: list[Operation] = parse_operations(puzzle_input)
    numbers_reachable = {0}
    for op_1, op_2, op_3 in product(operations + [Ident()], repeat=3):
        reached = op_3.apply_to(op_2.apply_to(op_1.apply_to(0)))
        numbers_reachable.add(reached)

    solution = sum(numbers_reachable)

    print(f"Solution is {solution}")


@register_solver(year="2026", key="5", variation="b")
def solve_b(puzzle_input: list[str], example: bool) -> None:
    operations: list[Operation] = parse_operations(puzzle_input)
    numbers_reachable = {0}
    done = False
    while not done:
        new_numbers_reachable = set()
        for operation in operations:
            for nr in numbers_reachable:
                new_numbers_reachable.add(operation.apply_to(nr))

        done = new_numbers_reachable <= numbers_reachable
        numbers_reachable.update(new_numbers_reachable)

    solution = sum(numbers_reachable)

    print(f"Solution is {solution}")
