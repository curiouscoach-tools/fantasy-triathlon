"""
Core scoring engine for the regional league.

This module contains the algorithms for:
- Calculating reference time from anchor performances
- Scoring all athletes against the reference time
- Calculating league standings
"""

from dataclasses import dataclass
from statistics import median, mean, stdev
from typing import Optional

from models import (
    Athlete, Anchor, Race, Result, Standing,
    Discipline, CalibrationQuality, ResultStatus,
    seconds_to_time_str
)


# Configuration
MIN_ANCHORS_FULL = 3        # Minimum for full calibration
MIN_ANCHORS_TRIM = 5        # Minimum to trim outliers
OUTLIER_TRIM_PERCENT = 0.2  # Trim top/bottom 20% of estimates
BEST_N_SCORES = 3           # Number of best scores for standings
MIN_RACES_ELIGIBLE = 3      # Minimum races for eligibility


@dataclass
class ReferenceTimeResult:
    """Result of reference time calculation."""
    reference_time_seconds: float
    anchor_count: int
    calibration_quality: CalibrationQuality
    anchor_estimates: list[dict]  # Details of each anchor's contribution
    method: str  # "anchors" or "winner_fallback"


@dataclass
class ScoringResult:
    """Result of scoring a race."""
    race_id: str
    reference_time: ReferenceTimeResult
    scores: list[tuple[str, float]]  # (athlete_id, score)
    anchor_ids: list[str]


