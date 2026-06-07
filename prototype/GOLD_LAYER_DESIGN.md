# Gold Layer Design

## Overview

The gold layer aggregates silver (parsed race results) into:
- **Athletes** - resolved identities with ratings
- **Races** - course difficulty and field strength factors
- **Results** - scored performances with explainability
- **Standings** - league tables

## Entity Relationship

```
┌─────────────┐       ┌─────────────┐       ┌─────────────┐
│  Athletes   │       │   Results   │       │    Races    │
├─────────────┤       ├─────────────┤       ├─────────────┤
│ id          │◄──────│ athlete_id  │       │ id          │
│ name        │       │ race_id     │──────►│ name        │
│ gender      │       │ time        │       │ date        │
│ ratings{}   │       │ points      │       │ discipline  │
│ history[]   │       │ breakdown{} │       │ distance    │
└─────────────┘       └─────────────┘       │ course{}    │
                                            │ field{}     │
                                            └─────────────┘
```

---

## Core Concepts

### Order of Operations

**Athlete ratings must be established FIRST**, then used to assess courses. This is because:

1. A strong field on a hard course can produce similar times to a weak field on an easy course
2. Without knowing athlete abilities, we can't distinguish course difficulty from field composition
3. Known fast athletes with consistent track records provide reliable course benchmarks

```
1. ESTABLISH ATHLETE RATINGS (from historical cross-race data)
   ↓
2. USE RATED ATHLETES to assess course difficulty
   ↓
3. ASSESS FIELD STRENGTH (average rating of participants)
   ↓
4. SCORE ALL RESULTS using course + field adjustments
```

### Course Difficulty (from known fast athletes)

**Use times from athletes with established ratings** - not just "fastest time."

An unknown athlete could post a fast time through measurement error, course-cutting, or being genuinely elite but new to the region. A known fast athlete with years of consistent results provides a reliable benchmark.

**Example: Graham Crammond at Coquet**
- Won in 59:14, consistent performer for years
- His time reliably indicates course characteristics
- Compare to his times at other courses to establish relative difficulty

**Calculating course difficulty:**
```
For each known-fast athlete at this race:
  expected_time = their_rating converted to time
  actual_time = their finish time
  ratio = actual_time / expected_time

course_difficulty = median(ratios across known athletes)
```

- Factor > 1.0 = harder course (athletes slower than expected)
- Factor < 1.0 = easier course (athletes faster than expected)
- Factor = 1.0 = as expected

### Field Strength (average rating of participants)

Field strength is simply: **how highly-rated were the athletes at this race?**

```
field_strength = average(ratings of all participants)
```

Or expressed as a comparison:
```
field_strength_shift = average_rating_here - average_rating_across_all_races
```

- Positive shift = stronger than average field
- Negative shift = weaker than average field

**Example from 2025 sprint triathlons:**

| Race | Finishers | Field Strength | Notes |
|------|-----------|----------------|-------|
| Coquet | 59 | Average | Small club field |
| Ellerton | 82 | Weaker | More beginners |
| Ponteland | 151 | Weaker | More beginners |
| Woodhorn | 274 | **Strong** | Large field attracts competition |

### Distribution Shape ≠ Course Difficulty

**Distribution shape (CV, skewness) reflects field composition, not course characteristics.**

| Metric | What it tells us |
|--------|------------------|
| Skewness | Right-skew = more beginners; Left-skew = elite outliers |
| CV (coefficient of variation) | High = wide ability range; Low = homogeneous field |
| Median | Contaminated by field composition |

**Example: Coquet's "symmetric" distribution (skewness 0.14)**

This looks symmetric but is actually:
- One elite outlier (Graham Crammond, 6.5min ahead of 2nd place) pulling left
- A compressed club-level pack in the middle
- A truncated tail (small field = fewer beginners)

Without top 3, skewness jumps to 0.35 (right-skewed as expected).

**Lesson:** Don't use median or distribution shape to assess course difficulty. Use known athletes' times.

### Scoring Logic

**For athletes with established ratings:**
1. Calculate expected time: `expected = rating_to_time(athlete_rating) × course_factor`
2. Compare actual to expected: `performance = expected / actual`
3. Award points based on outperformance

