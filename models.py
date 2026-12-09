from dataclasses import dataclass
from enum import StrEnum, auto
@dataclass
class TagEntry:
    name: str
    line: int

class TokenType(StrEnum):
    DOCTYPE = auto()
    COMMENT = auto()
    OPEN_TAG = auto()
    CLOSE_TAG = auto()
    TEXT = auto()
    ERROR = auto()

@dataclass
class Token:
    kind: TokenType
    value: str
    line: int
    self_closing: bool = False

@dataclass
class ValidationResult:
    is_valid: bool
    message: str
    error_line: int | None = None

