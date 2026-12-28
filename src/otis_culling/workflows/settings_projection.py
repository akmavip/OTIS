"""Project validated preferences without adding domain-only fields to worker cache keys."""

from dataclasses import fields

from ..core import CullingSettings as WorkerSettings
from ..domain.settings import CullingSettings as DomainSettings
from ..domain.settings import serialize_settings


def worker_settings(settings: DomainSettings, *, queued: bool = False) -> WorkerSettings:
    """Preserve the queue's serialized enum values and the direct caller's native values."""
    names = [field.name for field in fields(WorkerSettings)]
    if queued:
        payload = serialize_settings(settings)
        payload["destination_root"] = settings.destination_root
        return WorkerSettings(**{name: payload[name] for name in names})
    return WorkerSettings(**{name: getattr(settings, name) for name in names})
