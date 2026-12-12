"""
sorter.py
Input validation, score standardization, and step-recording Merge Sort
for the Scholarship Shortlist visualizer (CISC 121).
"""

import math

# Scoring bounds and weights (must sum to 1.0)
MAX_GPA = 4.3
VOLUNTEER_CAP = 150.0
MAX_ESSAY = 100.0

WEIGHT_GPA = 0.40
WEIGHT_ESSAY = 0.35
WEIGHT_VOLUNTEER = 0.25


def _to_valid_number(value):
    """Return value as a finite float, or None if it is invalid (e.g., text, bool, NaN)."""
    if isinstance(value, bool) or value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number):
        return None
    return number


def validate_and_score(raw_applicants, top_n):
    """
    Check all preconditions and calculate each applicant's final score (0-100).

    Returns:
        (scored_applicants, top_n_int, error_message)
        If any check fails, the first two values are None and error_message explains why.
    """
    # Precondition 4: at least one applicant
    if not raw_applicants:
        return None, None, "Please enter at least one applicant."

    # Precondition 1: Top N must be a whole number from 1 to the total number of applicants
    top_n_num = _to_valid_number(top_n)
    if top_n_num is None or not top_n_num.is_integer():
        return None, None, "Top N must be a whole number."

    top_n_int = int(top_n_num)
    if top_n_int < 1 or top_n_int > len(raw_applicants):
        return None, None, f"Top N must be between 1 and {len(raw_applicants)}."

    scored = []
    for row_num, row in enumerate(raw_applicants, start=1):
        # Precondition 2: every student must have a non-empty name
        raw_name = row.get("name")
        if raw_name is None:
            return None, None, f"Row {row_num}: Student name cannot be empty."
        name = str(raw_name).strip()
        if name == "":
            return None, None, f"Row {row_num}: Student name cannot be empty."

        # Precondition 3: numeric fields must be valid numbers within bounds
        gpa = _to_valid_number(row.get("gpa"))
        volunteer_hours = _to_valid_number(row.get("volunteer_hours"))
        essay_score = _to_valid_number(row.get("essay_score"))

        if gpa is None or volunteer_hours is None or essay_score is None:
            return (
                None,
                None,
                f"Row {row_num} ({name}): GPA, volunteer hours, and essay score must all be numbers.",
            )

        if not (0.0 <= gpa <= MAX_GPA):
            return None, None, f"Row {row_num} ({name}): GPA must be between 0.0 and {MAX_GPA}."
        if volunteer_hours < 0.0:
            return None, None, f"Row {row_num} ({name}): Volunteer hours cannot be negative."
        if not (0.0 <= essay_score <= MAX_ESSAY):
            return None, None, f"Row {row_num} ({name}): Essay score must be between 0 and 100."

        # Standardize all three metrics to a 0-100 scale
        gpa_score = (gpa / MAX_GPA) * 100.0
        volunteer_score = (min(volunteer_hours, VOLUNTEER_CAP) / VOLUNTEER_CAP) * 100.0

        final_score = round(
            (WEIGHT_GPA * gpa_score)
            + (WEIGHT_ESSAY * essay_score)
            + (WEIGHT_VOLUNTEER * volunteer_score),
            2,
        )

        scored.append({
            "name": name,
            "gpa": gpa,
            "volunteer_hours": volunteer_hours,
            "essay_score": essay_score,
            "final_score": final_score,
        })

    return scored, top_n_int, None


