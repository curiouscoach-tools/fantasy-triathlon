#!/usr/bin/env python3
"""
Demonstration of the regional league scoring engine.

Run with: python demo.py

This script:
1. Loads sample data (20 athletes, 5 anchors, 3 races)
2. Scores each race using anchor-based calibration
3. Calculates league standings
4. Shows how the system handles different scenarios
"""

from models import Discipline
from scoring import ScoringEngine
from sample_data import create_sample_data, print_data_summary


def main():
    print("\n" + "="*70)
    print("  REGIONAL LEAGUE SCORING ENGINE - DEMONSTRATION")
    print("="*70)

    # Load sample data
    athletes, anchors, races, results = create_sample_data()
    print_data_summary(athletes, anchors, races, results)

    # Create scoring engine
    engine = ScoringEngine(athletes, anchors, races, results)

    # Score each race
    print("\n" + "="*70)
    print("  SCORING RACES")
    print("="*70)

    scoring_results = {}
    for race_id in races:
        result = engine.score_race(race_id)
        scoring_results[race_id] = result
        engine.print_race_report(race_id, result)

    # Calculate and display standings
    print("\n" + "="*70)
    print("  LEAGUE STANDINGS")
    print("="*70)

    # Overall standings (all genders)
    standings = engine.calculate_standings(
        Discipline.TRIATHLON,
        "2026"
    )
    engine.print_standings(standings, "2026 Triathlon League - Overall")

    # Female standings
    female_standings = engine.calculate_standings(
        Discipline.TRIATHLON,
        "2026",
        gender="F"
    )
    engine.print_standings(female_standings, "2026 Triathlon League - Female")

    # Male standings
    male_standings = engine.calculate_standings(
        Discipline.TRIATHLON,
        "2026",
        gender="M"
    )
    engine.print_standings(male_standings, "2026 Triathlon League - Male (Open)")

    # Explain what happened
    print("\n" + "="*70)
    print("  WHAT THE DEMO SHOWED")
    print("="*70)

    print("""
    RACE 1 (Tees Barrage Sprint):
    - 4 anchors present → HIGH calibration quality
    - Reference time calculated from weighted anchor estimates
    - All athletes scored against this reference

    RACE 2 (Durham Cathedral Standard):
    - 3 anchors present → MEDIUM calibration quality
    - Different distance, but scoring still comparable
    - Reference time reflects the tougher standard distance

    RACE 3 (Northumberland Sprint):
    - Only 2 anchors present → UNCALIBRATED
    - Fell back to percentage-of-winner scoring
    - Results flagged as lower confidence

    STANDINGS:
    - Athletes need 3 races to be eligible
    - Best 3 scores count toward total
    - Athletes with <3 races shown but marked ineligible
    - Separate tables for Open (male) and Female

    KEY INSIGHT:
    The scoring produces comparable numbers across different races and
    distances because anchors calibrate each race independently. A score
    of 950 means "95% of reference performance" regardless of whether
    it was a sprint or standard distance race.
    """)

    print("\n" + "="*70)
    print("  ANCHOR CONTRIBUTION ANALYSIS")
    print("="*70)

    # Show how different anchors contributed
    for race_id, sr in scoring_results.items():
        if sr.reference_time.method == "anchors":
            print(f"\n{races[race_id].name}:")
            estimates = sr.reference_time.anchor_estimates
            if len(estimates) >= 2:
                refs = [e["implied_reference"] for e in estimates]
                spread = (max(refs) - min(refs)) / min(refs) * 100
                print(f"  Anchor spread: {spread:.1f}% (lower = more consistent)")

                # Show agreement
                from statistics import mean, stdev
                avg = mean(refs)
                std = stdev(refs) if len(refs) > 1 else 0
                print(f"  Mean implied reference: {avg/60:.1f} mins ± {std/60:.1f} mins")


if __name__ == "__main__":
    main()
