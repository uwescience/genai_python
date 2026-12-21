# Episode 3: AI Code Review and AI Pair Programming

**Length:** 55 minutes
**Format:** short setup demo, hand coding, AI review, AI pair programming

## Learning outcomes

By the end of this episode, learners will be able to:

1. Use a git branch and `git diff` to keep AI-assisted changes isolated and reviewable.
2. Implement a small change by hand from a docstring and TODO comments.
3. Ask an AI for a focused code review that doesn't change their code.
4. Decide, for each review comment, whether to accept, reject, or defer it, and give a reason.
5. Direct an AI to implement a well-specified TODO, and verify the result before keeping it.

These support course objectives 2 (conduct a code review using AI) and 3 (implement a small feature using AI).

## Files used

| File | Who sees it | Purpose |
|---|---|---|
| `src/draft_clean_survey.py` | Learners | The program with 7 TODOs. Learners edit this file. |
| `src/check_todos.py` | Learners | A scoreboard: shows how many test cases each TODO passes |
| `data/todo_test_cases.csv` | Learners | 45 cases: 10 correct as-is, plus 5 for each TODO |
| `data/customer_survey_responses.csv` | Learners | 20 synthetic survey responses to run the program on |
| `course_materials/episode_03/student_example_todo12.py` | Instructor | A flawed first attempt at TODO 1 & 2, for the review demo |
| `course_materials/episode_03/solution_clean_survey.py` | Instructor | Reference solution for all 7 TODOs. **Keep it out of the learners' repository.** |

## Before class

**Instructor**
- [ ] Remove `course_materials/episode_03/` from the learners' copy of the repository, or make sure it's on a branch they don't clone.
- [ ] Run `python -m src.check_todos` on the starting code. You should see `Total: 10/45 cases pass.`
- [ ] Do a practice run of the AI review prompt on `student_example_todo12.py` and save the output. If the AI tools fail in class, you can use it as a fallback.

**Learners** (from the end of Episode 2)
- [ ] Have the course repository open in VS Code with the project's virtual environment active.
- [ ] Have read the docstring of `normalize_state` in `src/draft_clean_survey.py`.

## Timeline

| Time | Min | Segment | Mode |
|---|---|---|---|
| 0:00 | 4 | 1. Goals and the code we're working on | Instructor |
| 0:04 | 7 | 2. Setup: branch, diff, and scoreboard | Demo + follow along |
| 0:11 | 12 | 3. Write TODO 1 and TODO 2 by hand | Hands-on (no AI) |
| 0:23 | 5 | 4. Run the program: what errors? | Hands-on + discussion |
| 0:28 | 10 | 5. AI code review | Hands-on |
| 0:38 | 6 | 6. Respond to the recommendations | Hands-on + discussion |
| 0:44 | 8 | 7. Ask AI to implement the remaining TODOs | Hands-on (pair programming) |
| 0:52 | 3 | 8. Wrap-up and preview of Episode 4 | Instructor |

---

## 1. Goals and the code we're working on (0:00–0:04, 4 min)

**Talking points**
- In Episode 2, the AI reviewed a document. Today it reviews **your code**, and then writes some code for you.
- Throughout, **you stay in control**. Every AI change goes on a branch, you read every change in a diff, and the scoreboard checks the result.
- Walk through `src/draft_clean_survey.py` quickly:
  - `cleanse_row` runs each step in order: `fix_swapped_city_state` → `normalize_city` → `normalize_state` → `normalize_zip` → `find_issues`.
  - Each function has a docstring that says what it **should** do. The `TODO` comments mark what it **doesn't do yet**.
  - Show the 7 numbered TODOs. Today, learners write TODO 1 and 2 themselves, and the AI helps with the rest.

---

## 2. Setup: branch, diff, and scoreboard (0:04–0:11, 7 min)

Demo each step, and have learners follow along.

**1. Create a branch.** Never let an AI edit your main branch directly.

```bash
git switch -c ep3-normalize-state
```

**2. See the starting score.**

```bash
python -m src.check_todos
```

Expected output:

```
TODO Description                               Passed
OK 0 Correct as-is (must stay unchanged)       10/10
   1 Full state name -> code                    0/5
   2 Non-USPS abbreviation -> code              0/5
   ...
Total: 10/45 cases pass.
```

Explain the scoreboard:
- It runs the program's `cleanse` function on `data/todo_test_cases.csv` and counts how many cases come out right for each TODO.
- Row `0` contains correct data. It must **stay** 10/10, which catches changes that break things that already worked.
- Add `-v` to see each failing case with its input, what the program produced, and what was wanted.
- This is a quick check, not a test suite. Episode 4 is about writing real tests.