def merge_sort_with_steps(applicants):
    """
    Sort applicants from highest to lowest final_score using Merge Sort.
    Records a snapshot dictionary at every split, comparison, and merge
    so the Gradio UI can replay the sort step by step.
    """
    # Copy the list so the original input is not modified
    arr = list(applicants)
    steps = []

    steps.append({
        "phase": "start",
        "array": list(arr),
        "left_range": None,
        "right_range": None,
        "compare_indices": [],
        "merged_range": None,
        "message": f"Starting Merge Sort on {len(arr)} applicant(s).",
    })

    # Base case for a 0- or 1-element list
    if len(arr) <= 1:
        steps.append({
            "phase": "done",
            "array": list(arr),
            "left_range": None,
            "right_range": None,
            "compare_indices": [],
            "merged_range": (0, len(arr) - 1) if arr else None,
            "message": "Only 1 applicant entered — the list is already sorted.",
        })
        return arr, steps

    def _merge(left, mid, right):
        # Copy the two sorted halves before merging them back together
        left_half = arr[left : mid + 1]
        right_half = arr[mid + 1 : right + 1]

        merged = []
        i = 0  # index for left_half
        j = 0  # index for right_half

        while i < len(left_half) and j < len(right_half):
            # Reconstruct the full list view so every card appears exactly once
            frame = (
                arr[:left]
                + merged
                + left_half[i:]
                + right_half[j:]
                + arr[right + 1 :]
            )

            # Calculate dynamic ranges so colours stay accurate as items move into merged
            merged_count = len(merged)
            rem_left = len(left_half) - i
            rem_right = len(right_half) - j

            cur_merged_range = (left, left + merged_count - 1) if merged_count > 0 else None
            left_start = left + merged_count
            cur_left_range = (left_start, left_start + rem_left - 1)
            right_start = left_start + rem_left
            cur_right_range = (right_start, right_start + rem_right - 1)

            left_app = left_half[i]
            right_app = right_half[j]

            # Keep the left applicant first on ties so original relative order is preserved (stability)
            if left_app["final_score"] > right_app["final_score"]:
                caption = (
                    f"Comparing {left_app['name']} ({left_app['final_score']}) vs "
                    f"{right_app['name']} ({right_app['final_score']}) — "
                    f"{left_app['name']} is higher and stays ahead."
                )
                pick_left = True
            elif left_app["final_score"] == right_app["final_score"]:
                caption = (
                    f"Comparing {left_app['name']} ({left_app['final_score']}) vs "
                    f"{right_app['name']} ({right_app['final_score']}) — "
                    f"tie! Keeping {left_app['name']} ahead to preserve original order."
                )
                pick_left = True
            else:
                caption = (
                    f"Comparing {left_app['name']} ({left_app['final_score']}) vs "
                    f"{right_app['name']} ({right_app['final_score']}) — "
                    f"{right_app['name']} is higher and moves ahead."
                )
                pick_left = False

            steps.append({
                "phase": "compare",
                "array": frame,
                "left_range": cur_left_range,
                "right_range": cur_right_range,
                "compare_indices": [left_start, right_start],
                "merged_range": cur_merged_range,
                "message": caption,
            })

            if pick_left:
                merged.append(left_app)
                i += 1
            else:
                merged.append(right_app)
                j += 1

        # Add any leftover applicants from whichever half still has items
        while i < len(left_half):
            merged.append(left_half[i])
            i += 1
        while j < len(right_half):
            merged.append(right_half[j])
            j += 1

        # Write the merged, sorted section back into the main list
        arr[left : right + 1] = merged

        steps.append({
            "phase": "merged",
            "array": list(arr),
            "left_range": None,
            "right_range": None,
            "compare_indices": [],
            "merged_range": (left, right),
            "message": f"Merged positions {left + 1} to {right + 1} from highest to lowest.",
        })

    def _merge_sort(left, right):
        # A sublist of size 1 is already sorted
        if left >= right:
            return

        mid = (left + right) // 2

        steps.append({
            "phase": "split",
            "array": list(arr),
            "left_range": (left, mid),
            "right_range": (mid + 1, right),
            "compare_indices": [],
            "merged_range": None,
            "message": (
                f"Splitting positions {left + 1}–{right + 1} into "
                f"Left ({left + 1}–{mid + 1}) and Right ({mid + 2}–{right + 1})."
            ),
        })

        # Recursively split/sort both halves, then merge them
        _merge_sort(left, mid)
        _merge_sort(mid + 1, right)
        _merge(left, mid, right)

    _merge_sort(0, len(arr) - 1)

    steps.append({
        "phase": "done",
        "array": list(arr),
        "left_range": None,
        "right_range": None,
        "compare_indices": [],
        "merged_range": (0, len(arr) - 1),
        "message": "Sorting complete! All applicants are ranked from highest to lowest.",
    })

    return arr, steps


if __name__ == "__main__":
    # Quick local check: includes an exact tie (Maya & Noah) and volunteer cap (Aria = 200h)
    sample = [
        {"name": "Maya", "gpa": 3.8, "volunteer_hours": 75, "essay_score": 84},
        {"name": "Liam", "gpa": 4.3, "volunteer_hours": 150, "essay_score": 90},
        {"name": "Noah", "gpa": 3.8, "volunteer_hours": 75, "essay_score": 84},
        {"name": "Aria", "gpa": 4.0, "volunteer_hours": 200, "essay_score": 88},
    ]

    scored, top_n, err = validate_and_score(sample, top_n=2)
    assert err is None, err

    ranked, history = merge_sort_with_steps(scored)
    print(f"Total steps recorded: {len(history)}")
    print(f"\nTop {top_n} Shortlist:")
    for rank, app in enumerate(ranked[:top_n], start=1):
        print(f"  #{rank} {app['name']} — {app['final_score']}")

    print("\nFull Ranking:")
    for rank, app in enumerate(ranked, start=1):
        print(f"  #{rank} {app['name']} — {app['final_score']}")

    # Quick validation check: Top N larger than applicant count
    _, _, bad_n_err = validate_and_score(sample, top_n=5)
    print(f"\nExpected error check (Top N = 5): {bad_n_err}")