**For new athletes (first race):**
1. Use position-based scoring
2. Adjust for field strength
3. Establish initial rating from this result

### Time Decay

- Current season: 100% weight
- Last season: 50% weight
- Older: not used

---

## Data Structures

### athletes.json

```json
{
  "meta": {
    "generated": "2025-06-07T10:30:00Z",
    "decay_seasons": 2
  },
  "athletes": {
    "ath_001": {
      "id": "ath_001",
      "canonical_name": "Graham Crammond",
      "aliases": ["Graham Crammond", "G Crammond"],
      "gender": "Male",
      "clubs": ["TOTAL TRI TRAINING"],
      "last_raced": "2025-06-15",

      "is_benchmark": true,
      "benchmark_confidence": "high",
      "benchmark_notes": "Consistent top performer for 3+ years",

      "ratings": {
        "triathlon_sprint": {
          "rating": 1850,
          "confidence": 0.95,
          "races_counted": 8,
          "expected_time_seconds": 3560
        },
        "triathlon_standard": {
          "rating": 1820,
          "confidence": 0.80,
          "races_counted": 3,
          "expected_time_seconds": 7680
        }
      },

      "history": [
        {
          "race_id": "coquet_2025_triathlon_sprint",
          "date": "2025-07-06",
          "time_seconds": 3554,
          "position": 1,
          "percentile": 0.0,
          "weight": 1.0
        }
      ]
    }
  },

  "_review": {
    "potential_duplicates": [
      {
        "ids": ["ath_045", "ath_089"],
        "reason": "Same name, different clubs",
        "names": ["Andrew Bell / ELSWICK HARRIERS", "Andrew Bell / WEARSIDE TRIATHLON"],
        "resolved": false
      }
    ]
  }
}
```

### races.json

```json
{
  "meta": {
    "generated": "2025-06-07T10:30:00Z"
  },
  "races": {
    "woodhorn_2025_triathlon_sprint": {
      "id": "woodhorn_2025_triathlon_sprint",
      "name": "Woodhorn Triathlon 2025 - Sprint",
      "date": "2025-06-15",
      "venue": "Woodhorn",
      "discipline": "triathlon",
      "distance": "sprint",

      "field": {
        "total_entries": 274,
        "finishers": 274,
        "dnf": 0,
        "average_rating": 1520,
        "rated_athletes": 45
      },

      "course": {
        "difficulty_factor": 1.12,
        "interpretation": "harder",
        "confidence": "high",
        "method": "benchmark_athlete_comparison",
        "benchmark_athletes": [
          {
            "athlete_id": "ath_001",
            "name": "Graham Crammond",
            "expected_seconds": 3560,
            "actual_seconds": 4464,
            "ratio": 1.25
          },
          {
            "athlete_id": "ath_002",
            "name": "James Potter",
            "expected_seconds": 3900,
            "actual_seconds": 4800,
            "ratio": 1.23
          }
        ],
        "notes": "Long run (~6.7km vs standard 5km)"
      },

      "field_strength": {
        "average_rating": 1520,
        "vs_average": "+85",
        "interpretation": "stronger",
        "rated_athlete_count": 45
      },

      "distribution": {
        "fastest_seconds": 4464,
        "median_seconds": 5790,
        "stdev_seconds": 870,
        "cv_percent": 14.7,
        "skewness": 0.96,
        "notes": "Right-skewed (large field, many beginners)"
      }
    },

    "coquet_2025_triathlon_sprint": {
      "id": "coquet_2025_triathlon_sprint",
      "name": "Coquet Triathlon 2025 - Sprint",
      "date": "2025-07-06",
      "venue": "Coquet",
      "discipline": "triathlon",
      "distance": "sprint",

      "field": {
        "total_entries": 60,
        "finishers": 59,
        "dnf": 1,
        "average_rating": 1435,
        "rated_athletes": 18
      },

      "course": {
        "difficulty_factor": 0.99,
        "interpretation": "average",
        "confidence": "high",
        "method": "benchmark_athlete_comparison",
        "benchmark_athletes": [
          {
            "athlete_id": "ath_001",
            "name": "Graham Crammond",
            "expected_seconds": 3560,
            "actual_seconds": 3554,
            "ratio": 1.00
          }
        ]
      },

      "field_strength": {
        "average_rating": 1435,
        "vs_average": "0",
        "interpretation": "average",
        "rated_athlete_count": 18
      },

      "distribution": {
        "fastest_seconds": 3554,
        "median_seconds": 4902,
        "stdev_seconds": 570,
        "cv_percent": 11.7,
        "skewness": 0.14,
        "notes": "Appears symmetric but driven by elite outlier + small homogeneous field"
      }
    }
  }
}
```

