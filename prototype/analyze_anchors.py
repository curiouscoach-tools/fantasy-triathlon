#!/usr/bin/env python3
"""
Proper anchor analysis: Use anchor athletes to establish race difficulty.

For athletes who race together multiple times:
- How consistent are their relative performances?
- Can we use this to establish race difficulty factors?
"""

import json
from pathlib import Path
from collections import defaultdict
from statistics import mean, stdev, median

def load_silver_data():
    """Load all silver JSON files."""
    silver_path = Path(__file__).parent / "data" / "silver"
    races = {}
    for json_file in silver_path.glob("*.json"):
        with open(json_file) as f:
            data = json.load(f)
            races[json_file.stem] = data
    return races

def normalize_name(name: str) -> str:
    """Normalize name for matching."""
    return name.strip().lower()

def main():
    races = load_silver_data()

    # Focus on sprint triathlons for now (same distance = direct comparison)
    sprint_races = {k: v for k, v in races.items()
                    if "triathlon" in k and v["race"]["distance"] == "sprint"}

    print(f"Analyzing {len(sprint_races)} sprint triathlon races:\n")
    for race_id, data in sorted(sprint_races.items()):
        finishers = len([r for r in data["results"] if r["status"] == "finished"])
        print(f"  {race_id}: {finishers} finishers")

    # Build athlete -> race -> time mapping
    athlete_times = defaultdict(dict)  # athlete_name -> {race_id: time_seconds}

    for race_id, data in sprint_races.items():
        for result in data["results"]:
            if result["status"] == "finished" and result["finish_time_seconds"]:
                key = normalize_name(result["name"])
                athlete_times[key][race_id] = result["finish_time_seconds"]

    # Find anchors (athletes in 2+ races)
    anchors = {name: times for name, times in athlete_times.items()
               if len(times) >= 2}

    print(f"\n{'='*70}")
    print(f"ANCHORS: {len(anchors)} athletes raced 2+ sprint triathlons")
    print(f"{'='*70}")

    # For each race pair, find shared anchors and their relative performance
    race_ids = sorted(sprint_races.keys())

    print(f"\n{'='*70}")
    print("RACE PAIR ANALYSIS: Anchor consistency across race pairs")
    print(f"{'='*70}")

    # Store race difficulty estimates
    race_speed_factors = defaultdict(list)  # race_id -> list of speed observations

    for i, race_a in enumerate(race_ids):
        for race_b in race_ids[i+1:]:
            # Find athletes who did both races
            shared_anchors = [name for name, times in anchors.items()
                             if race_a in times and race_b in times]

            if len(shared_anchors) < 3:
                continue

            print(f"\n{race_a} vs {race_b}")
            print(f"  Shared anchors: {len(shared_anchors)}")

            # Calculate time ratio (race_b / race_a) for each anchor
            ratios = []
            for name in shared_anchors:
                time_a = anchors[name][race_a]
                time_b = anchors[name][race_b]
                ratio = time_b / time_a
                ratios.append((name, time_a, time_b, ratio))

                # Record speed observations for each race
                # If ratio > 1, race_b was slower (harder) than race_a
                race_speed_factors[race_b].append(ratio)
                race_speed_factors[race_a].append(1/ratio)

            # Sort by ratio
            ratios.sort(key=lambda x: x[3])

            # Show stats
            ratio_values = [r[3] for r in ratios]
            avg_ratio = mean(ratio_values)
            med_ratio = median(ratio_values)

            if len(ratio_values) > 1:
                std_ratio = stdev(ratio_values)
                cv = std_ratio / avg_ratio * 100  # coefficient of variation
            else:
                std_ratio = 0
                cv = 0

            print(f"  Time ratio ({race_b}/{race_a}): median={med_ratio:.3f}, mean={avg_ratio:.3f}, CV={cv:.1f}%")

            if cv > 5:
                print(f"  ⚠️  High variance - anchors not consistent between these races")
            else:
                print(f"  ✓ Good consistency")

            # Show individual anchors
            print(f"  {'Name':<25} {'Race A':>10} {'Race B':>10} {'Ratio':>8}")
            print(f"  {'-'*55}")
            for name, time_a, time_b, ratio in ratios[:10]:  # Top 10
                print(f"  {name.title():<25} {time_a/60:>10.1f}m {time_b/60:>10.1f}m {ratio:>8.3f}")
            if len(ratios) > 10:
                print(f"  ... and {len(ratios)-10} more")

    # Now estimate race difficulty factors
    print(f"\n{'='*70}")
    print("RACE DIFFICULTY ESTIMATES")
    print(f"{'='*70}")
    print("\nMethod: Average of pairwise comparisons with other races")
    print("Factor > 1.0 = slower/harder race, Factor < 1.0 = faster/easier race\n")

    # Normalize to geometric mean = 1.0
    race_factors = {}
    for race_id in race_ids:
        if race_speed_factors[race_id]:
            # Use geometric mean of ratios
            from math import exp, log
            log_ratios = [log(r) for r in race_speed_factors[race_id]]
            geo_mean = exp(mean(log_ratios))
            race_factors[race_id] = geo_mean

    # Normalize so average is 1.0
    if race_factors:
        avg_factor = mean(race_factors.values())
        race_factors = {k: v/avg_factor for k, v in race_factors.items()}

    for race_id in sorted(race_factors.keys()):
        factor = race_factors[race_id]
        finishers = len([r for r in sprint_races[race_id]["results"] if r["status"] == "finished"])
        bar = "█" * int(factor * 20)
        difficulty = "harder" if factor > 1.02 else "easier" if factor < 0.98 else "average"
        print(f"  {race_id:<40} {factor:.3f} ({difficulty:>7}) {bar}")

    # Now let's look at predicting performance
    print(f"\n{'='*70}")
    print("ANCHOR PERFORMANCE PREDICTION TEST")
    print(f"{'='*70}")
    print("\nFor each anchor, predict their time at each race based on other races.")
    print("Error = predicted - actual. Positive = they were faster than predicted.\n")

    # For each anchor with 3+ races, hold one out and predict
    good_anchors = {name: times for name, times in anchors.items() if len(times) >= 3}

    if good_anchors:
        all_errors = []
        print(f"{'Anchor':<25} {'Race':<30} {'Actual':>8} {'Predicted':>10} {'Error':>8}")
        print("-" * 85)

        for name in sorted(good_anchors.keys())[:10]:  # Top 10 for brevity
            times = good_anchors[name]

            for held_out_race in times.keys():
                other_races = {r: t for r, t in times.items() if r != held_out_race}

                # Predict held_out time based on average adjusted time from other races
                # adjusted_time = actual_time / race_factor
                predictions = []
                for other_race, other_time in other_races.items():
                    if other_race in race_factors and held_out_race in race_factors:
                        # Predict: other_time * (held_out_factor / other_factor)
                        predicted = other_time * (race_factors[held_out_race] / race_factors[other_race])
                        predictions.append(predicted)

                if predictions:
                    predicted_time = mean(predictions)
                    actual_time = times[held_out_race]
                    error_pct = (predicted_time - actual_time) / actual_time * 100
                    all_errors.append(error_pct)

                    print(f"{name.title():<25} {held_out_race:<30} {actual_time/60:>7.1f}m {predicted_time/60:>9.1f}m {error_pct:>+7.1f}%")

        if all_errors:
            print(f"\n  Mean absolute error: {mean([abs(e) for e in all_errors]):.1f}%")
            print(f"  Prediction spread: {min(all_errors):.1f}% to {max(all_errors):.1f}%")

    # Finally, show what scoring could look like
    print(f"\n{'='*70}")
    print("EXAMPLE: Scoring a race using anchor calibration")
    print(f"{'='*70}")

    # Pick Woodhorn Sprint as example
    example_race = "woodhorn_2025_triathlon_sprint"
    if example_race in sprint_races and example_race in race_factors:
        race_data = sprint_races[example_race]
        factor = race_factors[example_race]

        print(f"\nRace: {example_race}")
        print(f"Difficulty factor: {factor:.3f}")

        # Find anchors in this race and calculate their "expected" times
        # based on their other race performances
        print(f"\nAnchor-based winner prediction:")

        anchor_predictions = []
        for name, times in anchors.items():
            if example_race in times:
                other_races = {r: t for r, t in times.items() if r != example_race}
                if other_races:
                    # What time would we expect this anchor based on other races?
                    predictions = []
                    for other_race, other_time in other_races.items():
                        if other_race in race_factors:
                            predicted = other_time * (factor / race_factors[other_race])
                            predictions.append(predicted)

                    if predictions:
                        expected = mean(predictions)
                        actual = times[example_race]
                        anchor_predictions.append({
                            "name": name,
                            "expected": expected,
                            "actual": actual,
                            "outperformance": (expected - actual) / expected * 100
                        })

        if anchor_predictions:
            # Sort by actual time (race order)
            anchor_predictions.sort(key=lambda x: x["actual"])

            print(f"\n  {'Anchor':<25} {'Expected':>10} {'Actual':>10} {'vs Expected':>12}")
            print(f"  {'-'*60}")
            for ap in anchor_predictions[:15]:
                sign = "+" if ap["outperformance"] > 0 else ""
                print(f"  {ap['name'].title():<25} {ap['expected']/60:>9.1f}m {ap['actual']/60:>9.1f}m {sign}{ap['outperformance']:>10.1f}%")

            # Expected winner time = fastest expected anchor time
            expected_winner = min(ap["expected"] for ap in anchor_predictions)
            actual_winner = min(ap["actual"] for ap in anchor_predictions)

            print(f"\n  Expected winner time (from anchors): {expected_winner/60:.1f}m")
            print(f"  Actual winner time: {actual_winner/60:.1f}m")

            # Did winner outperform?
            if actual_winner < expected_winner:
                print(f"  → Winner outperformed anchors by {(expected_winner-actual_winner)/60:.1f}m ({(expected_winner-actual_winner)/expected_winner*100:.1f}%)")
            else:
                print(f"  → Winner underperformed anchors by {(actual_winner-expected_winner)/60:.1f}m")

if __name__ == "__main__":
    main()
