from advent.registry import register_solver
from advent.year_2026.puzzle_7.hints import Hint, parse_hint


def parse_input(puzzle_input: list[str]) -> dict[str, Hint]:
    result = {}
    for line in puzzle_input:
        hint = parse_hint(line)
        result[hint.ident] = hint

    return result


def calculate_coordinates(hint: Hint, hints: dict[str, Hint]):
    if hint.is_ready():
        return

    if related_identifiers := hint.get_related_identifiers():
        for related_ident in related_identifiers:
            related_hint = hints[related_ident]
            if not related_hint.is_ready():
                # Recurse
                calculate_coordinates(related_hint, hints)
        # All related hints should be ready
        related_coords = {
            related_ident: hints[related_ident].coords
            for related_ident in related_identifiers
        }
        hint.calculate_and_set_coords(related_coords)


@register_solver(year="2026", key="7", variation="a")
def solve_a(puzzle_input: list[str], example: bool) -> None:
    hints = parse_input(puzzle_input)
    print(f"{hints=}")
    shovel_hint = hints["SHOVEL"]
    calculate_coordinates(shovel_hint, hints)
    print(f"Solution is {shovel_hint.coords[0]},{shovel_hint.coords[1]}")


@register_solver(year="2026", key="7", variation="b")
def solve_b(puzzle_input: list[str], example: bool) -> None:
    hints = parse_input(puzzle_input)
    print(f"{hints=}")
    x_hint = hints["X"]
    calculate_coordinates(x_hint, hints)
    print(f"Solution is {x_hint.coords[0]},{x_hint.coords[1]}")
