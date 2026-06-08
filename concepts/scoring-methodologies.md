---
type: concept
created: 2026-06-06
owner:
review-by:
status: working
tags: [scoring, methodology, comparison]
---

# Scoring Methodologies for Multi-Sport Leagues

There are three main approaches to scoring triathlon league tables, each with different implications for fairness.

## 1. Position-Based (Northern Trier approach)

**Formula:** `Score = 100 - (Position ÷ (Starters + 1)) × 100`

**How it works:**
- Winning a race with 200 starters = 99.5 points
- Winning a race with 40 starters = 97.5 points
- Finishing 5th of 66 starters = 92.5 points

**Pros:**
- Simple to calculate
- Rewards showing up to popular races
- Easy to explain

**Cons:**
- **Smaller races give an advantage** - finishing 3rd of 20 (85 points) beats finishing 15th of 200 (92.5 points)? No, wait - let me recalculate:
  - 3rd of 20: 100 - (3÷21)×100 = 85.7 points
  - 15th of 200: 100 - (15÷201)×100 = 92.5 points
- Actually the formula does reward bigger races. But the **quality of field** isn't accounted for - winning a small club race with weak field scores nearly as well as winning a competitive race
- Penalises fast athletes at small races (no matter how fast, can't score >97.5 at a 40-person race)

**Source:** [[source-northern-trier-series]]

## 2. Percentage-of-Winner (UK Club Championships)

**Formula:** `Score = (Winner's Time ÷ Your Time) × 1000`

**How it works:**
- Winner always scores 1000
- If you're 5% slower than winner, you score 950
- Your score reflects your relative performance, not field size

**Pros:**
- Field size doesn't matter - only your time relative to winner
- Rewards actual performance
- Can compare across different races

**Cons:**
- A weak field with a slow winner makes everyone's percentage look better
- Doesn't account for course difficulty
- Age-group winners vary in ability

**Variations:**
- Score within your age group (winner of F55-59 = 1000 for that category)
- Score against overall winner (harder comparison)
- Use 10,000 base instead of 1000 for more granularity

**Source:** Glossop Triathlon Club, Welsh Triathlon Super Series, [[source-british-triathlon-east-adult-league]]

**Working Example - British Triathlon East Region:**
- Winner of Open/Female = 10,000 points
- Others relative to winner's time
- Best 3 of unlimited races count
- **Must race both Sprint and Standard distances** - avoids gaming
- This is an official British Triathlon regional series

## 3. Par-Time / Pacesetter (USA Triathlon)

**Formula:** `Score = (Par Time ÷ Your Time) × 100`

**How it works:**
1. Identify "pacesetters" - athletes with established ranking scores
2. Calculate their expected time: `actual time × (their score ÷ 100)`
3. Drop top/bottom 20%, average the middle 60% = par time
4. Your score = how you compare to par time

**Pros:**
- Most robust - accounts for course difficulty, conditions, field strength
- Allows comparison across any race
- Self-correcting over time as more data accumulates

**Cons:**
- Complex to administer
- Needs historical data / bootstrapping period
- Harder to explain to athletes

**Source:** [USA Triathlon Rankings](https://www.usatriathlon.org/rankings)

## 4. World #1 Projection (My Tri Ranking)

**Formula:** `Score = percentage difference from projected World #1 time`

**How it works:**
- Calculate what time the world #1 would do on this course
- Express your time as percentage of that benchmark

**Pros:**
- Consistent benchmark across all races
- Aspirational / understandable ("I'm 65% of Alex Yee")

**Cons:**
- How do you project World #1 time for local courses?
- May not be meaningful for age-groupers

**Source:** [My Tri Ranking](https://www.mytriranking.com/how-the-rankings-work)

## Comparison Table

| Method | Field Size Matters? | Course Difficulty? | Admin Complexity |
|--------|--------------------|--------------------|------------------|
| Position-based | Yes (larger = better max score) | No | Low |
| % of Winner | No | No (weak winner = inflated %) | Low |
| Par Time | No | Yes (pacesetters calibrate) | High |
| World #1 | No | Partially | Medium |

## Recommendation for Regional League

For a volunteer-run regional committee, the **percentage-of-winner** approach is probably the sweet spot:
- No field size bias
- Simple calculation
- Can be done from results on the day
- Fair enough that athletes accept it

The par-time approach is more accurate but requires infrastructure the region likely doesn't have.

## Related
- [[position-based-scoring]]
- [[percentage-of-winner]]
- [[par-time-scoring]]
- [[how-do-existing-tri-leagues-handle-cross-distance-scoring]]
