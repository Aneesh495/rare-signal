# ADR-003: Multilingual Canonicalization and Obsolete Entity Alias Tracking

## Status
Accepted

## Context
Geographic, chemical, and historical answers appear across exonyms (`Wien` / `Vienna`), diacritics (`Sao Paulo` / `São Paulo`), and obsolete historical names (`Ceylon` / `Sri Lanka`). Without canonical folding, synonym variants split probability mass and distort tier depth scoring.

## Decision
Normalize all surfaces via Unicode NFKD folding, confusable homoglyph guards, transliteration tables, and an explicit canonical `AliasGraph`. Obsolete or deprecated surfaces retain provenance caveats (`obsolete_caveat`) instead of being merged blindly.

## Consequences
Rank lists and game scoring deduplicate aliases under one `canonical_id` while preventing double-counting of synonymous answers.
