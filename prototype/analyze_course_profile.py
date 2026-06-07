#!/usr/bin/env python3
"""
Two-stage course analysis:
  Stage 1: Estimate course profile from split times
  Stage 2: Calibrate with anchor athletes

This separates "distance" effects from "difficulty" effects.
"""

import json
from pathlib import Path
from statistics import median, mean
from collections import defaultdict

# Benchmark fastest times for standard sprint distances
# Based on: 750m swim, 20km bike, 5km run
# These represent "fast club athlete" not elite pro
STANDARD_FASTEST = {
    'swim': 10 * 60,   # 10 min for 750m
    'bike': 30 * 60,   # 30 min for 20km
    'run': 17 * 60,    # 17 min for 5km
}

# Standard distances (for reference)
STANDARD_DISTANCES = {
    'swim': 750,   # meters
    'bike': 20000, # meters
    'run': 5000,   # meters
}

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
    """Get split time, handling alternate names."""
    splits = result.get('splits') or {}
    if split_name in splits:
        return splits[split_name]
    # Handle 'cycle' vs 'bike'
    if split_name == 'bike' and 'cycle' in splits:
        return splits['cycle']
    return None

def analyze_race_profile(race_data):
    """
    Stage 1: Estimate course profile from fastest splits.

    Returns dict with:
      - leg_factors: estimated distance multiplier per leg
      - estimated_distances: what we think the actual distances are
      - profile_time: expected time for a "standard fast" athlete
    """
    results = [r for r in race_data['results']
               if r['status'] == 'finished' and r.get('splits')]

    if len(results) < 10:
        return None

    leg_factors = {}
    estimated_distances = {}

    for leg in ['swim', 'bike', 'run']:
        times = [get_split(r, leg) for r in results]
        times = [t for t in times if t and t > 0]

        if not times:
            continue

        fastest = min(times)

        # Estimate distance factor: actual_fastest / expected_fastest
        # If fastest is 12min vs expected 10min, factor = 1.2 (20% longer)
        factor = fastest / STANDARD_FASTEST[leg]
        leg_factors[leg] = factor

        # Estimate actual distance
        estimated_distances[leg] = int(STANDARD_DISTANCES[leg] * factor)

    # Calculate expected time for a "standard fast" athlete
    # Using the estimated leg factors
    profile_time = sum(
        STANDARD_FASTEST[leg] * leg_factors.get(leg, 1.0)
        for leg in ['swim', 'bike', 'run']
    )
    # Add T1 + T2 estimate (typically ~2 min total)
    profile_time += 2 * 60

    return {
        'leg_factors': leg_factors,
        'estimated_distances': estimated_distances,
        'profile_time': profile_time,
        'finishers_with_splits': len(results)
    }

