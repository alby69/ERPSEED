from dataclasses import dataclass
from typing import Generic, TypeVar


T = TypeVar("T")


@dataclass(frozen=True)
class Error:
    code: str
    message: str


@dataclass(frozen=True)
class Result(Generic[T]):
    value: T | None = None
    error: Error | None = None

    @classmethod
    def ok(cls, value: T):
        return cls(value=value)

    @classmethod
    def fail(cls, code: str, message: str):
        return cls(error=Error(code=code, message=message))

    @property
    def is_ok(self):
        return self.error is None
