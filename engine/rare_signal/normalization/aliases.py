"""Alias collision detection and canonical-identity disambiguation."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AliasCollisionReport:
    """Describes an ambiguous surface string shared across multiple canonical entities."""

    normalized_surface: str
    candidate_ids: tuple[str, ...]
    candidate_types: tuple[str, ...]
    is_collision: bool


class AliasCollisionIndex:
    """Tracks surface-to-canonical-ID mappings to prevent alias double-counting and homonym confusion."""

    def __init__(self) -> None:
        self._surface_to_ids: dict[str, list[str]] = {}
        self._id_to_type: dict[str, str] = {}

    def register(self, normalized_surface: str, canonical_id: str, entity_type: str) -> None:
        self._id_to_type[canonical_id] = entity_type
        bucket = self._surface_to_ids.setdefault(normalized_surface, [])
        if canonical_id not in bucket:
            bucket.append(canonical_id)

    def inspect(self, normalized_surface: str) -> AliasCollisionReport:
        ids = tuple(self._surface_to_ids.get(normalized_surface, ()))
        types = tuple(self._id_to_type.get(cid, "unknown") for cid in ids)
        return AliasCollisionReport(
            normalized_surface=normalized_surface,
            candidate_ids=ids,
            candidate_types=types,
            is_collision=len(ids) > 1,
        )

    def resolve_for_types(
        self,
        normalized_surface: str,
        allowed_types: tuple[str, ...],
    ) -> tuple[str, ...]:
        """Filter colliding canonical IDs by expected DSL entity types."""
        ids = self._surface_to_ids.get(normalized_surface, [])
        if not allowed_types:
            return tuple(ids)
        allowed_set = set(allowed_types)
        filtered = [cid for cid in ids if self._id_to_type.get(cid) in allowed_set]
        return tuple(filtered)

    def all_collisions(self) -> list[AliasCollisionReport]:
        return [
            self.inspect(surf)
            for surf, ids in sorted(self._surface_to_ids.items())
            if len(ids) > 1
        ]