def main():
    races = load_silver_data()

    # Sprint triathlons only
    sprint_races = {k: v for k, v in races.items()
                    if "triathlon" in k and v["race"]["distance"] == "sprint"}

    print("="*70)
    print("STAGE 1: COURSE PROFILE FROM SPLITS")
    print("="*70)
    print("\nComparing fastest splits to standard sprint benchmarks")
    print("(750m swim / 20km bike / 5km run)\n")

    profiles = {}

    for race_id in sorted(sprint_races.keys()):
        data = sprint_races[race_id]
        profile = analyze_race_profile(data)

        if not profile:
            continue

        profiles[race_id] = profile

        print(f"{race_id}")

        # Show leg analysis
        for leg in ['swim', 'bike', 'run']:
            if leg not in profile['leg_factors']:
                continue
            factor = profile['leg_factors'][leg]
            est_dist = profile['estimated_distances'][leg]
            std_dist = STANDARD_DISTANCES[leg]

            if leg == 'swim':
                dist_str = f"{est_dist}m (std: {std_dist}m)"
            else:
                dist_str = f"{est_dist/1000:.1f}km (std: {std_dist/1000:.0f}km)"

            diff = (factor - 1) * 100
            if abs(diff) < 5:
                status = "standard"
            elif diff > 0:
                status = f"+{diff:.0f}% long"
            else:
                status = f"{diff:.0f}% short"

            print(f"  {leg.upper():5} factor: {factor:.2f}  est. distance: {dist_str:25} ({status})")

        # Profile time
        print(f"  Expected fastest overall: {profile['profile_time']/60:.1f} min")

        # Actual fastest
        actual_fastest = min(r['finish_time_seconds'] for r in data['results']
                            if r['status'] == 'finished')
        print(f"  Actual fastest overall:   {actual_fastest/60:.1f} min")

        diff_pct = (actual_fastest - profile['profile_time']) / profile['profile_time'] * 100
        if abs(diff_pct) < 3:
            terrain = "Profile matches well"
        elif diff_pct > 0:
            terrain = f"Actual {diff_pct:.1f}% slower → terrain/conditions harder"
        else:
            terrain = f"Actual {-diff_pct:.1f}% faster → terrain/conditions easier"
        print(f"  → {terrain}")
        print()

    # Stage 2: Anchor calibration
    print("="*70)
    print("STAGE 2: ANCHOR CALIBRATION")
    print("="*70)
    print("\nUsing profile-adjusted times for anchor comparison\n")

    # Build athlete times
    athlete_times = defaultdict(dict)
    for race_id, data in sprint_races.items():
        for result in data["results"]:
            if result["status"] == "finished" and result["finish_time_seconds"]:
                key = normalize_name(result["name"])
                athlete_times[key][race_id] = result["finish_time_seconds"]

    anchors = {name: times for name, times in athlete_times.items() if len(times) >= 2}

    # For each anchor, calculate "profile-adjusted" time
    # adjusted_time = actual_time / profile_factor
    # where profile_factor = profile_time / baseline_profile_time

    # Use mean profile time as baseline
    baseline_profile = mean(p['profile_time'] for p in profiles.values())

    profile_factors = {}
    for race_id, profile in profiles.items():
        profile_factors[race_id] = profile['profile_time'] / baseline_profile

    print(f"Baseline profile time: {baseline_profile/60:.1f} min\n")
    print("Profile factors (distance-based only):")
    for race_id in sorted(profile_factors.keys()):
        pf = profile_factors[race_id]
        print(f"  {race_id[:35]:<35} {pf:.3f}")

    # Now compare anchor performance across races using profile-adjusted times
    print("\n" + "-"*70)
    print("Anchor consistency with profile-adjusted times:")
    print("-"*70 + "\n")

    race_ids = sorted(profiles.keys())
    residual_factors = defaultdict(list)

    for i, race_a in enumerate(race_ids):
        for race_b in race_ids[i+1:]:
            shared = [n for n in anchors if race_a in anchors[n] and race_b in anchors[n]]
            if len(shared) < 3:
                continue

            # Calculate actual ratio vs profile-predicted ratio
            actual_ratios = []
            for name in shared:
                actual_ratio = anchors[name][race_b] / anchors[name][race_a]
                actual_ratios.append(actual_ratio)

            observed_ratio = median(actual_ratios)
            predicted_ratio = profile_factors[race_b] / profile_factors[race_a]

            residual = observed_ratio / predicted_ratio

            # Store residuals for each race
            residual_factors[race_b].append(residual)
            residual_factors[race_a].append(1/residual)

            residual_pct = (residual - 1) * 100
            status = "✓" if abs(residual_pct) < 5 else "⚠️"

            print(f"{race_a[:20]:20} → {race_b[:20]:20}")
            print(f"  Profile predicts: {predicted_ratio:.3f}x")
            print(f"  Anchors show:     {observed_ratio:.3f}x")
            print(f"  Residual:         {residual:.3f} ({residual_pct:+.1f}%) {status}")
            print()

    # Final combined factors
    print("="*70)
    print("FINAL COMBINED DIFFICULTY FACTORS")
    print("="*70)
    print("\nCombined = profile_factor × residual_factor")
    print("  - Profile factor: from course distances (splits)")
    print("  - Residual factor: terrain/conditions (anchor calibration)")
    print()

    # Calculate mean residual for each race
    race_residuals = {}
    for race_id in profiles.keys():
        if residual_factors[race_id]:
            # Geometric mean of residuals
            from math import exp, log
            log_residuals = [log(r) for r in residual_factors[race_id]]
            race_residuals[race_id] = exp(mean(log_residuals))
        else:
            race_residuals[race_id] = 1.0

    # Normalize residuals to mean = 1
    mean_residual = mean(race_residuals.values())
    race_residuals = {k: v/mean_residual for k, v in race_residuals.items()}

    # Combined factors
    combined = {}
    for race_id in profiles.keys():
        combined[race_id] = profile_factors[race_id] * race_residuals[race_id]

    # Normalize combined to mean = 1
    mean_combined = mean(combined.values())
    combined = {k: v/mean_combined for k, v in combined.items()}

    print(f"{'Race':<35} {'Profile':>8} {'Residual':>10} {'Combined':>10} {'Interpretation'}")
    print("-"*80)

    for race_id in sorted(combined.keys()):
        pf = profile_factors[race_id]
        rf = race_residuals[race_id]
        cf = combined[race_id]

        # Interpretation
        if cf > 1.1:
            interp = "harder"
        elif cf < 0.9:
            interp = "easier"
        else:
            interp = "average"

        print(f"{race_id:<35} {pf:>8.3f} {rf:>10.3f} {cf:>10.3f} {interp:>14}")

    # Detailed breakdown for each race
    print("\n" + "="*70)
    print("RACE SUMMARIES")
    print("="*70)

    for race_id in sorted(profiles.keys()):
        profile = profiles[race_id]
        data = sprint_races[race_id]

        print(f"\n{race_id}")
        print("-"*50)

        # Course profile
        print("Course profile (estimated from fastest splits):")
        for leg in ['swim', 'bike', 'run']:
            if leg in profile['estimated_distances']:
                est = profile['estimated_distances'][leg]
                std = STANDARD_DISTANCES[leg]
                if leg == 'swim':
                    print(f"  {leg.upper():5}: ~{est}m ({std}m standard)")
                else:
                    print(f"  {leg.upper():5}: ~{est/1000:.1f}km ({std/1000:.0f}km standard)")

        # Factors
        print(f"\nDifficulty breakdown:")
        print(f"  Distance effect:  {profile_factors[race_id]:.3f} ({'longer' if profile_factors[race_id] > 1 else 'shorter'} than standard)")
        print(f"  Terrain effect:   {race_residuals[race_id]:.3f} ({'harder' if race_residuals[race_id] > 1 else 'easier'} than distance suggests)")
        print(f"  Combined factor:  {combined[race_id]:.3f}")

        # Winner
        winner = data['results'][0]
        print(f"\nWinner: {winner['name']} ({winner['finish_time_str']})")

if __name__ == "__main__":
    main()
