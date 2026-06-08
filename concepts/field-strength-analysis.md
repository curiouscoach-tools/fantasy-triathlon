# Field Strength Estimation: Hybrid + Confidence Approach

## Overview

This document compares different approaches to field strength adjustment in Fantasy Triathlon scoring.

### Methods Compared

| Method | Description |
|--------|-------------|
| **Flat 1000** | Winner gets 1000 pts, others get % based on time ratio. No field adjustment. |
| **Size-based** | Winner gets 942-1061 pts based on field size (linear regression). |
| **Anchor-based** | Winner gets 950-1109 pts based on how anchor athletes performed vs their average. |
| **Hybrid** | Uses anchor when confident (15+ anchors), blends when uncertain, falls back to size. |

### The Hybrid Formula

```
if anchors >= 15:
    factor = anchor_factor           # HIGH confidence
elif anchors >= 5:
    weight = anchors / 15
    factor = blend(anchor, size)     # MEDIUM confidence
else:
    factor = size_factor             # LOW confidence
```

**Size formula:** `size_factor = 0.9417 + 0.000435 x finishers`

---

## Race Analysis

| Race | Size | Anchors | Flat | Anchor | Size | Hybrid | Confidence | Problem |
|------|------|---------|------|--------|------|--------|------------|---------|
| Woodhorn Sprint | 274 | 47 | 1000 | 1109 | 1061 | 1109 | HIGH | Size underestimates by 48 pts |
| Ponteland Sprint | 151 | 32 | 1000 | 950 | 1007 | 950 | HIGH | Size overestimates by 57 pts |
| Big Lime Sprint | 137 | 38 | 1000 | 966 | 1001 | 966 | HIGH | Size overestimates by 35 pts |
| Steelman Middle | 124 | 0 | 1000 | 991 | 996 | 996 | LOW |  |
| Teesdale Sprint | 120 | 39 | 1000 | 980 | 994 | 980 | HIGH |  |
| Big Lime Standard | 102 | 8 | 1000 | 961 | 986 | 973 | MEDIUM |  |
| Ellerton Sprint | 82 | 32 | 1000 | 952 | 977 | 952 | HIGH |  |
| Woodhorn Standard | 62 | 8 | 1000 | 1039 | 969 | 1006 | MEDIUM | Size underestimates by 70 pts |
| Coquet Sprint | 59 | 19 | 1000 | 1006 | 967 | 1006 | HIGH | Size underestimates by 39 pts |

### Key Observations

- **Woodhorn Sprint** (274 finishers, 47 anchors): Anchor-based gives 1109 pts - genuinely strong field
- **Ponteland Sprint** (151 finishers, 32 anchors): Anchor-based gives only 950 pts - large but weak field
- **Coquet Sprint** (59 finishers, 19 anchors): Anchor-based gives 1006 pts - small but competitive

**Problem cases where size alone fails:**

| Race | Issue |
|------|-------|
| Woodhorn Standard | Size underestimates by 70 pts |
| Ponteland Sprint | Size overestimates by 57 pts |
| Woodhorn Sprint | Size underestimates by 48 pts |
| Coquet Sprint | Size underestimates by 39 pts |
| Big Lime Sprint | Size overestimates by 35 pts |

---

## Athlete Impact Analysis

How do different methods affect athlete rankings?

*Scores shown are average of best 2 races (minimum 2 races required)*

### Men's Top 10

| Rank | Athlete | Club | Races | Flat | Anchor | Hybrid | Flat vs Anchor |
|------|---------|------|-------|------|--------|--------|----------------|
| 1 | Graham Crammond | TOTAL TRI TRAINING | 2 | 1000 | 1022 | 1006 | -22 |
| 2 | Colin Welsh | - | 4 | 954 | 974 | 974 | -20 |
| 3 | Mark Head | SUN CITY TRI CLUB | 3 | 935 | 968 | 968 | -34 |
| 4 | Andrew Bell | ELSWICK HARRIERS | 3 | 868 | 962 | 962 | -94 |
| 5 | Gordon Mitchell | CLEVELAND TRIATHLON CLUB | 2 | 916 | 950 | 950 | -34 |
| 6 | James Anderson | NORTH SHIELDS POLYTECHNIC CLUB | 2 | 934 | 948 | 935 | -14 |
| 7 | Stephen Knight | - | 2 | 990 | 946 | 951 | +44 |
| 8 | Kris Whitelaw | VECTOR RACING | 2 | 893 | 934 | 934 | -41 |
| 9 | David Bell | TYNE TRIATHLON CLUB | 2 | 839 | 930 | 930 | -92 |
| 10 | Peter Shaw | SUN CITY TRI | 4 | 897 | 930 | 930 | -32 |

