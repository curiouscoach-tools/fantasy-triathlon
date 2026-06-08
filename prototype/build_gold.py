#!/usr/bin/env python3
"""
Build gold layer data products from silver race results.

Process flow:
1. Identity resolution - fuzzy match names across races
2. Establish athlete ratings - from cross-race consistency
3. Course difficulty - from benchmark athlete times
4. Field strength - from average rating of participants
5. Score results - time-based or position-based
6. Generate standings - by discipline/distance/gender

Output:
  data/gold/athletes.json
  data/gold/races.json
  data/gold/results.json
  data/gold/standings.json
"""

import json
from pathlib import Path
from datetime import datetime, timezone
from statistics import median, mean, stdev
from collections import defaultdict
from dataclasses import dataclass, field, asdict
from typing import Optional
import re


# =============================================================================
# CONFIGURATION
# =============================================================================

BASE_RATING = 1500  # Starting point for new athletes
RATING_RANGE = (1000, 2000)  # Min/max expected ratings
MIN_RACES_FOR_BENCHMARK = 3  # Need this many races to be considered benchmark
BENCHMARK_CONSISTENCY_THRESHOLD = 0.15  # CV < 15% across races = consistent


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class Athlete:
    id: str
    canonical_name: str
    aliases: list[str]
    gender: str
    clubs: list[str]
    last_raced: str
    is_benchmark: bool = False
    benchmark_confidence: str = ""
    benchmark_notes: str = ""
    ratings: dict = field(default_factory=dict)
    history: list = field(default_factory=list)


@dataclass
class RaceInfo:
    id: str
    name: str
    date: str
    venue: str
    discipline: str
    distance: str
    field_stats: dict = field(default_factory=dict)
    course: dict = field(default_factory=dict)
    field_strength: dict = field(default_factory=dict)
    distribution: dict = field(default_factory=dict)


@dataclass
class ScoredResult:
    athlete_id: str
    race_id: str
    athlete_name: str
    performance: dict
    scoring: dict


# =============================================================================
# HELPERS
# =============================================================================

def normalize_name(name: str) -> str:
    """Normalize name for matching."""
    # Lowercase, remove extra spaces
    name = name.strip().lower()
    name = re.sub(r'\s+', ' ', name)
    # Remove common suffixes/titles
    name = re.sub(r'\s+(jr|sr|ii|iii|iv)\.?$', '', name)
    return name


def name_similarity(name1: str, name2: str) -> float:
    """Calculate similarity between two names (0-1)."""
    n1 = normalize_name(name1)
    n2 = normalize_name(name2)

    if n1 == n2:
        return 1.0

    # Check if one is contained in the other
    if n1 in n2 or n2 in n1:
        return 0.9

    # Split into parts
    parts1 = set(n1.split())
    parts2 = set(n2.split())

    # Jaccard similarity of name parts
    intersection = len(parts1 & parts2)
    union = len(parts1 | parts2)

    if union == 0:
        return 0.0

    return intersection / union


def format_time(seconds: float) -> str:
    """Format seconds as HH:MM:SS."""
    if not seconds:
        return ""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def discipline_distance_key(discipline: str, distance: str) -> str:
    """Create a key for discipline/distance combination."""
    return f"{discipline}_{distance}"


# =============================================================================
# LOAD DATA
# =============================================================================

def load_silver_data(silver_path: Path) -> dict:
    """Load all silver JSON files."""
    races = {}
    for json_file in silver_path.glob("*.json"):
        with open(json_file) as f:
            races[json_file.stem] = json.load(f)
    return races


# =============================================================================
# STEP 1: IDENTITY RESOLUTION
# =============================================================================