### results.json

```json
{
  "meta": {
    "generated": "2025-06-07T10:30:00Z",
    "scoring_version": "3.0"
  },
  "results": [
    {
      "athlete_id": "ath_001",
      "race_id": "woodhorn_2025_triathlon_sprint",
      "athlete_name": "Graham Crammond",

      "performance": {
        "time_seconds": 4464,
        "time_str": "01:14:24",
        "overall_position": 1,
        "gender_position": 1,
        "category": "Vet",
        "category_position": 1,
        "percentile": 0.0,
        "status": "finished"
      },

      "scoring": {
        "points": 112,

        "breakdown": {
          "method": "time_based",
          "athlete_rating": 1850,
          "expected_time": 3560,
          "course_factor": 1.12,
          "adjusted_expected": 3987,
          "actual_time": 4464,
          "performance_ratio": 0.89,
          "base_points": 100,
          "performance_adjustment": 12
        },

        "explanation": "Expected ~66min on this course (your rating + course factor 1.12). Finished in 74min. Course is hard (long run). Performance slightly below your usual standard but still dominant win in a strong field."
      }
    },

    {
      "athlete_id": "ath_099",
      "race_id": "woodhorn_2025_triathlon_sprint",
      "athlete_name": "New Athlete",

      "performance": {
        "time_seconds": 5790,
        "time_str": "01:36:30",
        "overall_position": 137,
        "percentile": 50.0,
        "status": "finished"
      },

      "scoring": {
        "points": 95,

        "breakdown": {
          "method": "position_based",
          "raw_percentile": 50.0,
          "field_strength": "stronger",
          "field_adjustment": 5,
          "adjusted_percentile": 45.0,
          "base_points": 100,
          "percentile_adjustment": -5
        },

        "explanation": "First recorded race. Finished mid-pack (50th percentile) in a strong field. Adjusted to 45th percentile equivalent. Initial rating: 1480."
      }
    }
  ]
}
```

### standings.json

```json
{
  "meta": {
    "generated": "2025-06-07T10:30:00Z",
    "season": "2025"
  },
  "standings": {
    "triathlon_sprint_male": {
      "discipline": "triathlon",
      "distance": "sprint",
      "gender": "Male",

      "table": [
        {
          "rank": 1,
          "athlete_id": "ath_001",
          "name": "Graham Crammond",
          "club": "TOTAL TRI TRAINING",
          "rating": 1850,
          "races_scored": 2,
          "total_points": 230,
          "average_points": 115,
          "best_result": {
            "race": "coquet_2025_triathlon_sprint",
            "points": 118
          }
        }
      ],

      "scoring_rules": {
        "min_races": 1,
        "count_best_n": 6,
        "method": "sum_of_best"
      }
    }
  }
}
```

---

## Design Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Course difficulty source | Known fast athletes' times | Reliable, consistent, not affected by field composition |
| Field strength source | Average rating of participants | Simple, objective |
| Distribution metrics | Stored but not used for course difficulty | They reflect field composition, not course |
| Benchmark athletes | Flagged explicitly | High-confidence ratings used for course calibration |
| Rating scale | 1000-2000 (like Elo) | Intuitive, comparable |
| New athletes | Position-based with field adjustment | Fair fallback, rating established after 2+ races |
| DNF/DQ | 0 points, no rating impact | Doesn't penalise bad days |
| History weight | 1.0 current, 0.5 last season | Keeps ratings current |
| Cross-discipline | Separate leagues | Not enough anchor data to compare fairly |

---

## Process Flow

