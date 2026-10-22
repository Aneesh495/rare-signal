"""Bipartite alias-to-canonical graph for collision neighborhoods and obsolete redirects.

Tracks relationships between normalized lexical surfaces and CanonicalEntity nodes so
retrieval, scoring, and UI discrepancy views can prove which forms share an entity and
which collide across distinct types (e.g., Quetzal bird vs. Quetzal currency).
"""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.normalization.unicode_fold import fold_unicode


@dataclass(frozen=True)
class AliasEdge:
    """Directed edge linking one normalized surface to a canonical entity."""

    surface_norm: str
    raw_surface: str
    canonical_id: str
    entity_type: str
    language: str
    script: str
    is_obsolete: bool
    redirect_surface: str | None = None


@dataclass(frozen=True)
class DisambiguationReport:
    """Resolution summary for a surface query across aliases and collisions."""

    raw_query: str
    normalized_query: str
    matched_entities: tuple[str, ...]
    collision_types: tuple[str, ...]
    is_ambiguous: bool
    obsolete_redirects: tuple[tuple[str, str], ...]
    neighborhood_surfaces: tuple[str, ...]


class AliasResolutionGraph:
    """Bipartite graph of lexical surfaces and canonical entities."""

    def __init__(self, kb: KnowledgeBase) -> None:
        self.kb = kb
        self.surface_to_edges: dict[str, list[AliasEdge]] = {}
        self.entity_to_surfaces: dict[str, set[str]] = {}
        self._build_graph()

    def _build_graph(self) -> None:
        for ent in self.kb.entities:
            surfaces = self.entity_to_surfaces.setdefault(ent.canonical_id, set())
            surfaces.add(ent.normalized_name)
            self.surface_to_edges.setdefault(ent.normalized_name, []).append(
                AliasEdge(
                    surface_norm=ent.normalized_name,
                    raw_surface=ent.display_name,
                    canonical_id=ent.canonical_id,
                    entity_type=ent.entity_type,
                    language=ent.language,
                    script="Latin",
                    is_obsolete=False,
                    redirect_surface=None,
                )
            )
            for alias in ent.aliases:
                sn = alias.normalized or fold_unicode(alias.surface)
                if not sn:
                    continue
                surfaces.add(sn)
                edges = self.surface_to_edges.setdefault(sn, [])
                if not any(e.canonical_id == ent.canonical_id and e.raw_surface == alias.surface for e in edges):
                    edges.append(
                        AliasEdge(
                            surface_norm=sn,
                            raw_surface=alias.surface,
                            canonical_id=ent.canonical_id,
                            entity_type=ent.entity_type,
                            language=alias.language,
                            script=alias.script,
                            is_obsolete=alias.is_obsolete,
                            redirect_surface=alias.canonical_redirect_surface,
                        )
                    )

    def resolve_surface(self, surface: str) -> DisambiguationReport:
        """Trace a surface through normalized aliases, obsolete redirects, and collisions."""
        norm = fold_unicode(surface)
        edges = self.surface_to_edges.get(norm, [])
        cids: list[str] = []
        types: list[str] = []
        redirects: list[tuple[str, str]] = []
        neighbors: set[str] = set()

        for edge in edges:
            if edge.canonical_id not in cids:
                cids.append(edge.canonical_id)
            if edge.entity_type not in types:
                types.append(edge.entity_type)
            if edge.is_obsolete:
                target = edge.redirect_surface or (
                    self.kb.by_id[edge.canonical_id].display_name
                    if edge.canonical_id in self.kb.by_id
                    else edge.canonical_id
                )
                redirects.append((edge.raw_surface, target))
            neighbors |= self.entity_to_surfaces.get(edge.canonical_id, set())

        neighbors.discard(norm)
        return DisambiguationReport(
            raw_query=surface,
            normalized_query=norm,
            matched_entities=tuple(cids),
            collision_types=tuple(sorted(types)),
            is_ambiguous=len(cids) > 1,
            obsolete_redirects=tuple(redirects),
            neighborhood_surfaces=tuple(sorted(neighbors)[:16]),
        )

    def list_collisions(self, *, limit: int = 50) -> list[tuple[str, tuple[str, ...]]]:
        """Return multi-entity colliding surfaces sorted by collision degree."""
        rows: list[tuple[str, tuple[str, ...]]] = []
        for surf, edges in self.surface_to_edges.items():
            uniq = tuple(sorted({e.canonical_id for e in edges}))
            if len(uniq) > 1:
                rows.append((surf, uniq))
        rows.sort(key=lambda item: (-len(item[1]), item[0]))
        return rows[:limit]

    def share_canonical_identity(self, surface_a: str, surface_b: str) -> bool:
        """Return True when two lexical surfaces map to at least one common canonical entity."""
        na = fold_unicode(surface_a)
        nb = fold_unicode(surface_b)
        cids_a = {e.canonical_id for e in self.surface_to_edges.get(na, [])}
        cids_b = {e.canonical_id for e in self.surface_to_edges.get(nb, [])}
        return bool(cids_a & cids_b)
