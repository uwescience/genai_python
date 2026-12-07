"""INSTRUCTOR REFERENCE SOLUTION for src/draft_clean_survey.py (all 7 TODOs).

Keep this file out of the learners' copy of the repository.

Cleanse the location fields (city, state, ZIP code) of Wonder Chocolates
survey responses.

Usage:
    python course_materials/episode_03/solution_clean_survey.py <input_csv> <output_csv>

The input CSV must have the columns ``q22_city``, ``q23_state``, and
``q24_zip`` (see data/customer_survey_responses.csv). The output CSV has the
same columns with cleansed values, plus a ``location_issues`` column that
lists any problems that could not be fixed automatically.
"""

import argparse
import sys

import pandas as pd  # type: ignore

CITY_COL = "q22_city"
STATE_COL = "q23_state"
ZIP_COL = "q24_zip"
ISSUES_COL = "location_issues"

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

# Traditional (pre-USPS) state abbreviations, written in upper case with
# periods and spaces removed, so "Calif.", "calif" and "N. Mex." all match.
# Abbreviations that are already USPS codes (e.g., "Pa.", "Va.") are left
# out because the code lookup handles them once periods are removed.
OLD_ABBREVIATIONS = {
    "ALA": "AL", "ARIZ": "AZ", "ARK": "AR", "CALIF": "CA", "CAL": "CA",
    "COLO": "CO", "CONN": "CT", "DEL": "DE", "FLA": "FL", "ILL": "IL",
    "IND": "IN", "KANS": "KS", "KAN": "KS", "MASS": "MA", "MICH": "MI",
    "MINN": "MN", "MISS": "MS", "MONT": "MT", "NEBR": "NE", "NEB": "NE",
    "NEV": "NV", "NMEX": "NM", "NDAK": "ND", "OKLA": "OK", "OREG": "OR",
    "ORE": "OR", "PENN": "PA", "PENNA": "PA", "SDAK": "SD", "TENN": "TN",
    "TEX": "TX", "WASH": "WA", "WVA": "WV", "WIS": "WI", "WISC": "WI",
    "WYO": "WY",
}

# Known misspellings of city names. An explicit table is predictable and
# easy to review; fuzzy matching (e.g., difflib) finds more misspellings but
# can "correct" a real city into a different one.
CITY_CORRECTIONS = {
    "SAN FRANSISCO": "San Francisco", "SEATLE": "Seattle",
    "PHILADEPHIA": "Philadelphia", "CINCINATTI": "Cincinnati",
    "TUSCON": "Tucson", "NASHVILE": "Nashville",
    "PITTSBURG": "Pittsburgh",  # Pittsburg, KS and CA exist; see notes
    "ALBUQUERQE": "Albuquerque",
}

# First three digits of ZIP codes for each state (approximate USPS ranges).
ZIP3_RANGES = {
    "AL": [(350, 369)], "AK": [(995, 999)], "AZ": [(850, 865)],
    "AR": [(716, 729)], "CA": [(900, 961)], "CO": [(800, 816)],
    "CT": [(60, 69)], "DE": [(197, 199)], "DC": [(200, 200), (202, 205)],
    "FL": [(320, 349)], "GA": [(300, 319), (398, 399)], "HI": [(967, 968)],
    "ID": [(832, 838)], "IL": [(600, 629)], "IN": [(460, 479)],
    "IA": [(500, 528)], "KS": [(660, 679)], "KY": [(400, 427)],
    "LA": [(700, 714)], "ME": [(39, 49)], "MD": [(206, 219)],
    "MA": [(10, 27), (55, 55)], "MI": [(480, 499)], "MN": [(550, 567)],
    "MS": [(386, 397)], "MO": [(630, 658)], "MT": [(590, 599)],
    "NE": [(680, 693)], "NV": [(889, 898)], "NH": [(30, 38)],
    "NJ": [(70, 89)], "NM": [(870, 884)], "NY": [(5, 5), (100, 149)],
    "NC": [(270, 289)], "ND": [(580, 588)], "OH": [(430, 459)],
    "OK": [(730, 749)], "OR": [(970, 979)], "PA": [(150, 196)],
    "RI": [(28, 29)], "SC": [(290, 299)], "SD": [(570, 577)],
    "TN": [(370, 385)], "TX": [(750, 799), (885, 885)], "UT": [(840, 847)],
    "VT": [(50, 54), (56, 59)], "VA": [(201, 201), (220, 246)],
    "WA": [(980, 994)], "WV": [(247, 268)], "WI": [(530, 549)],
    "WY": [(820, 831)],
}


