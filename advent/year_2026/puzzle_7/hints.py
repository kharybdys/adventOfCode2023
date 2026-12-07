import re
from abc import ABC, abstractmethod
from collections.abc import Generator
from typing import Self


class Hint(ABC):

    def __init__(self, ident: str):
        self.ident = ident
        self.coords: tuple[int, int] | None = None

    @abstractmethod
    def get_related_identifiers(self) -> set[str]:
        ...

    @abstractmethod
    def calculate_and_set_coords(self, related_coords: dict[str, tuple[int, int]]):
        ...

    def verify_or_set_coords(self, coords: tuple[int, int]):
        if self.coords is not None:
            if self.coords != coords:
                raise ValueError(f"Inconsistency, asked to set {coords} on {self}")
        else:
            self.coords = coords


class At(Hint):
    PATTERN = re.compile(r"(?P<ident>\w+) is at (?P<x>[-+]?\d+),(?P<y>[-+]?\d+)")

    def __init__(self, ident: str, coords: tuple[int, int] | None):
        super().__init__(ident)
        self.coords = coords

    def __repr__(self):
        return f"At[{self.ident} at {self.coords}]"

    def get_related_identifiers(self) -> set[str]:
        return set()

    def calculate_and_set_coords(self, related_coords: dict[str, tuple[int, int]]):
        pass


class Distance(Hint):
    PATTERN = re.compile(r"(?P<ident>\w+) is (?P<x>[-+]?\d+),(?P<y>[-+]?\d+) from (?P<from_ident>\w+)")

    def __init__(self, ident: str, distance: tuple[int, int], from_identifier: str):
        super().__init__(ident)
        self.distance = distance
        self.from_ident = from_identifier

    def __repr__(self):
        return f"Distance[{self.ident} at {self.coords}, distance from {self.from_ident} is {self.distance}]"

    def get_related_identifiers(self) -> set[str]:
        return {self.from_ident}

    def calculate_and_set_coords(self, related_coords: dict[str, tuple[int, int]]):
        from_coords = related_coords[self.from_ident]
        self.coords = (self.distance[0] + from_coords[0], self.distance[1] + from_coords[1])
        print(f"Just calculated my coords: {self}")

    def invert(self) -> Self:
        return Distance(
            ident=self.from_ident,
            distance=(-1 * self.distance[0], -1 * self.distance[1]),
            from_identifier=self.ident,
        )


class DoubleSofar(Hint):
    """ from -> to -> ident are equal distances """
    def __init__(self, ident: str, from_identifier: str, to_identifier: str):
        super().__init__(ident)
        self.from_ident = from_identifier
        self.to_ident = to_identifier

    def __repr__(self):
        return f"DoubleSofar[{self.ident} at {self.coords}, double from {self.from_ident} to {self.to_ident}]"

    def get_related_identifiers(self) -> set[str]:
        return {self.from_ident, self.to_ident}

    def calculate_and_set_coords(self, related_coords: dict[str, tuple[int, int]]):
        print(f"{related_coords=}")
        from_coords = related_coords[self.from_ident]
        to_coords = related_coords[self.to_ident]
        self.coords = (2 * from_coords[0] - to_coords[0], 2 * from_coords[1] - to_coords[1])
        print(f"Just calculated my coords: {self}")


class Between(Hint):
    PATTERN = re.compile(r"(?P<ident>\w+) is between (?P<between_1>\w+) and (?P<between_2>\w+)")

    def __init__(self, ident: str, between_1: str, between_2: str):
        super().__init__(ident)
        self.between_1 = between_1
        self.between_2 = between_2

    def __repr__(self):
        return f"Between[{self.ident} at {self.coords}, between {self.between_1} and {self.between_2}]"

    def get_related_identifiers(self) -> set[str]:
        return {self.between_1, self.between_2}

    def calculate_and_set_coords(self, related_coords: dict[str, tuple[int, int]]):
        b1_coords = related_coords[self.between_1]
        b2_coords = related_coords[self.between_2]
        self.coords = ((b1_coords[0] + b2_coords[0]) // 2, (b1_coords[1] + b2_coords[1]) // 2)
        print(f"Just calculated my coords: {self}")

    def generate_double_sofars(self) -> Generator[DoubleSofar, None, None]:
        yield DoubleSofar(
            ident=self.between_1,
            from_identifier=self.between_2,
            to_identifier=self.ident,
        )
        yield DoubleSofar(
            ident=self.between_2,
            from_identifier=self.between_1,
            to_identifier=self.ident,
        )


def parse_hint(line: str) -> Generator[Hint, None, None]:
    if matched := At.PATTERN.fullmatch(line):
        yield At(
            ident=matched.group("ident"),
            coords=(int(matched.group("x")),
                    int(matched.group("y"))),
        )
    elif matched := Distance.PATTERN.fullmatch(line):
        distance = Distance(
            ident=matched.group("ident"),
            distance=(int(matched.group("x")),
                      int(matched.group("y"))),
            from_identifier=matched.group("from_ident"),
        )
        yield distance
        yield distance.invert()

    elif matched := Between.PATTERN.fullmatch(line):
        between = Between(
            ident=matched.group("ident"),
            between_1=matched.group("between_1"),
            between_2=matched.group("between_2"),
        )
        yield between
        yield from between.generate_double_sofars()
    else:
        raise ValueError(f"Cannot match to pattern: {line}")
