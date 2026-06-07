#!/usr/bin/env python3
"""
Find potential anchor athletes who appear in multiple races.
Quick analysis script for gold layer planning.
"""

import json
from pathlib import Path
from collections import defaultdict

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

    # Track athlete appearances across races
    # Key: normalized name, Value: list of (race_id, result) tuples
    athlete_races = defaultdict(list)

    # Only look at triathlon races for now
    tri_races = {k: v for k, v in races.items() if "triathlon" in k}

    print(f"Analyzing {len(tri_races)} triathlon races:")
    for race_id, data in tri_races.items():
        race_meta = data["race"]
        finishers = [r for r in data["results"] if r["status"] == "finished"]
        print(f"  - {race_meta['name']}: {len(finishers)} finishers")

        for result in finishers:
            key = normalize_name(result["name"])
            athlete_races[key].append({
                "race_id": race_id,
                "race_name": race_meta["name"],
                "distance": race_meta["distance"],
                "time_seconds": result["finish_time_seconds"],
                "time_str": result["finish_time_str"],
                "position": result["overall_position"],
                "gender": result["gender"],
                "category": result["category"],
                "club": result["club"]
            })

    # Find athletes in 2+ races
    anchors = {name: appearances for name, appearances in athlete_races.items()
               if len(appearances) >= 2}

    print(f"\n{'='*60}")
    print(f"POTENTIAL ANCHORS: {len(anchors)} athletes in 2+ triathlon races")
    print(f"{'='*60}\n")

    # Sort by number of appearances
    for name, appearances in sorted(anchors.items(), key=lambda x: -len(x[1])):
        print(f"\n{name.title()} ({len(appearances)} races)")
        print("-" * 40)

        # Check for cross-distance appearances
        distances = set(a["distance"] for a in appearances)
        if len(distances) > 1:
            print(f"  ⭐ CROSS-DISTANCE: {', '.join(distances)}")

        for app in sorted(appearances, key=lambda x: x["race_id"]):
            club = f" [{app['club']}]" if app['club'] else ""
            print(f"  {app['distance']:8} | {app['time_str']:>10} | P{app['position']:>3} | {app['race_name'][:30]}{club}")

    # Summary stats
    print(f"\n{'='*60}")
    print("ANCHOR QUALITY SUMMARY")
    print(f"{'='*60}")

    cross_distance = [n for n, a in anchors.items()
                      if len(set(x["distance"] for x in a)) > 1]
    same_distance = [n for n, a in anchors.items()
                     if len(set(x["distance"] for x in a)) == 1]

    print(f"Cross-distance anchors (sprint+standard): {len(cross_distance)}")
    print(f"Same-distance anchors (sprint only): {len(same_distance)}")

    # List cross-distance anchors
    if cross_distance:
        print("\nCross-distance anchor athletes:")
        for name in cross_distance:
            apps = anchors[name]
            sprint_times = [a["time_seconds"] for a in apps if a["distance"] == "sprint"]
            standard_times = [a["time_seconds"] for a in apps if a["distance"] == "standard"]

            if sprint_times and standard_times:
                ratio = standard_times[0] / sprint_times[0]
                print(f"  {name.title()}: sprint {sprint_times[0]/60:.1f}min, standard {standard_times[0]/60:.1f}min, ratio {ratio:.2f}x")

if __name__ == "__main__":
    main()