**3. Know how to see and undo changes.**

| Command | What it does |
|---|---|
| `git diff` | Show changes you haven't committed. The **Source Control** view in VS Code shows the same thing side by side. |
| `git restore src/draft_clean_survey.py` | Throw away all uncommitted changes to the file |
| `git commit -am "message"` | Save a checkpoint you can return to |

**Rule for today:** commit before you ask an AI to change anything. Then `git diff` shows exactly what the AI did, and `git restore` undoes it.

---

## 3. Write TODO 1 and TODO 2 by hand (0:11–0:23, 12 min)

**Turn off Copilot code completions first.** Use the Copilot menu in the status bar. The point is to write the code yourself, so you understand it well enough to judge the AI's review of it.

| Time | Step |
|---|---|
| 0:11 | Read the function and see what it does now (2 min) |
| 0:13 | TODO 1: full state names (4 min) |
| 0:17 | TODO 2: traditional abbreviations (5 min) |
| 0:22 | Check with the scoreboard (1 min) |

### Step 1: read the function and see what it does now (2 min)

This is the function you'll change, in `src/draft_clean_survey.py`:

```python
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
    # TODO: 1. Substitute abbreviation for full state name
    # TODO: 2. Handle common abbreviations that are not USPS codes
    #       (e.g., "Calif.", "Mass.", "Penn.").
    return state
```

Three things to notice:
- `key` is already in upper case, so `"new jersey"` becomes `"NEW JERSEY"`.
- `STATE_NAMES`, near the top of the file, maps upper-case full names to codes, e.g. `"NEW JERSEY": "NJ"`.
- If nothing matches, the last line returns the input unchanged, as the docstring says.

Run this from the repository root to see what the function does now. Keep it handy, and re-run it after every change:

```bash
python -c "
from src.draft_clean_survey import normalize_state
for s in ['tx', 'Oregon', 'new jersey', 'Calif.', 'calif', 'Fla.', 'Narnia']:
    print(f'{s!r:>14} -> {normalize_state(s)!r}')"
```

Output before your changes:

```
          'tx' -> 'TX'
      'Oregon' -> 'Oregon'
  'new jersey' -> 'new jersey'
      'Calif.' -> 'Calif.'
       'calif' -> 'calif'
        'Fla.' -> 'Fla.'
      'Narnia' -> 'Narnia'
```

Goal: every line except `'Narnia'` should end in a two-letter code.

### Step 2: TODO 1, full state names (4 min)

**Task:** return the code for a full state name in any letter case. For example, "Oregon" → "OR" and "new jersey" → "NJ".

Try it yourself first. Open a hint only if you're stuck.

<details>
<summary>Hint 1: what to look up</summary>

You already have the name in upper case (`key`), and a dictionary that maps upper-case names to codes (`STATE_NAMES`). What's the Python way to check whether a key is in a dictionary?

</details>

<details>
<summary>Hint 2: fill in the blanks</summary>

Replace the `TODO: 1` comment with:

```python
    if key in ________:
        return ________[key]
```

</details>

### Step 3: TODO 2, traditional abbreviations (5 min)

**Task:** handle abbreviations that are not USPS codes, such as "Calif." → "CA", "Mass." → "MA", "Penn." → "PA".

Before you write code, answer two questions:
1. Should "calif" (lowercase, no period) work too? Real survey data has both forms.
2. Is the list in the TODO comment **all** the abbreviations you need, or only examples?

<details>
<summary>Hint 1: where to put the data</summary>

You need a second dictionary, this time mapping abbreviations to codes. Define it **at the top of the file**, next to `STATE_NAMES`, not inside the function. Then it's built once, and everyone can find it.

</details>

<details>
<summary>Hint 2: handling different ways of writing it</summary>

You don't need a dictionary entry for every way of writing an abbreviation ("Calif.", "calif", "CALIF."). Instead, convert the input to one standard form before the lookup: upper case (which `key` already is) with the periods removed. Then store the dictionary keys in that same form.

```python
>>> "Calif.".upper().replace(".", "")
'CALIF'
```

</details>

<details>
<summary>Hint 3: a skeleton to complete</summary>

At the top of the file, just after `STATE_CODES = ...`:

```python
# Traditional abbreviations, in upper case with the periods removed.
OLD_ABBREVIATIONS = {
    "CALIF": "CA",
    "MASS": "MA",
    # Add more here. Run `python -m src.check_todos -v` to see which ones fail.
}
```

