"""Tests for src/cleanse_survey.py.

Tests for behavior that is still a TODO in cleanse_survey.py are marked
``xfail(strict=True)``. They are expected to fail now. When you implement a
TODO, its tests start passing, pytest reports them as XPASS(strict) failures,
and you should delete the ``@TODO`` marker on those tests.
"""
from pathlib import Path

import pandas as pd  # type: ignore
import pytest

import clean_survey as cs # type: ignore

TODO = pytest.mark.xfail(strict=True, reason="TODO in cleanse_survey.py")

SAMPLE_CSV = Path(__file__).resolve().parent.parent / "data" / "customer_survey_responses.csv"


def make_df(rows):
    """Build a survey DataFrame from (city, state, zip) tuples."""
    return pd.DataFrame(
        {
            "respondent_id": [f"R{i:03d}" for i in range(1, len(rows) + 1)],
            cs.CITY_COL: [r[0] for r in rows],
            cs.STATE_COL: [r[1] for r in rows],
            cs.ZIP_COL: [r[2] for r in rows],
            "q25_comments": ["comment"] * len(rows),
        }
    )


# ---------------------------------------------------------------- clean_text

@pytest.mark.parametrize(
    "value, expected",
    [
        ("  Seattle ", "Seattle"),
        ("Seattle", "Seattle"),
        ("", ""),
        ("   ", ""),
        (None, ""),
        (float("nan"), ""),
        (98103, "98103"),
    ],
)
def test_clean_text(value, expected):
    assert cs.clean_text(value) == expected


# ----------------------------------------------------------- normalize_state

@pytest.mark.parametrize(
    "state, expected",
    [
        ("WA", "WA"),
        ("tx", "TX"),
        ("Ca", "CA"),
        (" MN ", "MN"),
        ("Oregon", "OR"),
        ("illinois", "IL"),
        ("NEW YORK", "NY"),
        ("district of columbia", "DC"),
        ("", ""),
        (None, ""),
    ],
)
def test_normalize_state_recognized(state, expected):
    assert cs.normalize_state(state) == expected


@pytest.mark.parametrize("state", ["New York City", "XX", "Narnia"])
def test_normalize_state_unrecognized_is_unchanged(state):
    assert cs.normalize_state(state) == state


@TODO
@pytest.mark.parametrize(
    "state, expected", [("Calif.", "CA"), ("Mass.", "MA"), ("Penn.", "PA")]
)
def test_normalize_state_nonstandard_abbreviations(state, expected):
    assert cs.normalize_state(state) == expected


# ------------------------------------------------------------ normalize_city

@pytest.mark.parametrize(
    "city, expected",
    [
        ("austin", "Austin"),
        ("DES MOINES", "Des Moines"),
        ("Sacramento ", "Sacramento"),
        ("Seattle", "Seattle"),
        ("", ""),
        (None, ""),
    ],
)
def test_normalize_city_title_case(city, expected):
    assert cs.normalize_city(city) == expected


@TODO
@pytest.mark.parametrize(
    "city, expected",
    [
        ("San Fransisco", "San Francisco"),
        ("Seatle", "Seattle"),
        ("Nashvile", "Nashville"),
    ],
)
def test_normalize_city_misspellings(city, expected):
    assert cs.normalize_city(city) == expected


# ------------------------------------------------------------- normalize_zip

@pytest.mark.parametrize(
    "zip_code, expected",
    [("98103", "98103"), (" 98103 ", "98103"), ("", ""), (None, "")],
)
def test_normalize_zip_valid_or_empty(zip_code, expected):
    assert cs.normalize_zip(zip_code) == expected


@pytest.mark.parametrize("zip_code", ["ABCDE", "123456789012"])
def test_normalize_zip_unfixable_is_unchanged(zip_code):
    assert cs.normalize_zip(zip_code) == zip_code


@TODO
def test_normalize_zip_plus_four():
    assert cs.normalize_zip("50309-2210") == "50309"


@TODO
@pytest.mark.parametrize(
    "zip_code, expected", [("2134", "02134"), ("501", "00501")]
)
def test_normalize_zip_pads_leading_zeros(zip_code, expected):
    assert cs.normalize_zip(zip_code) == expected


@TODO
@pytest.mark.parametrize(
    "zip_code, expected", [("8O205", "80205"), ("8o205", "80205")]
)
def test_normalize_zip_letter_o_is_zero(zip_code, expected):
    assert cs.normalize_zip(zip_code) == expected


# ---------------------------------------------------- fix_swapped_city_state

@pytest.mark.parametrize(
    "city, state",
    [
        ("Seattle", "WA"),
        ("Portland", "Oregon"),
        ("", ""),
        ("WA", "NY"),  # both valid states: ambiguous, so leave as entered
    ],
)
def test_fix_swapped_city_state_no_swap(city, state):
    assert cs.fix_swapped_city_state(city, state) == (city, state)


@TODO
def test_fix_swapped_city_state_swaps():
    assert cs.fix_swapped_city_state("NY", "New York City") == ("New York City", "NY")


# --------------------------------------------------------------- find_issues

def test_find_issues_all_empty_is_not_an_issue():
    assert cs.find_issues("", "", "") == []


def test_find_issues_valid_location():
    assert cs.find_issues("Seattle", "WA", "98103") == []


