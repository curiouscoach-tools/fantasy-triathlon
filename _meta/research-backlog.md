# Research Backlog - Fantasy Triathlon

## Current Focus
**Validation phase** - Replaying historical seasons to generate evidence for committee presentation.

## Open Threads
Things noticed but not yet followed up. Promote to backlog or delete after 14 days.

---

## High Priority (Validation Phase)
- [ ] Upload 2024 race results
- [ ] Build anchor pool from 2024 cross-race appearances
- [ ] Generate 2024 league tables
- [ ] Clear and replay 2025 season in chronological order
- [ ] Document how standings evolved race-by-race
- [ ] Note any surprising or controversial rankings

## Medium Priority (Post-Validation)
- [ ] Replay 2026 season when data available
- [ ] Compare predicted vs actual outcomes
- [ ] Prepare committee presentation materials
- [ ] Normalise age categories in bronze→silver (see below)

## Low Priority / Later (Post-Approval)
- [ ] SQLite persistence for production
- [ ] Admin interface for result uploads
- [ ] Age grading integration
- [ ] Aquathlon/aquabike support

## Completed
- [x] Set up vault structure
- [x] Define initial research questions
- [x] Create core question notes
- [x] Research British Triathlon regional league rules (BT East)
- [x] Investigate World Triathlon / MyTriRanking methodology
- [x] Build working prototype (models, scoring, demo)
- [x] Create implementation specification
- [x] Ingest 2025 Northern Trier results (11 races, 635 athletes)
- [x] Build gold layer data pipeline (build_gold.py)
- [x] Create interactive standings viewer (standings.html)
- [x] Implement field strength adjustment (hybrid approach)
- [x] Add combined all-distances standings
- [x] Document scoring method comparison (field-strength-analysis.md)

---

## Reference: Age Category Normalisation

When age-group standings are needed, normalise categories in `process_bronze.py`.

**Target categories:**

| Normalised | Age range |
|------------|-----------|
| U20 | Under 20 |
| Senior | 20-39 |
| Vet | 40-49 |
| Super-vet | 50-59 |
| Vintage | 60-69 |
| Super-vintage | 70+ |

**Mapping from raw data:**

| Raw format | Normalised |
|------------|------------|
| U20, Jnr, 17-19 | U20 |
| Snr, Senior, Open Senior, 20-39, 2024, 2529, 3034, 3539 | Senior |
| Vet, Vet 40, Open Vet, 40-49, 4044, 4549 | Vet |
| SVet, Vet 50, 50-59, 5054, 5559 | Super-vet |
| Vint, Vet 60, 60-69, 6064, 6569 | Vintage |
| SVint, Vet 70, 70-79, 7579 | Super-vintage |

**Notes:**
- Store both `category_raw` and `category` in silver
- Fix column parsing issues at Woodhorn Sprint and Coquet (category column offset)
- Some races (Steelman) use single letters (F, O) - may need manual mapping
