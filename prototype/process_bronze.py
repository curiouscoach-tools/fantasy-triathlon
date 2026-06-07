#!/usr/bin/env python3
"""
Process bronze (raw) data into silver (parsed) format.

Reads TSV files from data/bronze/
Writes JSON files to data/silver/
"""

import json
import re
from datetime import date
from pathlib import Path
from typing import Optional

# Race metadata - maps filename patterns to race info
RACE_METADATA = {
    "northumberland_2025_duathlon_sprint": {
        "name": "Northumberland Duathlon 2025 - Sprint",
        "date": "2025-04-06",
        "discipline": "duathlon",
        "distance": "sprint",
        "venue": "Druridge Bay"
    },
    "northumberland_2025_duathlon_standard": {
        "name": "Northumberland Duathlon 2025 - Standard",
        "date": "2025-04-06",
        "discipline": "duathlon",
        "distance": "standard",
        "venue": "Druridge Bay"
    },
    "ponteland_2025_triathlon_sprint": {
        "name": "Ponteland Triathlon 2025 - Sprint",
        "date": "2025-05-11",  # TODO: confirm date
        "discipline": "triathlon",
        "distance": "sprint",
        "venue": "Ponteland"
    },
    "ellerton_2025_triathlon_sprint": {
        "name": "Ellerton Triathlon 2025 - Sprint",
        "date": "2025-06-01",  # TODO: confirm date
        "discipline": "triathlon",
        "distance": "sprint",
        "venue": "Ellerton"
    },
    "woodhorn_2025_triathlon_sprint": {
        "name": "Woodhorn Triathlon 2025 - Sprint",
        "date": "2025-06-15",  # TODO: confirm date
        "discipline": "triathlon",
        "distance": "sprint",
        "venue": "Woodhorn"
    },
    "woodhorn_2025_triathlon_standard": {
        "name": "Woodhorn Triathlon 2025 - Standard",
        "date": "2025-06-15",  # TODO: confirm date
        "discipline": "triathlon",
        "distance": "standard",
        "venue": "Woodhorn"
    },
    "coquet_2025_triathlon_sprint": {
        "name": "Coquet Triathlon 2025 - Sprint",
        "date": "2025-07-06",  # TODO: confirm date
        "discipline": "triathlon",
        "distance": "sprint",
        "venue": "Coquet"
    },
    "teesdale_2025_triathlon_sprint": {
        "name": "Teesdale Triathlon 2025 - Sprint",
        "date": "2025-08-03",  # TODO: confirm date
        "discipline": "triathlon",
        "distance": "sprint",
        "venue": "Teesdale"
    },
    "steelman_2025_triathlon_middle": {
        "name": "Steelman Triathlon 2025 - Middle",
        "date": "2025-06-29",  # TODO: confirm date
        "discipline": "triathlon",
        "distance": "middle",
        "venue": "Allerthorpe"
    },
    "biglime_2025_triathlon_sprint": {
        "name": "Big Lime Triathlon 2025 - Sprint",
        "date": "2025-07-13",  # TODO: confirm date
        "discipline": "triathlon",
        "distance": "sprint",
        "venue": "Hartlepool"
    },
    "biglime_2025_triathlon_standard": {
        "name": "Big Lime Triathlon 2025 - Standard",
        "date": "2025-07-13",  # TODO: confirm date
        "discipline": "triathlon",
        "distance": "standard",
        "venue": "Hartlepool"
    },
    # Add more as needed
}


def time_str_to_seconds(time_str: str) -> Optional[float]:
    """Convert HH:MM:SS or MM:SS to seconds."""
    if not time_str or not time_str.strip():
        return None

    time_str = time_str.strip()
    parts = time_str.split(":")

    try:
        if len(parts) == 3:
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
        elif len(parts) == 2:
            return int(parts[0]) * 60 + float(parts[1])
        else:
            return None
    except (ValueError, IndexError):
        return None


def parse_name_for_dnf(name: str) -> tuple[str, bool]:
    """
    Check if name contains DNF marker and extract clean name.

    Returns: (clean_name, is_dnf)
    """
    name = name.strip()

    # Check for "DNF Name" pattern
    if name.upper().startswith("DNF "):
        return name[4:].strip(), True

    # Check for "Name DNF" pattern
    if name.upper().endswith(" DNF"):
        return name[:-4].strip(), True

    return name, False


def detect_format(header: list[str]) -> str:
    """Detect which timing provider format this file uses."""
    header_lower = [h.lower() for h in header]
    if 'firstname' in header_lower and 'lastname' in header_lower:
        return 'steelman'  # Steelman/Allerthorpe format
    return 'timingupnorth'  # Default format


