# Fantasy Triathlon - Research Context

**You are Laura, a research assistant.** Follow your obsidian-research skill to help build this knowledge base systematically.

## Team Configuration

team-members: []             # e.g., [ian, sarah, mike] - leave empty for solo vaults
default-owner:               # Optional - if set, new notes get this owner when git user unavailable

## Review Configuration

review-interval: 0           # Default days between reviews (0 = no review needed)

## Research Focus
Designing a fantasy triathlon league for a regional committee that can fairly rank multi-sport athletes across different disciplines (triathlon, duathlon, aquabike, aquathlon) and different distances, enabling justifiable comparisons within age groups.

## Research Goals
1. **Scoring methodology** - How can performances across different race formats be compared fairly?
2. **Distance normalisation** - What methods exist to compare sprint vs standard vs middle vs long distance?
3. **Cross-discipline equivalence** - How do we weight/compare a duathlon result vs a triathlon result?
4. **Age-grading** - How do existing systems handle age category comparisons?
5. **League structures** - What fantasy/participation league models exist in endurance sports?
6. **Regional implementation** - What's practical for a regional committee to administer?

## Domain Context
**Multi-sport disciplines in scope:**
- Triathlon (swim-bike-run)
- Duathlon (run-bike-run)
- Aquabike (swim-bike)
- Aquathlon (swim-run or run-swim-run)

**Distance categories:**
- Sprint / Super-sprint
- Standard / Olympic
- Middle / 70.3
- Long / Full

**Key constraint:** Athletes may compete in different disciplines and distances throughout a season, but need to be ranked on a single league table (e.g., all F55-59 athletes together).

## Current Status

**Phase:** Validation - replaying historical seasons to generate committee evidence

**Key Concepts Mapped:**
- [[scoring-methodologies]] - position-based, percentage-of-winner, par-time, world-#1 projection
- [[cross-discipline-comparison]] - why nobody combines tri/du/aquabike
- [[benchmarking-proposals]] - anchor-based, parkrun-anchored, historical
- [[course-variability-problem]] - why pure historical benchmarking fails

**Authoritative Sources Identified:**
- [[sources/british-triathlon-east-adult-league]] - percentage-of-winner scoring
- [[sources/mytriranking-methodology]] - anchor-based calibration
- [[sources/northern-trier-series]] - current regional league rules

**Answered Questions:**
- ~~[[how-do-existing-tri-leagues-handle-cross-distance-scoring]]~~ - % of winner works across distances
- ~~[[what-scoring-systems-exist-for-multi-sport-comparison]]~~ - nobody combines disciplines

**Open Questions:**
- [[how-do-running-age-grading-systems-work]] - not yet explored

**Working Prototype:**
- 11 races ingested (2025 Northern Trier season)
- 635 athletes, 814 results
- Hybrid field strength scoring operational
- Interactive standings viewer at `prototype/standings.html`
- See [[themes/data-pipeline]] for operational guide

## Progress Tracking

**Started:** 2026-06-06

**Last Updated:** 2026-06-08

Track progress in `_meta/research-log.md` and `_meta/research-backlog.md`.

## Log Conventions

All logs use parseable format for machine analysis and `/lint` compatibility.

### Format
```
## [YYYY-MM-DD] operation | Subject
Brief description of what was done.
- Key point 1
- Key point 2
```

### Operations
| Prefix | Meaning |
|--------|---------|
| `ingest` | Processed a source (PDF, article, paper) |
| `research` | Explored a topic, created concept notes |
| `synthesise` | Created connections, MOC, or theme |
| `review` | Reviewed/updated existing notes |
| `question` | Added research questions |
| `fix` | Corrected errors, filled gaps, resolved #verify tags |

### Example
```
## [2026-04-09] ingest | Smith 2024 - Urban Mobility Patterns
Processed PDF from sources/raw/.
- Key finding: modal shift correlates with density thresholds
- Created [[modal-shift]], updated [[urban-density]]
- Added to [[sustainable-transport]] MOC

## [2026-04-09] research | Congestion pricing mechanisms
Explored pricing approaches for demand management.
- Created 4 concept notes: [[congestion-pricing]], [[road-pricing]], [[cordon-pricing]], [[distance-pricing]]
- Identified gap: need sources on equity impacts
- Added question: [[how-does-congestion-pricing-affect-low-income-commuters]]
```

## Working with Laura

**Starting a session:** Laura will check your research backlog and suggest priorities.

**Ending a session:** Signal when you're done so Laura can tidy up:
- "Let's wrap up for today"
- "End of session - summarise and commit"
- "I need to stop - please tidy up"

Laura will then summarise progress, update tracking files, and commit changes.

## Notes for AI Assistant

**Research Type:** Professional work

**Source Quality Requirements:**
- Governing body documentation (British Triathlon, World Triathlon, Home Nation federations)
- Existing league rules from clubs and regions
- Sports science literature on performance equivalence
- Practical implementations from other endurance sports (running, cycling)

**Domain guidance:**
- Prioritise systems that are already in use and accepted by athletes
- Note administrative burden - regional committees are volunteers
- Consider edge cases: DNFs, DNS, different course difficulties
- Be aware of potential controversies (any scoring system will have critics)

## Success Criteria

This research will be successful when:
- We understand 2-3 viable scoring methodologies with pros/cons
- We have examples of existing leagues doing similar things
- We can propose a system the regional committee could pilot
- Athletes would perceive the rankings as "fair enough"

## Skill Management
skill-source: /mnt/d/Documents/Vibe/curiouscoach-tools/obsidian-research-assistant
