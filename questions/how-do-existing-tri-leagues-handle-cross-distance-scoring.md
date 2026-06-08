---
type: question
created: 2026-06-06
owner:
review-by:
status: answered
priority: high
tags: [scoring, distance-normalisation, existing-systems]
---

# How do existing triathlon leagues handle cross-distance scoring?

## Context
We need to rank athletes who compete across sprint, standard, middle, and long distances within the same league table. This is the foundational challenge for any fantasy triathlon league.

## Why This Matters
If we can find existing systems that athletes and clubs already accept, we can adopt or adapt rather than inventing from scratch. Existing systems have faced scrutiny and iteration.

## Current Understanding
- Different distances mean very different finish times (sprint ~1hr vs long ~10+hrs)
- Raw times are not comparable
- Some form of normalisation or points system must be used

## What We Don't Know
- What systems do British Triathlon regions currently use?
- Do club championships handle this?
- What about parkrun's age-grading - does triathlon have equivalent?
- How do World Triathlon rankings work?

## Potential Approaches
- Search British Triathlon regional league rules
- Look at club championship scoring systems
- Examine World Triathlon ranking methodology
- Check if any commercial fantasy tri platforms exist

## Related Concepts
- [[distance-normalisation]]
- [[points-based-scoring]]
- [[time-based-scoring]]

## Relevant Sources
(none yet)

## Related Questions
- [[what-scoring-systems-exist-for-multi-sport-comparison]]
- [[how-do-running-age-grading-systems-work]]

## What Would Constitute an Answer?
Documentation of 2-3 existing systems with their rules, showing how they handle distance variation, with notes on athlete reception.

## Investigation Notes

### 2026-06-06
Researched British Triathlon East Region Adult League.

**Key finding:** They sidestep the distance comparison problem elegantly:
- Each race (sprint or standard) produces scores as % of that race's winner
- A score of 9200 at a sprint = 92% of sprint winner
- A score of 8800 at a standard = 88% of standard winner
- These are directly comparable because both are percentages
- Best 3 scores count regardless of which distances they came from

**The requirement to race both distances** ensures no one can game by only doing their preferred format, but the actual comparison works because percentages normalise the raw times.

This doesn't solve course difficulty (flat vs hilly) but does solve the "sprint times are shorter than standard times" problem.

**Sources documented:**
- [[source-british-triathlon-east-adult-league]]
- [[source-northern-trier-series]]

## Answer
**Percentage-of-winner scoring.** Each race produces scores as percentage of the category winner (typically 10,000 = 100%). These percentage scores are directly comparable across distances because they measure "how close were you to the best person at this specific race" rather than absolute times.

Remaining gap: What about cross-discipline (tri vs du vs aquabike)?
