---
type: concept
created: 2026-06-06
owner:
review-by:
status: draft
tags: [scoring, benchmarking, proposals, hybrid, recommended]
---

# Hybrid Proposal: Anchor Athletes + Historical Profiles

A refined scoring system that uses **returning athletes as the calibration thread** while building historical depth over time.

## Core Insight

The course changes. The benchmarkers don't (much).

If Alice raced Smalltown in 2024 and 2025, her relative performance tells us how the courses compare - regardless of whether the bike route changed.

## How It Works

### Phase 1: Bootstrap (Season 1)

**Identify Anchor Athletes:**
- Athletes who raced 4+ regional events last season
- Spread across age groups and abilities
- Willing to be "anchors" (informal commitment to race regionally)

**Assign Initial Ratings:**
- Use last season's results to estimate ability
- Simple method: average finishing percentile across races
- Rating scale: 0-1000 (where 1000 = theoretical perfect regional performance)

**Example initial ratings:**
| Athlete | Last Season Avg Percentile | Initial Rating |
|---------|---------------------------|----------------|
| Alice | Top 8% | 920 |
| Bob | Top 25% | 750 |
| Carol | Top 40% | 600 |
| Dave | Top 15% | 850 |

### Phase 2: Race Scoring

**At each race:**

1. **Identify anchors present** (minimum 3 for valid calibration)

2. **Each anchor produces a Reference Time estimate:**
   ```
   Reference Time = Anchor's Actual Time × (1000 ÷ Anchor's Rating)
   ```

   Example: Alice (rating 920) finishes in 1:15:00
   ```
   Reference Time = 75 mins × (1000 ÷ 920) = 81.5 mins
   ```

3. **Aggregate anchor estimates:**
   - Drop highest and lowest if 5+ anchors
   - Average remaining = **Race Reference Time (RRT)**

4. **Score all athletes:**
   ```
   Score = (RRT ÷ Actual Time) × 1000
   ```

   Example: RRT = 80 mins, you finish in 88 mins
   ```
   Score = (80 ÷ 88) × 1000 = 909
   ```

### Phase 3: Rating Updates (End of Season)

**Update anchor ratings based on season performance:**
- Compare each anchor's scores across all races
- Adjust ratings toward their demonstrated ability
- New anchors can be added; inactive anchors retired

**Historical profile building:**
- Store RRT for each race/year
- Over time, build expected ranges for recurring events
- Use history to sanity-check current-year calibration

### Phase 4: Mature System (Season 3+)

**Historical cross-check:**
- If Smalltown typically produces RRT of 78-82 mins, and this year's anchors suggest 95 mins, flag for review
- Could indicate: major course change, anchor having bad days, or data error

**Course version tagging (optional):**
- If race organiser confirms "same course as 2024", weight historical data higher
- If "new bike route", rely more on anchors, less on history

## Handling Edge Cases

### Not enough anchors at a race
- Minimum 3 for full scoring
- With 1-2 anchors: provisional scores, wider uncertainty
- With 0 anchors: fallback to percentage-of-winner (flagged as "unanchored")

### Anchor has a bad day
- One outlier is dropped if 5+ anchors
- Over time, consistently bad performances update their rating downward
- Season-end adjustment smooths out single-race anomalies

### New athlete with no history
- They get scored immediately (that's the point)
- They don't become anchors until they have regional history

### Anchor moves away or retires
- Inactive for 2 seasons → removed from anchor pool
- Pool refreshed annually

### New race with no history
- Works fine - anchors calibrate it on day one
- History begins accumulating

## Data Requirements

| Data | Source | Difficulty |
|------|--------|------------|
| Race results | Race organisers, timing companies | Medium (inconsistent formats) |
| Anchor identification | Regional committee | Low |
| Initial ratings | Last season results | Low-Medium |
| Rating updates | Calculated from scores | Automated |
| Historical RRT | Stored from each race | Low (just logging) |

## Administrative Burden

**Setup (once):**
- Select initial anchor pool (~15-20 athletes)
- Calculate initial ratings from historical results
- Build spreadsheet/tool for calculations

**Per race:**
- Obtain results
- Identify which anchors competed
- Run calculation (automated once built)
- Publish scores

**End of season:**
- Update anchor ratings
- Add/remove anchors
- Archive historical data

**Estimated volunteer time:** 1-2 hours per race once established.

## Why This Works Better Than Pure Historical

| Problem | Pure Historical | Hybrid Approach |
|---------|-----------------|-----------------|
| Course changes | Breaks comparison | Anchors recalibrate |
| New courses | No baseline | Works immediately |
| Field strength varies | Not accounted for | Anchors are constant |
| Weather/conditions | Not accounted for | Anchors experience same |
| Multi-year bootstrap | Required | Optional enhancement |

## Why This Is Simpler Than MyTriRanking

| Aspect | MyTriRanking | This Proposal |
|--------|--------------|---------------|
| Reference point | World #1 (Alex Yee) | Regional anchor pool |
| Projection complexity | Estimate what Yee would do | Direct calculation from anchors |
| Data scale | National results database | Regional results only |
| Benchmarker selection | Algorithmic | Committee selection |

## Cross-Discipline Application

**This approach works for all disciplines:**
- Triathlon anchor pool
- Duathlon anchor pool
- Aquathlon anchor pool
- Aquabike anchor pool

Some athletes may be anchors in multiple disciplines (the versatile racers). Their ratings would be independent per discipline.

## Success Metrics

After Season 1, evaluate:
- Do athletes perceive scores as fair?
- Are anchor estimates consistent with each other at races?
- Do scores correlate with finishing positions (sanity check)?
- Is admin burden manageable?

## Related
- [[benchmarking-proposals]]
- [[course-variability-problem]]
- [[scoring-methodologies]]
