---
type: context
created: 2026-06-06
owner:
review-by:
status: draft
tags: [implementation, technical, specification]
---

# Regional League Scoring System - Implementation Specification

## Overview

An automated scoring system for regional multi-sport leagues using anchor-athlete benchmarking.

---

## System Components

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  Results Input  │────▶│  Scoring Engine │────▶│  League Output  │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                               │
                               ▼
                        ┌─────────────────┐
                        │  Data Store     │
                        │  - Athletes     │
                        │  - Anchors      │
                        │  - Race History │
                        └─────────────────┘
```

---

## 1. Data Model

### Athletes
```
athlete {
  id: unique identifier
  name: string
  gender: "M" | "F"
  date_of_birth: date (for age category calculation)
  club: string (optional)

  # Matching helpers
  aliases: string[]  # Alternative name spellings

  # Calculated
  created: datetime
  last_raced: datetime
}
```

### Anchors
```
anchor {
  athlete_id: reference
  discipline: "triathlon" | "duathlon" | "aquathlon" | "aquabike"
  rating: number (0-1000)
  confidence: number (0-1)  # How reliable is this rating?

  # History
  rating_history: [{date, rating, reason}]
  races_as_anchor: count

  # Status
  active: boolean
  last_updated: datetime
}
```

### Races
```
race {
  id: unique identifier
  name: string
  date: date
  discipline: "triathlon" | "duathlon" | "aquathlon" | "aquabike"
  distance: "super-sprint" | "sprint" | "standard" | "middle" | "long"

  # Location/course
  venue: string
  course_version: string (optional - e.g., "2024-bike-diversion")

  # Calibration
  reference_time: number (calculated)
  anchor_count: number
  calibration_quality: "high" | "medium" | "low" | "uncalibrated"

  # Metadata
  source: string (where results came from)
  processed: datetime
}
```

### Results
```
result {
  race_id: reference
  athlete_id: reference

  # Times
  finish_time: duration
  swim_time: duration (optional)
  t1_time: duration (optional)
  bike_time: duration (optional)
  t2_time: duration (optional)
  run_time: duration (optional)

  # Position
  overall_position: number
  gender_position: number
  category_position: number
  category: string (e.g., "F50-54")

  # Scoring
  score: number (calculated)
  was_anchor: boolean

  # Status
  status: "finished" | "dnf" | "dns" | "dq"
}
```

### League Standings
```
standing {
  athlete_id: reference
  discipline: string
  season: string (e.g., "2026")

  scores: [{race_id, score, date}]
  best_n_scores: number[]
  total: number
  rank: number

  # Requirements tracking
  races_completed: number
  distances_completed: string[]  # For "must do sprint AND standard" rules
}
```

---

## 2. Core Algorithms

### 2.1 Athlete Matching

The hardest problem. Results come with names that vary:
- "John Smith" vs "J Smith" vs "John P Smith"
- "O'Brien" vs "OBrien" vs "O Brien"
- Typos: "Jonh Smith"

**Approach: Fuzzy matching with manual review**

```python
def match_athlete(name, gender, age_category, club=None):
    # Normalise input
    normalised = normalise_name(name)

    # Exact match on normalised name + gender
    exact = find_exact_match(normalised, gender)
    if exact and confidence > 0.95:
        return exact

    # Fuzzy match
    candidates = fuzzy_search(normalised, gender, threshold=0.85)

    # Filter by age category (if athlete DOB known)
    candidates = filter_by_age(candidates, age_category)

    # Filter by club (if provided and athlete has club)
    if club:
        candidates = boost_by_club(candidates, club)

    if len(candidates) == 1 and candidates[0].confidence > 0.9:
        return candidates[0]

    if len(candidates) > 0:
        return flag_for_review(candidates)

    # No match - create new athlete
    return create_new_athlete(name, gender, age_category, club)
```

**Manual review queue:**
- Ambiguous matches flagged for human decision
- Decision is remembered (aliases updated)
- Over time, matching improves

### 2.2 Reference Time Calculation

```python
def calculate_reference_time(race_id):
    # Get all anchor results for this race
    anchor_results = get_anchor_results(race_id)

    # Need minimum anchors for valid calibration
    if len(anchor_results) < MIN_ANCHORS:  # MIN_ANCHORS = 3
        return None, "uncalibrated"

    # Calculate reference time from each anchor
    estimates = []
    for result in anchor_results:
        anchor = get_anchor(result.athlete_id, race.discipline)
        # Reference = what a 1000-rated athlete would do
        estimate = result.finish_time * (1000 / anchor.rating)
        estimates.append({
            'value': estimate,
            'anchor_id': anchor.id,
            'anchor_rating': anchor.rating,
            'confidence': anchor.confidence
        })

    # Weight by anchor confidence
    weighted_estimates = weight_by_confidence(estimates)

    # If enough anchors, drop outliers
    if len(weighted_estimates) >= 5:
        weighted_estimates = drop_outliers(weighted_estimates, trim=0.2)

    # Weighted average
    reference_time = weighted_average(weighted_estimates)

    # Determine calibration quality
    spread = calculate_spread(weighted_estimates)
    if len(anchor_results) >= 5 and spread < 0.05:
        quality = "high"
    elif len(anchor_results) >= 3 and spread < 0.10:
        quality = "medium"
    else:
        quality = "low"

    return reference_time, quality
