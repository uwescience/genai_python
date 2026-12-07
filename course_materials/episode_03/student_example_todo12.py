"""INSTRUCTOR SAMPLE: a typical first attempt at TODO 1 and TODO 2.

Paste this ``normalize_state`` over the one in src/draft_clean_survey.py to
demo the AI code review if learners' own code gives the review too little
to find. It runs, and it passes TODO 1, but it has realistic flaws:

  1. Overfits to the examples: only the three abbreviations named in the
     TODO comment are handled, so "Fla." and "Tex." fail (TODO 2: 3/5).
  2. Case- and period-sensitive: "calif." and "Calif" are not recognized.
  3. Loops over STATE_NAMES instead of using a dictionary lookup.
  4. Rebuilds the abbreviation dictionary on every call.
  5. The docstring was not updated to say abbreviations are accepted.
  6. The TODO comments were left in place.

Expected scoreboard (python -m src.check_todos): TODO 1 5/5, TODO 2 3/5.
"""


def normalize_state(state):
    """Return the two-letter USPS code for ``state``.

    Accepts a two-letter code or a full state name, in any letter case
    (e.g., "tx", "Oregon"). Returns the empty string for an empty input.
    Returns the input unchanged if it is not recognized.
    """
    state = clean_text(state)  # noqa: F821  (defined in draft_clean_survey.py)
    if state == "":
        return ""
    key = state.upper()
    if key in STATE_CODES:  # noqa: F821
        return key
    # TODO: 1. Substitute abbreviation for full state name
    for name in STATE_NAMES:  # noqa: F821
        if name == state.upper():
            return STATE_NAMES[name]  # noqa: F821
    # TODO: 2. Handle common abbreviations that are not USPS codes
    #       (e.g., "Calif.", "Mass.", "Penn.").
    abbreviations = {"Calif.": "CA", "Mass.": "MA", "Penn.": "PA"}
    if state in abbreviations:
        return abbreviations[state]
    return state