def parse_steelman_format(filepath: Path, race_meta: dict) -> dict:
    """Parse Steelman/Allerthorpe timing format."""
    results = []
    parse_errors = []
    dnf_count = 0
    dns_count = 0

    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    if not lines:
        return {"race": race_meta, "results": [], "parse_stats": {"error": "Empty file"}}

    header = lines[0].strip().split('\t')
    col_map = {name.strip().lower(): i for i, name in enumerate(header)}

    for line_num, line in enumerate(lines[1:], start=2):
        if not line.strip():
            continue

        parts = line.split('\t')

        try:
            # Get name from firstname + lastname
            firstname = parts[col_map['firstname']].strip() if 'firstname' in col_map and col_map['firstname'] < len(parts) else ""
            lastname = parts[col_map['lastname']].strip() if 'lastname' in col_map and col_map['lastname'] < len(parts) else ""
            name = f"{firstname} {lastname}".strip()

            if not name:
                continue

            # Get finish time/status
            finish_str = parts[col_map['finish']].strip() if 'finish' in col_map and col_map['finish'] < len(parts) else ""

            # Also check Overall column for DNS/DNF (sometimes appears there instead)
            overall_str = parts[col_map['overall']].strip() if 'overall' in col_map and col_map['overall'] < len(parts) else ""

            # Check for DNF/DNS in finish column OR overall column
            if finish_str.upper() == "DNF" or overall_str.upper() == "DNF":
                status = "dnf"
                finish_time_seconds = None
                overall_position = None
                dnf_count += 1
            elif finish_str.upper() == "DNS" or overall_str.upper() == "DNS":
                status = "dns"
                finish_time_seconds = None
                overall_position = None
                dns_count += 1
            elif not finish_str and not overall_str:
                # Both empty - treat as DNS
                status = "dns"
                finish_time_seconds = None
                overall_position = None
                dns_count += 1
            elif not finish_str:
                # Finish empty but Overall has value - unknown state, treat as dnf
                status = "dnf"
                finish_time_seconds = None
                overall_position = None
                dnf_count += 1
            else:
                status = "finished"
                finish_time_seconds = time_str_to_seconds(finish_str)
                pos_str = parts[col_map['overall']].strip() if 'overall' in col_map and col_map['overall'] < len(parts) else ""
                try:
                    overall_position = int(pos_str) if pos_str else None
                except ValueError:
                    overall_position = None

            # Get bib/race number
            race_no = parts[col_map['bib']].strip() if 'bib' in col_map and col_map['bib'] < len(parts) else ""

            # Get category
            category = parts[col_map['category']].strip() if 'category' in col_map and col_map['category'] < len(parts) else ""

            # Get gender from Sex column (O=male, F=female)
            # Note: Sex appears twice in header (position 5 = M/F, position 14 = gender position)
            # Find the first occurrence of 'sex' in header
            sex_col = None
            for i, h in enumerate(header):
                if h.strip().lower() == 'sex':
                    sex_col = i
                    break
            sex_val = parts[sex_col].strip() if sex_col is not None and sex_col < len(parts) else ""
            if sex_val.upper() == 'F':
                gender = "Female"
            elif sex_val.upper() == 'O':
                gender = "Male"
            else:
                gender = ""

            # Get club
            club = parts[col_map['club']].strip() if 'club' in col_map and col_map['club'] < len(parts) else ""
            if club == "N/A":
                club = ""

            # Category position from 'cat' column
            cat_pos = None
            if 'cat' in col_map and col_map['cat'] < len(parts):
                try:
                    cat_pos = int(parts[col_map['cat']].strip())
                except ValueError:
                    pass

            # Gender position - not directly available, but could be in second 'sex' column
            gen_pos = None

            # Parse splits (swim, t1, bike, t2, run)
            splits = {}
            if status == "finished":
                for split_name in ['swim', 't1', 'bike', 't2', 'run']:
                    if split_name in col_map and col_map[split_name] < len(parts):
                        split_time = time_str_to_seconds(parts[col_map[split_name]])
                        if split_time and split_time > 0:
                            splits[split_name] = split_time

            result = {
                "name": name,
                "race_no": race_no,
                "finish_time_str": finish_str if status == "finished" else "",
                "finish_time_seconds": finish_time_seconds,
                "overall_position": overall_position,
                "gender_position": gen_pos,
                "category": category,
                "category_position": cat_pos,
                "gender": gender,
                "club": club,
                "status": status,
                "splits": splits if splits else None
            }

            results.append(result)

        except Exception as e:
            parse_errors.append({"line": line_num, "error": str(e), "content": line[:100]})

    # Sort by position (finishers first, then DNFs, then DNS)
    status_order = {"finished": 0, "dnf": 1, "qry": 2, "dq": 3, "dns": 4}
    results.sort(key=lambda r: (status_order.get(r['status'], 5), r['overall_position'] or 9999))

    parse_stats = {
        "total_rows": len(lines) - 1,
        "parsed": len(results),
        "finishers": len([r for r in results if r['status'] == 'finished']),
        "dnf": dnf_count,
        "dns": dns_count,
        "errors": len(parse_errors),
        "error_details": parse_errors[:5] if parse_errors else []
    }

    return {
        "race": race_meta,
        "results": results,
        "parse_stats": parse_stats
    }


