"""Prefix Trie with bounded Levenshtein edit-distance search for interactive autocomplete."""

from __future__ import annotations

from dataclasses import dataclass, field

from rare_signal.models_types import CanonicalEntity
from rare_signal.normalization.unicode_fold import fold_unicode


@dataclass
class _TrieNode:
    children: dict[str, _TrieNode] = field(default_factory=dict)
    entries: list[tuple[str, str]] = field(default_factory=list)  # (canonical_id, display_surface)


class PrefixTrieIndex:
    """Memory-bounded prefix Trie supporting exact prefix and edit-distance-1 typo recovery."""

    def __init__(self, entities: list[CanonicalEntity]) -> None:
        self.root = _TrieNode()
        for ent in entities:
            seen_keys: set[str] = set()
            for al in ent.aliases:
                key = fold_unicode(al.surface, fold_roman=False)
                if not key or key in seen_keys:
                    continue
                seen_keys.add(key)
                self._insert(key, ent.canonical_id, al.surface)

    def _insert(self, key: str, canonical_id: str, surface: str) -> None:
        node = self.root
        for ch in key:
            node = node.children.setdefault(ch, _TrieNode())
        node.entries.append((canonical_id, surface))

    def prefix_search(self, query: str, *, limit: int = 10) -> list[tuple[str, str]]:
        """Collect canonical entities matching normalized prefix."""
        if limit <= 0:
            return []
        key = fold_unicode(query, fold_roman=False)
        if not key:
            return []
        node = self.root
        for ch in key:
            nxt = node.children.get(ch)
            if nxt is None:
                return []
            node = nxt
        out: list[tuple[str, str]] = []
        seen_cids: set[str] = set()
        stack: list[_TrieNode] = [node]
        while stack and len(out) < limit:
            curr = stack.pop(0)
            for cid, surf in curr.entries:
                if cid not in seen_cids:
                    seen_cids.add(cid)
                    out.append((cid, surf))
                    if len(out) >= limit:
                        break
            for ch in sorted(curr.children.keys()):
                stack.append(curr.children[ch])
        return out

    def fuzzy_search(self, query: str, *, max_edits: int = 1, limit: int = 8) -> list[tuple[str, str, int]]:
        """Bounded Levenshtein search across Trie nodes up to max_edits."""
        if limit <= 0:
            return []
        target = fold_unicode(query, fold_roman=False)
        if not target:
            return []
        m = len(target)
        init_row = list(range(m + 1))
        hits: dict[str, tuple[str, int]] = {}

        # Preserve recursive depth-first visitation order without consuming
        # the Python call stack on long canonical aliases.
        pending = [(child, ch, init_row)
                   for ch, child in reversed(self.root.children.items())]
        while pending:
            node, ch, prev_row = pending.pop()
            curr_row = [prev_row[0] + 1]
            for j in range(1, m + 1):
                ins = curr_row[j - 1] + 1
                dele = prev_row[j] + 1
                sub = prev_row[j - 1] + (0 if target[j - 1] == ch else 1)
                curr_row.append(min(ins, dele, sub))

            if curr_row[-1] <= max_edits and node.entries:
                dist = curr_row[-1]
                for cid, surf in node.entries:
                    prev = hits.get(cid)
                    if prev is None or dist < prev[1]:
                        hits[cid] = (surf, dist)

            if min(curr_row) <= max_edits:
                pending.extend((child, next_ch, curr_row)
                               for next_ch, child in reversed(node.children.items()))

        ranked = [(cid, surf, dist) for cid, (surf, dist) in hits.items()]
        ranked.sort(key=lambda x: (x[2], x[0]))
        return ranked[:limit]