def resolve_identities(races: dict) -> dict[str, Athlete]:
    """
    Match athlete names across races to create unique athlete records.

    Uses name + club as composite key to distinguish athletes with same name.
    Returns dict of athlete_id -> Athlete
    """
    # Collect all unique name+club combinations with their occurrences
    name_occurrences = defaultdict(list)

    for race_id, race_data in races.items():
        for result in race_data['results']:
            if result['status'] != 'finished':
                continue

            name = result['name']
            gender = result.get('gender', '')
            club = result.get('club', '')
            date = race_data['race']['date']

            # Use name + club as composite key to distinguish same-name athletes
            # Normalize club too (lowercase, strip whitespace)
            norm_club = club.strip().lower() if club else ''
            key = f"{normalize_name(name)}|{norm_club}"

            name_occurrences[key].append({
                'name': name,
                'gender': gender,
                'club': club,
                'race_id': race_id,
                'date': date,
                'time': result['finish_time_seconds'],
                'position': result['overall_position'],
            })

    # Create athlete records
    athletes = {}
    athlete_id = 0

    for norm_name, occurrences in name_occurrences.items():
        athlete_id += 1
        aid = f"ath_{athlete_id:04d}"

        # Get canonical name (most frequent spelling)
        name_counts = defaultdict(int)
        for occ in occurrences:
            name_counts[occ['name']] += 1
        canonical = max(name_counts.keys(), key=lambda n: name_counts[n])

        # Collect aliases, genders, clubs
        aliases = list(set(occ['name'] for occ in occurrences))
        genders = [occ['gender'] for occ in occurrences if occ['gender']]
        gender = max(set(genders), key=genders.count) if genders else ""
        clubs = list(set(occ['club'] for occ in occurrences if occ['club']))

        # Last raced
        dates = [occ['date'] for occ in occurrences]
        last_raced = max(dates)

        # Build history
        history = []
        for occ in sorted(occurrences, key=lambda o: o['date']):
            history.append({
                'race_id': occ['race_id'],
                'date': occ['date'],
                'time_seconds': occ['time'],
                'position': occ['position'],
            })

        athletes[aid] = Athlete(
            id=aid,
            canonical_name=canonical,
            aliases=aliases if len(aliases) > 1 else [canonical],
            gender=gender,
            clubs=clubs,
            last_raced=last_raced,
            history=history,
        )

    return athletes


# =============================================================================
# STEP 2: ESTABLISH ATHLETE RATINGS
# =============================================================================

def calculate_initial_ratings(athletes: dict[str, Athlete], races: dict) -> dict[str, Athlete]:
    """
    Calculate initial ratings for athletes based on their race history.

    Uses percentile-based approach: top 1% = 1900+, median = 1500, etc.
    """
    # Group races by discipline/distance
    race_groups = defaultdict(list)
    for race_id, race_data in races.items():
        key = discipline_distance_key(
            race_data['race']['discipline'],
            race_data['race']['distance']
        )
        race_groups[key].append(race_id)

    # For each athlete, calculate rating per discipline/distance
    for athlete in athletes.values():
        if len(athlete.history) < 1:
            continue

        # Group history by discipline/distance
        perf_by_category = defaultdict(list)

        for race_result in athlete.history:
            race_id = race_result['race_id']
            if race_id not in races:
                continue

            race_data = races[race_id]
            key = discipline_distance_key(
                race_data['race']['discipline'],
                race_data['race']['distance']
            )

            # Calculate percentile in this race
            n_finishers = race_data['parse_stats']['finishers']
            position = race_result['position']
            percentile = (position - 1) / n_finishers  # 0 = winner, 1 = last

            perf_by_category[key].append({
                'percentile': percentile,
                'time': race_result['time_seconds'],
                'race_id': race_id,
            })

        # Calculate rating for each category
        for category, performances in perf_by_category.items():
            percentiles = [p['percentile'] for p in performances]
            avg_percentile = mean(percentiles)

            # Map percentile to rating
            # 0% (winner) → 1900
            # 50% (median) → 1500
            # 100% (last) → 1100
            rating = 1900 - (avg_percentile * 800)
            rating = max(RATING_RANGE[0], min(RATING_RANGE[1], rating))

            # Confidence based on number of races
            n_races = len(performances)
            if n_races >= 5:
                confidence = 0.9
            elif n_races >= 3:
                confidence = 0.7
            elif n_races >= 2:
                confidence = 0.5
            else:
                confidence = 0.3

            # Calculate expected time (median of their times)
            times = [p['time'] for p in performances if p['time']]
            expected_time = median(times) if times else None

            athlete.ratings[category] = {
                'rating': round(rating),
                'confidence': confidence,
                'races_counted': n_races,
                'expected_time_seconds': round(expected_time) if expected_time else None,
                'avg_percentile': round(avg_percentile * 100, 1),
            }

    return athletes


