"""Mechanism-first recovery path: evidence informs readiness, not possibility."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Candidate:
    name: str
    mechanism: str
    expected_effect: float
    permission: bool = False
    rollback: bool = False


def admit(candidate: Candidate) -> str:
    if not candidate.permission or not candidate.rollback:
        return "BLOCKED"
    if not candidate.mechanism.strip() or candidate.expected_effect <= 0:
        return "REJECTED"
    return "EXPLORATION"
