#!/usr/bin/env python3
"""
Timetable Filter Script
Filters `timetable.json` by course tag and available free slots.
"""

import argparse
import json
import os
import re
import sys
from typing import Dict, List, Set, Tuple

# Day normalization mapping
DAY_MAP = {
    'M': 'M', 'MON': 'M', 'MONDAY': 'M',
    'T': 'T', 'TUE': 'T', 'TUESDAY': 'T',
    'W': 'W', 'WED': 'W', 'WEDNESDAY': 'W',
    'TH': 'Th', 'THU': 'Th', 'THURSDAY': 'Th',
    'F': 'F', 'FRI': 'F', 'FRIDAY': 'F',
    'S': 'S', 'SAT': 'S', 'SATURDAY': 'S',
    'SU': 'Su', 'SUN': 'Su', 'SUNDAY': 'Su'
}

def parse_slots_input(slots_str: str) -> Set[Tuple[str, int]]:
    """
    Parses a string of free slots into a set of (Day, Hour) tuples.
    Supports formats like:
      - "M1 M2 M3 W1 W2"
      - "M1-5, T2-4, W1-3, Th1, F2-3"
      - "M1, M2, W3, Th5"
    """
    free_slots = set()
    if not slots_str:
        return free_slots
    
    # Split by spaces or commas
    tokens = re.split(r'[\s,]+', slots_str.strip())
    
    for token in tokens:
        if not token:
            continue
        # Match day prefix and hour/range e.g. Th1-5, M3, T1-3
        match = re.match(r'^([A-Za-z]+)(\d+)(?:-(\d+))?$', token)
        if match:
            day_raw, h_start, h_end = match.groups()
            day_key = DAY_MAP.get(day_raw.upper(), day_raw)
            start_h = int(h_start)
            end_h = int(h_end) if h_end else start_h
            for h in range(start_h, end_h + 1):
                free_slots.add((day_key, h))
        else:
            print(f"⚠️  Warning: Skipping unrecognized slot token '{token}'", file=sys.stderr)
            
    return free_slots

def get_section_slots(section_data: dict) -> Set[Tuple[str, int]]:
    """Extracts all (Day, Hour) tuples required by a section's schedule."""
    slots = set()
    schedules = section_data.get('schedule', [])
    for item in schedules:
        days = item.get('days', [])
        hours = item.get('hours', [])
        for day in days:
            for hour in hours:
                slots.add((day, hour))
    return slots

def filter_timetable(
    timetable_data: dict,
    tag: str = "",
    free_slots: Set[Tuple[str, int]] = None,
    allow_empty_schedule: bool = False
) -> dict:
    """
    Filters timetable courses by tag prefix and validates that:
    1. Every section included has ALL its classes within free_slots.
    2. Every section type (L, P, T) required by the course has AT LEAST ONE valid section.
    """
    if free_slots is None:
        free_slots = set()
        
    tag_clean = tag.strip().upper() if tag else ""
    courses = timetable_data.get("courses", {})
    filtered_courses = {}
    
    for course_code, course_info in courses.items():
        # Tag check: course_code must start with tag if tag is specified
        if tag_clean and not course_code.upper().startswith(tag_clean):
            continue
        
        sections = course_info.get("sections", {})
        if not sections:
            continue

        # Identify all required section types for this course (e.g. {'L', 'P'}, {'L', 'T'})
        required_types = {sec_name[0].upper() for sec_name in sections.keys()}
        
        valid_sections = {}
        valid_types = set()
        
        for sec_name, sec_info in sections.items():
            sec_type = sec_name[0].upper()
            sec_slots = get_section_slots(sec_info)
            
            # Handle unscheduled sections (e.g., project/thesis)
            if not sec_slots:
                if allow_empty_schedule:
                    valid_sections[sec_name] = sec_info
                    valid_types.add(sec_type)
                continue
            
            # Check if all slots required by this section fit into available free_slots
            if sec_slots.issubset(free_slots):
                valid_sections[sec_name] = sec_info
                valid_types.add(sec_type)
                
        # Course is valid ONLY IF every required section type has at least one valid section
        if required_types.issubset(valid_types):
            course_copy = dict(course_info)
            course_copy["sections"] = valid_sections
            filtered_courses[course_code] = course_copy
            
    result = dict(timetable_data)
    result["courses"] = filtered_courses
    return result