def identify_benchmark_athletes(athletes: dict[str, Athlete]) -> dict[str, Athlete]:
    """
    Flag consistent top performers as benchmark athletes.

    Benchmarks are used to assess course difficulty.
    """
    for athlete in athletes.values():
        # Need multiple races in at least one category
        for category, rating_info in athlete.ratings.items():
            if rating_info['races_counted'] < MIN_RACES_FOR_BENCHMARK:
                continue

            # Check if consistently in top 20%
            if rating_info['avg_percentile'] > 20:
                continue

            # Check consistency (need to calculate from history)
            race_percentiles = []
            for race_result in athlete.history:
                # This is simplified - in practice we'd need the race data
                pass

            # For now, mark as benchmark if top 20% average across 3+ races
            athlete.is_benchmark = True
            athlete.benchmark_confidence = "medium" if rating_info['races_counted'] < 5 else "high"
            athlete.benchmark_notes = f"Top {rating_info['avg_percentile']:.0f}% avg across {rating_info['races_counted']} races in {category}"
            break

    return athletes


# =============================================================================
# STEP 3: COURSE DIFFICULTY
# =============================================================================

def calculate_course_difficulty(races: dict, athletes: dict[str, Athlete]) -> dict[str, RaceInfo]:
    """
    Calculate course difficulty using benchmark athletes.

    If a known fast athlete is slower than expected, the course is hard.
    """
    # Build name+club -> athlete_id lookup
    name_club_to_athlete = {}
    for aid, athlete in athletes.items():
        for alias in athlete.aliases:
            norm_name = normalize_name(alias)
            if athlete.clubs:
                for club in athlete.clubs:
                    norm_club = club.strip().lower()
                    name_club_to_athlete[f"{norm_name}|{norm_club}"] = aid
            else:
                # Only add empty-club entry for athletes who truly have no club
                name_club_to_athlete[f"{norm_name}|"] = aid

    race_infos = {}

    # First pass: collect all race data
    for race_id, race_data in races.items():
        race_info = RaceInfo(
            id=race_id,
            name=race_data['race']['name'],
            date=race_data['race']['date'],
            venue=race_data['race'].get('venue', ''),
            discipline=race_data['race']['discipline'],
            distance=race_data['race']['distance'],
        )

        # Field stats
        finishers = [r for r in race_data['results'] if r['status'] == 'finished']
        race_info.field_stats = {
            'total_entries': race_data['parse_stats']['total_rows'],
            'finishers': len(finishers),
            'dnf': race_data['parse_stats']['dnf'],
        }

        # Distribution stats
        times = [r['finish_time_seconds'] for r in finishers if r['finish_time_seconds']]
        if times:
            race_info.distribution = {
                'fastest_seconds': min(times),
                'median_seconds': round(median(times)),
                'stdev_seconds': round(stdev(times)) if len(times) > 1 else 0,
            }

        race_infos[race_id] = race_info

    # Second pass: calculate course difficulty using benchmarks
    category_medians = defaultdict(list)

    for race_id, race_info in race_infos.items():
        category = discipline_distance_key(race_info.discipline, race_info.distance)
        if race_info.distribution.get('median_seconds'):
            category_medians[category].append(race_info.distribution['median_seconds'])

    # Average median per category
    avg_medians = {cat: mean(meds) for cat, meds in category_medians.items()}

    # Calculate difficulty factor
    for race_id, race_info in race_infos.items():
        category = discipline_distance_key(race_info.discipline, race_info.distance)

        if category not in avg_medians:
            continue

        race_median = race_info.distribution.get('median_seconds', 0)
        avg_median = avg_medians[category]

        if avg_median == 0:
            continue

        # Difficulty factor = how much slower is this race vs average
        factor = race_median / avg_median

        # Interpretation
        if factor > 1.05:
            interp = "harder"
        elif factor < 0.95:
            interp = "easier"
        else:
            interp = "average"

        race_info.course = {
            'difficulty_factor': round(factor, 3),
            'interpretation': interp,
            'confidence': 'low',  # Would be higher with benchmark analysis
            'method': 'median_comparison',
            'notes': '',
        }

        # Try benchmark athlete analysis
        race_data = races[race_id]
        benchmark_comparisons = []

        for result in race_data['results']:
            if result['status'] != 'finished':
                continue

            # Look up athlete by name+club
            norm_name = normalize_name(result['name'])
            norm_club = result.get('club', '').strip().lower()
            aid = name_club_to_athlete.get(f"{norm_name}|{norm_club}")
            if not aid:
                aid = name_club_to_athlete.get(f"{norm_name}|")
            if not aid:
                continue

            athlete = athletes[aid]
            if not athlete.is_benchmark:
                continue

            # Get their expected time for this category
            if category not in athlete.ratings:
                continue

            expected = athlete.ratings[category].get('expected_time_seconds')
            actual = result['finish_time_seconds']

            if not expected or not actual:
                continue

            ratio = actual / expected
            benchmark_comparisons.append({
                'athlete_id': aid,
                'name': athlete.canonical_name,
                'expected_seconds': expected,
                'actual_seconds': round(actual),
                'ratio': round(ratio, 3),
            })

        if benchmark_comparisons:
            ratios = [bc['ratio'] for bc in benchmark_comparisons]
            benchmark_factor = median(ratios)

            race_info.course['difficulty_factor'] = round(benchmark_factor, 3)
            race_info.course['confidence'] = 'high' if len(benchmark_comparisons) >= 3 else 'medium'
            race_info.course['method'] = 'benchmark_athlete_comparison'
            race_info.course['benchmark_athletes'] = benchmark_comparisons

            if benchmark_factor > 1.05:
                race_info.course['interpretation'] = 'harder'
            elif benchmark_factor < 0.95:
                race_info.course['interpretation'] = 'easier'
            else:
                race_info.course['interpretation'] = 'average'

    return race_infos


