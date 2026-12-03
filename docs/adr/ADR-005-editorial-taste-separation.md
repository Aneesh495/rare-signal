# ADR-005: Separation of Popularity Priors from Curated Editorial Taste

## Status
Accepted

## Context
Low corpus familiarity does not guarantee a high trivia reward. Curators regularly elevate striking, memorable, or canonical niche answers over obscure technical strings of equal frequency, producing inverse misses where naive rarity models fail.

## Decision
Model editorial top-tier likelihood (`P(top_editorial | accepted)`) separately from conditional five-tier ordinal payouts (`P(tier | accepted)`), incorporating editorial memorability, prototype salience, and category hierarchies alongside IPW cohort debiasing.

## Consequences
Models explicitly capture why a mid-frequency canonical entity beats an ultra-rare obscure alias for top-tier curation, documented empirically via automated miss-case extraction.
