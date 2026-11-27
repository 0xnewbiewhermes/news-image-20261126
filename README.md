# World in One Day — Thursday, 26 November 2026

[![Bounty](https://img.shields.io/badge/make.fun-news--image--20261126-1D4ED8?style=flat-square)](https://make.fun/bounty/news-image-20261126)
[![License: MIT](https://img.shields.io/badge/license-MIT-15803D?style=flat-square)](./LICENSE)
[![Format](https://img.shields.io/badge/image-1024x1024_PNG-B45309?style=flat-square)](#)

A single `1024x1024` editorial news broadsheet summarizing **Thursday, 26 November 2026 (00:00–23:59 UTC)** for the [make.fun `news-image-20261126` bounty](https://make.fun/bounty/news-image-20261126).

## Editorial Design
- **Strict single-day boundary**: 38 verified unique stories strictly from Thursday, 26 November 2026, paired with an explicit `DATE CHECK · LEFT OUT` audit box excluding prior-day (Nov 25) and next-day (Nov 27) stories.
- **Global & topical breadth**: Covers all 7 inhabited continents across 9 full-name regions and 12+ news beats (macro/ECB, Middle East security, US extreme weather, Gaza, Latin America diplomacy, Southeast Asian markets, Horn of Africa, paleontology, World Bank finance, Oceania trade, NFL sports, maritime trade, climate, space law, culture).
- **Epistemic transparency**: Every story carries an explicit verification badge (`OFFICIAL`, `CONFIRMED`, `REPORTED`, `CLAIM`) with named sources.
- **Deterministic output**: `main.ts` uses Node 22+ standard library only (`import.meta.dirname`) and deterministically writes `entry.png` to `MAKEFUN_OUTPUT_DIR` (or `/output`).

## Reproduction
```bash
# Regenerate HTML + entry.png via headless Edge (optional during authoring)
python build_broadsheet.py

# Deterministic competition entrypoint (Node 22+ stdlib only)
MAKEFUN_OUTPUT_DIR=./out node main.ts
```
