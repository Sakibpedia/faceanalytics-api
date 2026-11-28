"""Consent-aware analytics for locally processed face events."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone

@dataclass(frozen=True)
class FaceEvent:
    """One face observation produced by a local detector/recognizer."""

    subject_id: str
    label: str
    confidence: float
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

class ConsentError(ValueError):
    """Raised when an event is recorded for a subject without consent."""

class AnalyticsStore:
    """Append-only store that refuses to record unconsented subjects."""

    def __init__(self, consented=()):
        self._consented = set(consented)
        self._events = []

    def grant(self, subject_id: str) -> None:
        self._consented.add(subject_id)

    def revoke(self, subject_id: str) -> None:
        self._consented.discard(subject_id)
        self._events = [e for e in self._events if e.subject_id != subject_id]

    def record(self, event: FaceEvent) -> None:
        if event.subject_id not in self._consented:
            raise ConsentError(f"no consent on record for {event.subject_id!r}")
        if not 0.0 <= event.confidence <= 1.0:
            raise ValueError("confidence must be between 0 and 1")
        self._events.append(event)

    def counts_by_label(self) -> dict[str, int]:
        return dict(Counter(e.label for e in self._events))

    def per_subject(self) -> dict[str, int]:
        return dict(Counter(e.subject_id for e in self._events))

    def mean_confidence(self) -> float:
        if not self._events:
            return 0.0
        return sum(e.confidence for e in self._events) / len(self._events)

    def summary(self) -> dict:
        return {
            "events": len(self._events),
            "labels": self.counts_by_label(),
            "subjects": self.per_subject(),
            "mean_confidence": round(self.mean_confidence(), 4),
        }
