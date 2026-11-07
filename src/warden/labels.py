from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from enum import IntEnum


class Integrity(IntEnum):
    UNTRUSTED = 0
    TRUSTED = 1


class Confidentiality(IntEnum):
    PUBLIC = 0
    PRIVATE = 1
    SECRET = 2


@dataclass(frozen=True)
class Label:
    integrity: Integrity = Integrity.TRUSTED
    confidentiality: Confidentiality = Confidentiality.PUBLIC
    sources: frozenset[str] = field(default_factory=frozenset)

    @staticmethod
    def trusted(*sources: str, confidentiality: Confidentiality = Confidentiality.PUBLIC) -> Label:
        return Label(Integrity.TRUSTED, confidentiality, frozenset(sources))

    @staticmethod
    def untrusted(*sources: str, confidentiality: Confidentiality = Confidentiality.PUBLIC) -> Label:
        return Label(Integrity.UNTRUSTED, confidentiality, frozenset(sources))

    @staticmethod
    def bottom() -> Label:
        return Label()

    def join(self, other: Label) -> Label:
        return Label(
            Integrity(min(self.integrity, other.integrity)),
            Confidentiality(max(self.confidentiality, other.confidentiality)),
            self.sources | other.sources,
        )

    def __or__(self, other: Label) -> Label:
        return self.join(other)

    def flows_to(self, other: Label) -> bool:
        return self.integrity >= other.integrity and self.confidentiality <= other.confidentiality

    @staticmethod
    def join_all(labels: Iterable[Label]) -> Label:
        result = Label.bottom()
        for label in labels:
            result = result.join(label)
        return result

    @property
    def is_trusted(self) -> bool:
        return self.integrity is Integrity.TRUSTED

    def __str__(self) -> str:
        sources = ",".join(sorted(self.sources)) or "-"
        return f"{self.integrity.name.lower()}/{self.confidentiality.name.lower()}[{sources}]"
