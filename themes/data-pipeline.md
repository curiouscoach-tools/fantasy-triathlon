# Data Pipeline - Map of Content

How to process race results into league standings.

## Quick Reference

```
Raw CSVs → process_bronze.py → silver/ → build_gold.py → gold/ → standings.html
```

| Step | Input | Script | Output |
|------|-------|--------|--------|
| 1. Collect | Timing company exports | (manual download) | `data/bronze/*.tsv` |
| 2. Parse | Bronze TSVs | `process_bronze.py` | `data/silver/*.json` |
| 3. Score | Silver JSONs | `build_gold.py` | `data/gold/*.json` |
| 4. View | Gold JSONs | `standings.html` | Interactive tables |

---

## Step-by-Step Guide

### 1. Collect Raw Results

Download results from timing companies and save as tab-separated:
- RaceOrganiser exports
- ResultsBase exports
- Other timing formats

Save to `prototype/data/bronze/` with descriptive names:
```
{venue}_{year}_{discipline}_{distance}.tsv
```

Example: `woodhorn_2025_triathlon_sprint.tsv`

### 2. Process Bronze → Silver

```bash
cd prototype
python3 process_bronze.py
```

**What it does:**
- Reads all TSVs from `data/bronze/`
- Extracts athlete info (name, club, gender, times)
- Normalises formats
- Writes per-race JSON to `data/silver/`

**Configuration:** Race metadata is defined at the top of `process_bronze.py` - update this when adding new races.

### 3. Build Gold Layer

```bash
python3 build_gold.py
```

**What it does:**
- Reads all silver JSON files
- Resolves athlete identities (fuzzy matching)
- Calculates field strength (hybrid anchor/size method)
- Scores all results (percentage of winner × field factor)
- Generates standings (best N of M races)
- Writes to `data/gold/`:
  - `athletes.json` - Master athlete list
  - `races.json` - Race metadata with field stats
  - `results.json` - All scored results
  - `standings.json` - League tables by category

### 4. View Standings

```bash
python3 -m http.server 8000
# Open http://localhost:8000/standings.html
```

**Features:**
- Filter by discipline, distance, gender
- Search by name or club
- Click athlete to see race breakdown
- Sort by any column

---

## Data Layer Reference

### Bronze (`data/bronze/`)
Raw TSV files as downloaded from timing companies. Untransformed.

### Silver (`data/silver/`)
One JSON file per race. Normalised structure:
```json
{
  "race_id": "woodhorn_2025_triathlon_sprint",
  "results": [
    {"name": "...", "club": "...", "gender": "...", "time_seconds": 4823}
  ]
}
```

### Gold (`data/gold/`)
Aggregated, scored, ready for display:
- `athletes.json` - Identity-resolved athletes
- `races.json` - Race metadata + field strength
- `results.json` - Scored results with points
- `standings.json` - League tables

---

## Key Concepts

### Field Strength (Hybrid Method)

| Anchors | Method | Confidence |
|---------|--------|------------|
| 15+ | Anchor-based | HIGH |
| 5-14 | Blend anchor + size | MEDIUM |
| 0-4 | Size-based estimate | LOW |

**Size formula:** `field_factor = 0.9417 + 0.000435 × finishers`

See [[prototype/field-strength-analysis]] for detailed comparison.

### Scoring Formula

```
points = 1000 × field_factor × (winner_time / athlete_time)
```

### Standings Rules

- Minimum 2 races to qualify
- Ranked by average of best 2 results
- Separate tables for each discipline/distance/gender combination
- "All distances" combines sprint/standard/middle

---

## Files Reference

### Active Scripts

| File | Purpose | Run when... |
|------|---------|-------------|
| `process_bronze.py` | Parse TSVs to silver | New race results added |
| `build_gold.py` | Generate gold + standings | After silver updated |

### Archived Scripts

Located in `prototype/_archive/`. These were used during development but are now superseded by `build_gold.py`:

| File | Original purpose |
|------|------------------|
| `analyze_anchors.py` | Field strength exploration |
| `analyze_anchors_v2.py` | Refined anchor analysis |
| `analyze_course_profile.py` | Course difficulty analysis |
| `analyze_v3.py` | Combined analysis |
| `find_anchors.py` | Identify anchor athletes |
| `models.py` | Original data models |
| `scoring.py` | Original scoring engine |
| `parsers.py` | Original parsers |
| `sample_data.py` | Synthetic test data |
| `demo.py` | Conceptual demo |
| `demo_real_data.py` | Real data demo |

### Documentation

| File | Purpose |
|------|---------|
| `README.md` | Overview + roadmap |
| `GOLD_LAYER_DESIGN.md` | Technical specification |
| `field-strength-analysis.md` | Scoring method comparison |

---

## Troubleshooting

### "No athletes qualify"
- Check minimum races requirement (default: 2)
- Verify gender filter matches data (Male/Female)

### Identity mismatch
- Same person split into multiple IDs
- Check for inconsistent club data across races
- Fix in `build_gold.py` identity resolution

### Field strength looks wrong
- Check anchor count in `races.json`
- Low anchors = size-based estimate (less accurate)

---

## Related

- [[prototype/README]] - Roadmap and status
- [[prototype/GOLD_LAYER_DESIGN]] - Technical specification
- [[prototype/field-strength-analysis]] - Scoring method comparison
- [[_meta/research-backlog]] - Next steps
