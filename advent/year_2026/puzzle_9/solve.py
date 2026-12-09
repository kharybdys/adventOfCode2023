from typing import Self

from advent.registry import register_solver
from advent.utils.enums import PrintEnum, Direction
from advent.utils.grid import Grid


class Trace(PrintEnum):
    UNKNOWN = "UNKNOWN", ".", 0, set(Direction.all())
    OBSTRUCTION = "OBSTRUCTION", "#", 0, set()
    NORTHEAST = "NORTHEAST", "L", 11, {Direction.NORTH, Direction.EAST}
    EASTWEST = "EASTWEST", "-", 3, {Direction.EAST, Direction.WEST}
    SOUTHEAST = "SOUTHEAST", "F", 5, {Direction.SOUTH, Direction.EAST}
    SOUTHWEST = "SOUTHWEST", "7", 7, {Direction.SOUTH, Direction.WEST}
    NORTHSOUTH = "NORTHSOUTH", "|", 2, {Direction.NORTH, Direction.SOUTH}
    NORTHWEST = "NORTHWEST", "J", 13, {Direction.NORTH, Direction.WEST}

    def __new__(cls, value, str_repr, base_print_time: int, allows_directions: set[Direction]):
        obj = object.__new__(cls)
        obj._value_ = value
        obj.str_repr = str_repr
        obj.base_print_time = base_print_time
        obj.allows_directions = allows_directions
        return obj

    @classmethod
    def from_directions(cls, directions: set[Direction]) -> Self:
        for opt in cls.__members__.values():
            if opt.allows_directions == directions:
                return opt
        raise ValueError(f"Cannot match set of directions {directions}")


def calculate_grid_print_time(grid: Grid[Trace]) -> int:
    solution = 0
    for x, y, t in grid.coords_iterator:
        solution += (x * 1000 + y + 1) * t.base_print_time
    return solution


def deduce_and_set_required_traces(grid: Grid[Trace]):
    repaired_traces = True
    while repaired_traces:
        repaired_traces = False
        for x, y, t in grid.coords_iterator:
            if t == Trace.UNKNOWN:
                degrees_of_freedom = {d for d in Direction.all() if d.opposite in grid.value_at_or(*d.next_coords(x, y), default=Trace.OBSTRUCTION).allows_directions}
                if len(degrees_of_freedom) == 2:
                    new_trace = Trace.from_directions(degrees_of_freedom)
                    print(f"Setting value at {x},{y} to {new_trace} from (negative) {degrees_of_freedom}")
                    grid.set_value_at(x, y, new_trace)
                    repaired_traces = True
                else:
                    required_connections = set()
                    for d in Direction.all():
                        neighbour_trace = grid.value_at_or(*d.next_coords(x, y), default=Trace.OBSTRUCTION)
                        if neighbour_trace != Trace.UNKNOWN and d.opposite in neighbour_trace.allows_directions:
                            required_connections.add(d)
                    if len(required_connections) == 2:
                        new_trace = Trace.from_directions(required_connections)
                        print(f"Setting value at {x},{y} to {new_trace} from (positive) {required_connections}")
                        grid.set_value_at(x, y, new_trace)
                        repaired_traces = True


@register_solver(year="2026", key="9", variation="a")
def solve_a(puzzle_input: list[str], example: bool) -> None:
    grid = Grid.from_lines(puzzle_input, Trace.from_char)

    deduce_and_set_required_traces(grid)

    print("Repaired grid:")
    grid.print_grid(lambda t: t.str_repr)

    print(f"Solution is {calculate_grid_print_time(grid)}")


def determine_closed_loop(grid: Grid[Trace]):
    # How?
    ...


@register_solver(year="2026", key="9", variation="b")
def solve_b(puzzle_input: list[str], example: bool) -> None:
    grid = Grid.from_lines(puzzle_input, Trace.from_char)

    deduce_and_set_required_traces(grid)

    determine_closed_loop(grid)
    print("Repaired grid:")
    grid.print_grid(lambda t: t.str_repr)

    print(f"Solution is {calculate_grid_print_time(grid)}")
