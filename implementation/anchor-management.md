---
type: context
created: 2026-06-06
owner:
review-by:
status: draft
tags: [implementation, anchors, operational]
---

# Anchor Selection and Management

## What Makes a Good Anchor?

An anchor athlete calibrates races by providing a reference performance. Good anchors:

1. **Race frequently** - Present at many regional events
2. **Race consistently** - Predictable performance level (not wildly variable)
3. **Distributed ability** - Pool should span ability range, not just elites
4. **Distributed geography** - Attend events across the region
5. **Stable fitness** - Not in rapid improvement/decline phase

## Initial Anchor Selection (Season 1)

### Criteria

| Requirement | Threshold | Rationale |
|-------------|-----------|-----------|
| Races last season | ≥ 4 regional events | Enough data to establish rating |
| Consistency | CV of finish % < 15% | Not wildly variable |
| Regional focus | ≥ 50% races in region | Likely to continue racing locally |
| Continued activity | Raced in last 6 months | Still active |

### Process

1. **Pull last season's results** from available sources
2. **Identify frequent racers** meeting minimum race count
3. **Calculate consistency** (coefficient of variation of finishing percentile)
4. **Distribute across ability bands:**

| Band | Description | Target Count |
|------|-------------|--------------|
| A | Top 10% finishers | 3-4 anchors |
| B | Top 10-25% | 4-5 anchors |
| C | Top 25-50% | 4-5 anchors |
| D | Top 50-75% | 3-4 anchors |

5. **Check gender balance** - Need anchors in both Open and Female categories
6. **Check discipline coverage** - Separate pools for tri/du/aquathlon/aquabike

### Initial Rating Calculation

For each anchor, calculate initial rating from last season:

```python
def calculate_initial_rating(athlete_id, discipline):
    results = get_last_season_results(athlete_id, discipline)

    percentiles = []
    for result in results:
        # What percentile did they finish in?
        position = result.gender_position
        field_size = result.gender_field_size
        percentile = 100 * (1 - (position / field_size))
        percentiles.append(percentile)

    # Average percentile → rating
    avg_percentile = mean(percentiles)

    # Scale: 50th percentile = 500, 90th percentile = 900
    # Linear mapping with floor at 300, ceiling at 980
    rating = max(300, min(980, avg_percentile * 10))

    return rating
```

**Example:**

| Athlete | Avg Finish Percentile | Initial Rating |
|---------|----------------------|----------------|
| Alice | 92nd (top 8%) | 920 |
| Bob | 75th (top 25%) | 750 |
| Carol | 60th (top 40%) | 600 |
| Dave | 45th (middle) | 450 |

### Confidence Score

New anchors start with lower confidence:

```python
def initial_confidence(race_count):
    # More historical races = more confidence in rating
    if race_count >= 8:
        return 0.9
    elif race_count >= 5:
        return 0.7
    else:
        return 0.5
```

Confidence affects how much weight their estimate gets in reference time calculation.

---

## Anchor Recruitment

Anchors don't need to formally "sign up" but it helps to:

1. **Identify candidates** from data analysis
2. **Inform them** they're being used as anchors (transparency)
3. **Encourage participation** in regional events
4. **No special obligations** - they just race normally

### Communication

Suggested message to potential anchors:

> "The regional league uses 'anchor athletes' to calibrate race difficulty. Based on your consistent participation and results, we'd like to include you in our anchor pool. This doesn't require anything extra from you - just keep racing! Your performances help us score everyone else fairly. Let us know if you have questions."

---

## Ongoing Management

### End-of-Season Rating Update

After each season, update anchor ratings based on demonstrated performance:

```python
def update_ratings(discipline, season):
    for anchor in get_anchors(discipline):
        results = get_season_results(anchor.athlete_id, discipline, season)

        if len(results) < 3:
            # Not enough data to update
            continue

        # What rating did their performances imply?
        implied_ratings = []
        for result in results:
            race = get_race(result.race_id)
            if race.reference_time and race.calibration_quality != "uncalibrated":
                implied = (race.reference_time / result.finish_time) * 1000
                implied_ratings.append(implied)

        if implied_ratings:
            new_implied = median(implied_ratings)

            # Blend old and new (conservative update)
            # Weight based on number of races and calibration quality
            weight = min(0.4, len(implied_ratings) * 0.08)
            new_rating = anchor.rating * (1 - weight) + new_implied * weight

            # Update with history
            update_anchor_rating(anchor, new_rating, reason=f"Season {season} update")
```

### Adding New Anchors

Each season, identify candidates who:
- Raced 4+ times as non-anchor
- Showed consistent performances
- Fill gaps in anchor distribution (ability, geography, gender)

### Removing Anchors

Remove or deactivate anchors who:
- Haven't raced regionally in 18+ months
- Show extreme inconsistency (possible injury, life changes)
- Request removal

### Handling Anchor Variability

**Problem:** Anchor has an unusually good or bad day, skewing the reference time.

**Solutions:**
1. **Multiple anchors** - Single outlier gets diluted
2. **Outlier trimming** - Drop highest/lowest estimates when 5+ anchors
3. **Confidence weighting** - Established anchors weighted higher
4. **Seasonal smoothing** - One bad race doesn't change rating much

### Edge Case: Anchor Becomes Elite

If an anchor improves dramatically (e.g., gets British Triathlon Age Group selection):
- Their rating will drift up through normal updates
- May naturally leave the anchor pool (racing nationally instead of regionally)
- System handles this gracefully

---

## Minimum Anchors Per Race

| Anchor Count | Action |
|--------------|--------|
| 5+ | Full calibration, drop outliers |
| 3-4 | Standard calibration |
| 1-2 | Provisional scores, flag for review |
| 0 | Fallback to % of winner (marked "uncalibrated") |

### Improving Anchor Coverage

If races consistently lack anchors:
1. **Recruit more anchors** in that geographic area
2. **Encourage existing anchors** to attend (informal, no obligation)
3. **Accept some races** will be uncalibrated (still usable, just flagged)

---

## Anchor Pool Dashboard

The system should show anchor administrators:

| Metric | Purpose |
|--------|---------|
| Total active anchors | Is pool sufficient? |
| Distribution by rating band | Is spread adequate? |
| Distribution by gender | Balance check |
| Races per anchor this season | Who's active? |
| Races with < 3 anchors | Coverage gaps |
| Anchor rating changes | Monitoring for issues |

---

## Privacy Considerations

- Anchor status is **not secret** but needn't be prominently displayed
- Individual anchor ratings could be **private to administrators**
- Public-facing system shows "calibrated" vs "uncalibrated" without naming anchors

---

## Related

- [[system-specification]]
- [[proposal-hybrid-benchmarking]]
