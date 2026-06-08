#!/usr/bin/env python3
"""
Demonstration using real race data from the 2025 Northern Trier league.

This script:
1. Loads real results from Northumberland Duathlon 2025
2. Identifies potential anchor athletes (based on club membership patterns)
3. Runs the scoring engine
4. Shows how it would work with real North East athletes
"""

from datetime import date
from pathlib import Path

from models import (
    Athlete, Anchor, Race, Result,
    Discipline, Distance, Gender, ResultStatus,
    time_str_to_seconds, seconds_to_time_str
)
from scoring import ScoringEngine


def load_northumberland_duathlon_sprint():
    """Load and parse the Northumberland Duathlon Sprint 2025 results."""

    data_file = Path(__file__).parent / "data" / "northumberland_duathlon_2025_sprint.tsv"

    athletes = {}
    results = []

    with open(data_file, 'r') as f:
        lines = f.readlines()

    # Get header to understand column positions
    header = lines[0].strip().split('\t')
    print(f"Header columns: {header}")

    # Find column indices
    col_map = {name.strip().lower(): i for i, name in enumerate(header)}
    print(f"Column map: {col_map}")

    # Skip header
    for line_num, line in enumerate(lines[1:], start=2):
        if not line.strip():
            continue

        parts = line.split('\t')

        # Parse fields using column map
        try:
            pos = int(parts[col_map['pos']].strip())
            race_no = parts[col_map['race no']].strip()
            name = parts[col_map['name']].strip()
            finish_time = parts[col_map['time']].strip()
            category = parts[col_map['category']].strip()
            cat_pos_str = parts[col_map['cat pos']].strip()
            cat_pos = int(cat_pos_str) if cat_pos_str else None
            gender_str = parts[col_map['gender']].strip()
            gen_pos_str = parts[col_map['gen pos']].strip()
            gen_pos = int(gen_pos_str) if gen_pos_str else None
            club = parts[col_map['club']].strip() if len(parts) > col_map['club'] else ""
        except (IndexError, ValueError, KeyError) as e:
            print(f"Skipping line {line_num}: {e}")
            print(f"  Parts: {parts[:10]}")
            continue

        # Create athlete ID
        athlete_id = name.lower().replace(' ', '_').replace("'", "")
        gender = Gender.M if gender_str.lower().startswith('m') else Gender.F

        # Create athlete
        if athlete_id not in athletes:
            athletes[athlete_id] = Athlete(
                id=athlete_id,
                name=name,
                gender=gender,
                club=club if club else None
            )

        # Create result
        result = Result(
            race_id="2025-northumberland-du-sprint",
            athlete_id=athlete_id,
            finish_time_seconds=time_str_to_seconds(finish_time),
            overall_position=pos,
            gender_position=gen_pos if gen_pos else pos,
            category=category,
            status=ResultStatus.FINISHED
        )
        results.append(result)

    # Create race
    race = Race(
        id="2025-northumberland-du-sprint",
        name="Northumberland Duathlon 2025 - Sprint",
        date=date(2025, 4, 6),
        discipline=Discipline.DUATHLON,
        distance=Distance.SPRINT,
        venue="Druridge Bay"
    )

    return athletes, race, results


def identify_potential_anchors(athletes: dict, results: list) -> dict:
    """
    Identify potential anchor athletes based on:
    - Club membership (established club members are more likely to race consistently)
    - Finishing position (spread across ability levels)

    In production, this would use historical data. Here we'll estimate
    initial ratings from finishing percentile.
    """
    # Clubs that suggest regular racers
    established_clubs = {
        "VO2MAX RACING TEAM",
        "NORTH SHIELDS POLYTECHNIC CLUB",
        "COALFIELDS TRIATHLON CLUB",
        "ALNWICK TRIATHLON CLUB",
        "CLEVELAND TRIATHLON CLUB",
        "WEARSIDE TRIATHLON CLUB",
        "SUN CITY TRIATHLON",
        "MORPETH HARRIERS & AC",
        "HEATON HARRIERS & AC",
    }

    total_finishers = len(results)
    anchors = {}

    for result in results:
        athlete = athletes[result.athlete_id]

        # Check if in established club
        if athlete.club and athlete.club.upper() in established_clubs:
            # Calculate initial rating from finishing percentile
            percentile = 100 * (1 - (result.overall_position / total_finishers))

            # Scale to rating (top finisher ~950, median ~500)
            rating = min(980, max(300, percentile * 10))

            anchors[(result.athlete_id, Discipline.DUATHLON)] = Anchor(
                athlete_id=result.athlete_id,
                discipline=Discipline.DUATHLON,
                rating=rating,
                confidence=0.7  # Lower confidence for first-time estimation
            )

    return anchors


