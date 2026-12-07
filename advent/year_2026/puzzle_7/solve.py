from collections import defaultdict, deque
from collections.abc import Generator
from itertools import product

from advent.registry import register_solver
from advent.year_2026.puzzle_7.hints import Hint, parse_hint, Between, Distance, DoubleSofar


def parse_input(puzzle_input: list[str]) -> dict[str, list[Hint]]:
    result: dict[str, list[Hint]] = defaultdict(list)
    for line in puzzle_input:
        for hint in parse_hint(line):
            result[hint.ident].append(hint)

    return result


def calculate_coordinates(target_ident: str, hints: dict[str, list[Hint]]):
    hints_to_process: deque[list[Hint]] = deque()
    idents_in_queue: set[str] = set()
    hints_to_process.append(hints[target_ident])
    idents_in_queue.add(target_ident)

    while len(hints_to_process) != 0:
        current_hints = hints_to_process.pop()
        # See if we can calculate it
        for hint in current_hints:
            related_coords = {
                related_ident: hints[related_ident][0].coords
                for related_ident in hint.get_related_identifiers()
            }
            if all(value is not None for value in related_coords.values()):
                hint.calculate_and_set_coords(related_coords)

        if coords := [hint.coords for hint in current_hints if hint.coords is not None]:
            # If we got coordinates, ensure it exists in all hints for this ident
            for same_hint in current_hints:
                same_hint.verify_or_set_coords(coords[0])
        else:
            # Else, "recurse"
            related_idents = set()
            for hint in current_hints:
                related_idents.update(hint.get_related_identifiers())
            new_idents = related_idents.difference(idents_in_queue)
            if new_idents:
                hints_to_process.append(current_hints)
                for new_ident in new_idents:
                    hints_to_process.append(hints[new_ident])
                idents_in_queue.update(new_idents)
            else:
                print(f"Putting {current_hints[0].ident} back into the front of the queue, not known but nothing to calculate")
                hints_to_process.appendleft(current_hints)


@register_solver(year="2026", key="7", variation="a")
def solve_a(puzzle_input: list[str], example: bool) -> None:
    hints = parse_input(puzzle_input)
    print(f"{hints=}")
    shovel_hint = hints["SHOVEL"][0]
    calculate_coordinates("SHOVEL", hints)
    print(f"Solution is {shovel_hint.coords[0]},{shovel_hint.coords[1]}")


def generate_matching_distances(d1_ident: str, d2_ident: str, hints: dict[str, list[Hint]]) -> Generator[tuple[Distance, Distance], None, None]:
    distances_from_1 = [hint for hint in hints[d1_ident] if isinstance(hint, Distance)]
    distances_from_2 = [hint for hint in hints[d2_ident] if isinstance(hint, Distance)]
    yield from product(distances_from_1, distances_from_2)


def simplify_hints(hints: dict[str, list[Hint]]):
    """Find combinations of hints that can be simplified."""
    # Pattern 1: distance P between A and B, distance Q between C and D, Z lies between A and C, Y lies between B and D,
    # thus Z to Y is the 1/2 P+Q
    # Patterns 2: Same idea but now A/B is not known or C/D is not known (Z/Y is). Both are found through a DoubleSofar
    for current_ident, current_hints in hints.items():
        for current_hint in current_hints:
            if isinstance(current_hint, Between):
                for first_distance, second_distance in generate_matching_distances(current_hint.between_1, current_hint.between_2, hints):
                    for other_hint in hints[first_distance.from_ident]:
                        if isinstance(other_hint, DoubleSofar) and other_hint.from_ident == second_distance.from_ident:
                            new_distance = Distance(
                                ident=current_hint.ident,
                                distance=((first_distance.distance[0] + second_distance.distance[0]) // 2,
                                          (first_distance.distance[1] + second_distance.distance[1]) // 2),
                                from_identifier=other_hint.to_ident
                            )
                            print(f"****\nGenerated from pattern 1: {new_distance}. \nInput: {current_hint=}, {first_distance=}, {second_distance=}, {other_hint=}")
                            hints[other_hint.from_ident].append(new_distance)
            if isinstance(current_hint, DoubleSofar):
                for from_distance, to_distance in generate_matching_distances(current_hint.from_ident, current_hint.to_ident, hints):
                    for other_hint in hints[from_distance.from_ident]:
                        if isinstance(other_hint, DoubleSofar) and other_hint.to_ident == to_distance.from_ident:
                            new_distance = Distance(
                                ident=current_hint.ident,
                                # Note, distance calculation unverified as pattern 2 does not exist in input set
                                distance=((from_distance.distance[0] + to_distance.distance[0]),
                                          (from_distance.distance[1] + to_distance.distance[1])),
                                from_identifier=other_hint.from_ident
                            )
                            print(f"****\nGenerated from pattern 2: {new_distance}. \nInput: {current_hint=}, {from_distance=}, {to_distance=}, {other_hint=}")
                            hints[other_hint.from_ident].append(new_distance)
    # Pattern 3: X between A and B, Y between C and D, P between X and Y, then P between A and C and P between B and D (but no way to determine which combinations are the diagonals)


@register_solver(year="2026", key="7", variation="b")
def solve_b_smart(puzzle_input: list[str], example: bool) -> None:
    hints = parse_input(puzzle_input)
    simplify_hints(hints)
    print(f"{hints=}")
    shovel_hint = hints["X"][0]
    calculate_coordinates("X", hints)
    print(f"Solution is {shovel_hint.coords[0]},{shovel_hint.coords[1]}")


def solve_b_brute(puzzle_input: list[str], example: bool) -> None:
    hints = parse_input(puzzle_input)
    simplify_hints(hints)
    x_hint = hints["X"][0]
    coordinates_by_ident: dict[str, tuple[int, int]] = {}
    while hints:
        current_ident = next(iter(hints.keys()))
        current_hints = hints.pop(current_ident)
        for hint in current_hints:
            related_coords = {
                related_ident: coordinates_by_ident.get(related_ident, None)
                for related_ident in hint.get_related_identifiers()
            }
            if all(value is not None for value in related_coords.values()):
                hint.calculate_and_set_coords(related_coords)
                coordinates_by_ident[current_ident] = hint.coords
                print(f"Size coordinates: {len(coordinates_by_ident)}")
        if current_ident not in coordinates_by_ident:
            hints[current_ident] = current_hints
    print(f"Solution is {x_hint.coords[0]},{x_hint.coords[1]}")