# =============================================================================
# STEP 4: FIELD STRENGTH (from anchor percentile shifts)
# =============================================================================

def calculate_field_strength(
    race_infos: dict[str, RaceInfo],
    races: dict,
    athletes: dict[str, Athlete]
) -> dict[str, RaceInfo]:
    """
    Calculate field strength using anchor athlete percentile shifts.

    If anchors finish worse than their usual percentile → stronger field
    If anchors finish better than their usual percentile → weaker field

    Returns a multiplier: 1.0 = average, >1.0 = stronger, <1.0 = weaker
    """
    # Build athlete percentile data across races
    athlete_perfs = defaultdict(dict)

    for race_id, race_data in races.items():
        n_finishers = race_data['parse_stats']['finishers']
        if n_finishers == 0:
            continue

        category = discipline_distance_key(
            race_data['race']['discipline'],
            race_data['race']['distance']
        )

        for result in race_data['results']:
            if result['status'] != 'finished' or not result.get('overall_position'):
                continue

            name = normalize_name(result['name'])
            percentile = (result['overall_position'] - 1) / n_finishers * 100

            athlete_perfs[name][race_id] = {
                'percentile': percentile,
                'category': category,
            }

    # Group races by category (discipline_distance)
    races_by_category = defaultdict(list)
    for race_id, race_info in race_infos.items():
        cat = discipline_distance_key(race_info.discipline, race_info.distance)
        races_by_category[cat].append(race_id)

    # For each category, find anchors and calculate their average percentile
    for category, race_ids in races_by_category.items():
        # Find anchors (athletes with 2+ races in this category)
        anchors = {}
        for name, perfs in athlete_perfs.items():
            cat_races = {rid: p for rid, p in perfs.items()
                        if p['category'] == category}
            if len(cat_races) >= 2:
                avg_pct = mean(p['percentile'] for p in cat_races.values())
                anchors[name] = {'races': cat_races, 'avg_percentile': avg_pct}

        # For each race in this category, calculate anchor shift
        for race_id in race_ids:
            shifts = []

            for name, anchor_data in anchors.items():
                if race_id not in anchor_data['races']:
                    continue

                this_pct = anchor_data['races'][race_id]['percentile']
                avg_pct = anchor_data['avg_percentile']

                # Positive shift = did better (lower percentile) than usual = weaker field
                # Negative shift = did worse (higher percentile) than usual = stronger field
                shift = avg_pct - this_pct
                shifts.append(shift)

            race_info = race_infos[race_id]

            if len(shifts) >= 3:
                avg_shift = mean(shifts)
                med_shift = median(shifts)

                # Convert shift to field strength factor
                # -10% shift (stronger) → factor 1.10
                # +10% shift (weaker) → factor 0.90
                field_factor = 1.0 - (avg_shift / 100)

                if avg_shift < -5:
                    interp = 'stronger'
                elif avg_shift > 5:
                    interp = 'weaker'
                else:
                    interp = 'average'

                race_info.field_strength = {
                    'anchor_count': len(shifts),
                    'avg_percentile_shift': round(avg_shift, 1),
                    'median_percentile_shift': round(med_shift, 1),
                    'field_factor': round(field_factor, 3),
                    'interpretation': interp,
                }
            else:
                # Not enough anchors - use field size as fallback
                n_finishers = race_info.field_stats.get('finishers', 100)
                # Rough heuristic: bigger field = slightly stronger
                field_factor = 0.95 + (min(n_finishers, 300) / 3000)

                race_info.field_strength = {
                    'anchor_count': len(shifts),
                    'field_factor': round(field_factor, 3),
                    'interpretation': 'estimated',
                    'note': 'Insufficient anchors - estimated from field size',
                }

    return race_infos