class ScoringEngine:
    """
    The main scoring engine.

    Holds references to all data and provides scoring methods.
    """

    def __init__(
        self,
        athletes: dict[str, Athlete],
        anchors: dict[tuple[str, Discipline], Anchor],  # (athlete_id, discipline) -> Anchor
        races: dict[str, Race],
        results: dict[str, list[Result]]  # race_id -> list of results
    ):
        self.athletes = athletes
        self.anchors = anchors
        self.races = races
        self.results = results

    def get_anchor(self, athlete_id: str, discipline: Discipline) -> Optional[Anchor]:
        """Get anchor record for an athlete in a discipline, if they are an anchor."""
        return self.anchors.get((athlete_id, discipline))

    def is_anchor(self, athlete_id: str, discipline: Discipline) -> bool:
        """Check if an athlete is an active anchor for a discipline."""
        anchor = self.get_anchor(athlete_id, discipline)
        return anchor is not None and anchor.active

    def calculate_reference_time(self, race_id: str) -> ReferenceTimeResult:
        """
        Calculate the reference time for a race using anchor performances.

        The reference time represents what a theoretical "1000-rated" athlete
        would achieve on this course in these conditions.

        Returns a ReferenceTimeResult with the reference time, quality metrics,
        and details of anchor contributions.
        """
        race = self.races[race_id]
        race_results = self.results.get(race_id, [])

        # Find anchor results
        anchor_estimates = []
        for result in race_results:
            if result.status != ResultStatus.FINISHED:
                continue

            anchor = self.get_anchor(result.athlete_id, race.discipline)
            if anchor is None or not anchor.active:
                continue

            # Calculate what reference time this anchor implies
            # Reference = Anchor's time × (1000 / Anchor's rating)
            implied_reference = result.finish_time_seconds * (1000 / anchor.rating)

            anchor_estimates.append({
                "athlete_id": result.athlete_id,
                "athlete_name": self.athletes[result.athlete_id].name,
                "anchor_rating": anchor.rating,
                "anchor_confidence": anchor.confidence,
                "finish_time": result.finish_time_seconds,
                "implied_reference": implied_reference,
                "weighted_reference": implied_reference * anchor.confidence
            })

        # Determine calibration approach based on anchor count
        anchor_count = len(anchor_estimates)

        if anchor_count >= MIN_ANCHORS_FULL:
            # We have enough anchors for calibration
            estimates_to_use = anchor_estimates.copy()

            # Trim outliers if we have enough anchors
            if anchor_count >= MIN_ANCHORS_TRIM:
                estimates_to_use = self._trim_outliers(
                    estimates_to_use,
                    key=lambda e: e["implied_reference"],
                    trim_percent=OUTLIER_TRIM_PERCENT
                )

            # Calculate weighted average
            total_weight = sum(e["anchor_confidence"] for e in estimates_to_use)
            reference_time = sum(
                e["implied_reference"] * e["anchor_confidence"]
                for e in estimates_to_use
            ) / total_weight

            # Determine quality based on spread
            if len(estimates_to_use) >= 2:
                refs = [e["implied_reference"] for e in estimates_to_use]
                spread = stdev(refs) / mean(refs) if mean(refs) > 0 else 0

                if anchor_count >= 5 and spread < 0.05:
                    quality = CalibrationQuality.HIGH
                elif spread < 0.10:
                    quality = CalibrationQuality.MEDIUM
                else:
                    quality = CalibrationQuality.LOW
            else:
                quality = CalibrationQuality.MEDIUM

            return ReferenceTimeResult(
                reference_time_seconds=reference_time,
                anchor_count=anchor_count,
                calibration_quality=quality,
                anchor_estimates=anchor_estimates,
                method="anchors"
            )

        else:
            # Not enough anchors - fall back to winner's time
            finishers = [r for r in race_results if r.status == ResultStatus.FINISHED]
            if not finishers:
                # No finishers at all - can't score
                return ReferenceTimeResult(
                    reference_time_seconds=0,
                    anchor_count=0,
                    calibration_quality=CalibrationQuality.UNCALIBRATED,
                    anchor_estimates=anchor_estimates,
                    method="no_finishers"
                )

            winner_time = min(r.finish_time_seconds for r in finishers)

            return ReferenceTimeResult(
                reference_time_seconds=winner_time,
                anchor_count=anchor_count,
                calibration_quality=CalibrationQuality.UNCALIBRATED,
                anchor_estimates=anchor_estimates,
                method="winner_fallback"
            )

    def _trim_outliers(self, items: list, key, trim_percent: float) -> list:
        """Remove top and bottom percentage of items based on key function."""
        if len(items) < 3:
            return items

        sorted_items = sorted(items, key=key)
        trim_count = max(1, int(len(items) * trim_percent))

        return sorted_items[trim_count:-trim_count] if trim_count < len(items) // 2 else sorted_items

    def score_race(self, race_id: str) -> ScoringResult:
        """
        Score all athletes in a race.

        Calculates reference time from anchors, then scores each finisher
        as: score = (reference_time / finish_time) × 1000

        Returns a ScoringResult with all scores and calibration details.
        """
        race = self.races[race_id]
        race_results = self.results.get(race_id, [])

        # Calculate reference time
        ref_result = self.calculate_reference_time(race_id)

        # Update race with calibration info
        race.reference_time_seconds = ref_result.reference_time_seconds
        race.anchor_count = ref_result.anchor_count
        race.calibration_quality = ref_result.calibration_quality

        # Score each finisher
        scores = []
        anchor_ids = []

        for result in race_results:
            if result.status != ResultStatus.FINISHED:
                continue

            if ref_result.reference_time_seconds > 0:
                # Score = (Reference Time / Actual Time) × 1000
                result.score = (ref_result.reference_time_seconds / result.finish_time_seconds) * 1000
            else:
                result.score = 0

            # Mark if this athlete was an anchor
            result.was_anchor = self.is_anchor(result.athlete_id, race.discipline)
            if result.was_anchor:
                anchor_ids.append(result.athlete_id)

            scores.append((result.athlete_id, result.score))

        return ScoringResult(
            race_id=race_id,
            reference_time=ref_result,
            scores=scores,
            anchor_ids=anchor_ids
        )

    def calculate_standings(
        self,
        discipline: Discipline,
        season: str,
        category: Optional[str] = None,
        gender: Optional[str] = None
    ) -> list[Standing]:
        """
        Calculate league standings for a discipline/season.

        Aggregates each athlete's best N scores from races in the season.
        Athletes must complete minimum races to be eligible.

        Args:
            discipline: The discipline to calculate standings for
            season: Season identifier (e.g., "2026")
            category: Optional age category filter
            gender: Optional gender filter

        Returns:
            List of Standing objects, sorted by rank
        """
        # Collect all scored results for this discipline/season
        athlete_scores: dict[str, list[tuple[str, float]]] = {}  # athlete_id -> [(race_id, score)]

        for race_id, race in self.races.items():
            if race.discipline != discipline:
                continue
            if not race_id.startswith(season):  # Simple season matching
                continue

            race_results = self.results.get(race_id, [])
            for result in race_results:
                if result.status != ResultStatus.FINISHED or result.score is None:
                    continue

                # Apply filters
                athlete = self.athletes.get(result.athlete_id)
                if athlete is None:
                    continue

                if gender and athlete.gender.value != gender:
                    continue

                if category and result.category != category:
                    continue

                if result.athlete_id not in athlete_scores:
                    athlete_scores[result.athlete_id] = []
                athlete_scores[result.athlete_id].append((race_id, result.score))

        # Build standings
        standings = []
        for athlete_id, scores in athlete_scores.items():
            # Sort by score descending
            sorted_scores = sorted(scores, key=lambda x: x[1], reverse=True)

            # Best N
            best_n = sorted_scores[:BEST_N_SCORES]
            best_n_values = [s[1] for s in best_n]

            standing = Standing(
                athlete_id=athlete_id,
                discipline=discipline,
                season=season,
                category=category,
                all_scores=sorted_scores,
                best_n_scores=best_n_values,
                total=sum(best_n_values),
                races_completed=len(scores),
                eligible=len(scores) >= MIN_RACES_ELIGIBLE
            )
            standings.append(standing)

        # Sort: eligible first, then by total descending
        standings.sort(key=lambda s: (not s.eligible, -s.total))

        # Assign ranks (only to eligible athletes)
        rank = 1
        for standing in standings:
            if standing.eligible:
                standing.rank = rank
                rank += 1
            else:
                standing.rank = None

        return standings

    def print_race_report(self, race_id: str, scoring_result: ScoringResult):
        """Print a formatted report for a scored race."""
        race = self.races[race_id]
        ref = scoring_result.reference_time

        print(f"\n{'='*60}")
        print(f"RACE: {race.name}")
        print(f"Date: {race.date} | {race.discipline.value.title()} | {race.distance.value.title()}")
        print(f"{'='*60}")

        print(f"\nCALIBRATION:")
        print(f"  Method: {ref.method}")
        print(f"  Anchors present: {ref.anchor_count}")
        print(f"  Quality: {ref.calibration_quality.value}")
        print(f"  Reference time: {seconds_to_time_str(ref.reference_time_seconds)}")

        if ref.anchor_estimates:
            print(f"\n  Anchor contributions:")
            for est in ref.anchor_estimates:
                print(f"    {est['athlete_name']:20} "
                      f"Rating:{est['anchor_rating']:4.0f}  "
                      f"Time:{seconds_to_time_str(est['finish_time']):>8}  "
                      f"→ Implied ref:{seconds_to_time_str(est['implied_reference']):>8}")

        print(f"\nRESULTS:")
        print(f"  {'Pos':<4} {'Name':<25} {'Time':<10} {'Score':<8} {'Anchor'}")
        print(f"  {'-'*4} {'-'*25} {'-'*10} {'-'*8} {'-'*6}")

        # Get results sorted by position
        race_results = sorted(
            [r for r in self.results[race_id] if r.status == ResultStatus.FINISHED],
            key=lambda r: r.overall_position
        )

        for result in race_results:
            athlete = self.athletes[result.athlete_id]
            anchor_flag = "  *" if result.was_anchor else ""
            print(f"  {result.overall_position:<4} "
                  f"{athlete.name:<25} "
                  f"{seconds_to_time_str(result.finish_time_seconds):<10} "
                  f"{result.score:>7.1f} "
                  f"{anchor_flag}")

        print()

    def print_standings(self, standings: list[Standing], title: str):
        """Print formatted league standings."""
        print(f"\n{'='*70}")
        print(f"STANDINGS: {title}")
        print(f"{'='*70}")
        print(f"  {'Rank':<5} {'Name':<25} {'Races':<6} {'Best 3 Scores':<25} {'Total':<8}")
        print(f"  {'-'*5} {'-'*25} {'-'*6} {'-'*25} {'-'*8}")

        for standing in standings:
            athlete = self.athletes.get(standing.athlete_id)
            name = athlete.name if athlete else standing.athlete_id

            rank_str = str(standing.rank) if standing.rank else "-"
            scores_str = " + ".join(f"{s:.0f}" for s in standing.best_n_scores)

            eligible_flag = "" if standing.eligible else " (ineligible)"

            print(f"  {rank_str:<5} "
                  f"{name:<25} "
                  f"{standing.races_completed:<6} "
                  f"{scores_str:<25} "
                  f"{standing.total:>7.0f}{eligible_flag}")

        print()