@pytest.mark.parametrize(
    "city, state, zip_code, expected",
    [
        ("", "WA", "98103", "missing city"),
        ("Seattle", "", "98103", "missing state"),
        ("Seattle", "WA", "", "missing zip"),
    ],
)
def test_find_issues_missing_field(city, state, zip_code, expected):
    assert cs.find_issues(city, state, zip_code) == [expected]


def test_find_issues_invalid_state():
    assert cs.find_issues("Sacramento", "Calif.", "95818") == ["invalid state 'Calif.'"]


@pytest.mark.parametrize("zip_code", ["2134", "50309-2210", "8O205"])
def test_find_issues_invalid_zip(zip_code):
    assert cs.find_issues("Boston", "MA", zip_code) == [f"invalid zip '{zip_code}'"]


def test_find_issues_multiple():
    issues = cs.find_issues("", "XX", "123")
    assert issues == ["missing city", "invalid state 'XX'", "invalid zip '123'"]


@TODO
def test_find_issues_zip_does_not_match_state():
    assert cs.find_issues("Columbus", "OH", "90210") != []


# ---------------------------------------------------------------- cleanse_row

def test_cleanse_row_normalizes_fields_and_keeps_others():
    row = make_df([("austin", "tx", "78704")]).iloc[0]
    result = cs.cleanse_row(row)
    assert result[cs.CITY_COL] == "Austin"
    assert result[cs.STATE_COL] == "TX"
    assert result[cs.ZIP_COL] == "78704"
    assert result[cs.ISSUES_COL] == ""
    assert result["respondent_id"] == "R001"
    assert result["q25_comments"] == "comment"


def test_cleanse_row_does_not_modify_input():
    row = make_df([("austin", "tx", "78704")]).iloc[0]
    cs.cleanse_row(row)
    assert row[cs.CITY_COL] == "austin"
    assert cs.ISSUES_COL not in row.index


def test_cleanse_row_joins_issues():
    row = make_df([("", "XX", "ABC")]).iloc[0]
    result = cs.cleanse_row(row)
    assert result[cs.ISSUES_COL] == "missing city; invalid state 'XX'; invalid zip 'ABC'"


# -------------------------------------------------------------------- cleanse

def test_cleanse_returns_same_rows_with_issues_column():
    df = make_df([("Seattle", "WA", "98103"), ("", "", ""), ("Chicago", "Illinois", "60614")])
    result = cs.cleanse(df)
    assert len(result) == 3
    assert list(result.columns) == list(df.columns) + [cs.ISSUES_COL]
    assert list(result[cs.STATE_COL]) == ["WA", "", "IL"]
    assert list(result[cs.ISSUES_COL]) == ["", "", ""]


def test_cleanse_does_not_modify_input():
    df = make_df([("austin", "tx", "78704")])
    original = df.copy()
    cs.cleanse(df)
    pd.testing.assert_frame_equal(df, original)


@pytest.mark.parametrize("dropped", [cs.CITY_COL, cs.STATE_COL, cs.ZIP_COL])
def test_cleanse_missing_column_raises(dropped):
    df = make_df([("Seattle", "WA", "98103")]).drop(columns=[dropped])
    with pytest.raises(ValueError, match=dropped):
        cs.cleanse(df)


# ----------------------------------------------------------------------- main

def test_main_writes_cleansed_csv(tmp_path, capsys):
    in_path = tmp_path / "in.csv"
    out_path = tmp_path / "out.csv"
    make_df([("austin", "tx", "78704"), ("Boston", "MA", "02134"), ("Miami", "XX", "33137")]
            ).to_csv(in_path, index=False)

    assert cs.main([str(in_path), str(out_path)]) == 0

    out = pd.read_csv(out_path, dtype=str, keep_default_na=False)
    assert list(out[cs.CITY_COL]) == ["Austin", "Boston", "Miami"]
    assert list(out[cs.STATE_COL]) == ["TX", "MA", "XX"]
    # The leading zero survives reading and writing.
    assert list(out[cs.ZIP_COL]) == ["78704", "02134", "33137"]
    assert list(out[cs.ISSUES_COL]) == ["", "", "invalid state 'XX'"]

    printed = capsys.readouterr().out
    assert "Cleansed 3 rows; 1 rows have location issues." in printed
    assert str(out_path) in printed


def test_main_requires_two_arguments():
    with pytest.raises(SystemExit):
        cs.main(["only_one.csv"])


def test_main_missing_input_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        cs.main([str(tmp_path / "nope.csv"), str(tmp_path / "out.csv")])


# ------------------------------------------------- end to end on sample data

@TODO
@pytest.mark.skipif(not SAMPLE_CSV.exists(), reason="sample data not found")
def test_sample_data_fully_cleansed(tmp_path):
    """Once every TODO is done, only real problems remain in the sample data:
    R015 has no ZIP code and R016's ZIP code is not in Ohio."""
    out_path = tmp_path / "out.csv"
    cs.main([str(SAMPLE_CSV), str(out_path)])
    out = pd.read_csv(out_path, dtype=str, keep_default_na=False).set_index("respondent_id")

    flagged = set(out.index[out[cs.ISSUES_COL] != ""])
    assert flagged == {"R015", "R016"}
    assert out.loc["R004", cs.ZIP_COL] == "02134"
    assert out.loc["R005", cs.CITY_COL] == "San Francisco"
    assert out.loc["R011", [cs.CITY_COL, cs.STATE_COL]].tolist() == ["New York City", "NY"]  # type: ignore
    assert out.loc["R017", cs.STATE_COL] == "CA"