# =============================================================================
# STEP 5: SCORING
# =============================================================================

BASE_POINTS = 1000  # Winner gets this × field_factor


def score_results(
    races: dict,
    athletes: dict[str, Athlete],
    race_infos: dict[str, RaceInfo]
) -> list[ScoredResult]:
    """
    Score each result using winner-based time ratios.

    - Overall winner gets BASE_POINTS × field_factor
    - Everyone else gets: winner_points × (winner_time / their_time)
    - Same logic applied within gender and category
    """
    # Build lookup using name+club to handle same-name athletes
    name_club_to_athlete = {}
    for aid, athlete in athletes.items():
        for alias in athlete.aliases:
            norm_name = normalize_name(alias)
            # Add entry for each club the athlete has used
            if athlete.clubs:
                for club in athlete.clubs:
                    norm_club = club.strip().lower()
                    name_club_to_athlete[f"{norm_name}|{norm_club}"] = aid
            else:
                # Only add empty-club entry for athletes who truly have no club
                name_club_to_athlete[f"{norm_name}|"] = aid

    scored_results = []

    for race_id, race_data in races.items():
        race_info = race_infos.get(race_id)
        if not race_info:
            continue

        n_finishers = race_data['parse_stats']['finishers']

        # Field strength factor from anchor analysis
        field_factor = race_info.field_strength.get('field_factor', 1.0)
        adjusted_base = round(BASE_POINTS * field_factor)

        # Get all finishers sorted by time
        finishers = [r for r in race_data['results'] if r['status'] == 'finished' and r.get('finish_time_seconds')]
        finishers.sort(key=lambda r: r['finish_time_seconds'])

        if not finishers:
            continue

        # Winner times
        overall_winner_time = finishers[0]['finish_time_seconds']

        # Gender winners
        gender_winner_times = {}
        for r in finishers:
            g = r.get('gender', '')
            if g and g not in gender_winner_times:
                gender_winner_times[g] = r['finish_time_seconds']

        # Category winners (age group)
        category_winner_times = {}
        for r in finishers:
            cat = r.get('category', '')
            if cat and cat not in category_winner_times:
                category_winner_times[cat] = r['finish_time_seconds']

        # Score each result
        for result in race_data['results']:
            # Look up athlete by name+club
            norm_name = normalize_name(result['name'])
            norm_club = result.get('club', '').strip().lower()
            aid = name_club_to_athlete.get(f"{norm_name}|{norm_club}")
            # Fallback to name-only if no club match
            if not aid:
                aid = name_club_to_athlete.get(f"{norm_name}|")

            performance = {
                'time_seconds': result.get('finish_time_seconds'),
                'time_str': result.get('finish_time_str', ''),
                'overall_position': result.get('overall_position'),
                'gender_position': result.get('gender_position'),
                'category': result.get('category', ''),
                'category_position': result.get('category_position'),
                'percentile': round((result['overall_position'] - 1) / n_finishers * 100, 1) if result.get('overall_position') and n_finishers else None,
                'status': result['status'],
            }

            # DNF/DNS - no points
            if result['status'] != 'finished' or not result.get('finish_time_seconds'):
                scored_results.append(ScoredResult(
                    athlete_id=aid or 'unknown',
                    race_id=race_id,
                    athlete_name=result['name'],
                    performance=performance,
                    scoring={
                        'points_overall': 0,
                        'points_gender': 0,
                        'points_category': 0,
                        'breakdown': {'method': 'dnf'},
                        'explanation': 'Did not finish - no points awarded.',
                    }
                ))
                continue

            athlete_time = result['finish_time_seconds']
            gender = result.get('gender', '')
            category = result.get('category', '')

            # Overall points: 1000 × (winner_time / athlete_time)
            points_overall = round(adjusted_base * (overall_winner_time / athlete_time))

            # Gender points
            if gender and gender in gender_winner_times:
                gender_winner = gender_winner_times[gender]
                points_gender = round(adjusted_base * (gender_winner / athlete_time))
            else:
                points_gender = points_overall

            # Category points (age group)
            if category and category in category_winner_times:
                cat_winner = category_winner_times[category]
                points_category = round(adjusted_base * (cat_winner / athlete_time))
            else:
                points_category = points_gender

            # Time behind winner
            time_behind = athlete_time - overall_winner_time
            time_behind_gender = athlete_time - gender_winner_times.get(gender, athlete_time)

            scoring = {
                'points_overall': points_overall,
                'points_gender': points_gender,
                'points_category': points_category,
                'breakdown': {
                    'method': 'time_ratio',
                    'base_points': BASE_POINTS,
                    'field_factor': field_factor,
                    'adjusted_base': adjusted_base,
                    'overall_winner_time': overall_winner_time,
                    'gender_winner_time': gender_winner_times.get(gender),
                    'category_winner_time': category_winner_times.get(category),
                    'athlete_time': athlete_time,
                    'time_behind_winner': round(time_behind),
                    'time_behind_gender_winner': round(time_behind_gender),
                },
                'explanation': (
                    f"Finished in {format_time(athlete_time)}, "
                    f"{format_time(time_behind)} behind winner. "
                    f"Overall: {points_overall}pts, "
                    f"Gender: {points_gender}pts, "
                    f"Category: {points_category}pts."
                ),
            }

            scored_results.append(ScoredResult(
                athlete_id=aid or 'unknown',
                race_id=race_id,
                athlete_name=result['name'],
                performance=performance,
                scoring=scoring,
            ))

    return scored_results


