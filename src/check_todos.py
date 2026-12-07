"""Scoreboard for the TODO exercises in draft_clean_survey.py.

Runs the module's ``cleanse`` function on data/todo_test_cases.csv and
reports, for each TODO, how many of its test cases come out right.

Usage (from the repository root):
    python -m src.check_todos                     # checks src/draft_clean_survey.py
    python -m src.check_todos path/to/module.py   # checks another version
    python -m src.check_todos -v                  # also lists every failing case
"""
import argparse
import importlib.util
import sys
from pathlib import Path

import pandas as pd  # type: ignore

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODULE = ROOT / "src" / "draft_clean_survey.py"
CASES = ROOT / "data" / "todo_test_cases.csv"

TODO_NAMES = {
    "0": "Correct as-is (must stay unchanged)",
    "1": "Full state name -> code",
    "2": "Non-USPS abbreviation -> code",
    "3": "Misspelled city",
    "4": "Fixable ZIP code",
    "5": "Swapped city and state",
    "6": "Flag ZIP that is not five digits",
    "7": "Flag ZIP that does not match state",
}


def load_module(path):
    """Import the Python file at ``path`` and return it as a module."""
    spec = importlib.util.spec_from_file_location("module_under_check", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def issue_ok(expected, actual):
    """Return True if the reported issues match the expected kind of issue.

    The exact wording of an issue is up to you, so only the kind is checked.
    """
    if expected == "":
        return actual == ""
    if expected == "invalid zip":
        return "zip" in actual.lower()
    return actual != ""  # "zip does not match state": any issue counts


def check(module):
    """Return the test cases with an ``ok`` column and a ``got`` column."""
    cases = pd.read_csv(CASES, dtype=str, keep_default_na=False)
    out = module.cleanse(cases)
    ok = []
    got = []
    for (_, case), (_, row) in zip(cases.iterrows(), out.iterrows()):
        actual = (row[module.CITY_COL], row[module.STATE_COL], row[module.ZIP_COL],
                  row[module.ISSUES_COL])
        expected = (case.expected_city, case.expected_state, case.expected_zip)
        ok.append(actual[:3] == expected and issue_ok(case.expected_issue, actual[3]))
        got.append(" | ".join(actual))
    return cases.assign(ok=ok, got=got)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Score the TODO exercises.")
    parser.add_argument("module", nargs="?", default=str(DEFAULT_MODULE),
                        help="Python file to check (default: src/draft_clean_survey.py)")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="list every failing case")
    args = parser.parse_args(argv)

    results = check(load_module(args.module))
    print(f"Checking {args.module}\n")
    print(f"{'TODO':<5}{'Description':<40}{'Passed':>8}")
    for todo, group in results.groupby("todo"):
        passed = int(group.ok.sum())
        mark = "OK " if passed == len(group) else "   "
        print(f"{mark}{todo:<2}{TODO_NAMES.get(todo, ''):<40}{passed:>4}/{len(group)}")
    total = int(results.ok.sum())
    print(f"\nTotal: {total}/{len(results)} cases pass.")

    if args.verbose:
        failed = results[~results.ok]
        if len(failed):
            print("\nFailing cases (city | state | zip | issues):")
        for _, r in failed.iterrows():
            want = " | ".join([r.expected_city, r.expected_state, r.expected_zip,
                               r.expected_issue or "(no issue)"])
            print(f"  {r.case_id} TODO {r.todo} {r.description}")
            print(f"      input: {r.q22_city} | {r.q23_state} | {r.q24_zip}")
            print(f"      got:   {r.got or '(empty)'}")
            print(f"      want:  {want}")
    return 0 if total == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
