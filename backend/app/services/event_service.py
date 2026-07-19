from datetime import UTC, datetime
from typing import Any

from app.mongodb import get_events_collection


class EventService:
    """Speichert und liest flexible Event-/Log-Dokumente in MongoDB."""

    def log_event(
        self,
        event: str,
        user: str,
        details: dict[str, Any] | None = None,
        ip: str | None = None,
    ) -> dict[str, Any] | None:
        doc = {
            "event": event,
            "user": user,
            "timestamp": datetime.now(UTC).isoformat(),
            "ip": ip,
            "details": details or {},
        }
        try:
            result = get_events_collection().insert_one(doc)
            doc["_id"] = str(result.inserted_id)
            return doc
        except Exception:
            # MongoDB ist Bonus – Ausfälle dürfen Geschäftsdaten-API nicht blockieren
            return None

    def list_events(self, limit: int = 50) -> list[dict[str, Any]]:
        try:
            cursor = (
                get_events_collection()
                .find()
                .sort("timestamp", -1)
                .limit(limit)
            )
            events: list[dict[str, Any]] = []
            for doc in cursor:
                doc["_id"] = str(doc["_id"])
                events.append(doc)
            return events
        except Exception:
            return []