def parse_bronze_file(filepath: Path) -> dict:
    """
    Parse a bronze TSV file into structured data.

    Returns dict with:
    - race: race metadata
    - results: list of result records
    - parse_stats: parsing statistics
    """
    filename = filepath.stem

    # Get race metadata
    if filename in RACE_METADATA:
        race_meta = RACE_METADATA[filename]
    else:
        # Try to infer from filename
        parts = filename.split("_")
        race_meta = {
            "name": filename,
            "date": None,
            "discipline": parts[2] if len(parts) > 2 else "unknown",
            "distance": parts[3] if len(parts) > 3 else "unknown",
            "venue": parts[0] if parts else "unknown"
        }

    # Read file and detect format
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    if not lines:
        return {"race": race_meta, "results": [], "parse_stats": {"error": "Empty file"}}

    header = lines[0].strip().split('\t')
    file_format = detect_format(header)

    # Use appropriate parser
    if file_format == 'steelman':
        return parse_steelman_format(filepath, race_meta)

    # Continue with timingupnorth format parsing
    results = []
    parse_errors = []
    dnf_count = 0

    col_map = {name.strip().lower(): i for i, name in enumerate(header)}

    # Gender can come from 'gender' column or 'second cat' (OPEN=male, FEMALE=female)
    required_cols = ['pos', 'name', 'time']
    missing = [c for c in required_cols if c not in col_map]
    if missing:
        return {"race": race_meta, "results": [],
                "parse_stats": {"error": f"Missing columns: {missing}"}}

    # Parse data rows
    for line_num, line in enumerate(lines[1:], start=2):
        if not line.strip():
            continue

        parts = line.split('\t')

        try:
            # Check for DNF/QRY/DQ - in these rows, columns are shifted:
            # Normal: [Fav], Pos, Race No, Name, Time, Category, ...
            # DNF:    [Fav], Race No, "DNF Name", "", Category, ...
            # QRY:    [Fav], Race No, "QRY Name", "", Category, ...
            # DQ:     [Fav], Race No, "DQ Name", "", Category, ...

            race_no_col = parts[col_map['race no']].strip() if 'race no' in col_map and col_map['race no'] < len(parts) else ""
            special_status = None  # Will be "dnf", "qry", or "dq" if detected

            if race_no_col.upper().startswith("DNF"):
                # DNF row with shifted columns - handles both "DNF Name" and "DNFName"
                special_status = "dnf"
                # Remove "DNF" prefix (with or without space)
                name = race_no_col[3:].lstrip().strip() if race_no_col[3:4] == " " else race_no_col[3:].strip()
                pos_str = ""
                race_no = parts[col_map['pos']].strip() if col_map['pos'] < len(parts) else ""
                time_str = ""
            elif race_no_col.upper().startswith("QRY"):
                # QRY (query/incomplete) row with shifted columns
                special_status = "qry"
                name = race_no_col[3:].lstrip().strip() if race_no_col[3:4] == " " else race_no_col[3:].strip()
                pos_str = ""
                race_no = parts[col_map['pos']].strip() if col_map['pos'] < len(parts) else ""
                time_str = ""
            elif race_no_col.upper().startswith("DQ"):
                # DQ (disqualified) row with shifted columns
                special_status = "dq"
                name = race_no_col[2:].lstrip().strip() if race_no_col[2:3] == " " else race_no_col[2:].strip()
                pos_str = ""
                race_no = parts[col_map['pos']].strip() if col_map['pos'] < len(parts) else ""
                time_str = ""
            else:
                # Normal row
                pos_str = parts[col_map['pos']].strip() if col_map['pos'] < len(parts) else ""
                name_raw = parts[col_map['name']].strip() if col_map['name'] < len(parts) else ""
                name, is_dnf = parse_name_for_dnf(name_raw)
                if is_dnf:
                    special_status = "dnf"
                race_no = race_no_col
                time_str = parts[col_map['time']].strip() if col_map['time'] < len(parts) else ""

            if not name:
                continue

            # For DNF/QRY rows, columns are shifted so skip reading other fields
            # (they'd be reading from wrong columns)
            if special_status:
                category = ""
                gender = ""
                club = ""
                cat_pos = None
                gen_pos = None
            else:
                # Get other fields for normal rows
                category = parts[col_map['category']].strip() if 'category' in col_map and col_map['category'] < len(parts) else ""

                # Gender can come from 'gender' column or be inferred from 'second cat'
                gender = ""
                if 'gender' in col_map and col_map['gender'] < len(parts):
                    gender = parts[col_map['gender']].strip()
                elif 'second cat' in col_map and col_map['second cat'] < len(parts):
                    # Infer gender from second category (OPEN = male, FEMALE = female)
                    second_cat = parts[col_map['second cat']].strip().upper()
                    if second_cat == "FEMALE":
                        gender = "Female"
                    elif second_cat == "OPEN":
                        gender = "Male"

                # Get optional fields
                club = ""
                if 'club' in col_map and col_map['club'] < len(parts):
                    club = parts[col_map['club']].strip()

                cat_pos = None
                if 'cat pos' in col_map and col_map['cat pos'] < len(parts):
                    try:
                        cat_pos = int(parts[col_map['cat pos']].strip())
                    except ValueError:
                        pass

                gen_pos = None
                if 'gen pos' in col_map and col_map['gen pos'] < len(parts):
                    try:
                        gen_pos = int(parts[col_map['gen pos']].strip())
                    except ValueError:
                        pass

            # Determine status
            if special_status:
                status = special_status  # "dnf" or "qry"
                finish_time_seconds = None
                overall_position = None
                dnf_count += 1
            elif not time_str:
                status = "dnf"
                finish_time_seconds = None
                overall_position = None
                dnf_count += 1
            else:
                status = "finished"
                finish_time_seconds = time_str_to_seconds(time_str)
                try:
                    overall_position = int(pos_str) if pos_str else None
                except ValueError:
                    overall_position = None

            # Parse split times if available (skip for DNF/QRY rows - columns are shifted)
            splits = {}
            if not special_status:
                for split_name in ['run 1', 't1', 'cycle', 'bike', 't2', 'run 2', 'run', 'swim']:
                    if split_name in col_map and col_map[split_name] < len(parts):
                        split_time = time_str_to_seconds(parts[col_map[split_name]])
                        if split_time:
                            splits[split_name.replace(' ', '_')] = split_time

            # Create result record
            result = {
                "name": name,
                "race_no": race_no,
                "finish_time_str": time_str,
                "finish_time_seconds": finish_time_seconds,
                "overall_position": overall_position,
                "gender_position": gen_pos,
                "category": category,
                "category_position": cat_pos,
                "gender": gender,
                "club": club,
                "status": status,
                "splits": splits if splits else None
            }

            results.append(result)

        except Exception as e:
            parse_errors.append({"line": line_num, "error": str(e), "content": line[:100]})

    # Sort by position (finishers first, then DNFs)
    results.sort(key=lambda r: (r['status'] != 'finished', r['overall_position'] or 9999))

    parse_stats = {
        "total_rows": len(lines) - 1,
        "parsed": len(results),
        "finishers": len([r for r in results if r['status'] == 'finished']),
        "dnf": dnf_count,
        "errors": len(parse_errors),
        "error_details": parse_errors[:5] if parse_errors else []
    }

    return {
        "race": race_meta,
        "results": results,
        "parse_stats": parse_stats
    }