In `normalize_state`, replace the `TODO: 2` comment with:

```python
    compact = key.replace(".", "")
    if compact in ________:
        return ________[compact]
```

With only the two entries above, the scoreboard shows TODO 2 at 2/5. The `-v` output tells you which abbreviations to add.

</details>

### Step 4: check with the scoreboard (1 min)

```bash
python -m src.check_todos -v
```

Goal: TODO 1 at 5/5, TODO 2 at 5/5, and row 0 still at 10/10. Re-run the `python -c` command from Step 1: every input except `'Narnia'` should now give a code.

**Stretch goals, if you finish early**
- Does `"N.Y."` work? `"New  Jersey"`, with two spaces? `"N. Mex."`? Decide whether each one *should* work, given the docstring.
- Update the docstring so it says what the function now accepts.
- Delete the `TODO` comments you've finished.

**Instructor notes**
- **Step 1 matters.** Running the function before changing it builds the habit of seeing the current behavior first. Learners will do the same with the AI's changes in Segment 7.
- **TODO 1:** most learners finish it without hints. Watch for learners who write a loop over `STATE_NAMES`. Don't correct them now; it gives the AI review something to find.
- **TODO 2:** many handle **only the three examples in the comment**, and see TODO 2 at 3/5 because `Fla.` and `Tex.` fail. That is the key moment of this segment: examples in a comment are not a specification, and the scoreboard caught it.
- **How much help to give:** hints 1 and 2 leave the design to the learner. Hint 3 gives a working structure. Encourage learners to try for 2 minutes before opening each hint.
- **Timing:** at 0:22, move on regardless. Learners who aren't finished can paste in `student_example_todo12.py`, so they have something to review in Segment 5.
- Re-enable Copilot completions at the end of this segment.

---

## 4. Run the program: what errors? (0:23–0:28, 5 min)

Have learners run the command exactly as written in the outline:

```bash
python -m src.draft_clean_survey
```

**What happens:**

```
usage: draft_clean_survey.py [-h] input_csv output_csv
draft_clean_survey.py: error: the following arguments are required: input_csv, output_csv
```

Ask:
- "What does this tell you?" The program needs an input file and an output file.
- "Where could you have found that out?" The module docstring and `--help`.

Then run it correctly:

```bash
python -m src.draft_clean_survey --help
python -m src.draft_clean_survey data/customer_survey_responses.csv cleansed.csv
```

Have learners open `cleansed.csv` and look at the `location_issues` column. Ask: "Which problems are still there? Which TODO fixes each one?"

**Point to make:** a run where the program *works* is not the same as one where it is *correct*. The program finishes, but many rows still have problems.

---

## 5. AI code review (0:28–0:38, 10 min)

**1. Commit your work first.**

```bash
git commit -am "TODO 1 and 2 in normalize_state"
```

**2. Start with a vague prompt (1 min).** In Copilot Chat in **Ask** mode, paste the outline's version:

> Please review my changes to @draft_clean_survey.py

Glance at the answer. It is usually long and generic, and it may review the whole file instead of your change.

**3. Use a structured prompt (5 min).** Start a **new chat**, so the first answer doesn't affect this one. Stay in **Ask** mode, attach the file, and paste:

> **Role:** You are a senior Python developer doing a code review. I am a researcher who wants to write correct, maintainable Python.
>
> **Context:** In #file:src/draft_clean_survey.py, I implemented TODO 1 and TODO 2 in `normalize_state`. The docstrings describe the intended behavior. My changes are in #changes.
>
> **Request:** Review only my changes to `normalize_state`. Check: (1) correctness against the docstring and the TODO comments, including inputs the examples don't cover; (2) readability and idiomatic Python; (3) efficiency. Don't edit any files, and don't implement the other TODOs.
>
> **Format:** A numbered list. For each issue give the line, the problem, why it matters, a suggested change, and the severity (high/medium/low). End with one thing I did well.

If `#changes` isn't available in your version of VS Code, run `git diff HEAD~1` in the terminal and paste the output into the prompt instead.

**4. Write down every recommendation (4 min).** You'll respond to each one in the next segment.

**Answer key for `student_example_todo12.py`.** Expect the AI to find most of these:

| Problem | Severity | Notes |
|---|---|---|
| Handles only the 3 abbreviations from the comment | High | The scoreboard shows this: TODO 2 at 3/5 |
| Case- and period-sensitive: "calif." and "Calif" aren't recognized | High | Real data has both forms |
| Loops over `STATE_NAMES` instead of using `STATE_NAMES.get(key)` | Medium | Slower, and harder to read |
| Abbreviation dictionary is rebuilt on every call | Low | Should be a constant at module level, like `STATE_NAMES` |
| Docstring not updated to mention abbreviations | Medium | The docstring is the specification for Episode 4's tests |
| TODO comments left in place | Low | Misleading for the next reader |
| Module docstring says `src/cleanse_survey.py` | Low | An old file name. A good sign that the AI read the whole file. |

---

## 6. Respond to the recommendations (0:38–0:44, 6 min)

For each recommendation, decide one of three things and write down your reason:

| Decision | When |
|---|---|
| **Accept** | It's correct, and it's worth the change |
| **Reject** | It's wrong, or it conflicts with the docstring or a deliberate design choice |
| **Defer** | It's correct, but it belongs to another TODO or another day |

Make the changes you accepted **yourself**. Then:

```bash
python -m src.check_todos
git diff
git commit -am "Address review of normalize_state"
```

**Discussion (2 min).** Ask: "Who rejected a recommendation? Why?" Typical good reasons for rejecting:
- **It adds a dependency**, e.g. "use the `us` package". That may be fine, but it's a project decision, not a review fix.
- **It goes beyond the docstring**, e.g. adding fuzzy matching for misspelled states.
- **It's wrong**, e.g. it refers to a line that doesn't exist, or it says code is broken that the scoreboard shows works.

**Key point:** a review is input to your decision. It is not a list of orders.

---

## 7. Ask AI to implement the remaining TODOs (0:44–0:52, 8 min)

Now the AI writes the code, and you review it. Do **one TODO at a time**.

**1. Switch Copilot Chat to Agent mode.** Agent mode can edit files and run commands, and it asks for your approval first.

**2. Give a narrow, verifiable request.** Start with TODO 4, which has the most precise docstring:

> In #file:src/draft_clean_survey.py, implement TODO 4 in `normalize_zip`, following its docstring exactly. Change only `normalize_zip`. Don't change any other function, and don't add any dependencies. Then run `python -m src.check_todos` and report the result.

**3. Verify before you keep it.**

```bash
git diff                  # read every changed line: does it match the docstring?
python -m src.check_todos # TODO 4 at 5/5, row 0 still at 10/10?
git commit -am "TODO 4: normalize_zip"   # or: git restore src/draft_clean_survey.py
```

**4. If time allows**, do TODO 5 (the swap) and then TODO 6 the same way. TODOs 3 and 7 are homework.

**Instructor notes: what to watch for**
- **The AI changes more than asked**, such as other functions, formatting, or new helper functions. Ask: "Did you approve that?" This is why the prompt says "change only".
- **TODO 3 (misspellings):** the AI often uses `difflib` fuzzy matching against a list of cities. Discuss: fuzzy matching might "correct" a real city into a different one, for example the real town of Pittsburg, KS into Pittsburgh. An explicit table of corrections is more predictable.
- **TODO 7 (ZIP vs. state):** the AI may suggest a package or a download of ZIP data. That is a dependency decision for the human. The reference solution uses a small table of ZIP prefix ranges instead.
- **TODO 5:** a correct swap must not swap "Washington" / "District of Columbia" (T015). Both are valid states, so the rule in the docstring keeps them as entered.

---

## 8. Wrap-up and preview of Episode 4 (0:52–0:55, 3 min)

**Recap**
1. **Branch, commit, diff.** These keep every AI change visible and easy to undo.
2. **Write it yourself first.** Then you can judge the review.
3. **Structured review prompts** give focused, useful reviews. The vague prompt gave generic ones.
4. **Accept, reject, or defer,** always with a reason.
5. **Narrow requests to the AI**, then verify with the diff and the scoreboard.

**Homework**
- [ ] Use the AI to finish TODOs 3, 5, 6, and 7, one at a time, committing after each one.
- [ ] Goal: `python -m src.check_todos` shows `Total: 45/45 cases pass.`
- [ ] Write down one AI change you rejected or reworked, and why.

**Next episode:** the scoreboard tells you *whether* a case passes, but it isn't a test suite. In Episode 4, you'll write real unit tests for `normalize_state` with pytest, and then have the AI generate more.

---

## If you're short on time

- **Cut first:** the vague-prompt comparison in Segment 5, and TODOs 5 and 6 in Segment 7.
- **Never cut:** writing TODO 1 and 2 by hand (Segment 3), and reading the AI's diff before keeping it (Segment 7).
- **If AI tools fail in class:** review `student_example_todo12.py` together using your saved practice output.
