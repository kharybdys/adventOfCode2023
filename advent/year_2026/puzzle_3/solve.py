from collections.abc import Generator
from itertools import combinations, permutations
from typing import Optional

from advent.registry import register_solver
from advent.utils.grid import Coords


def generate_tree_coordinates(puzzle_input: list[str]) -> Generator[Coords, None, None]:
    for y, line in enumerate(puzzle_input):
        for x, item in enumerate(line):
            if item == "#":
                yield Coords(x, y)


def generate_square(tree_1: Coords, tree_2: Coords) -> Optional[frozenset[Coords]]:
    if tree_1.x == tree_2.x or tree_1.y == tree_2.y:
        return None
    if abs(tree_1.x - tree_2.x) != abs(tree_1.y - tree_2.y):
        return None
    return frozenset({tree_1, tree_2, Coords(tree_1.x, tree_2.y), Coords(tree_2.x, tree_1.y)})


@register_solver(year="2026", key="3", variation="a")
def solve_a(puzzle_input: list[str], example: bool) -> None:
    tree_coordinates = set(generate_tree_coordinates(puzzle_input))
    squares: set[frozenset[Coords]] = set()
    for tree_1, tree_2 in combinations(tree_coordinates, 2):
        square = generate_square(tree_1, tree_2)
        if square is not None and len(square) == 4 and square <= tree_coordinates:
            squares.add(square)

    print(f"Solution is {len(squares)}")


def generate_rotated_square(tree_1: Coords, tree_2: Coords) -> frozenset[Coords]:
    diff_x = tree_2.x - tree_1.x
    diff_y = tree_2.y - tree_1.y
    return frozenset({
        tree_1,
        tree_2,
        Coords(x=tree_2.x - diff_y, y=tree_2.y + diff_x),
        Coords(x=tree_2.x - diff_x - diff_y, y=tree_2.y + diff_x - diff_y)
    })


@register_solver(year="2026", key="3", variation="b")
def solve_b(puzzle_input: list[str], example: bool) -> None:
    tree_coordinates = set(generate_tree_coordinates(puzzle_input))
    squares: set[frozenset[Coords]] = set()
    for tree_1, tree_2 in combinations(tree_coordinates, 2):
        square = generate_rotated_square(tree_1, tree_2)
        if square <= tree_coordinates:
            squares.add(square)

    print(f"Solution is {len(squares)}")
