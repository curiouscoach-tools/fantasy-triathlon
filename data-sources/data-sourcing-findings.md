---
type: context
created: 2026-06-06
owner:
review-by:
status: working
tags: [data, sources, results, practical]
---

# Data Sourcing Findings

## Races in the 2025 Northern Trier League

Mark Christie's 2025 league races:
1. Northumberland Duathlon (6 Apr 2025)
2. Ponteland Triathlon (18 May 2025)
3. Ellerton Triathlon (14 Jun 2025)
4. Woodhorn Triathlon (5-6 Jul 2025)
5. Steelman Triathlon (19 Jul 2025)
6. Hartlepool Big Lime Triathlon (Aug 2025)
7. Coquet Triathlon (date TBC)
8. Teesdale Triathlon (date TBC)
9. Coalfields Duathlon (date TBC)

## Results Sources Identified

| Race | Timing Company | Results URL | Accessible? |
|------|---------------|-------------|-------------|
| Northumberland Duathlon | Timing Up North | resultsbase.net/event/7003 | 403 Forbidden |
| Ponteland | Embrace Events | racebest.com/results/q8t3v | No results yet |
| Ellerton | Timing Up North | timingupnorthresults.co.uk | 403 Forbidden |
| Woodhorn | Timing Up North | resultsbase.net/event/7163 | 403 Forbidden |
| Steelman | British Triathlon | britishtriathlon.org | 403 Forbidden |
| Hartlepool | Timing Up North | timingupnorthresults.co.uk | 403 Forbidden |
| Teesdale | Timing Up North | timingupnorthresults.co.uk | 403 Forbidden |

## The Problem: Timing Websites Block Automated Access

All major timing websites return **403 Forbidden** errors when accessed programmatically:
- timingupnorthresults.co.uk
- resultsbase.net
- britishtriathlon.org/events/results

This is common anti-scraping protection.

## What We Know About Results

From search snippets (not full data):

**Hartlepool Big Lime 2025:**
- 276 finishers total
- Standard Tri M top 3: Matthew Alderson (1:59:43), Stephen Knight (2:02:18), Liam Walshaw (2:02:53)
- Standard Tri F top 3: Fran Bell (2:18:39), Sarah Watts (2:21:11), Lucy Crookes (2:21:29)

**Ellerton 2025:**
- Events: Sprint Tri, Standard Tri, Aquabike Sprint/Standard, Relays
- Results exist but behind blocked website

**Woodhorn 2025:**
- Events: Sprint/Standard Tri, Aquabike, Aquathlon, Relays
- Results exist but behind blocked website

## Options for Getting Data

### Option 1: Manual Download
User visits timing websites in browser, downloads CSV/Excel exports manually, provides to system.

**Pros:** Works now, no API needed
**Cons:** Manual effort per race

### Option 2: Contact Timing Companies
Request data access agreement with:
- Timing Up North Ltd
- Results Base
- Wild Deer Events

**Pros:** Proper data relationship
**Cons:** May take time, may have conditions

### Option 3: Race Organiser Partnership
Work with race organisers directly. They receive results from timing companies and may share more freely.

**Pros:** Local relationship, motivated to help
**Cons:** Fragmented, varies by race

### Option 4: MyTriRanking Data
If your contact at MyTriRanking can share their data, they've already aggregated results for many of these races.

**Pros:** Pre-processed, athlete matching done
**Cons:** Depends on relationship/willingness

### Option 5: British Triathlon API
Check if British Triathlon has an official API for results access.

**Pros:** Official, comprehensive
**Cons:** May not exist or may be restricted

## Northern Trier League Standings

The Northern Trier site embeds Google Sheets for standings:
- docs.google.com links embedded in the site
- These contain calculated league standings (not raw results)
- Could be useful for validation once we have our own calculations

## Recommendations

**Immediate:** Ask user to manually download 2-3 race result CSVs to test the prototype with real data.

**Short-term:** Establish relationship with one timing company (Timing Up North seems to cover most races).

**Medium-term:** Build ingestion for common CSV formats from timing companies.

## Related

- [[system-specification]]
- [[scoring-methodologies]]
