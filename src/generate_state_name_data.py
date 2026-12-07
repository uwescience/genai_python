"""Generate data/state_name_survey_responses.csv: 100 survey locations whose
state field has realistic errors, for testing cleanse_survey.normalize_state.

Usage:
    python src/generate_state_name_data.py <output_csv>

Columns:
    respondent_id, q22_city, q23_state, q24_zip  -- same names as the survey,
                                                   so cleanse_survey.py can read it
    expected_state  -- what a correct normalize_state should return. For
                       inputs that cannot be recognized, this is the input
                       unchanged (the documented behavior).
    error_type      -- the kind of error, for grouping test results
"""
import csv
import sys

# A correct city and ZIP code for each state used below.
LOCATION = {
    "AL": ("Birmingham", "35203"), "AK": ("Anchorage", "99501"),
    "AZ": ("Tucson", "85701"), "AR": ("Little Rock", "72201"),
    "CA": ("Los Angeles", "90012"), "CO": ("Boulder", "80302"),
    "CT": ("Hartford", "06103"), "DE": ("Wilmington", "19801"),
    "DC": ("Washington", "20001"), "FL": ("Orlando", "32801"),
    "GA": ("Savannah", "31401"), "HI": ("Honolulu", "96813"),
    "ID": ("Boise", "83702"), "IL": ("Springfield", "62701"),
    "IN": ("Indianapolis", "46204"), "IA": ("Cedar Rapids", "52401"),
    "KS": ("Wichita", "67202"), "KY": ("Louisville", "40202"),
    "LA": ("New Orleans", "70112"), "ME": ("Portland", "04101"),
    "MD": ("Baltimore", "21201"), "MA": ("Cambridge", "02139"),
    "MI": ("Detroit", "48226"), "MN": ("St. Paul", "55102"),
    "MS": ("Jackson", "39201"), "MO": ("St. Louis", "63101"),
    "MT": ("Missoula", "59802"), "NE": ("Omaha", "68102"),
    "NV": ("Las Vegas", "89101"), "NH": ("Concord", "03301"),
    "NJ": ("Newark", "07102"), "NM": ("Albuquerque", "87102"),
    "NY": ("Buffalo", "14202"), "NC": ("Raleigh", "27601"),
    "ND": ("Fargo", "58102"), "OH": ("Cleveland", "44113"),
    "OK": ("Tulsa", "74103"), "OR": ("Eugene", "97401"),
    "PA": ("Pittsburgh", "15222"), "RI": ("Providence", "02903"),
    "SC": ("Charleston", "29401"), "SD": ("Sioux Falls", "57104"),
    "TN": ("Memphis", "38103"), "TX": ("Houston", "77002"),
    "UT": ("Salt Lake City", "84101"), "VT": ("Montpelier", "05602"),
    "VA": ("Richmond", "23219"), "WA": ("Spokane", "99201"),
    "WV": ("Charleston", "25301"), "WI": ("Madison", "53703"),
    "WY": ("Cheyenne", "82001"),
}

