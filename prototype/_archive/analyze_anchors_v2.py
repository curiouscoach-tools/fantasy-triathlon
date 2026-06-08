#!/usr/bin/env python3
"""
Anchor analysis v2: Fixed difficulty factor calculation.

The key insight: if we observe pairwise ratios between races,
we need to solve for factors that are CONSISTENT across all pairs.

Approach: Set one race as baseline (factor=1.0), derive others from
direct pairwise comparisons, then verify consistency.
"""

import json
from pathlib import Path
from collections import defaultdict
from statistics import mean, median
from math import log, exp

def load_silver_data():
    silver_path = Path(__file__).parent / "data" / "silver"
    races = {}
    for json_file in silver_path.glob("*.json"):
        with open(json_file) as f:
            data = json.load(f)
            races[json_file.stem] = data
    return races

def normalize_name(name: str) -> str:
    return name.strip().lower()

def main():
    races = load_silver_data()

    # Sprint triathlons only
    sprint_races = {k: v for k, v in races.items()
                    if "triathlon" in k and v["race"]["distance"] == "sprint"}

    print(f"Analyzing {len(sprint_races)} sprint triathlon races:\n")
    for race_id, data in sorted(sprint_races.items()):
        finishers = len([r for r in data["results"] if r["status"] == "finished"])
        winner = data["results"][0]
        print(f"  {race_id}")
        print(f"    Finishers: {finishers}, Winner: {winner['name']} ({winner['finish_time_str']})")

    # Build athlete -> race -> time
    athlete_times = defaultdict(dict)
    for race_id, data in sprint_races.items():
        for result in data["results"]:
            if result["status"] == "finished" and result["finish_time_seconds"]:
                key = normalize_name(result["name"])
                athlete_times[key][race_id] = result["finish_time_seconds"]

    # Anchors = 2+ races
    anchors = {name: times for name, times in athlete_times.items() if len(times) >= 2}
    print(f"\nAnchors (2+ races): {len(anchors)}")

    # Calculate pairwise ratios
    race_ids = sorted(sprint_races.keys())
    pairwise_ratios = {}  # (race_a, race_b) -> list of ratios (time_b / time_a)

    print(f"\n{'='*70}")
    print("PAIRWISE RATIOS (time at race B / time at race A)")
    print(f"{'='*70}\n")

    for i, race_a in enumerate(race_ids):
        for race_b in race_ids[i+1:]:
            shared = [name for name in anchors if race_a in anchors[name] and race_b in anchors[name]]
            if len(shared) < 3:
                continue

            ratios = []
            for name in shared:
                time_a = anchors[name][race_a]
                time_b = anchors[name][race_b]
                ratios.append(time_b / time_a)

            med_ratio = median(ratios)
            pairwise_ratios[(race_a, race_b)] = med_ratio
            pairwise_ratios[(race_b, race_a)] = 1.0 / med_ratio

            print(f"{race_a[:20]:20} → {race_b[:20]:20}: {med_ratio:.3f}x ({len(shared)} anchors)")

    # Now derive consistent factors
    # Use Ellerton as baseline (factor = 1.0) since it's "average"
    baseline = "ellerton_2025_triathlon_sprint"

    print(f"\n{'='*70}")
    print(f"DERIVING FACTORS (baseline: {baseline} = 1.000)")
    print(f"{'='*70}\n")

    factors = {baseline: 1.0}

    # First pass: direct ratios from baseline
    for race_id in race_ids:
        if race_id == baseline:
            continue
        if (baseline, race_id) in pairwise_ratios:
            # ratio = time_at_race / time_at_baseline
            factors[race_id] = pairwise_ratios[(baseline, race_id)]
            print(f"  {race_id}: {factors[race_id]:.3f} (direct from baseline)")
        elif (race_id, baseline) in pairwise_ratios:
            factors[race_id] = 1.0 / pairwise_ratios[(race_id, baseline)]
            print(f"  {race_id}: {factors[race_id]:.3f} (inverse from baseline)")

    # For any missing, try indirect derivation
    for race_id in race_ids:
        if race_id in factors:
            continue
        # Try to find a path through known factors
        for known_race, known_factor in list(factors.items()):
            if (known_race, race_id) in pairwise_ratios:
                factors[race_id] = known_factor * pairwise_ratios[(known_race, race_id)]
                print(f"  {race_id}: {factors[race_id]:.3f} (via {known_race})")
                break

    # Verify consistency
    print(f"\n{'='*70}")
    print("CONSISTENCY CHECK: predicted ratio vs observed ratio")
    print(f"{'='*70}\n")

    errors = []
    for (race_a, race_b), observed_ratio in pairwise_ratios.items():
        if race_a in factors and race_b in factors:
            predicted_ratio = factors[race_b] / factors[race_a]
            error_pct = (predicted_ratio - observed_ratio) / observed_ratio * 100
            errors.append(abs(error_pct))

            status = "✓" if abs(error_pct) < 5 else "⚠️"
            print(f"  {race_a[:15]:15} → {race_b[:15]:15}: observed {observed_ratio:.3f}, predicted {predicted_ratio:.3f}, error {error_pct:+.1f}% {status}")

    if errors:
        print(f"\n  Mean absolute error: {mean(errors):.1f}%")
        print(f"  Max error: {max(errors):.1f}%")

    # Now test predictions
    print(f"\n{'='*70}")
    print("PREDICTION TEST: For each anchor, predict time from other races")
    print(f"{'='*70}\n")

    all_errors = []

    # Test with athletes who have 3+ races
    test_anchors = {name: times for name, times in anchors.items() if len(times) >= 3}

    print(f"Testing {len(test_anchors)} anchors with 3+ races:\n")
    print(f"{'Athlete':<25} {'Target Race':<20} {'Predicted':>10} {'Actual':>10} {'Error':>8}")
    print("-" * 80)

    for name in sorted(test_anchors.keys())[:15]:
        times = test_anchors[name]

        for target_race in times.keys():
            if target_race not in factors:
                continue

            # Predict from other races
            predictions = []
            for source_race, source_time in times.items():
                if source_race == target_race:
                    continue
                if source_race not in factors:
                    continue

                # Correct formula: source_time * (target_factor / source_factor)
                predicted = source_time * (factors[target_race] / factors[source_race])
                predictions.append(predicted)

            if predictions:
                predicted_time = mean(predictions)
                actual_time = times[target_race]
                error_pct = (predicted_time - actual_time) / actual_time * 100
                all_errors.append(error_pct)

                print(f"{name.title():<25} {target_race[:20]:<20} {predicted_time/60:>9.1f}m {actual_time/60:>9.1f}m {error_pct:>+7.1f}%")

    if all_errors:
        print(f"\nPrediction accuracy:")
        print(f"  Mean error: {mean(all_errors):+.1f}%")
        print(f"  Mean absolute error: {mean([abs(e) for e in all_errors]):.1f}%")
        print(f"  Range: {min(all_errors):.1f}% to {max(all_errors):.1f}%")

    # Final difficulty factors (normalized to mean = 1.0)
    print(f"\n{'='*70}")
    print("FINAL RACE DIFFICULTY FACTORS")
    print(f"{'='*70}\n")

    avg_factor = mean(factors.values())
    normalized = {k: v/avg_factor for k, v in factors.items()}

    for race_id in sorted(normalized.keys()):
        f = normalized[race_id]
        interpretation = "harder" if f > 1.05 else "easier" if f < 0.95 else "average"
        bar = "█" * int(f * 15)

        winner = sprint_races[race_id]["results"][0]
        print(f"  {race_id[:35]:<35} {f:.3f} ({interpretation:>7}) {bar}")
        print(f"    Winner: {winner['name']} in {winner['finish_time_str']}")

if __name__ == "__main__":
    main()
