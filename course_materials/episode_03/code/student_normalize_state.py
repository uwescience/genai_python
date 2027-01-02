"""Check a student's ``normalize_state`` (TODO 1 and TODO 2 of
src/clean_survey.py) against the test cases in todo_test_cases.csv.

Usage:
    python course_materials/episode_03/code/student_normalize_state.py \
        [<input_csv>] [<output_csv>]

This script follows the structure of src/clean_survey.py, but it calls only
``normalize_state``, applying it directly to the state column.
``<input_csv>`` defaults to todo_test_cases.csv and ``<output_csv>`` defaults
to result.csv, both in the same folder as this script. The script keeps the
test cases for TODOs 0, 1, and 2 (the cases that depend only on
``normalize_state``), prints the original, updated, and expected state for
each case, reports how many cases are correct for each TODO, and writes the
same table to ``<output_csv>``.

NOTE: ``normalize_state`` below is a student's attempt at TODO 1 and TODO 2,
copied from src/clean_survey.py. It is meant for the AI code review exercise,
so it is left as written.
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

import pandas as pd  # type: ignore

CODE_DIR = Path(__file__).resolve().parent
DEFAULT_INPUT_CSV = CODE_DIR / "todo_test_cases.csv"
DEFAULT_OUTPUT_CSV = CODE_DIR / "result.csv"

CASE_ID_COL = "case_id"
TODO_COL = "todo"
STATE_COL = "q23_state"
ORIG_STATE_COL = "original_state"
UPDATED_STATE_COL = "updated_state"
EXPECTED_STATE_COL = "expected_state"
IS_CORRECTED_COL = "Correct?"

STATE_TODOS = ["0", "1", "2"]  # test cases that depend only on normalize_state

STATE_NAMES = {
    "ALABAMA": "AL", "ALASKA": "AK", "ARIZONA": "AZ", "ARKANSAS": "AR",
    "CALIFORNIA": "CA", "COLORADO": "CO", "CONNECTICUT": "CT",
    "DELAWARE": "DE", "DISTRICT OF COLUMBIA": "DC", "FLORIDA": "FL",
    "GEORGIA": "GA", "HAWAII": "HI", "IDAHO": "ID", "ILLINOIS": "IL",
    "INDIANA": "IN", "IOWA": "IA", "KANSAS": "KS", "KENTUCKY": "KY",
    "LOUISIANA": "LA", "MAINE": "ME", "MARYLAND": "MD",
    "MASSACHUSETTS": "MA", "MICHIGAN": "MI", "MINNESOTA": "MN",
    "MISSISSIPPI": "MS", "MISSOURI": "MO", "MONTANA": "MT",
    "NEBRASKA": "NE", "NEVADA": "NV", "NEW HAMPSHIRE": "NH",
    "NEW JERSEY": "NJ", "NEW MEXICO": "NM", "NEW YORK": "NY",
    "NORTH CAROLINA": "NC", "NORTH DAKOTA": "ND", "OHIO": "OH",
    "OKLAHOMA": "OK", "OREGON": "OR", "PENNSYLVANIA": "PA",
    "RHODE ISLAND": "RI", "SOUTH CAROLINA": "SC", "SOUTH DAKOTA": "SD",
    "TENNESSEE": "TN", "TEXAS": "TX", "UTAH": "UT", "VERMONT": "VT",
    "VIRGINIA": "VA", "WASHINGTON": "WA", "WEST VIRGINIA": "WV",
    "WISCONSIN": "WI", "WYOMING": "WY",
}
STATE_CODES = set(STATE_NAMES.values())


def clean_text(value: object) -> str:
    """Return ``value`` as a string with surrounding whitespace removed.
    Missing values (NaN or None) become the empty string.

    Arguments:
        ``value``: any value, typically a string read from a CSV cell.
    Returns:
        ``value`` converted to a string with leading and trailing whitespace
        removed, or the empty string if ``value`` is missing.
    """
    if value is None:
        return ""
    return str(value).strip()


def normalize_state(state: str) -> str:
    """Return the two-letter USPS code for ``state``. For example, return "WA" for "Washington".

    Arguments:
        ``state``: a string containing a two-letter code or a full state name.
    Returns:
        The two-letter USPS code for the state, or the input unchanged if it is not recognized.

    Accepts a two-letter code or a full state name, in any letter case
    (e.g., "tx", "Oregon"). Returns the empty string for an empty input.
    Returns the input unchanged if it is not recognized.
    """
    state = clean_text(state)
    if state == "":
        return ""
    key = state.upper()
    if key in STATE_CODES:
        return key
    # TODO: 1. Substitute abbreviation for full state namees:
    if key in STATE_NAMES:
        return STATE_NAMES[key]
    abbreviations = {"Calif.": "CA",
                        "Mass.": "MA", "Penn.": "PA"}
    if key in abbreviations:
        return abbreviations[key]
    # TODO: 2. Handle common abbreviations that are not USPS codes
    #       (e.g., "Calif.", "Mass.", "Penn.").
    return state


def main(argv: Optional[list[str]] = None) -> int:
    """Run ``normalize_state`` on the state test cases and report the results.

    Arguments:
        ``argv``: the command-line arguments (optional input and output CSV
            paths; both default to files in this script's folder). If None,
            the arguments are read from ``sys.argv``.
    Returns:
        The process exit status (0 for success).
    """
    parser = argparse.ArgumentParser(
        description="Check normalize_state against the TODO 1 and 2 test cases.")
    parser.add_argument("input_csv", nargs="?", default=str(DEFAULT_INPUT_CSV),
                        help="path of the test cases CSV (default: todo_test_cases.csv "
                        "in this script's folder)")
    parser.add_argument("output_csv", nargs="?", default=str(DEFAULT_OUTPUT_CSV),
                        help="path of the results CSV (default: result.csv in this "
                        "script's folder)")
    args = parser.parse_args(argv)

    # Read every column as text so values are compared exactly as written.
    df = pd.read_csv(args.input_csv, dtype=str, keep_default_na=False)
    df = df[df[TODO_COL].isin(STATE_TODOS)].reset_index(drop=True)

    result_df = pd.DataFrame({
        CASE_ID_COL: df[CASE_ID_COL],
        TODO_COL: df[TODO_COL],
        ORIG_STATE_COL: df[STATE_COL],
        UPDATED_STATE_COL: df[STATE_COL].map(normalize_state),
        EXPECTED_STATE_COL: df[EXPECTED_STATE_COL],
    })
    result_df[IS_CORRECTED_COL] = result_df[UPDATED_STATE_COL] == result_df[EXPECTED_STATE_COL]

    print(result_df.to_string(index=False))
    print()
    for todo, group in result_df.groupby(TODO_COL):
        print(f"TODO {todo}: {group[IS_CORRECTED_COL].sum()}/{len(group)} correct")
    result_df.to_csv(args.output_csv, index=False)
    print(f"Wrote {args.output_csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