# (state as entered, expected code or None if unrecognizable, error type)
ENTRIES = [
    # --- Correct values: a revised function must not change these (10)
    ("CA", "CA", "correct"), ("NY", "NY", "correct"), ("TX", "TX", "correct"),
    ("Florida", "FL", "correct"), ("Ohio", "OH", "correct"),
    ("Washington", "WA", "correct"), ("West Virginia", "WV", "correct"),
    ("Kansas", "KS", "correct"), ("Arkansas", "AR", "correct"),
    ("Virginia", "VA", "correct"),

    # --- Letter case and whitespace (10)
    ("ca", "CA", "case"), ("Ny", "NY", "case"), ("GEORGIA", "GA", "case"),
    ("new jersey", "NJ", "case"), ("nOrTh CaRoLiNa", "NC", "case"),
    ("  Utah", "UT", "whitespace"), ("Maine  ", "ME", "whitespace"),
    ("New  Mexico", "NM", "whitespace"), ("South   Dakota", "SD", "whitespace"),
    ("\tIdaho", "ID", "whitespace"),

    # --- Misspellings: missing letter (12)
    ("Calfornia", "CA", "missing letter"), ("Pennsylvana", "PA", "missing letter"),
    ("Massachusets", "MA", "missing letter"), ("Tennesee", "TN", "missing letter"),
    ("Missisippi", "MS", "missing letter"), ("Conecticut", "CT", "missing letter"),
    ("Virgina", "VA", "missing letter"), ("Illnois", "IL", "missing letter"),
    ("Oregn", "OR", "missing letter"), ("Colorad", "CO", "missing letter"),
    ("Minnesta", "MN", "missing letter"), ("Wisconsn", "WI", "missing letter"),

    # --- Misspellings: extra or doubled letter (10)
    ("Floridda", "FL", "extra letter"), ("Tennnessee", "TN", "extra letter"),
    ("Michiggan", "MI", "extra letter"), ("Alabamma", "AL", "extra letter"),
    ("Texxas", "TX", "extra letter"), ("Nevadda", "NV", "extra letter"),
    ("Arizonna", "AZ", "extra letter"), ("Hawaiii", "HI", "extra letter"),
    ("Oklahomma", "OK", "extra letter"), ("Kentuckey", "KY", "extra letter"),

    # --- Misspellings: swapped letters (10)
    ("Gerogia", "GA", "swapped letters"), ("Louisaina", "LA", "swapped letters"),
    ("Nebrsaka", "NE", "swapped letters"), ("Wyomnig", "WY", "swapped letters"),
    ("Montaan", "MT", "swapped letters"), ("Indaina", "IN", "swapped letters"),
    ("Ohoi", "OH", "swapped letters"), ("Mayrland", "MD", "swapped letters"),
    ("Deleware", "DE", "swapped letters"), ("Arkanass", "AR", "swapped letters"),

    # --- Misspellings: wrong letter or phonetic spelling (13)
    ("Missouri", "MO", "correct"),  # control among look-alikes
    ("Misouri", "MO", "wrong letter"), ("Kentucy", "KY", "wrong letter"),
    ("Conneticut", "CT", "wrong letter"), ("Iowah", "IA", "phonetic"),
    ("Allabama", "AL", "phonetic"), ("Arizona", "AZ", "correct"),
    ("Masachusetts", "MA", "wrong letter"), ("Pensylvania", "PA", "wrong letter"),
    ("Utaw", "UT", "phonetic"), ("Okalahoma", "OK", "phonetic"),
    ("Vermount", "VT", "phonetic"), ("Rode Island", "RI", "phonetic"),

    # --- Abbreviations that are not USPS codes (15)
    ("Calif.", "CA", "old abbreviation"), ("Mass.", "MA", "old abbreviation"),
    ("Penn.", "PA", "old abbreviation"), ("Fla.", "FL", "old abbreviation"),
    ("Tex.", "TX", "old abbreviation"), ("Wash.", "WA", "old abbreviation"),
    ("Ill.", "IL", "old abbreviation"), ("Mich.", "MI", "old abbreviation"),
    ("Minn.", "MN", "old abbreviation"), ("Ariz.", "AZ", "old abbreviation"),
    ("Colo.", "CO", "old abbreviation"), ("Tenn.", "TN", "old abbreviation"),
    ("Conn.", "CT", "old abbreviation"), ("Wisc", "WI", "old abbreviation"),
    ("Calif", "CA", "old abbreviation"),

    # --- Spacing and punctuation in multi-word names (12)
    ("NewYork", "NY", "missing space"), ("NorthDakota", "ND", "missing space"),
    ("New-Hampshire", "NH", "punctuation"), ("N.Y.", "NY", "punctuation"),
    ("N. Carolina", "NC", "directional abbreviation"),
    ("S Carolina", "SC", "directional abbreviation"),
    ("So. Dakota", "SD", "directional abbreviation"),
    ("W. Virginia", "WV", "directional abbreviation"),
    ("N Dakota", "ND", "directional abbreviation"),
    ("Washington D.C.", "DC", "punctuation"),
    ("Washington DC", "DC", "punctuation"),
    ("D.C.", "DC", "punctuation"),

    # --- Cannot be recognized: expected is the input unchanged (8)
    ("Narnia", None, "unrecognizable"), ("XX", None, "unrecognizable"),
    ("New York City", None, "city in state field"),
    ("Los Angeles", None, "city in state field"),
    ("USA", None, "unrecognizable"), ("N/A", None, "unrecognizable"),
    ("Ontario", None, "not a US state"), ("12345", None, "unrecognizable"),
]


def main(out_path):
    if len(ENTRIES) != 100:
        raise SystemExit(f"expected 100 entries, found {len(ENTRIES)}")
    fallback = ("Springfield", "")
    with open(out_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["respondent_id", "q22_city", "q23_state", "q24_zip",
                    "expected_state", "error_type"])
        for i, (entered, expected, kind) in enumerate(ENTRIES, 1):
            city, zip_code = LOCATION.get(expected, fallback)
            w.writerow([f"S{i:03d}", city, entered, zip_code,
                        expected if expected else entered, kind])
    print(f"wrote {len(ENTRIES)} rows to {out_path}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