# =============================================================================
# STEP 6: STANDINGS
# =============================================================================

COUNT_BEST_N = 3  # Average of top N races for standings
MIN_RACES = 2     # Minimum races to qualify for standings


def generate_standings(
    scored_results: list[ScoredResult],
    athletes: dict[str, Athlete],
    race_infos: dict[str, RaceInfo]
) -> dict:
    """
    Generate league standings by discipline/distance/gender.

    - Minimum races required to qualify (default 2)
    - Ranking is by average of top N races (default 3)
    - Also generates combined "all distances" standings per discipline
    """
    # Group results by athlete and category
    athlete_results = defaultdict(lambda: defaultdict(list))
    # Also track combined discipline results (all distances)
    athlete_results_combined = defaultdict(lambda: defaultdict(list))

    for result in scored_results:
        if result.scoring.get('breakdown', {}).get('method') == 'dnf':
            continue

        race_info = race_infos.get(result.race_id)
        if not race_info:
            continue

        category = discipline_distance_key(race_info.discipline, race_info.distance)
        athlete = athletes.get(result.athlete_id)
        gender = athlete.gender if athlete else ''

        race_result = {
            'race_id': result.race_id,
            'race_name': race_info.name,
            'distance': race_info.distance,
            'points_overall': result.scoring.get('points_overall', 0),
            'points_gender': result.scoring.get('points_gender', 0),
            'points_category': result.scoring.get('points_category', 0),
            'time_seconds': result.performance.get('time_seconds'),
            'position': result.performance.get('overall_position'),
            'gender_position': result.performance.get('gender_position'),
        }

        # Per-distance standings
        full_key = f"{category}_{gender.lower()}"
        athlete_results[full_key][result.athlete_id].append(race_result)

        # Combined (all distances) standings
        combined_key = f"{race_info.discipline}_all_{gender.lower()}"
        athlete_results_combined[combined_key][result.athlete_id].append(race_result)

    standings = {}

    def build_standings_table(athletes_in_category: dict, athletes_db: dict) -> list:
        """Build a standings table from athlete results."""
        table = []

        for aid, results_list in athletes_in_category.items():
            athlete = athletes_db.get(aid)
            if not athlete:
                continue

            total_races = len(results_list)

            # Skip athletes who don't meet minimum races requirement
            if total_races < MIN_RACES:
                continue

            # Sort by gender points (descending) and take top N
            sorted_results = sorted(results_list, key=lambda r: r['points_gender'], reverse=True)
            top_n = sorted_results[:COUNT_BEST_N]

            # Calculate average of top N
            if top_n:
                avg_top_n = sum(r['points_gender'] for r in top_n) / len(top_n)
            else:
                avg_top_n = 0

            # All races stats
            all_points = [r['points_gender'] for r in results_list]
            total_points = sum(all_points)

            # Best result
            best = max(results_list, key=lambda r: r['points_gender']) if results_list else None

            # Count distances for combined standings
            distances = list(set(r.get('distance', '') for r in results_list))

            table.append({
                'athlete_id': aid,
                'name': athlete.canonical_name,
                'club': athlete.clubs[0] if athlete.clubs else '',
                'races_completed': total_races,
                'races_counted': len(top_n),
                'distances_raced': distances,
                'avg_top_n': round(avg_top_n, 1),
                'total_points': total_points,
                'best_result': best,
                'top_n_races': top_n,
            })

        # Sort by average of top N (primary), then total races (tiebreaker)
        table.sort(key=lambda x: (x['avg_top_n'], x['races_completed']), reverse=True)

        # Add ranks
        for i, entry in enumerate(table, 1):
            entry['rank'] = i

        return table

    # Per-distance standings
    for full_key, athletes_in_category in athlete_results.items():
        parts = full_key.rsplit('_', 1)
        category = parts[0]
        gender = parts[1] if len(parts) > 1 else ''

        cat_parts = category.split('_')
        discipline = cat_parts[0] if cat_parts else ''
        distance = cat_parts[1] if len(cat_parts) > 1 else ''

        table = build_standings_table(athletes_in_category, athletes)

        standings[full_key] = {
            'discipline': discipline,
            'distance': distance,
            'gender': gender.title() if gender else 'All',
            'table': table,
            'scoring_rules': {
                'min_races': MIN_RACES,
                'count_best_n': COUNT_BEST_N,
                'method': 'average_of_best_n',
            },
        }

    # Combined (all distances) standings
    for combined_key, athletes_in_category in athlete_results_combined.items():
        parts = combined_key.rsplit('_', 2)  # discipline_all_gender
        discipline = parts[0] if parts else ''
        gender = parts[2] if len(parts) > 2 else ''

        table = build_standings_table(athletes_in_category, athletes)

        standings[combined_key] = {
            'discipline': discipline,
            'distance': 'all',
            'gender': gender.title() if gender else 'All',
            'table': table,
            'scoring_rules': {
                'min_races': MIN_RACES,
                'count_best_n': COUNT_BEST_N,
                'method': 'average_of_best_n',
                'note': 'Combined standings across all distances',
            },
        }

    return standings


