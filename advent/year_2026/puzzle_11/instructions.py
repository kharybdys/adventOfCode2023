import re
from abc import ABC, abstractmethod
from collections.abc import Generator


class Conditional(ABC):
    @abstractmethod
    def verify(self, value: int) -> bool:
        ...


class NoCondition(Conditional):
    def __repr__(self) -> str:
        return "NoCondition"

    def verify(self, value: int) -> bool:
        return True


class GreaterThan(Conditional):
    PATTERN = re.compile(r"\s+if acc > (?P<discriminator>-?\d+)")

    def __init__(self, discriminator: str):
        self._discriminator = int(discriminator)

    def __repr__(self) -> str:
        return f"GreaterThan[{self._discriminator}]"

    def verify(self, value: int) -> bool:
        return value > self._discriminator


class LessThan(Conditional):
    PATTERN = re.compile(r"\s+if acc < (?P<discriminator>-?\d+)")

    def __init__(self, discriminator: str):
        self._discriminator = int(discriminator)

    def __repr__(self) -> str:
        return f"LessThan[{self._discriminator}]"

    def verify(self, value: int) -> bool:
        return value < self._discriminator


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


class Add(Instruction):
    PATTERN = re.compile(r"acc = acc \+ (?P<addition>-?\d+)")

    def __init__(self, conditional: Conditional, addition: str):
        super().__init__(conditional)
        self._addition = int(addition)

    def __repr__(self) -> str:
        return f"Add[{self._addition}, {self._conditional}]"

    def _calculate(self, value: int) -> int:
        return value + self._addition


class Subtract(Instruction):
    PATTERN = re.compile(r"acc = (?P<subtract_from>-?\d+) - acc")

    def __init__(self, conditional: Conditional, subtract_from: str):
        super().__init__(conditional)
        self._subtract_from = int(subtract_from)

    def __repr__(self) -> str:
        return f"Subtract[{self._subtract_from}, {self._conditional}]"

    def _calculate(self, value: int) -> int:
        return self._subtract_from - value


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
