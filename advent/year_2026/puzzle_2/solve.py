from advent.registry import register_solver


def convert_to_waypoint(waypoint_str: str) -> int:
    match waypoint_str:
        case "r":
            return 0
        case "o":
            return 1
        case "y":
            return 2
        case "g":
            return 3
        case "b":
            return 4
        case "v":
            return 5
        case _:
            raise ValueError(f"Cannot convert given {waypoint_str} to a waypoint")


def convert_to_sort_order(waypoint_str: str) -> int:
    sort_order = convert_to_waypoint(waypoint_str)
    if sort_order == 0:
        sort_order += 6
    return sort_order


class WaypointTracker:
    def __init__(self):
        self._current_waypoint = 0
        self._current_multiple = 0

    @property
    def position(self) -> int:
        return 6 * self._current_multiple + self._current_waypoint

    def move_to_next(self, waypoint: str):
        new_waypoint = convert_to_waypoint(waypoint)
        if new_waypoint <= self._current_waypoint:
            self._current_multiple += 1
        self._current_waypoint = new_waypoint


@register_solver(year="2026", key="2", variation="a")
def solve_a(puzzle_input: list[str], example: bool) -> None:
    if len(puzzle_input) != 1:
        raise ValueError(f"Expected a single line of input, got '{puzzle_input}'")

    waypoint_tracker = WaypointTracker()
    for instr in puzzle_input[0]:
        waypoint_tracker.move_to_next(instr)

    print(f"Solution is {waypoint_tracker.position}")


@register_solver(year="2026", key="2", variation="b")
def solve_b(puzzle_input: list[str], example: bool) -> None:
    if len(puzzle_input) != 1:
        raise ValueError(f"Expected a single line of input, got '{puzzle_input}'")
    new_program = list(sorted(puzzle_input[0], reverse=True, key=lambda x: convert_to_sort_order(x)))

    waypoint_tracker = WaypointTracker()
    for instr in new_program:
        waypoint_tracker.move_to_next(instr)

    print(f"Solution is {waypoint_tracker.position}, for new program {new_program}")