```

### 2.3 Score Calculation

```python
def calculate_scores(race_id):
    race = get_race(race_id)
    reference_time, quality = calculate_reference_time(race_id)

    # Store calibration info
    race.reference_time = reference_time
    race.calibration_quality = quality
    save(race)

    if reference_time is None:
        # Fallback: percentage of winner
        reference_time = get_winner_time(race_id)
        quality = "uncalibrated"

    # Score all finishers
    results = get_results(race_id, status="finished")
    for result in results:
        result.score = (reference_time / result.finish_time) * 1000
        result.was_anchor = is_anchor(result.athlete_id, race.discipline)
        save(result)

    return len(results)
```

### 2.4 League Standing Calculation

```python
def calculate_standings(discipline, season, category=None):
    # Get all scored results for this discipline/season
    results = get_season_results(discipline, season, category)

    # Group by athlete
    by_athlete = group_by(results, 'athlete_id')

    standings = []
    for athlete_id, athlete_results in by_athlete.items():
        # Sort by score descending
        sorted_scores = sorted(athlete_results, key=lambda r: r.score, reverse=True)

        # Take best N (configurable, typically 3)
        best_n = sorted_scores[:BEST_N_COUNT]

        # Check eligibility (minimum races, distance requirements)
        eligible = check_eligibility(athlete_results, discipline)

        standings.append({
            'athlete_id': athlete_id,
            'scores': [r.score for r in sorted_scores],
            'best_n_scores': [r.score for r in best_n],
            'total': sum(r.score for r in best_n),
            'races_completed': len(athlete_results),
            'eligible': eligible
        })

    # Rank (eligible athletes first, then by total)
    standings.sort(key=lambda s: (not s['eligible'], -s['total']))
    for i, standing in enumerate(standings):
        standing['rank'] = i + 1 if standing['eligible'] else None

    return standings
```

### 2.5 Anchor Rating Update (End of Season)

```python
def update_anchor_ratings(discipline, season):
    anchors = get_active_anchors(discipline)

    for anchor in anchors:
        # Get all their results this season
        results = get_anchor_season_results(anchor.athlete_id, discipline, season)

        if len(results) < MIN_ANCHOR_RACES:  # Minimum races to update
            continue

        # Calculate what rating their performances suggest
        implied_ratings = []
        for result in results:
            race = get_race(result.race_id)
            if race.calibration_quality in ["high", "medium"]:
                # Implied rating = reference_time / their_time * 1000
                implied = (race.reference_time / result.finish_time) * 1000
                implied_ratings.append(implied)

        if len(implied_ratings) >= 3:
            # New rating is weighted average of old and implied
            # More races = more weight to new data
            new_implied = median(implied_ratings)
            weight = min(0.5, len(implied_ratings) * 0.1)  # Max 50% adjustment
            new_rating = anchor.rating * (1 - weight) + new_implied * weight

            # Record history
            anchor.rating_history.append({
                'date': today(),
                'old_rating': anchor.rating,
                'new_rating': new_rating,
                'based_on': len(implied_ratings)
            })
            anchor.rating = new_rating
            save(anchor)
```

---

## 3. Results Ingestion

### Supported Formats

Results come in many formats. The system should handle:

| Source | Format | Notes |
|--------|--------|-------|
| Timing companies | CSV, Excel | Most common |
| Race organisers | PDF, Excel | Often messy |
| British Triathlon | API? | If available |
| Manual entry | Web form | Fallback |

### Ingestion Pipeline

```
Raw Results File
       │
       ▼
┌─────────────────┐
│  Format Parser  │ ← Detect and parse CSV/Excel/PDF
└─────────────────┘
       │
       ▼
┌─────────────────┐
│  Field Mapper   │ ← Map columns to standard fields
└─────────────────┘
       │
       ▼
┌─────────────────┐
│ Athlete Matcher │ ← Match names to existing athletes
└─────────────────┘
       │
       ▼
┌─────────────────┐
│  Review Queue   │ ← Flag ambiguous matches
└─────────────────┘
       │
       ▼