def print_summary(filtered_data: dict, free_slots: Set[Tuple[str, int]]):
    """Prints a friendly terminal output of the filtered courses and sections."""
    courses = filtered_data.get("courses", {})
    print("\n" + "=" * 65)
    print(f"  FILTER RESULTS: {len(courses)} Subject(s) Available")
    print("=" * 65)
    
    if not courses:
        print("❌ No subjects matched your tag and free slot criteria.")
        print("   Try expanding your free slots or using a broader tag.\n")
        return

    for code, info in courses.items():
        title = info.get("course_name", "N/A")
        units = info.get("units", 0)
        sections = info.get("sections", {})
        print(f"\n📌 \033[1m{code}\033[0m - {title} ({units} Units)")
        
        for sec_name, sec_info in sections.items():
            instructors = ", ".join(sec_info.get("instructor", []))
            schedules = sec_info.get("schedule", [])
            sched_strs = []
            for s in schedules:
                days = "".join(s.get("days", []))
                hours = ",".join(str(h) for h in s.get("hours", []))
                room = s.get("room", "")
                sched_strs.append(f"{days} {hours} [{room}]")
            sched_formatted = " | ".join(sched_strs) if sched_strs else "No fixed schedule"
            
            print(f"   └─ \033[36mSection {sec_name}\033[0m: {sched_formatted}")
            if instructors:
                print(f"      Instructor: {instructors}")
    print("\n" + "=" * 65 + "\n")

def main():
    parser = argparse.ArgumentParser(description="Filter timetable.json by tag and free slots.")
    parser.add_argument("--file", "-f", default="timetable.json", help="Path to timetable.json file")
    parser.add_argument("--tag", "-t", default="", help="Course tag prefix (e.g. CS, BIO, MATH, BITS)")
    parser.add_argument("--slots", "-s", default="", help="Free slots string e.g. 'M1-3, T2-4, W1, Th5, F7-8'")
    parser.add_argument("--out", "-o", default="filtered_timetable.json", help="Output JSON file path")
    parser.add_argument("--include-unscheduled", action="store_true", help="Include sections with no scheduled hours")
    
    args = parser.parse_args()

    # If running interactively without arguments
    tag = args.tag
    slots_str = args.slots
    
    if not sys.argv[1:]:
        print("--- Timetable Filter (Interactive Mode) ---")
        tag = input("Enter course tag prefix (e.g. CS, BIO, AN) [Leave empty for all]: ").strip()
        slots_str = input("Enter available free slots (e.g. M1-3, T2-4, W1-2, Th5, F7-8): ").strip()

    # Load timetable.json
    file_path = args.file
    if not os.path.exists(file_path):
        print(f"Error: File '{file_path}' not found.", file=sys.stderr)
        sys.exit(1)

    with open(file_path, "r", encoding="utf-8") as f:
        timetable_data = json.load(f)

    # Parse slots
    free_slots = parse_slots_input(slots_str)
    print(f"✓ Parsed {len(free_slots)} free slot hour(s): {sorted(list(free_slots))}")

    # Filter
    filtered_result = filter_timetable(
        timetable_data,
        tag=tag,
        free_slots=free_slots,
        allow_empty_schedule=args.include_unscheduled
    )

    # Display results
    print_summary(filtered_result, free_slots)

    # Save output to JSON
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(filtered_result, f, indent=4)
    print(f"💾 Saved filtered timetable to '{args.out}'")

if __name__ == "__main__":
    main()