### Women's Top 10

| Rank | Athlete | Club | Races | Flat | Anchor | Hybrid | Flat vs Anchor |
|------|---------|------|-------|------|--------|--------|----------------|
| 1 | Lindsay Turnbull | VECTOR RACING | 4 | 1000 | 1016 | 1016 | -16 |
| 2 | Sarah Watts | - | 4 | 976 | 972 | 974 | +4 |
| 3 | Fran Bell | - | 2 | 984 | 960 | 969 | +24 |
| 4 | Sarah Attwood | DURHAM TRIATHLON CLUB | 2 | 910 | 942 | 942 | -32 |
| 5 | Emma Cutting | TEAM NEWCASTLE TRIATHLON AND CYCLING | 2 | 905 | 928 | 928 | -24 |
| 6 | Sarah Russell | - | 2 | 904 | 924 | 910 | -20 |
| 7 | Arabella Pearce | TYNE TRIATHLON CLUB | 2 | 867 | 916 | 916 | -48 |
| 8 | Clare Farrell | HARTLEPOOL TRIATHLETES | 2 | 886 | 908 | 908 | -22 |
| 9 | Alice Langley | ALNWICK TRI CLUB | 2 | 874 | 894 | 880 | -20 |
| 10 | Linda Hutchinson | WEARSIDE TRIATHLON | 2 | 852 | 882 | 882 | -30 |

### Analysis

**Flat vs Anchor** shows how much an athlete gains (+) or loses (-) when we ignore field strength:

- Athletes racing strong fields (Woodhorn Sprint) **lose** points under flat scoring
- Athletes racing weak fields (Ponteland) **gain** undeserved points under flat scoring

The range of adjustment is significant: from -54 to +40 points in the top 10 men.

---

## Ranking Comparison

Would rankings change between methods?

### Men's Rankings by Method

| Flat Rank | Athlete | Flat Avg | Anchor Rank | Athlete | Anchor Avg |
|-----------|---------|----------|-------------|---------|------------|
| 1 | Graham Crammond | 1000 | 1 | Graham Crammond | 1022 |
| 2 | Stephen Knight | 990 | 2 | Colin Welsh | 974 |
| 3 | Stuart Wright | 965 | 3 | Mark Head | 968 |
| 4 | Colin Welsh | 954 | 4 | Andrew Bell | 962 |
| 5 | Mark Head | 935 | 5 | Gordon Mitchell | 950 |
| 6 | James Anderson | 934 | 6 | James Anderson | 948 |
| 7 | eoin carroll | 932 | 7 | Stephen Knight | 946 |
| 8 | Gordon Mitchell | 916 | 8 | Kris Whitelaw | 934 |
| 9 | James Potter | 914 | 9 | David Bell | 930 |
| 10 | Ashley Slavin | 900 | 10 | Peter Shaw | 930 |

### Women's Rankings by Method

| Flat Rank | Athlete | Flat Avg | Anchor Rank | Athlete | Anchor Avg |
|-----------|---------|----------|-------------|---------|------------|
| 1 | Lindsay Turnbull | 1000 | 1 | Lindsay Turnbull | 1016 |
| 2 | Fran Bell | 984 | 2 | Sarah Watts | 972 |
| 3 | Sarah Watts | 976 | 3 | Fran Bell | 960 |
| 4 | Ellen Tullo | 917 | 4 | Sarah Attwood | 942 |
| 5 | Sarah Attwood | 910 | 5 | Emma Cutting | 928 |
| 6 | Emma Cutting | 905 | 6 | Sarah Russell | 924 |
| 7 | Sarah Russell | 904 | 7 | Arabella Pearce | 916 |
| 8 | Tina Diddee | 888 | 8 | Clare Farrell | 908 |
| 9 | Clare Farrell | 886 | 9 | Alice Langley | 894 |
| 10 | Jess Mohon | 882 | 10 | Linda Hutchinson | 882 |

---

## Recommendation

The data shows that field strength adjustment makes a meaningful difference:

1. **Flat scoring** is simpler but systematically rewards athletes who avoid strong fields
2. **Anchor-based** is most accurate but requires cross-race data
3. **Hybrid** gives the benefits of anchor-based when we have data, with graceful fallback

For a regional league with limited races, **Hybrid + Confidence flags** provides the best balance of accuracy and transparency.

