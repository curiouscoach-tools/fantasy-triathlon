# Regional League Scoring Engine - Prototype

A working prototype of the anchor-based scoring system for regional multi-sport leagues.

## Quick Start

```bash
cd prototype
python3 demo.py
```

## Files

| File | Purpose |
|------|---------|
| `models.py` | Data models (Athlete, Anchor, Race, Result, Standing) |
| `scoring.py` | Core scoring engine with all algorithms |
| `sample_data.py` | Realistic sample data (20 athletes, 5 anchors, 3 races) |
| `demo.py` | Demonstration script |

## How It Works

### 1. Anchor-Based Calibration

Each race is calibrated using "anchor" athletes - athletes with known, stable ability ratings.

When an anchor finishes a race, their time implies a **reference time** - what a theoretical "1000-rated" athlete would achieve:

```
Reference Time = Anchor's Time × (1000 ÷ Anchor's Rating)
```

Multiple anchors produce multiple estimates, which are weighted by confidence and averaged.

### 2. Scoring

All finishers are scored against the reference time:

```
Score = (Reference Time ÷ Your Time) × 1000
```

- Score of 1000 = matched the reference
- Score of 900 = 10% slower than reference
- Score of 1100 = 10% faster than reference

### 3. Calibration Quality

| Anchors Present | Quality | Notes |
|-----------------|---------|-------|
| 5+ | HIGH (if low spread) | Outliers trimmed |
| 3-4 | MEDIUM | Direct average |
| 1-2 | UNCALIBRATED | Falls back to % of winner |
| 0 | UNCALIBRATED | Uses winner time as reference |

### 4. League Standings

- Best N scores count (default: 3)
- Minimum races required for eligibility (default: 3)
- Separate tables by gender/category

## Sample Data

The demo includes:

- **20 athletes** across 4 clubs
- **5 anchors** with ratings from 600-920
- **3 races**: 2 sprints, 1 standard distance

### Anchor Pool

| Athlete | Rating | Description |
|---------|--------|-------------|
| Alice Thompson | 920 | Strong F50 |
| Bob Harrison | 880 | Strong M50 |
| Frank Roberts | 720 | Mid-pack M60 |
| Isla Brown | 680 | Mid-pack F50 |
| Nathan Evans | 600 | Steady M60 |

### Races

| Race | Anchors | Calibration |
|------|---------|-------------|
| Tees Barrage Sprint | 5 | Anchored (but high spread) |
| Durham Cathedral Standard | 3 | Anchored |
| Northumberland Sprint | 2 | Uncalibrated (fallback) |

## What the Demo Shows

1. **Race 1**: Full anchor calibration with 5 anchors
2. **Race 2**: Calibration works across different distances
3. **Race 3**: Graceful fallback when not enough anchors
4. **Standings**: Eligibility rules and best-N scoring

## Observations

The sample data shows realistic anchor spread - different ability levels produce different reference time estimates. The system handles this by:

- Weighting by confidence
- Trimming outliers when 5+ anchors present
- Flagging calibration quality

High spread suggests anchor ratings may need tuning over time.

## Next Steps

This prototype demonstrates the core algorithms. To make it production-ready:

1. **Add results ingestion** - Parse CSV/Excel from timing companies
2. **Add athlete matching** - Fuzzy matching for name variations
3. **Add persistence** - SQLite database instead of in-memory
4. **Add web interface** - For non-technical operation
5. **Add rating updates** - End-of-season anchor recalibration

## Requirements

- Python 3.10+
- No external dependencies (stdlib only)
