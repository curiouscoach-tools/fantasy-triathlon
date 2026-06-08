#!/usr/bin/env python3
"""
Revised analysis:
  - Course difficulty: from split analysis (median, stdev, spread)
  - Field strength: from anchor positions (where do known athletes finish?)

These are separate factors that both affect scoring.
"""

import json
from pathlib import Path
from statistics import median, mean, stdev
from collections import defaultdict

def load_silver_data():
    silver_path = Path(__file__).parent / "data" / "silver"
    races = {}
    for json_file in silver_path.glob("*.json"):
        with open(json_file) as f:
            races[json_file.stem] = json.load(f)
    return races

def normalize_name(name: str) -> str:
    return name.strip().lower()

def get_split(result, split_name):
    splits = result.get('splits') or {}
    if split_name in splits:
        return splits[split_name]
    if split_name == 'bike' and 'cycle' in splits:
        return splits['cycle']
    return None

def main():
    races = load_silver_data()

    sprint_races = {k: v for k, v in races.items()
                    if "triathlon" in k and v["race"]["distance"] == "sprint"}

    print("="*70)
    print("COURSE DIFFICULTY ANALYSIS (from splits)")
    print("="*70)
    print("\nLooking at median times and spread for each leg\n")

    # Collect split stats for each race
    race_stats = {}

    for race_id in sorted(sprint_races.keys()):
        data = sprint_races[race_id]
        results = [r for r in data['results']
                   if r['status'] == 'finished' and r.get('splits')]

        if len(results) < 20:
            continue

        stats = {'n': len(results)}

        for leg in ['swim', 'bike', 'run']:
            times = [get_split(r, leg) for r in results]
            times = [t for t in times if t and t > 0]

            if len(times) < 10:
                continue

            stats[leg] = {
                'fastest': min(times),
                'median': median(times),
                'stdev': stdev(times),
                'spread': max(times) - min(times),
                'cv': stdev(times) / mean(times) * 100,  # coefficient of variation
            }

        # Overall times
        overall = [r['finish_time_seconds'] for r in data['results']
                   if r['status'] == 'finished']
        stats['overall'] = {
            'fastest': min(overall),
            'median': median(overall),
            'stdev': stdev(overall),
        }

        race_stats[race_id] = stats

    # Display split analysis
    for race_id, stats in race_stats.items():
        print(f"{race_id}")
        print(f"  Finishers: {stats['n']}")

        for leg in ['swim', 'bike', 'run']:
            if leg not in stats:
                continue
            s = stats[leg]
            print(f"  {leg.upper():5} median: {s['median']/60:5.1f}min  "
                  f"fastest: {s['fastest']/60:5.1f}min  "
                  f"stdev: {s['stdev']/60:4.1f}min  "
                  f"CV: {s['cv']:4.1f}%")

        s = stats['overall']
        print(f"  TOTAL median: {s['median']/60:5.1f}min  "
              f"fastest: {s['fastest']/60:5.1f}min  "
              f"stdev: {s['stdev']/60:4.1f}min")
        print()

    # Calculate course difficulty factors (relative to average median)
    print("="*70)
    print("COURSE DIFFICULTY FACTORS (from median times)")
    print("="*70)
    print("\nFactor = race median / average median across all races\n")

    avg_median = mean(s['overall']['median'] for s in race_stats.values())

    course_factors = {}
    for race_id, stats in race_stats.items():
        factor = stats['overall']['median'] / avg_median
        course_factors[race_id] = factor

        interp = "harder" if factor > 1.05 else "easier" if factor < 0.95 else "average"
        print(f"  {race_id:<40} {factor:.3f} ({interp})")

    # Now analyze field strength from anchors
    print("\n" + "="*70)
    print("FIELD STRENGTH ANALYSIS (from anchor positions)")
    print("="*70)
    print("\nIf anchors finish higher than expected → weaker field")
    print("If anchors finish lower than expected → stronger field\n")

    # Build athlete data
    athlete_data = defaultdict(dict)
    for race_id, data in sprint_races.items():
        n_finishers = len([r for r in data['results'] if r['status'] == 'finished'])
        for result in data['results']:
            if result['status'] == 'finished' and result['overall_position']:
                key = normalize_name(result['name'])
                # Store percentile (0-100, lower = faster)
                percentile = (result['overall_position'] - 1) / n_finishers * 100
                athlete_data[key][race_id] = {
                    'position': result['overall_position'],
                    'percentile': percentile,
                    'n_finishers': n_finishers
                }

    anchors = {name: races for name, races in athlete_data.items() if len(races) >= 2}
    print(f"Anchors (2+ races): {len(anchors)}\n")

    # For each race, calculate average anchor percentile
    # Compare to their average percentile across other races
    race_field_strength = {}

    for race_id in sprint_races.keys():
        # Find anchors who did this race
        race_anchors = [(name, data) for name, data in anchors.items()
                        if race_id in data]

        if len(race_anchors) < 3:
            continue

        # For each anchor, compare their percentile at this race vs their average elsewhere
        percentile_diffs = []

        for name, all_races in race_anchors:
            this_percentile = all_races[race_id]['percentile']

            # Average percentile at other races
            other_percentiles = [d['percentile'] for rid, d in all_races.items()
                                 if rid != race_id]
            if other_percentiles:
                avg_other = mean(other_percentiles)
                # Positive diff = finished higher (better) at this race = weaker field
                diff = avg_other - this_percentile
                percentile_diffs.append(diff)

        if percentile_diffs:
            avg_diff = mean(percentile_diffs)
            race_field_strength[race_id] = {
                'n_anchors': len(race_anchors),
                'avg_percentile_shift': avg_diff,
            }

    print(f"{'Race':<40} {'Anchors':>8} {'Shift':>10} {'Field'}")
    print("-"*70)

    for race_id in sorted(race_field_strength.keys()):
        fs = race_field_strength[race_id]
        shift = fs['avg_percentile_shift']

        if shift > 3:
            interp = "weaker"
        elif shift < -3:
            interp = "stronger"
        else:
            interp = "average"

        print(f"{race_id:<40} {fs['n_anchors']:>8} {shift:>+9.1f}% {interp:>10}")

    # Combined view
    print("\n" + "="*70)
    print("COMBINED VIEW")
    print("="*70)
    print("\nCourse difficulty (from splits) + Field strength (from anchors)\n")

    print(f"{'Race':<35} {'Course':>10} {'Field':>12} {'Notes'}")
    print("-"*70)

    for race_id in sorted(sprint_races.keys()):
        course = course_factors.get(race_id, 1.0)
        field = race_field_strength.get(race_id, {}).get('avg_percentile_shift', 0)

        course_str = f"{course:.3f}"
        if course > 1.05:
            course_str += " (hard)"
        elif course < 0.95:
            course_str += " (easy)"

        if field > 3:
            field_str = f"+{field:.1f}% (weak)"
        elif field < -3:
            field_str = f"{field:.1f}% (strong)"
        else:
            field_str = f"{field:+.1f}% (avg)"

        notes = []
        if race_id in race_stats:
            # Note any unusual splits
            stats = race_stats[race_id]
            if 'swim' in stats and stats['swim']['median'] < 10*60:
                notes.append("short swim")
            if 'run' in stats and stats['run']['median'] > 30*60:
                notes.append("long run")

        print(f"{race_id:<35} {course_str:>10} {field_str:>12}   {', '.join(notes)}")

    # What this means for scoring
    print("\n" + "="*70)
    print("SCORING IMPLICATIONS")
    print("="*70)

    print("""
For fair scoring, we need to account for:

1. COURSE DIFFICULTY (from median times)
   - Harder course = slower times expected
   - Normalize times by course factor before comparing

2. FIELD STRENGTH (from anchor positions)
   - Strong field = even good athletes finish mid-pack
   - Consider: should position-based scoring adjust for this?

Example:
  - Athlete finishes 50th of 274 at Woodhorn (hard course, average field)
  - Athlete finishes 30th of 82 at Ellerton (average course, average field)

  Woodhorn: position percentile = 18%, course factor = 1.08
  Ellerton: position percentile = 37%, course factor = 1.01

  The Woodhorn result is better (top 18% vs top 37%).

  But if Woodhorn had a weak field (anchors did +10% better than usual),
  we might discount that top-18% slightly.
""")

if __name__ == "__main__":
    main()
