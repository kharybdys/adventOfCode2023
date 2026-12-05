from abc import ABC, abstractmethod
import re
from re import Pattern


class Operation(ABC):
    def apply_to(self, start: int) -> int:
        result = self._apply_to(start)
        if result > 9999:
            return start
        return result

    @abstractmethod
    def _apply_to(self, start: int) -> int:
        ...


class Ident(Operation):
    def __repr__(self):
        return f"Ident[]"

    def _apply_to(self, start: int) -> int:
        return start


class AddDigits(Operation):
    def __init__(self, digit: str):
        self._digit = digit

    def __repr__(self):
        return f"AddDigits[{self._digit}]"

    def _apply_to(self, start: int) -> int:
        start_str = str(start)
        return int(f"{start_str}{self._digit}")


class Multiply(Operation):
    def __init__(self, multiplicant: str):
        self._multiplicant = int(multiplicant)

    def __repr__(self):
        return f"Multiply[{self._multiplicant}]"

    def _apply_to(self, start: int) -> int:
        return start * self._multiplicant


class Divide(Operation):
    def __init__(self, divisor: str):
        self._divisor = int(divisor)

    def __repr__(self):
        return f"Divide[{self._divisor}]"

    def _apply_to(self, start: int) -> int:
        return start // self._divisor


class Replace(Operation):
    def __init__(self, replace_this: str, with_this: str):
        self._replace_this = replace_this
        self._with_this = with_this

    def __repr__(self):
        return f"Replace[{self._replace_this} => {self._with_this}]"

    def _apply_to(self, start: int) -> int:
        start_str = str(start)
        return int(start_str.replace(self._replace_this, self._with_this))


class Oct(Operation):
    def __repr__(self):
        return f"Oct[]"

    def _apply_to(self, start: int) -> int:
        oct_digits_reversed = []
        while start >= 8:
            oct_digits_reversed.append(start % 8)
            start = start // 8
        oct_digits_reversed.append(start)

        return int("".join(map(str, reversed(oct_digits_reversed))))


class Backspace(Operation):
    def __repr__(self):
        return f"Backspace[]"

    def _apply_to(self, start: int) -> int:
        start_str = str(start)
        if len(start_str) == 1:
            return 0
        else:
            return int(start_str[:-1])


_PATTERN_TO_OPERATION: dict[Pattern, type[Operation]] = {
    re.compile(r"\[(\d+)]"): AddDigits,
    re.compile(r"\[\*(\d+)]"): Multiply,
    re.compile(r"\[/(\d+)]"): Divide,
    re.compile(r"\[(\d+)->(\d+)]"): Replace,
    re.compile(r"\[oct]"): Oct,
    re.compile(r"\[bksp]"): Backspace,
}


def parse_operation(operation_str: str) -> Operation:
    for pattern, operation_cls in _PATTERN_TO_OPERATION.items():
        if matched := pattern.fullmatch(operation_str):
            return operation_cls(*matched.groups())
