from dataclasses import dataclass, replace
from functools import cached_property
from typing import Generator, TypeVar


@dataclass
class Range:
    start: int
    stop: int

    @cached_property
    def size(self) -> int:
        return self.stop - self.start

    def within(self, value: float) -> bool:
        return self.start <= value < self.stop

    def before(self, value: float | int) -> bool:
        return self.stop <= value

    def after(self, value: float | int) -> bool:
        return self.start > value


@dataclass
class InclusiveRange(Range):
    @cached_property
    def size(self) -> int:
        return self.stop - self.start + 1

    def within(self, value: float | int) -> bool:
        return self.start <= value <= self.stop


def merge_ranges_with_same_start(start: int, ranges: list[Range]) -> tuple[int, int]:
    return start, max(r.stop for r in ranges)


T = TypeVar("T", bound=Range)


def consolidate(ranges: dict[int, list[T]], example_range: T) -> Generator[T, None, None]:
    """ Consolidates the range grouped by start into an iterable of Ranges without any overlap.
        Accepts overlapping ranges in the input.
    """
    if not ranges:
        return
    while ranges:
        start, stop = merge_ranges_with_same_start(*ranges.popitem())
        while stop in ranges:
            stop = max(r.stop for r in ranges.pop(stop))
        yield replace(example_range, **{"start": start, "stop": stop})
