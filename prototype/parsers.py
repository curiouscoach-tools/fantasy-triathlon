"""
Parsers for different results formats.
"""

import re
from datetime import date
from typing import Optional
from models import (
    Athlete, Race, Result,
    Discipline, Distance, Gender, ResultStatus,
    time_str_to_seconds
)


def parse_timing_up_north_format(
    raw_data: str,
    race_id: str,
    race_name: str,
    race_date: date,
    discipline: Discipline,
    distance: Distance,
    venue: str
) -> tuple[dict[str, Athlete], Race, list[Result]]:
    """
    Parse results from Timing Up North format (tab-separated, screen-grabbed).

    Expected columns:
    Fav, Pos, Race No, Name, Time, Category, Cat Pos, Gender, Gen Pos, Club,
    [Split times vary by discipline]

    Returns:
        Tuple of (athletes dict, race, results list)
    """
    athletes = {}
    results = []

    lines = raw_data.strip().split('\n')

    # Skip header line if present
    start_idx = 0
    if lines[0].startswith('Fav') or 'Pos' in lines[0].split('\t')[0:3]:
        start_idx = 1

    for line in lines[start_idx:]:
        if not line.strip():
            continue

        # Split by tab
        parts = line.split('\t')

        # Handle the "Fav" column which may be empty or contain a marker
        # The structure seems to be: [Fav], Pos, Race No, Name, Time, Category, Cat Pos, Gender, Gen Pos, Club, ...
        # But Fav might be empty, causing offset issues

        # Let's find the position column (should be a number)
        offset = 0
        try:
            # Try to parse first field as position
            int(parts[0])
        except ValueError:
            # First field is not a number (probably empty Fav column)
            offset = 1

        try:
            pos = int(parts[offset])
            race_no = parts[offset + 1].strip()
            name = parts[offset + 2].strip()
            finish_time_str = parts[offset + 3].strip()
            category = parts[offset + 4].strip()
            cat_pos = int(parts[offset + 5]) if parts[offset + 5].strip() else None
            gender_str = parts[offset + 6].strip()
            gen_pos = int(parts[offset + 7]) if parts[offset + 7].strip() else None
            club = parts[offset + 8].strip() if len(parts) > offset + 8 else ""

        except (IndexError, ValueError) as e:
            print(f"Warning: Could not parse line: {line[:50]}... Error: {e}")
            continue

        # Parse gender
        gender = Gender.M if gender_str.lower().startswith('m') else Gender.F

        # Create athlete ID from name (simplified - in production would use proper matching)
        athlete_id = name.lower().replace(' ', '_').replace("'", "")

        # Create athlete if not exists
        if athlete_id not in athletes:
            athletes[athlete_id] = Athlete(
                id=athlete_id,
                name=name,
                gender=gender,
                club=club if club else None
            )

        # Parse finish time
        try:
            finish_seconds = time_str_to_seconds(finish_time_str)
        except ValueError:
            print(f"Warning: Could not parse time '{finish_time_str}' for {name}")
            continue

        # Create result
        result = Result(
            race_id=race_id,
            athlete_id=athlete_id,
            finish_time_seconds=finish_seconds,
            overall_position=pos,
            gender_position=gen_pos if gen_pos else pos,
            category=category,
            status=ResultStatus.FINISHED
        )
        results.append(result)

    # Create race
    race = Race(
        id=race_id,
        name=race_name,
        date=race_date,
        discipline=discipline,
        distance=distance,
        venue=venue
    )

    return athletes, race, results


def parse_category_to_age_range(category: str) -> tuple[Optional[int], Optional[int]]:
    """
    Parse age category string to min/max age.

    Examples:
        "4549" -> (45, 49)
        "5054" -> (50, 54)
        "U20" -> (0, 19)
        "6569" -> (65, 69)
    """
    if not category:
        return None, None

    category = category.upper().strip()

    if category.startswith('U'):
        # Under-age category
        try:
            max_age = int(category[1:]) - 1
            return 0, max_age
        except ValueError:
            return None, None

    # Try to parse as 4-digit age range (e.g., "4549")
    if len(category) == 4 and category.isdigit():
        return int(category[:2]), int(category[2:])

    # Try to parse as range with separator (e.g., "45-49")
    match = re.match(r'(\d+)[-–](\d+)', category)
    if match:
        return int(match.group(1)), int(match.group(2))

    return None, None


def standardise_club_name(club: str) -> str:
    """
    Standardise club names for matching.

    Handles common variations:
    - "TRI CLUB" vs "TRIATHLON CLUB"
    - "& AC" vs "AC"
    - Case variations
    """
    if not club:
        return ""

    club = club.upper().strip()

    # Common substitutions
    substitutions = [
        ("TRIATHLON CLUB", "TRI"),
        ("TRIATHLON", "TRI"),
        (" & ", " AND "),
        ("HARRIERS AND AC", "HARRIERS"),
        ("HARRIERS & AC", "HARRIERS"),
        (" AC", ""),
        (" RC", ""),
    ]

    for old, new in substitutions:
        club = club.replace(old, new)

    return club.strip()