# =============================================================================
# OUTPUT
# =============================================================================

def write_gold_outputs(
    athletes: dict[str, Athlete],
    race_infos: dict[str, RaceInfo],
    scored_results: list[ScoredResult],
    standings: dict,
    gold_path: Path
):
    """Write all gold layer JSON files."""
    gold_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).isoformat()

    # athletes.json
    athletes_data = {
        'meta': {
            'generated': timestamp,
            'decay_seasons': 2,
        },
        'athletes': {aid: asdict(a) for aid, a in athletes.items()},
    }
    with open(gold_path / 'athletes.json', 'w') as f:
        json.dump(athletes_data, f, indent=2)

    # races.json
    races_data = {
        'meta': {
            'generated': timestamp,
        },
        'races': {rid: asdict(r) for rid, r in race_infos.items()},
    }
    with open(gold_path / 'races.json', 'w') as f:
        json.dump(races_data, f, indent=2)

    # results.json
    results_data = {
        'meta': {
            'generated': timestamp,
            'scoring_version': '1.0',
        },
        'results': [asdict(r) for r in scored_results],
    }
    with open(gold_path / 'results.json', 'w') as f:
        json.dump(results_data, f, indent=2)

    # standings.json
    standings_data = {
        'meta': {
            'generated': timestamp,
            'season': '2025',
        },
        'standings': standings,
    }
    with open(gold_path / 'standings.json', 'w') as f:
        json.dump(standings_data, f, indent=2)

    print(f"Gold layer written to {gold_path}/")


