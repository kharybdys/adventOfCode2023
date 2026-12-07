import re
from abc import ABC, abstractmethod


class Hint(ABC):

    def __init__(self, ident: str):
        self.ident = ident
        self.coords: tuple[int, int] | None = None

    def is_ready(self) -> bool:
        return self.coords is not None

    @abstractmethod
    def get_related_identifiers(self) -> list[str]:
        ...

    @abstractmethod
    def calculate_and_set_coords(self, related_coords: dict[str, tuple[int, int]]):
        ...


class At(Hint):
    PATTERN = re.compile(r"(?P<ident>\w+) is at (?P<x>[-+]?\d+),(?P<y>[-+]?\d+)")

    def __init__(self, ident: str, coords: tuple[int, int]):
        super().__init__(ident)
        self.coords = coords

    def __repr__(self):
        return f"At[{self.ident} at {self.coords}]"

    def get_related_identifiers(self) -> list[str]:
        return []

    def calculate_and_set_coords(self, related_coords: dict[str, tuple[int, int]]):
        pass


class Distance(Hint):
    PATTERN = re.compile(r"(?P<ident>\w+) is (?P<x>[-+]?\d+),(?P<y>[-+]?\d+) from (?P<from_ident>\w+)")

    def __init__(self, ident: str, distance: tuple[int, int], from_identifier: str):
        super().__init__(ident)
        self._distance = distance
        self._from_identifier = from_identifier

    def __repr__(self):
        return f"Distance[{self.ident} at {self.coords}, distance from {self._from_identifier} is {self._distance}]"

    def get_related_identifiers(self) -> list[str]:
        return [self._from_identifier]

    def calculate_and_set_coords(self, related_coords: dict[str, tuple[int, int]]):
        from_coords = related_coords[self._from_identifier]
        self.coords = (self._distance[0] + from_coords[0], self._distance[1] + from_coords[1])
        print(f"Just calculated my coords: {self}")


class Between(Hint):
    PATTERN = re.compile(r"(?P<ident>\w+) is between (?P<between_1>\w+) and (?P<between_2>\w+)")

    def __init__(self, ident: str, between_1: str, between_2: str):
        super().__init__(ident)
        self._between_1 = between_1
        self._between_2 = between_2

    def __repr__(self):
        return f"Distance[{self.ident} at {self.coords}, between {self._between_1} and {self._between_2}]"

    def get_related_identifiers(self) -> list[str]:
        return [self._between_1, self._between_2]

    def calculate_and_set_coords(self, related_coords: dict[str, tuple[int, int]]):
        b1_coords = related_coords[self._between_1]
        b2_coords = related_coords[self._between_2]
        self.coords = ((b1_coords[0] + b2_coords[0]) // 2, (b1_coords[1] + b2_coords[1]) // 2)
        print(f"Just calculated my coords: {self}")


def parse_hint(line: str) -> Hint:
    if matched := At.PATTERN.fullmatch(line):
        return At(
            ident=matched.group("ident"),
            coords=(int(matched.group("x")),
                    int(matched.group("y"))),
        )
    elif matched := Distance.PATTERN.fullmatch(line):
        return Distance(
            ident=matched.group("ident"),
            distance=(int(matched.group("x")),
                      int(matched.group("y"))),
            from_identifier=matched.group("from_ident"),
        )
    elif matched := Between.PATTERN.fullmatch(line):
        return Between(
            ident=matched.group("ident"),
            between_1=matched.group("between_1"),
            between_2=matched.group("between_2"),
        )
    else:
        raise ValueError(f"Cannot match to pattern: {line}")
