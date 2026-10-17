"""Multi-level hierarchical taxonomy shrinkage (Global -> Category -> Entity Type)."""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.models_types import CanonicalEntity


@dataclass(frozen=True)
class HierarchicalPriorNode:
    """Shrunk familiarity, memorability, and rarity prior at one taxonomy level."""

    key: str
    count: int
    mean_familiarity: float
    mean_memorability: float
    shrinkage_factor: float


class MultiLevelTaxonomyPriors:
    """Three-level Empirical Bayes partial pooling across Global -> Category -> EntityType."""

    def __init__(self, entities: list[CanonicalEntity], *, prior_strength: float = 12.0) -> None:
        self.prior_strength = prior_strength
        n = max(1, len(entities))
        self.global_fam = sum(e.contextual_familiarity for e in entities) / n
        self.global_mem = sum(e.editorial_memorability for e in entities) / n

        by_cat: dict[str, list[CanonicalEntity]] = {}
        by_type: dict[tuple[str, str], list[CanonicalEntity]] = {}
        for e in entities:
            cat = e.categories[0] if e.categories else "General"
            by_cat.setdefault(cat, []).append(e)
            by_type.setdefault((cat, e.entity_type), []).append(e)

        self.cat_priors: dict[str, HierarchicalPriorNode] = {}
        for cat, grp in by_cat.items():
            nc = len(grp)
            w = nc / (nc + prior_strength)
            raw_fam = sum(e.contextual_familiarity for e in grp) / nc
            raw_mem = sum(e.editorial_memorability for e in grp) / nc
            self.cat_priors[cat] = HierarchicalPriorNode(
                key=cat,
                count=nc,
                mean_familiarity=round(w * raw_fam + (1.0 - w) * self.global_fam, 4),
                mean_memorability=round(w * raw_mem + (1.0 - w) * self.global_mem, 4),
                shrinkage_factor=round(w, 4),
            )

        self.type_priors: dict[tuple[str, str], HierarchicalPriorNode] = {}
        for (cat, etype), grp in by_type.items():
            nt = len(grp)
            w = nt / (nt + prior_strength * 0.6)
            parent = self.cat_priors[cat]
            raw_fam = sum(e.contextual_familiarity for e in grp) / nt
            raw_mem = sum(e.editorial_memorability for e in grp) / nt
            self.type_priors[(cat, etype)] = HierarchicalPriorNode(
                key=f"{cat}:{etype}",
                count=nt,
                mean_familiarity=round(w * raw_fam + (1.0 - w) * parent.mean_familiarity, 4),
                mean_memorability=round(w * raw_mem + (1.0 - w) * parent.mean_memorability, 4),
                shrinkage_factor=round(w, 4),
            )

    def lookup(self, category: str, entity_type: str) -> HierarchicalPriorNode:
        node = self.type_priors.get((category, entity_type))
        if node is not None:
            return node
        cat_node = self.cat_priors.get(category)
        if cat_node is not None:
            return cat_node
        return HierarchicalPriorNode(
            key="global",
            count=0,
            mean_familiarity=round(self.global_fam, 4),
            mean_memorability=round(self.global_mem, 4),
            shrinkage_factor=0.0,
        )
