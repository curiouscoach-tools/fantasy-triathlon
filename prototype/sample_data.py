"""
Sample data for demonstrating the scoring engine.

This creates a realistic scenario with:
- 20 athletes (mix of abilities)
- 5 anchors
- 3 races
- Varying anchor attendance
"""

from datetime import date
from models import (
    Athlete, Anchor, Race, Result,
    Discipline, Distance, Gender, ResultStatus,
    time_str_to_seconds
)


def create_sample_data():
    """Create and return sample data for demonstration."""

    # =========================================================================
    # ATHLETES
    # =========================================================================
    athletes = {
        # Strong athletes
        "A001": Athlete("A001", "Alice Thompson", Gender.F, date(1970, 5, 15), "Tees Tri"),
        "A002": Athlete("A002", "Bob Harrison", Gender.M, date(1968, 3, 22), "Durham Tri"),
        "A003": Athlete("A003", "Carol Williams", Gender.F, date(1975, 8, 10), "Newcastle Tri"),
        "A004": Athlete("A004", "Dave Mitchell", Gender.M, date(1972, 11, 5), "Tees Tri"),
        "A005": Athlete("A005", "Emma Clarke", Gender.F, date(1980, 2, 28), "Sunderland Tri"),

        # Mid-pack athletes
        "A006": Athlete("A006", "Frank Roberts", Gender.M, date(1965, 7, 19), "Durham Tri"),
        "A007": Athlete("A007", "Grace Lee", Gender.F, date(1978, 4, 12), "Newcastle Tri"),
        "A008": Athlete("A008", "Henry Walker", Gender.M, date(1982, 9, 30), "Tees Tri"),
        "A009": Athlete("A009", "Isla Brown", Gender.F, date(1971, 1, 8), "Sunderland Tri"),
        "A010": Athlete("A010", "James Taylor", Gender.M, date(1969, 6, 25), "Durham Tri"),

        # Regular participants
        "A011": Athlete("A011", "Karen Wilson", Gender.F, date(1973, 12, 3), "Newcastle Tri"),
        "A012": Athlete("A012", "Liam Davies", Gender.M, date(1985, 10, 17), "Tees Tri"),
        "A013": Athlete("A013", "Mia Johnson", Gender.F, date(1979, 3, 9), "Sunderland Tri"),
        "A014": Athlete("A014", "Nathan Evans", Gender.M, date(1967, 8, 21), "Durham Tri"),
        "A015": Athlete("A015", "Olivia Smith", Gender.F, date(1983, 5, 6), "Newcastle Tri"),

        # Occasional racers
        "A016": Athlete("A016", "Peter White", Gender.M, date(1976, 2, 14), "Tees Tri"),
        "A017": Athlete("A017", "Quinn Adams", Gender.F, date(1981, 11, 28), "Sunderland Tri"),
        "A018": Athlete("A018", "Ryan Green", Gender.M, date(1974, 7, 7), "Durham Tri"),
        "A019": Athlete("A019", "Sophie Hall", Gender.F, date(1986, 4, 19), "Newcastle Tri"),
        "A020": Athlete("A020", "Tom Baker", Gender.M, date(1970, 9, 11), "Tees Tri"),
    }

    # =========================================================================
    # ANCHORS (5 athletes designated as anchors for triathlon)
    # =========================================================================
    # Anchors are spread across ability levels
    anchors = {
        # (athlete_id, discipline) -> Anchor
        ("A001", Discipline.TRIATHLON): Anchor("A001", Discipline.TRIATHLON, rating=920, confidence=0.9),   # Strong F
        ("A002", Discipline.TRIATHLON): Anchor("A002", Discipline.TRIATHLON, rating=880, confidence=0.85),  # Strong M
        ("A006", Discipline.TRIATHLON): Anchor("A006", Discipline.TRIATHLON, rating=720, confidence=0.8),   # Mid M
        ("A009", Discipline.TRIATHLON): Anchor("A009", Discipline.TRIATHLON, rating=680, confidence=0.75),  # Mid F
        ("A014", Discipline.TRIATHLON): Anchor("A014", Discipline.TRIATHLON, rating=600, confidence=0.8),   # Steady M
    }

    # =========================================================================
    # RACES
    # =========================================================================
    races = {
        "2026-R001": Race(
            "2026-R001",
            "Tees Barrage Sprint Triathlon",
            date(2026, 5, 10),
            Discipline.TRIATHLON,
            Distance.SPRINT,
            "Tees Barrage"
        ),
        "2026-R002": Race(
            "2026-R002",
            "Durham Cathedral Triathlon",
            date(2026, 6, 14),
            Discipline.TRIATHLON,
            Distance.STANDARD,
            "Durham"
        ),
        "2026-R003": Race(
            "2026-R003",
            "Northumberland Sprint Tri",
            date(2026, 7, 5),
            Discipline.TRIATHLON,
            Distance.SPRINT,
            "Druridge Bay"
        ),
    }

    # =========================================================================
    # RESULTS
    # =========================================================================
    # Times are realistic for sprint (~1:10-1:40) and standard (~2:20-3:00)

    results = {
        # ----- Race 1: Tees Barrage Sprint -----
        # Good anchor coverage (4 anchors present)
        "2026-R001": [
            # Strong performances
            Result("2026-R001", "A002", time_str_to_seconds("1:08:30"), 1, 1, "M50-54"),   # Anchor
            Result("2026-R001", "A001", time_str_to_seconds("1:12:15"), 2, 1, "F50-54"),   # Anchor
            Result("2026-R001", "A004", time_str_to_seconds("1:10:45"), 3, 2, "M50-54"),
            Result("2026-R001", "A003", time_str_to_seconds("1:18:20"), 4, 2, "F50-54"),
            Result("2026-R001", "A005", time_str_to_seconds("1:15:30"), 5, 3, "F40-49"),

            # Mid-pack
            Result("2026-R001", "A008", time_str_to_seconds("1:16:00"), 6, 3, "M40-49"),
            Result("2026-R001", "A006", time_str_to_seconds("1:22:45"), 7, 4, "M60+"),     # Anchor
            Result("2026-R001", "A007", time_str_to_seconds("1:20:10"), 8, 4, "F40-49"),
            Result("2026-R001", "A010", time_str_to_seconds("1:24:30"), 9, 5, "M50-54"),
            Result("2026-R001", "A009", time_str_to_seconds("1:28:00"), 10, 5, "F50-54"),  # Anchor

            # Back of pack
            Result("2026-R001", "A012", time_str_to_seconds("1:19:15"), 11, 6, "M40-49"),
            Result("2026-R001", "A011", time_str_to_seconds("1:25:40"), 12, 6, "F50-54"),
            Result("2026-R001", "A014", time_str_to_seconds("1:32:00"), 13, 7, "M60+"),    # Anchor
            Result("2026-R001", "A013", time_str_to_seconds("1:30:20"), 14, 7, "F40-49"),
            Result("2026-R001", "A016", time_str_to_seconds("1:35:50"), 15, 8, "M50-54"),
        ],

        # ----- Race 2: Durham Cathedral Standard -----
        # Different field, 3 anchors present, longer distance
        "2026-R002": [
            # Strong performances
            Result("2026-R002", "A004", time_str_to_seconds("2:22:00"), 1, 1, "M50-54"),
            Result("2026-R002", "A001", time_str_to_seconds("2:28:30"), 2, 1, "F50-54"),   # Anchor
            Result("2026-R002", "A002", time_str_to_seconds("2:25:15"), 3, 2, "M50-54"),   # Anchor
            Result("2026-R002", "A003", time_str_to_seconds("2:38:45"), 4, 2, "F50-54"),
            Result("2026-R002", "A005", time_str_to_seconds("2:32:10"), 5, 3, "F40-49"),

            # Mid-pack
            Result("2026-R002", "A007", time_str_to_seconds("2:42:30"), 6, 4, "F40-49"),
            Result("2026-R002", "A009", time_str_to_seconds("2:55:00"), 7, 5, "F50-54"),   # Anchor
            Result("2026-R002", "A010", time_str_to_seconds("2:48:20"), 8, 3, "M50-54"),
            Result("2026-R002", "A011", time_str_to_seconds("2:52:15"), 9, 6, "F50-54"),
            Result("2026-R002", "A013", time_str_to_seconds("2:58:40"), 10, 7, "F40-49"),

            # Back of pack
            Result("2026-R002", "A015", time_str_to_seconds("2:50:00"), 11, 8, "F40-49"),
            Result("2026-R002", "A017", time_str_to_seconds("3:02:30"), 12, 9, "F40-49"),
            Result("2026-R002", "A018", time_str_to_seconds("2:56:45"), 13, 4, "M50-54"),
            Result("2026-R002", "A020", time_str_to_seconds("3:05:20"), 14, 5, "M50-54"),
        ],

        # ----- Race 3: Northumberland Sprint -----
        # Smaller field, only 2 anchors (will trigger LOW calibration)
        "2026-R003": [
            Result("2026-R003", "A003", time_str_to_seconds("1:16:30"), 1, 1, "F50-54"),
            Result("2026-R003", "A005", time_str_to_seconds("1:14:00"), 2, 2, "F40-49"),
            Result("2026-R003", "A006", time_str_to_seconds("1:20:15"), 3, 1, "M60+"),     # Anchor
            Result("2026-R003", "A007", time_str_to_seconds("1:19:45"), 4, 3, "F40-49"),
            Result("2026-R003", "A008", time_str_to_seconds("1:15:30"), 5, 2, "M40-49"),

            Result("2026-R003", "A009", time_str_to_seconds("1:26:00"), 6, 4, "F50-54"),   # Anchor
            Result("2026-R003", "A011", time_str_to_seconds("1:24:20"), 7, 5, "F50-54"),
            Result("2026-R003", "A012", time_str_to_seconds("1:18:45"), 8, 3, "M40-49"),
            Result("2026-R003", "A015", time_str_to_seconds("1:28:10"), 9, 6, "F40-49"),
            Result("2026-R003", "A019", time_str_to_seconds("1:32:00"), 10, 7, "F40-49"),
        ],
    }

    return athletes, anchors, races, results


def print_data_summary(athletes, anchors, races, results):
    """Print a summary of the sample data."""
    print("\n" + "="*60)
    print("SAMPLE DATA SUMMARY")
    print("="*60)

    print(f"\nAthletes: {len(athletes)}")
    print(f"  Male: {sum(1 for a in athletes.values() if a.gender == Gender.M)}")
    print(f"  Female: {sum(1 for a in athletes.values() if a.gender == Gender.F)}")

    print(f"\nAnchors: {len(anchors)}")
    for (athlete_id, disc), anchor in anchors.items():
        athlete = athletes[athlete_id]
        print(f"  {athlete.name}: Rating {anchor.rating:.0f} ({disc.value})")

    print(f"\nRaces: {len(races)}")
    for race in races.values():
        result_count = len(results.get(race.id, []))
        anchor_count = sum(
            1 for r in results.get(race.id, [])
            if (r.athlete_id, race.discipline) in anchors
        )
        print(f"  {race.name}: {result_count} finishers, {anchor_count} anchors")

    print()