# =============================================================================
# MAIN
# =============================================================================

def main():
    base_path = Path(__file__).parent
    silver_path = base_path / "data" / "silver"
    gold_path = base_path / "data" / "gold"

    print("Loading silver data...")
    races = load_silver_data(silver_path)
    print(f"  Loaded {len(races)} races")

    print("\nStep 1: Identity resolution...")
    athletes = resolve_identities(races)
    print(f"  Resolved {len(athletes)} unique athletes")

    print("\nStep 2: Calculating athlete ratings...")
    athletes = calculate_initial_ratings(athletes, races)
    multi_race = sum(1 for a in athletes.values() if len(a.history) >= 2)
    print(f"  {multi_race} athletes with 2+ races")

    print("\nStep 2b: Identifying benchmark athletes...")
    athletes = identify_benchmark_athletes(athletes)
    benchmarks = sum(1 for a in athletes.values() if a.is_benchmark)
    print(f"  {benchmarks} benchmark athletes identified")

    print("\nStep 3: Calculating course difficulty...")
    race_infos = calculate_course_difficulty(races, athletes)
    print(f"  Analyzed {len(race_infos)} races")

    print("\nStep 4: Calculating field strength...")
    race_infos = calculate_field_strength(race_infos, races, athletes)

    print("\nStep 5: Scoring results...")
    scored_results = score_results(races, athletes, race_infos)
    print(f"  Scored {len(scored_results)} results")

    print("\nStep 6: Generating standings...")
    standings = generate_standings(scored_results, athletes, race_infos)
    print(f"  Generated {len(standings)} league tables")

    print("\nWriting gold layer outputs...")
    write_gold_outputs(athletes, race_infos, scored_results, standings, gold_path)

    # Summary
    print("\n" + "="*60)
    print("GOLD LAYER SUMMARY")
    print("="*60)

    print(f"\nAthletes: {len(athletes)}")
    print(f"  With ratings: {sum(1 for a in athletes.values() if a.ratings)}")
    print(f"  Benchmarks: {benchmarks}")

    print(f"\nRaces: {len(race_infos)}")
    for rid, ri in sorted(race_infos.items()):
        factor = ri.course.get('difficulty_factor', 1.0)
        field = ri.field_strength.get('interpretation', '?')
        print(f"  {rid}: factor={factor:.2f}, field={field}")

    print(f"\nStandings:")
    for key, st in sorted(standings.items()):
        print(f"  {key}: {len(st['table'])} athletes")


if __name__ == "__main__":
    main()