┌─────────────────┐
│  Score & Store  │ ← Calculate scores, save results
└─────────────────┘
```

### Field Mapping Configuration

Each results source may have different column names:

```yaml
# Example mapping for "FastTiming Ltd" results
source: fasttiming
mappings:
  name: "Athlete Name"
  finish_time: "Finish"
  swim_time: "Swim"
  t1_time: "T1"
  bike_time: "Bike"
  t2_time: "T2"
  run_time: "Run"
  category: "Cat"
  club: "Club"
  position: "Pos"

time_format: "HH:MM:SS"
```

Store mappings per timing company / source, reuse for future races.

---

## 4. Technology Options

### Option A: Python CLI + SQLite (Simplest)

**Components:**
- Python scripts for ingestion, scoring, reporting
- SQLite database (single file, no server needed)
- CSV/HTML output for publishing

**Pros:**
- Single person can run it
- No hosting costs
- Version control via Git
- Works offline

**Cons:**
- Command-line only (less accessible)
- No web interface for review queue
- Publishing requires manual upload

**Good for:** Technical volunteer willing to run scripts

### Option B: Python + Web UI (Recommended)

**Components:**
- Python backend (FastAPI or Flask)
- Simple web interface (HTML/CSS, minimal JS)
- SQLite or PostgreSQL database
- Hosted on free tier (Render, Railway, Fly.io)

**Pros:**
- Web interface for review queue
- Multiple volunteers can access
- Auto-publish league tables
- Still simple to maintain

**Cons:**
- Needs hosting (free tier usually sufficient)
- Slightly more complex deployment

**Good for:** Committee with 2-3 people involved

### Option C: Full Web Platform

**Components:**
- Modern web framework (Next.js, SvelteKit)
- Proper database (PostgreSQL)
- User accounts, permissions
- API for third-party access

**Pros:**
- Athletes can view their own profiles
- Self-service race submission
- Scalable

**Cons:**
- Significant development effort
- Ongoing maintenance burden
- Overkill for regional league

**Good for:** If this grows beyond one region

---

## 5. Recommended Implementation: Option B

### Tech Stack

```
Backend:   Python 3.11+ with FastAPI
Database:  SQLite (dev) / PostgreSQL (prod)
Frontend:  HTML + Tailwind CSS + htmx (minimal JS)
Hosting:   Render.com or Railway.app (free tier)
Storage:   Git repo for code, DB backup to cloud storage
```

### Directory Structure

```
regional-league/
├── app/
│   ├── main.py              # FastAPI app
│   ├── models.py            # Data models
│   ├── database.py          # DB connection
│   ├── scoring.py           # Core algorithms
│   ├── matching.py          # Athlete matching
│   ├── ingestion/
│   │   ├── parser.py        # Format detection
│   │   ├── csv_parser.py
│   │   ├── excel_parser.py
│   │   └── mappings/        # Source-specific mappings
│   └── templates/           # HTML templates
├── data/
│   ├── league.db            # SQLite database
│   └── uploads/             # Uploaded result files
├── tests/
├── requirements.txt
├── README.md
└── .env                     # Configuration
```

### Key Screens

1. **Dashboard** - Season overview, recent races, pending reviews
2. **Ingest Results** - Upload file, map fields, review matches
3. **Review Queue** - Resolve ambiguous athlete matches
4. **Manage Anchors** - View/edit anchor pool and ratings
5. **Race Detail** - View race results, calibration info, scores
6. **League Tables** - Standings by discipline/category
7. **Athlete Profile** - Individual results history

---

## 6. Implementation Phases

### Phase 1: Core Engine (MVP)

**Goal:** Calculate scores for manually-prepared data

- Data models and database schema
- Score calculation algorithm
- Reference time calculation
- Basic CLI for running calculations
- CSV output for league tables

**Deliverable:** Working scorer, manually triggered

### Phase 2: Ingestion Pipeline

**Goal:** Accept race results in common formats

- CSV and Excel parsers
- Field mapping configuration
- Athlete matching (exact + fuzzy)
- Review queue for ambiguous matches

**Deliverable:** Upload results file → get scores

### Phase 3: Web Interface

**Goal:** Non-technical volunteers can operate system

- Web UI for all operations
- Dashboard and reporting
- Anchor management screens
- Published league tables (public pages)

**Deliverable:** Committee can run entire league via browser

### Phase 4: Polish & Scale

**Goal:** Robust system for ongoing use

- Automated backups
- Historical data migration
- Season rollover process
- Documentation and training

**Deliverable:** Production-ready system

---

## 7. Open Questions

- [ ] Who hosts and maintains the system long-term?
- [ ] How do athletes register / verify their identity?
- [ ] Integration with British Triathlon membership?
- [ ] GDPR considerations for storing athlete data?
- [ ] What's the budget (if any) for hosting/development?

---

## Related

- [[proposal-hybrid-benchmarking]]
- [[scoring-methodologies]]
- [[course-variability-problem]]