def clean_text(value):
    """Return ``value`` as a string with surrounding whitespace removed.

    Missing values (NaN or None) become the empty string.
    """
    if value is None or pd.isna(value):
        return ""
    return str(value).strip()


def normalize_state(state):
    """Return the two-letter USPS code for ``state``.

    Accepts, in any letter case:
      - a two-letter code ("tx", "N.Y.");
      - a full state name ("Oregon", "new  jersey");
      - a traditional abbreviation ("Calif.", "Mass", "N. Mex.").
    Returns the empty string for an empty input.
    Returns the input unchanged if it is not recognized.
    """
    state = clean_text(state)
    if state == "":
        return ""
    words = state.upper().replace(".", " ").split()
    full_name = " ".join(words)        # "NEW  JERSEY" -> "NEW JERSEY"
    compact = "".join(words)           # "N. MEX." -> "NMEX"
    if compact in STATE_CODES:         # TODO 1 (codes, incl. "N.Y.")
        return compact
    if full_name in STATE_NAMES:       # TODO 1 (full names)
        return STATE_NAMES[full_name]
    if compact in OLD_ABBREVIATIONS:   # TODO 2
        return OLD_ABBREVIATIONS[compact]
    return state


def is_state(value):
    """Return True if ``value`` is recognized as a US state."""
    return normalize_state(value) in STATE_CODES


def normalize_city(city):
    """Return ``city`` in title case, with known misspellings corrected
    (e.g., "austin" -> "Austin", "Seatle" -> "Seattle").

    Returns the empty string for an empty input.
    """
    city = clean_text(city)
    key = " ".join(city.upper().split())
    if key in CITY_CORRECTIONS:        # TODO 3
        return CITY_CORRECTIONS[key]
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
    zip_code = clean_text(zip_code)    # TODO 4
    if zip_code == "":
        return ""
    candidate = zip_code.upper().replace("O", "0")
    if len(candidate) == 10 and candidate[5] == "-":
        candidate = candidate[:5]
    if candidate.isdigit() and len(candidate) < 5:
        candidate = candidate.zfill(5)
    if candidate.isdigit() and len(candidate) == 5:
        return candidate
    return zip_code


def fix_swapped_city_state(city, state):
    """Return ``(city, state)``, swapping them if they were entered in the
    wrong fields.

    Example: city="NY", state="New York City" -> ("New York City", "NY").
    The values are swapped only when ``city`` is a valid state and
    ``state`` is not.
    """
    if is_state(city) and not is_state(state):  # TODO 5
        return state, city
    return city, state


def zip_matches_state(zip_code, state):
    """Return True if the five-digit ``zip_code`` is in ``state``.

    Returns True when the state has no known ZIP ranges, so that unknown
    cases are not flagged.
    """
    ranges = ZIP3_RANGES.get(state)
    if ranges is None:
        return True
    zip3 = int(zip_code[:3])
    return any(low <= zip3 <= high for low, high in ranges)


def find_issues(city, state, zip_code):
    """Return a list of problems with a cleansed location.

    Checks:
      - Missing city, state, or ZIP code (only if at least one is present;
        a respondent who skipped all three is not an issue).
      - State is not a valid USPS code.
      - ZIP code is not five digits.
      - ZIP code is not in the state.
    """
    if city == "" and state == "" and zip_code == "":
        return []
    issues = []
    for name, value in [("city", city), ("state", state), ("zip", zip_code)]:
        if value == "":
            issues.append(f"missing {name}")
    if state and state not in STATE_CODES:
        issues.append(f"invalid state '{state}'")
    zip_valid = len(zip_code) == 5 and zip_code.isdigit()
    if zip_code and not zip_valid:                                   # TODO 6
        issues.append(f"invalid zip '{zip_code}'")
    if zip_valid and state in STATE_CODES and not zip_matches_state(zip_code, state):
        issues.append(f"zip '{zip_code}' is not in {state}")         # TODO 7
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
    cleansed = cleanse(df)
    cleansed.to_csv(args.output_csv, index=False)

    n_issues = (cleansed[ISSUES_COL] != "").sum()
    print(f"Cleansed {len(cleansed)} rows; {n_issues} rows have location issues.")
    print(f"Wrote {args.output_csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
