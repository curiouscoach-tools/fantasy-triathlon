"""
Data models for the regional league scoring system.
"""

from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum
from typing import Optional


class Discipline(Enum):
    TRIATHLON = "triathlon"
    DUATHLON = "duathlon"
    AQUATHLON = "aquathlon"
    AQUABIKE = "aquabike"


class Distance(Enum):
    SUPER_SPRINT = "super-sprint"
    SPRINT = "sprint"
    STANDARD = "standard"
    MIDDLE = "middle"
    LONG = "long"


class Gender(Enum):
    M = "M"
    F = "F"


class CalibrationQuality(Enum):
    HIGH = "high"          # 5+ anchors, low spread
    MEDIUM = "medium"      # 3-4 anchors, moderate spread
    LOW = "low"            # 3+ anchors, high spread
    UNCALIBRATED = "uncalibrated"  # <3 anchors, used % of winner


class ResultStatus(Enum):
    FINISHED = "finished"
    DNF = "dnf"
    DNS = "dns"
    DQ = "dq"


@dataclass
class Athlete:
    id: str
    name: str
    gender: Gender
    date_of_birth: Optional[date] = None
    club: Optional[str] = None
    aliases: list[str] = field(default_factory=list)

    def age_on(self, target_date: date) -> Optional[int]:
        if self.date_of_birth is None:
            return None
        age = target_date.year - self.date_of_birth.year
        if (target_date.month, target_date.day) < (self.date_of_birth.month, self.date_of_birth.day):
            age -= 1
        return age

    def age_category_on(self, target_date: date) -> Optional[str]:
        age = self.age_on(target_date)
        if age is None:
            return None
        if age < 20:
            return "U20"
        elif age < 30:
            return "20-29"
        elif age < 40:
            return "30-39"
        elif age < 50:
            return "40-49"
        elif age < 60:
            return "50-59"
        else:
            return "60+"


@dataclass
class Anchor:
    athlete_id: str
    discipline: Discipline
    rating: float  # 0-1000
    confidence: float = 0.8  # 0-1
    active: bool = True
    rating_history: list[dict] = field(default_factory=list)

    def record_update(self, old_rating: float, new_rating: float, reason: str):
        self.rating_history.append({
            "date": datetime.now().isoformat(),
            "old_rating": old_rating,
            "new_rating": new_rating,
            "reason": reason
        })


@dataclass
class Race:
    id: str
    name: str
    date: date
    discipline: Discipline
    distance: Distance
    venue: str
    course_version: Optional[str] = None

    # Calculated after scoring
    reference_time_seconds: Optional[float] = None
    anchor_count: int = 0
    calibration_quality: CalibrationQuality = CalibrationQuality.UNCALIBRATED


@dataclass
class Result:
    race_id: str
    athlete_id: str
    finish_time_seconds: float
    overall_position: int
    gender_position: int
    category: str
    status: ResultStatus = ResultStatus.FINISHED

    # Optional split times
    swim_time_seconds: Optional[float] = None
    t1_time_seconds: Optional[float] = None
    bike_time_seconds: Optional[float] = None
    t2_time_seconds: Optional[float] = None
    run_time_seconds: Optional[float] = None

    # Calculated
    score: Optional[float] = None
    was_anchor: bool = False


@dataclass
class Standing:
    athlete_id: str
    discipline: Discipline
    season: str
    category: Optional[str] = None

    all_scores: list[tuple[str, float]] = field(default_factory=list)  # (race_id, score)
    best_n_scores: list[float] = field(default_factory=list)
    total: float = 0.0
    rank: Optional[int] = None
    races_completed: int = 0
    eligible: bool = False


# Helper functions for time conversion

def seconds_to_time_str(seconds: float) -> str:
    """Convert seconds to HH:MM:SS or MM:SS format."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)

    if hours > 0:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    else:
        return f"{minutes}:{secs:02d}"


def time_str_to_seconds(time_str: str) -> float:
    """Convert HH:MM:SS or MM:SS to seconds."""
    parts = time_str.split(":")
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
    elif len(parts) == 2:
        return int(parts[0]) * 60 + float(parts[1])
    else:
        raise ValueError(f"Cannot parse time: {time_str}")