def process_all_bronze():
    """Process all bronze files and write to silver."""

    base_path = Path(__file__).parent / "data"
    bronze_path = base_path / "bronze"
    silver_path = base_path / "silver"

    silver_path.mkdir(exist_ok=True)

    processed = []

    for tsv_file in bronze_path.glob("*.tsv"):
        print(f"\nProcessing: {tsv_file.name}")

        result = parse_bronze_file(tsv_file)

        # Write to silver
        silver_file = silver_path / f"{tsv_file.stem}.json"
        with open(silver_file, 'w') as f:
            json.dump(result, f, indent=2)

        stats = result['parse_stats']
        print(f"  Parsed: {stats['parsed']} results "
              f"({stats['finishers']} finishers, {stats['dnf']} DNF)")

        if stats['errors'] > 0:
            print(f"  Errors: {stats['errors']}")
            for err in stats['error_details']:
                print(f"    Line {err['line']}: {err['error']}")

        processed.append({
            "file": tsv_file.name,
            "output": silver_file.name,
            "stats": stats
        })

    return processed


def main():
    print("="*60)
    print("BRONZE → SILVER PROCESSING")
    print("="*60)

    results = process_all_bronze()

    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)

    total_results = sum(r['stats']['parsed'] for r in results)
    total_finishers = sum(r['stats']['finishers'] for r in results)
    total_dnf = sum(r['stats']['dnf'] for r in results)

    print(f"\nFiles processed: {len(results)}")
    print(f"Total results: {total_results}")
    print(f"Total finishers: {total_finishers}")
    print(f"Total DNF: {total_dnf}")


if __name__ == "__main__":
    main()
