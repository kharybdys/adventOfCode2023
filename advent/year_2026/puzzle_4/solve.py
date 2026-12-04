from collections import defaultdict

from advent.registry import register_solver


def generate_constraints(line: str) -> dict[str, list[int]]:
    constraints = defaultdict(list)
    for i, c in enumerate(line):
        constraints[c].append(i)
    constraints.pop("?", None)
    return constraints


def validate_pattern_length(constraints: dict[str, list[int]], length: int) -> bool:
    taken_pattern_positions = set()
    for coords in constraints.values():
        new_pattern_positions = {coord % length for coord in coords}
        if taken_pattern_positions.intersection(new_pattern_positions):
            return False
        taken_pattern_positions.update(new_pattern_positions)
    return True


def find_pattern_length(constraints: dict[str, list[int]], max_length: int) -> int:
    for length in range(1, max_length):
        if validate_pattern_length(constraints, length):
            return length
    return max_length


@register_solver(year="2026", key="4", variation="a")
def solve_a(puzzle_input: list[str], example: bool) -> None:
    solution = 0
    for line in puzzle_input:
        constraints = generate_constraints(line)
        solution += find_pattern_length(constraints, len(line))

    print(f"Solution is {solution}")


@register_solver(year="2026", key="4", variation="b")
def solve_b(puzzle_input: list[str], example: bool) -> None:
    line = "".join(puzzle_input)
    constraints = generate_constraints(line)
    solution = find_pattern_length(constraints, len(line))
    print(f"Solution is {solution}")