def main():
    print("\n" + "="*70)
    print("  REAL DATA DEMO: Northumberland Duathlon 2025 Sprint")
    print("="*70)

    # Load real data
    athletes, race, results = load_northumberland_duathlon_sprint()

    print(f"\nLoaded {len(athletes)} athletes, {len(results)} results")

    # Show field summary
    male_count = sum(1 for a in athletes.values() if a.gender == Gender.M)
    female_count = sum(1 for a in athletes.values() if a.gender == Gender.F)
    clubs = set(a.club for a in athletes.values() if a.club)

    print(f"Male: {male_count}, Female: {female_count}")
    print(f"Clubs represented: {len(clubs)}")
    for club in sorted(clubs):
        count = sum(1 for a in athletes.values() if a.club == club)
        print(f"  - {club}: {count} athletes")

    # Identify potential anchors
    anchors = identify_potential_anchors(athletes, results)
    print(f"\nIdentified {len(anchors)} potential anchors from club members:")

    for (athlete_id, disc), anchor in sorted(anchors.items(), key=lambda x: -x[1].rating):
        athlete = athletes[athlete_id]
        result = next(r for r in results if r.athlete_id == athlete_id)
        print(f"  {athlete.name:25} Pos:{result.overall_position:3}  "
              f"Rating:{anchor.rating:5.0f}  Club:{athlete.club}")

    # Create scoring engine
    races = {race.id: race}
    results_by_race = {race.id: results}

    engine = ScoringEngine(athletes, anchors, races, results_by_race)

    # Score the race
    print("\n" + "="*70)
    print("  SCORING WITH ANCHOR CALIBRATION")
    print("="*70)

    scoring_result = engine.score_race(race.id)
    engine.print_race_report(race.id, scoring_result)

    # Compare with percentage-of-winner scoring
    print("\n" + "="*70)
    print("  COMPARISON: Anchor-Based vs Percentage-of-Winner")
    print("="*70)

    winner_time = min(r.finish_time_seconds for r in results)

    print(f"\n{'Name':<25} {'Time':<10} {'Anchor Score':>12} {'% Winner':>12} {'Diff':>8}")
    print("-" * 70)

    for result in sorted(results, key=lambda r: r.overall_position)[:15]:
        athlete = athletes[result.athlete_id]
        pct_winner = (winner_time / result.finish_time_seconds) * 1000

        diff = result.score - pct_winner if result.score else 0

        anchor_flag = " *" if result.was_anchor else ""

        print(f"{athlete.name:<25} "
              f"{seconds_to_time_str(result.finish_time_seconds):<10} "
              f"{result.score:>11.1f}{anchor_flag} "
              f"{pct_winner:>11.1f} "
              f"{diff:>+7.1f}")

    print("\n* = anchor athlete")
    print("\nNote: Positive diff means anchor-based score is higher (race calibrated harder)")
    print("      Negative diff means anchor-based score is lower (race calibrated easier)")

    # Analysis
    print("\n" + "="*70)
    print("  ANALYSIS")
    print("="*70)

    ref = scoring_result.reference_time

    if ref.method == "anchors":
        print(f"""
    CALIBRATION WORKED:
    - {ref.anchor_count} anchors used for calibration
    - Quality: {ref.calibration_quality.value}
    - Reference time: {seconds_to_time_str(ref.reference_time_seconds)}

    This reference time represents what a "1000-rated" athlete would achieve
    on this course in these conditions.

    Winner David Bell scored {results[0].score:.0f} - meaning he performed
    at {results[0].score/10:.1f}% of the theoretical 1000-rated athlete.
    """)
    else:
        print(f"""
    CALIBRATION FELL BACK TO WINNER:
    - Only {ref.anchor_count} anchors present (need 3+)
    - Scored as percentage of winner instead
    - Winner automatically scores 1000
    """)


if __name__ == "__main__":
    main()
