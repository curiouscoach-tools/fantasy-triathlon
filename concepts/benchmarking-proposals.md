---
type: concept
created: 2026-06-06
owner:
review-by:
status: draft
tags: [scoring, benchmarking, proposals, regional]
---

# Benchmarking Proposals for Regional League

Three approaches to benchmarked scoring that don't rely on the race winner.

---

## Proposal A: Regional Benchmarker Pool

### Concept
Identify 10-20 "known quantity" athletes in the region who race frequently and consistently. Use their collective performance at each race to calibrate expected times.

### How It Works

**Setup (once):**
1. Select benchmarkers: athletes who raced 5+ events last season with consistent results
2. Assign each a "Benchmark Rating" (BR) from 70-100 based on historical performance
3. BR 100 = theoretical perfect regional performance; BR 80 = solid age-grouper

**At each race:**
1. Identify which benchmarkers competed
2. For each benchmarker: `Expected Time = Actual Time × (100 ÷ BR)`
3. Average these to get **Race Reference Time (RRT)**
4. All athletes scored: `Score = (RRT ÷ Actual Time) × 1000`

**Example:**
| Benchmarker | BR | Actual Time | Expected Time (BR=100) |
|-------------|-----|-------------|------------------------|
| Alice | 85 | 1:15:00 | 1:15 × (100÷85) = 1:28:14 |
| Bob | 78 | 1:22:00 | 1:22 × (100÷78) = 1:45:08 |
| Carol | 82 | 1:18:30 | 1:18:30 × (100÷82) = 1:36:11 |

Average RRT = 1:36:31

An athlete finishing in 1:25:00 scores: (96.5 ÷ 85) × 1000 = **1135** ... wait, let me recalculate.

RRT = 96 mins 31 secs = 96.5 mins
Athlete time = 85 mins
Score = (96.5 ÷ 85) × 1000 = **1135 points**

### Pros
- Accounts for course difficulty and conditions (benchmarkers calibrate)
- Weak winner doesn't inflate scores
- Builds regional community (benchmarkers are recognised)
- Self-correcting over time (benchmarker ratings update)

### Cons
- Need to bootstrap benchmarker ratings initially
- What if no benchmarkers at a race?
- Benchmarker selection could be political
- More complex than percentage-of-winner

### Data Requirements
- Historical results for benchmarker selection
- Benchmarker participation at most races
- Spreadsheet to calculate (not trivial but doable)

### Minimum Viable Version
- Start with 10 benchmarkers (volunteers who commit to racing frequently)
- Set initial BR by committee estimate or last season's results
- Require minimum 2 benchmarkers per race for valid scoring

---

## Proposal B: Parkrun-Anchored Scoring

### Concept
Use athletes' parkrun times as an external, standardised benchmark. Parkrun data is public, courses are measured, and most regional triathletes have parkrun history.

### How It Works

**Setup:**
1. Athletes register with their parkrun profile
2. System pulls their parkrun PB or recent average (e.g., last 10 runs)
3. This becomes their "Running Index" (RI)

**At each race:**
1. For athletes with RI, calculate their **Expected Run Split** based on race distance
2. Compare actual run split to expected: `Run Ratio = Expected ÷ Actual`
3. Athletes who beat expectations score higher
4. Final score combines run ratio with overall position or time

**Why this works:**
- Parkrun is external, objective, widely participated
- Running is the discipline that varies most with course difficulty
- A hilly tri run that's "slow" compared to flat parkrun PB is understood

**Scoring formula (one option):**
```
Run Expectation = Parkrun PB × Distance Factor × Course Factor
Run Performance = Run Expectation ÷ Actual Run Time
Overall Score = Run Performance × Position Adjustment
```

### Pros
- External data source - no reliance on race results
- Athletes understand parkrun benchmarking
- Accounts for individual ability, not just race conditions
- Data already exists and is public

### Cons
- Only benchmarks run, not swim/bike
- Not all athletes have parkrun history
- Doesn't account for fatigue after swim/bike
- Parkrun PB vs race run isn't 1:1 (freshness, drafting rules differ)

### Data Requirements
- Athlete parkrun IDs (voluntary registration)
- Web scraping or API access to parkrun results
- Race results with split times (run split specifically)

### Minimum Viable Version
- Pilot with athletes who opt in and provide parkrun links
- Use parkrun as tiebreaker or bonus rather than primary score
- Manual lookup initially, automate later if successful

---

## Proposal C: Course-Historical Benchmarking

### Concept
Build up historical data for each course over multiple years. Score athletes against "what this course typically produces" rather than today's field.

### How It Works

**Year 1 (bootstrap):**
- Use percentage-of-winner scoring
- Record all results with conditions (weather, course variations)
- Establish Course Baseline Times (CBT) by age group

**Year 2+:**
1. Before race: Look up CBT for this course/distance/age-group
2. Adjust CBT for conditions if needed (e.g., +5% for headwind)
3. Score athletes: `Score = (CBT ÷ Actual Time) × 1000`

**Example:**
Smalltown Sprint Triathlon - historical F50-59 median = 1:28:00

This year, headwind adjustment = +3%, so CBT = 1:31:00

Athlete finishes in 1:25:00 → Score = (91 ÷ 85) × 1000 = **1071 points**

### Pros
- Truly benchmarks the course, not the field
- No reliance on who shows up
- Gets better over time as data accumulates
- Transparent - athletes can see historical data

### Cons
- Takes years to build reliable baselines
- New courses have no history
- Course changes (road works, route tweaks) reset the benchmark
- Weather adjustments are subjective

### Data Requirements
- Multi-year results archive
- Course identification (same venue ≠ same course if route changes)
- Weather records or race-day condition notes

### Minimum Viable Version
- Start with 3-5 established annual races
- Use median time rather than winner (more stable)
- Add new courses as they run 3+ times

---

## Comparison Matrix

| Aspect | A: Benchmarker Pool | B: Parkrun-Anchored | C: Course-Historical |
|--------|---------------------|---------------------|----------------------|
| **Calibrates for** | Course + conditions | Individual ability | Course (long-term) |
| **Bootstrap difficulty** | Medium (need to rate benchmarkers) | Low (parkrun data exists) | High (need years of data) |
| **Ongoing admin** | Medium (track benchmarkers) | Low (automated possible) | Low (once established) |
| **Data dependency** | Benchmarkers must race | Athletes need parkrun | Recurring courses only |
| **Fairness** | High (if benchmarkers representative) | Medium (run-biased) | High (if course stable) |
| **Athlete understanding** | Medium | High (parkrun familiar) | High (historical context) |
| **Cross-discipline?** | Could work | No (run only) | Yes (per discipline) |

---

## Recommendation

**Start with Proposal A (Regional Benchmarker Pool)** for these reasons:

1. Works immediately - no multi-year bootstrap
2. Handles any course, including new ones
3. Can be extended to all disciplines (tri, du, aquathlon, aquabike)
4. Creates engaged community (benchmarkers are stakeholders)
5. Similar principle to MyTriRanking but simpler execution

**Hybrid option:** Combine A with elements of C - use benchmarkers for calibration, but also build course history as a cross-check.

---

## Open Questions

- How many benchmarkers are needed for reliable calibration?
- Should benchmarker ratings be public or private?
- How do we handle benchmarkers having a bad day?
- What happens when a benchmarker moves away or retires?

## Related
- [[scoring-methodologies]]
- [[source-mytriranking-methodology]]
- [[cross-discipline-comparison]]