```
1. IDENTITY RESOLUTION
   silver/*.json → fuzzy match names → athletes.json
   Flag potential duplicates for manual review

2. ESTABLISH ATHLETE RATINGS (from historical data)
   For athletes with 2+ races:
   → Calculate cross-race consistency
   → Establish rating with confidence level
   → Flag consistent top performers as "benchmark" athletes
   → Write to athletes.json

3. COURSE DIFFICULTY (from benchmark athletes)
   For each race:
   → Find benchmark athletes who participated
   → Compare their actual times to expected (from rating)
   → Calculate course difficulty factor
   → Write to races.json

4. FIELD STRENGTH (from average rating)
   For each race:
   → Calculate average rating of participants
   → Compare to overall average
   → Write to races.json

5. SCORING
   For each result:
   → If rated athlete: time-based scoring with course adjustment
   → If new athlete: position-based with field adjustment
   → Calculate points
   → Write to results.json

6. STANDINGS
   Aggregate results by discipline/distance/gender
   Apply scoring rules (best N of M)
   Write to standings.json

7. RATING UPDATE
   Recalculate athlete ratings from all weighted results
   Update athletes.json
```

---

## Explainability for Participants

Each scored result includes an `explanation` field in plain English.

**For experienced athletes (time-based):**

> "Your time of 1:14:24 at Woodhorn Sprint earned 112 points.
> Based on your rating (1850), we expected ~66min on this course.
> Woodhorn is a hard course (factor 1.12, long run).
> The field was strong (average rating +85 above normal)."

**For new athletes (position-based):**

> "This was your first recorded race. You finished 137th of 274 (50th percentile).
> Woodhorn had a strong field, so this is equivalent to ~45th percentile at an average race.
> Initial rating: 1480. Race more events to improve your rating confidence."

**Course profile information:**

> "Woodhorn Sprint course profile:
> - Difficulty factor: 1.12 (harder than average)
> - Based on: Graham Crammond (expected 59min, actual 74min)
> - Notes: Long run (~6.7km vs standard 5km)
> - Field: Strong (average rating 1520, +85 vs normal)"

---

## Why Not Use Median or Distribution Shape?

**Median is contaminated by field composition.** Woodhorn median (96.5min) looks similar to Ellerton (95.9min), but course characteristics are different.

**Distribution shape reflects who showed up, not the course:**
- Right-skew = more beginners (typical for large fields)
- Low CV = homogeneous ability level (typical for small club races)
- Symmetric with left outlier = elite athlete in club field (e.g., Coquet)

**Example: Coquet's misleading distribution**
- Skewness: 0.14 (appears symmetric)
- Reality: Graham Crammond 6.5min ahead of 2nd place, small club field
- Without top 3: skewness jumps to 0.35

**Lesson:** Store distribution metrics for analysis, but use benchmark athletes for course difficulty.

---

## Low-Data Disciplines

For duathlon, aquabike, aquathlon with insufficient benchmark athletes:

1. **Separate league tables** - don't attempt cross-discipline comparison
2. **Use split analysis as fallback** - fastest times can indicate course length
3. **Flag low confidence** - show athletes when fewer than 3 benchmark athletes available
4. **Accumulate data** - as more races happen, benchmarks will emerge

---

## Files

| File | Purpose |
|------|---------|
| `data/gold/athletes.json` | Athlete registry with ratings and benchmark flags |
| `data/gold/races.json` | Course difficulty and field strength data |
| `data/gold/results.json` | Scored results with explanations |
| `data/gold/standings.json` | League tables |
| `data/gold/_review/duplicates.json` | Potential duplicate athletes for manual review |

---

## Analysis Scripts

| Script | Purpose |
|--------|---------|
| `analyze_v3.py` | Course difficulty + field strength analysis |
| `find_anchors.py` | Identify athletes racing multiple events |
| `process_bronze.py` | Parse raw TSV to silver JSON |

---

## Next Steps

1. Build `build_gold.py` to implement this pipeline
2. Load more historical race data (2024 season) for stronger benchmark network
3. Identify and flag benchmark athletes
4. Test scoring with real data
5. Build simple UI to display standings and explain scores
6. Get committee feedback on explainability
