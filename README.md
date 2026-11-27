# World in One Day — Thursday, 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/0xnewbiewhermes/news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/0xnewbiewhermes/news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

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
