# Research Log - Fantasy Triathlon

## Overview
This log tracks the evolution of research in this vault.

## Timeline

## [2026-06-08] synthesise | Field strength analysis complete
Comprehensive comparison of scoring methods documented.
- Created [[prototype/field-strength-analysis]] comparing Flat, Size-based, Anchor-based, and Hybrid scoring
- Key finding: flat scoring systematically rewards avoiding strong fields (Andrew Bell loses 94 pts, Stephen Knight gains 44 pts)
- Hybrid approach recommended: use anchors when confident (15+), blend when uncertain (5-14), fall back to size when insufficient (<5)
- Generated PDF version for committee presentation
- Updated roadmap with validation plan

## [2026-06-08] synthesise | Combined standings working
Extended scoring engine to merge results across distances.
- Added "All Distances" option to standings viewer
- Triathletes can now be ranked across sprint, standard, and middle events
- Verified percentage-of-winner scoring works across distances (spreads similar: sprint 39.5%, standard 35.3%, middle 33%)
- Combined standings show 53 men (vs 29 sprint-only) and 26 women (vs 20 sprint-only)
- Fixed identity resolution bug for Lindsay Turnbull (split due to inconsistent club data)

## [2026-06-07] synthesise | Scoring engine fully operational
Built complete data pipeline from CSV to interactive standings.
- Created `build_gold.py` - transforms raw CSV results into gold layer JSON
- Built `standings.html` - interactive league table viewer with filters
- Loaded 11 races from 2025 season (9 triathlons, 2 duathlons)
- 635 athletes identified, 814 race results processed
- Percentage-of-winner scoring with field strength adjustment working
- Standings include race-by-race breakdown on click

## [2026-06-07] ingest | 2025 Northern Trier results
Successfully ingested real race data from multiple timing sources.
- Manual CSV download from timing company websites (RaceOrganiser, ResultsBase)
- Parsed varied formats, standardised to common schema
- Built fuzzy matching for athlete identity resolution
- Created gold layer data model (races.json, athletes.json, results.json, standings.json)

## [2026-06-06] research | Data sourcing investigation
Attempted to pull real-world results data for Northern Trier 2025 races.
- Identified 9 races in the league
- Found results exist on timingupnorthresults.co.uk, resultsbase.net, etc.
- **Problem: All timing websites block automated access (403 Forbidden)**
- Captured partial data from search snippets (Hartlepool top finishers)
- Created [[data-sources/data-sourcing-findings]] with options
- Recommendation: Manual CSV download for prototype testing, then establish timing company relationship

## [2026-06-06] synthesise | Working prototype
Built working Python prototype of the scoring engine.
- Core files: models.py, scoring.py, sample_data.py, demo.py
- Sample data: 20 athletes, 5 anchors, 3 races
- Demo shows anchor calibration, fallback behaviour, standings calculation
- Key observation: anchor rating spread affects calibration quality
- No external dependencies - runs with Python 3.10+ stdlib only
- Location: prototype/

## [2026-06-06] synthesise | Implementation specification
Created detailed technical specification for automated scoring system.
- Full data model (athletes, anchors, races, results, standings)
- Core algorithms with pseudocode (matching, scoring, rating updates)
- Results ingestion pipeline design
- Technology options comparison (CLI vs Web UI vs Full Platform)
- Recommended stack: Python/FastAPI + SQLite/Postgres + htmx
- Phased implementation plan (MVP → Ingestion → Web UI → Polish)
- Created [[implementation/system-specification]] and [[implementation/anchor-management]]
- Key challenge identified: athlete name matching across result sources

## [2026-06-06] synthesise | Hybrid proposal - anchor athletes
Refined benchmarking approach addressing course variability problem.
- Key insight: courses change, but returning athletes provide calibration thread
- Created [[course-variability-problem]] - why pure historical benchmarking fails
- Created [[proposal-hybrid-benchmarking]] - detailed hybrid approach
- Anchors calibrate on the day; history provides sanity-check
- Works for new courses, course changes, all disciplines
- Simpler than MyTriRanking but same core principle

## [2026-06-06] synthesise | Benchmarking proposals
Developed three alternative scoring approaches that benchmark courses rather than relying on winner's time.
- Proposal A: Regional Benchmarker Pool (MyTriRanking-inspired, simplified)
- Proposal B: Parkrun-Anchored Scoring (external data source for run calibration)
- Proposal C: Course-Historical Benchmarking (multi-year baseline)
- Created [[benchmarking-proposals]] with comparison matrix
- Recommendation: Start with A, hybrid with C over time

## [2026-06-06] research | Cross-discipline comparison - the verdict
Deep dive into MyTriRanking and World Triathlon approaches.
- **Key finding: Nobody combines disciplines.** Even sophisticated systems keep them separate.
- MyTriRanking explicitly states tri/du scores are incompatible (different benchmarks)
- World Triathlon maintains separate rankings per discipline
- Created [[cross-discipline-comparison]] concept note
- Created [[source-mytriranking-methodology]]
- Marked [[what-scoring-systems-exist-for-multi-sport-comparison]] as answered
- Recommendation: parallel league tables per discipline, possible "Multi-Sport Champion" award for versatility

## [2026-06-06] ingest | British Triathlon East Region Adult League
Captured detailed rules from official BT East regional series.
- Uses percentage-of-winner scoring (10,000 base)
- Requires both Sprint AND Standard races - clever anti-gaming measure
- Key insight: % scores are directly comparable across distances (sidesteps the "how to compare sprint vs standard" problem)
- Marked [[how-do-existing-tri-leagues-handle-cross-distance-scoring]] as answered
- Remaining question: cross-discipline comparison (tri vs du vs aquabike)

## [2026-06-06] research | Scoring methodology survey
Researched existing scoring systems across UK, USA, and World Triathlon.
- Identified 4 main approaches: position-based, percentage-of-winner, par-time, world-#1 projection
- Analysed Northern Trier system (position-based) and documented the "small race advantage" concern
- USA Triathlon's par-time system is most robust but requires infrastructure
- Percentage-of-winner may be sweet spot for volunteer-run regional leagues
- Created [[scoring-methodologies]] concept note and [[source-northern-trier-series]]
- Key sources: [USA Triathlon](https://www.usatriathlon.org/rankings), [My Tri Ranking](https://www.mytriranking.com/how-the-rankings-work)

## [2026-06-06] research | Initial scope and questions
Defined research focus for fantasy triathlon league scoring.
- Core challenge: comparing athletes across disciplines (tri, du, aquabike, aquathlon) and distances (sprint to long)
- Target output: justifiable league tables for age groups (e.g., F55-59)
- Created 3 question notes: [[how-do-existing-tri-leagues-handle-cross-distance-scoring]], [[what-scoring-systems-exist-for-multi-sport-comparison]], [[how-do-running-age-grading-systems-work]]
- Updated CLAUDE.md with research context
- Key insight: cross-discipline comparison may be harder than cross-distance

### 2026-06-06 - Vault Created
- Initial vault structure created
- Templates installed
- Ready for research to begin

---

## How to Use This Log

After significant research sessions, add an entry:
- Date
- What you explored
- Key findings or insights
- Questions that emerged
- Next steps

Use this to track session-by-session progress and key insights.
