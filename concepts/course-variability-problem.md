---
type: concept
created: 2026-06-06
owner:
review-by:
status: working
tags: [courses, variability, benchmarking, problem]
---

# The Course Variability Problem

## Why Multi-Sport Courses Aren't Stable

Unlike cycling time trials (with approved, measured courses like "E2/25"), multi-sport events have inherent variability:

### Swim
- Lake entry/exit points change
- Buoy positions vary (sometimes on the day due to conditions)
- Tidal/current conditions differ
- Water temperature affects wetsuit rules → affects times
- Chop and visibility vary

### Transition
- T1/T2 layout changes
- Mount/dismount line positions shift
- Surface changes (grass vs tarmac)
- Distance from swim exit to T1, T2 to finish

### Bike
- Road works and diversions
- New roundabouts, traffic islands
- Surface deterioration or resurfacing
- Different marshalling → different junction handling
- Drafting enforcement varies

### Run
- Route tweaks for safety or logistics
- Surface changes
- Out-and-back vs loop variations

## Impact on Historical Benchmarking

If "Smalltown Sprint 2025" has a different bike course than 2024, historical median times are misleading. A 5-minute course change could look like athletes getting faster/slower.

## Potential Solutions

### 1. Component-Based Normalisation

Separate times into swim/bike/run, normalise each by distance:
- Swim: time per 400m
- Bike: time per 20km (with elevation adjustment?)
- Run: time per 5km

**Problem:** Doesn't account for transitions, fatigue sequencing, or discipline-specific course difficulty (hilly run vs flat run).

### 2. Anchor Athletes (Hybrid A+C)

Use returning athletes as the calibration thread:
- Alice raced Smalltown in 2024 (1:25:00) and 2025 (1:28:00)
- If Alice's fitness is stable, course was ~3.5% harder in 2025
- Weight by number of returning athletes

**This makes benchmarkers the bridge between years, not the course itself.**

### 3. Course Fingerprinting

Record course characteristics, not just times:
- Swim distance + conditions
- Bike distance + elevation + road quality
- Run distance + elevation + surface

Compare "like with like" - only benchmark against years with similar fingerprint.

**Problem:** Adds significant admin burden; who records the fingerprint?

### 4. Tolerance Bands

Accept imprecision:
- Don't claim precision beyond ±5%
- Use course history as guide, not gospel
- Flag years with known major changes

### 5. Percentile-Based Rather Than Time-Based

Instead of "your time vs historical median time", use:
- "Your percentile in this year's field vs historical percentile distribution"
- Less affected by course changes if field strength is stable

**Problem:** Brings back field-strength dependency.

## Recommended Approach: Anchor Athletes

The cleanest solution is to **make benchmarkers the constant, not the course**.

Historical data becomes useful for:
1. Estimating benchmarker ratings initially
2. Cross-checking for anomalies
3. Building athlete profiles over time

But the actual race calibration comes from benchmarkers present on the day.

**Key insight:** MyTriRanking's "benchmarker" approach isn't just about sophistication - it's the only way to handle course variability without requiring years of identical courses.

## Course Registry (Nice to Have)

If the region wanted to invest in infrastructure:
- Maintain a course registry with distances and characteristics
- Tag each race result with course version
- Enable like-for-like historical comparison

But this is significant admin - probably beyond volunteer capacity.

## Related
- [[benchmarking-proposals]]
- [[scoring-methodologies]]
