"""Cleanse the location fields (city, state, ZIP code) of Wonder Chocolates
survey responses.

Usage:
    python src/cleanse_survey.py <input_csv> <output_csv>

The input CSV must have the columns ``q22_city``, ``q23_state``, and
``q24_zip`` (see data/customer_survey_responses.csv). The output CSV has the
same columns with cleansed values, plus a ``location_issues`` column that
lists any problems that could not be fixed automatically.

NOTE: This is a PARTIAL implementation for the course exercise. Functions
marked ``TODO`` are stubs that return their input unchanged. Complete them
so that the program fixes all of the problems in the sample data.
"""

import argparse
import sys

import pandas as pd  # type: ignore

CITY_COL = "q22_city"
STATE_COL = "q23_state"
ZIP_COL = "q24_zip"
ISSUES_COL = "location_issues"
ORIG_STATE_COL = "original_state"
UPDATED_STATE_COL = "updated_state"
EXPECTED_STATE_COL = "expected_state"
IS_CORRECTED_COL = "Correct?"

IS_DEBUG_STATE_COL = True  # set to True for output specific for debugging state name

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


def clean_text(value):
    """Return ``value`` as a string with surrounding whitespace removed.

    Missing values (NaN or None) become the empty string.
    """
    if value is None or pd.isna(value):
        return ""
    return str(value).strip()


def normalize_state(state):
    """Return the two-letter USPS code for ``state``.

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


def normalize_city(city):
    """Return ``city`` in title case (e.g., "austin" -> "Austin").

    Returns the empty string for an empty input.
    """
    city = clean_text(city)
    # TODO: 3. Correct common misspellings
    #       (e.g., "San Fransisco" -> "San Francisco", "Seatle" -> "Seattle").
    return city.title()


def normalize_zip(zip_code):
    """Return ``zip_code`` as a five-digit string.

    Rules:
      - ZIP+4 codes keep only the first five digits ("50309-2210" -> "50309").
      - Codes with fewer than five digits are padded with leading zeros,
        since spreadsheets often drop them ("2134" -> "02134").
      - The letter "O" is treated as the digit zero ("8O205" -> "80205").
      - Returns the empty string for an empty input.
      - Returns the input unchanged if it still is not five digits.
    """
    # TODO: 4: Implement the rules in the docstring.
    return clean_text(zip_code)


def fix_swapped_city_state(city, state):
    """Return ``(city, state)``, swapping them if they were entered in the
    wrong fields.

    Example: city="NY", state="New York City" -> ("New York City", "NY").
    The values are swapped only when ``city`` is a valid state and
    ``state`` is not.
    """
    # TODO: 5. implement the swap.
    return city, state


def find_issues(city, state, zip_code):
    """Return a list of problems with a cleansed location.

    Checks:
      - Missing city, state, or ZIP code (only if at least one is present;
        a respondent who skipped all three is not an issue).
      - State is not a valid USPS code.
      - ZIP code is not five digits.
    """
    if city == "" and state == "" and zip_code == "":
        return []
    issues = []
    for name, value in [("city", city), ("state", state), ("zip", zip_code)]:
        if value == "":
            issues.append(f"missing {name}")
    if state and state not in STATE_CODES:
        issues.append(f"invalid state '{state}'")
    # TODO: 6. Find zipcodes that are not five digits
    # TODO: 7. flag a ZIP code that does not belong to the state, using the
    #       first digit or first three digits of the ZIP
    #       (e.g., "90210" is in CA, so it does not match "OH").
    return issues


def cleanse_row(row):
    """Return a copy of ``row`` with cleansed location fields and a
    ``location_issues`` column."""
    row = row.copy()
    city, state = fix_swapped_city_state(clean_text(row[CITY_COL]),
            clean_text(row[STATE_COL]))
    city = normalize_city(city)
    state = normalize_state(state)
    zip_code = normalize_zip(row[ZIP_COL])
    row[CITY_COL], row[STATE_COL], row[ZIP_COL] = city, state, zip_code
    row[ISSUES_COL] = "; ".join(find_issues(city, state, zip_code))
    return row


def cleanse(df):
    """Return a cleansed copy of the survey DataFrame ``df``."""
    missing = [c for c in (CITY_COL, STATE_COL, ZIP_COL) if c not in df.columns]
    if missing:
        raise ValueError(f"Input is missing columns: {', '.join(missing)}")
    return df.apply(cleanse_row, axis=1)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Cleanse city, state, and ZIP code in survey responses.")
    parser.add_argument("input_csv", help="path of the CSV file to cleanse")
    parser.add_argument("output_csv", help="path of the cleansed CSV file")
    args = parser.parse_args(argv)

    # Read every column as text so ZIP codes keep their leading zeros.
    df = pd.read_csv(args.input_csv, dtype=str, keep_default_na=False)
    clean_df = cleanse(df)
    if IS_DEBUG_STATE_COL:
        clean_df[ORIG_STATE_COL] = df[STATE_COL]  # for debugging
        s_corrected = clean_df[STATE_COL] == clean_df[EXPECTED_STATE_COL]
        clean_df[IS_CORRECTED_COL] = s_corrected
        selected_columns = [ORIG_STATE_COL, STATE_COL, EXPECTED_STATE_COL, IS_CORRECTED_COL]
        clean_df = clean_df[selected_columns]
        clean_df = clean_df.rename(columns={STATE_COL: UPDATED_STATE_COL})  # type: ignore
    #
    else:
        num_issues = (clean_df[ISSUES_COL] != "").sum()
        print(f"Cleansed {len(clean_df)} rows; {num_issues} rows have location issues.")
    clean_df.to_csv(args.output_csv, index=False)
    print(f"Wrote {args.output_csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
