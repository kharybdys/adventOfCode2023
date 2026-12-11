import re
from abc import ABC, abstractmethod
from collections.abc import Generator

from advent.utils.range import Range


class Conditional(ABC):
    @abstractmethod
    def verify(self, value: int) -> bool:
        ...

    @abstractmethod
    def split(self, r: Range) -> tuple[Range | None, Range | None]:
        """ Splits the range in a range where the conditional would verify as true
            and one where it would verify as false.
         Returns None if no values would provide that value
         """
        ...


class NoCondition(Conditional):
    def __repr__(self) -> str:
        return "NoCondition"

    def verify(self, value: int) -> bool:
        return True

    def split(self, r: Range) -> tuple[Range | None, Range | None]:
        return r, None


class GreaterThan(Conditional):
    PATTERN = re.compile(r"\s+if acc > (?P<discriminator>-?\d+)")

    def __init__(self, discriminator: str):
        self._discriminator = int(discriminator)

    def __repr__(self) -> str:
        return f"GreaterThan[{self._discriminator}]"

    def verify(self, value: int) -> bool:
        return value > self._discriminator

    def split(self, r: Range) -> tuple[Range | None, Range | None]:
        if r.start > self._discriminator:
            return r, None
        if r.stop <= self._discriminator + 1:
            return None, r
        return Range(self._discriminator + 1, r.stop), Range(r.start, self._discriminator + 1)


class LessThan(Conditional):
    PATTERN = re.compile(r"\s+if acc < (?P<discriminator>-?\d+)")

    def __init__(self, discriminator: str):
        self._discriminator = int(discriminator)

    def __repr__(self) -> str:
        return f"LessThan[{self._discriminator}]"

    def verify(self, value: int) -> bool:
        return value < self._discriminator

    def split(self, r: Range) -> tuple[Range | None, Range | None]:
        if r.start >= self._discriminator:
            return None, r
        if r.stop <= self._discriminator:
            return r, None
        return Range(r.start, self._discriminator), Range(self._discriminator, r.stop)


class Instruction(ABC):
    def __init__(self, conditional: Conditional):
        self._conditional = conditional

    def calculate(self, value: int) -> int:
        if self._conditional.verify(value):
            return self._calculate(value)
        else:
            return value

    @abstractmethod
    def _calculate(self, value: int) -> int:
        ...

    def reverse_calculate(self, r: Range) -> Generator[Range, None, None]:
        if isinstance(self._conditional, NoCondition):
            yield self._reverse_calculate(r)
        else:
            original_range = self._reverse_calculate(r)

            true_orig_range, false_orig_range = self._conditional.split(original_range)
            if true_orig_range is not None:
                yield true_orig_range

            true_range, false_range = self._conditional.split(r)
            if false_range is not None:
                yield false_range

    @abstractmethod
    def _reverse_calculate(self, r: Range) -> Range:
        ...


class Add(Instruction):
    PATTERN = re.compile(r"acc = acc \+ (?P<addition>-?\d+)")

    def __init__(self, conditional: Conditional, addition: str):
        super().__init__(conditional)
        self._addition = int(addition)

    def __repr__(self) -> str:
        return f"Add[{self._addition}, {self._conditional}]"

    def _calculate(self, value: int) -> int:
        return value + self._addition

    def _reverse_calculate(self, r: Range) -> Range:
        return Range(r.start - self._addition, r.stop - self._addition)


class Subtract(Instruction):
    PATTERN = re.compile(r"acc = (?P<subtract_from>-?\d+) - acc")

    def __init__(self, conditional: Conditional, subtract_from: str):
        super().__init__(conditional)
        self._subtract_from = int(subtract_from)

    def __repr__(self) -> str:
        return f"Subtract[{self._subtract_from}, {self._conditional}]"

    def _calculate(self, value: int) -> int:
        return self._subtract_from - value

    def _reverse_calculate(self, r: Range) -> Range:
        return Range(self._subtract_from - r.stop + 1, self._subtract_from - r.start + 1)


def parse_instructions(puzzle_input: list[str]) -> Generator[Instruction, None, None]:
    for line in puzzle_input:
        conditional = NoCondition()
        if matched := GreaterThan.PATTERN.search(line):
            conditional = GreaterThan(**matched.groupdict())
            line = line[:matched.start()] + line[matched.end():]
        elif matched := LessThan.PATTERN.search(line):
            conditional = LessThan(**matched.groupdict())
            line = line[:matched.start()] + line[matched.end():]

        if matched := Add.PATTERN.fullmatch(line):
            yield Add(
                conditional=conditional,
                **matched.groupdict(),
            )
        elif matched := Subtract.PATTERN.fullmatch(line):
            yield Subtract(
                conditional=conditional,
                **matched.groupdict(),
            )
        else:
            raise ValueError(f"Cannot match to pattern: `{line}`")
