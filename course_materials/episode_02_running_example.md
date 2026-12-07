# Episode 2: Running Example and AI Warmup

**Length:** 55 minutes
**Format:** short instructor segments, two hands-on AI exercises, group discussion

## Learning outcomes

By the end of this episode, learners will be able to:

1. Describe the Wonder Chocolates scenario and the three business questions that the rest of the course builds on.
2. Apply the four prompting skills (role, context, specific request, precise references) to a real task.
3. Explain why a vague prompt gives a plausible-looking but incomplete result ("vibe" design).
4. Use an AI assistant in VS Code to critique an existing document without letting it change the document.
5. Judge AI feedback: tell useful critique apart from generic or wrong critique.

These support course objective 2 (conduct a review using AI). Episode 3 applies the same review skills to code.

## Before class

**Instructor**
- [ ] Make a **student copy** of the survey that removes the instructor-only parts ("Purpose (for instructors)", the instructor notes inside questions, and the "Instructor Appendix"). Otherwise the AI reads the answers to the exercise, including the critique prompts. Suggested name: `course_materials/customer_survey_student.md`.
- [ ] Check that Copilot Chat opens in VS Code (⌃⌘I on a Mac) and that **Ask** mode is available.
- [ ] Open a Google Form in the browser, signed in, in case you demo Gemini's "Help me create a form". If your account doesn't have it, use any chatbot.
- [ ] Have `wonder_chocolate.pdf` (the company logo) ready to show.

**Learners**
- [ ] Clone the course repository and open it in VS Code.
- [ ] Sign in to GitHub Copilot in VS Code.

## Timeline

| Time | Min | Segment | Mode |
|---|---|---|---|
| 0:00 | 8 | 1. Meet Wonder Chocolates | Instructor |
| 0:08 | 10 | 2. Review of LLM basics: prompts, tokens, context | Instructor + quick poll |
| 0:18 | 12 | 3. "Vibe" design of a survey | Hands-on + discussion |
| 0:30 | 13 | 4. Ask AI to critique an existing survey | Hands-on + discussion |
| 0:43 | 7 | 5. Summary of insights | Group discussion |
| 0:50 | 5 | 6. Summary and preview of Episode 3 | Instructor |

---

## 1. Meet Wonder Chocolates (0:00–0:08, 8 min)

**Goal:** give learners a scenario they will work with for the whole course.

**Talking points**
- Wonder Chocolates is a fictional, mid-sized premium chocolate maker. It sells through grocery stores, its own shops, and its website.
- **The problem:** sales are declining, and management doesn't know why.
- They want a customer survey that answers three questions:
  1. **Why** are sales declining?
  2. **Which** chocolate offerings are in higher demand?
  3. **How** does Wonder compare with the competitors its customers are considering?
- **Where the course goes from here.** Point out that each later episode works with this survey's data:

| Episode | What learners do with the survey |
|---|---|
| 3 | Write and review code that cleanses city, state, and ZIP code |
| 4 | Write tests for that cleansing code |
| 5 | Count the responses to each question |
| 6–7 | Analyze the sentiment of comments by state |

**Ask the room (1 min):** "If you were Wonder's CEO, what is the first question you would want answered?" Take two or three answers. Many will say something like "Is it price?" Point out that this is already a hypothesis, and a good survey tests hypotheses instead of assuming them.

---

## 2. Review of LLM basics (0:08–0:18, 10 min)

**Goal:** refresh the prerequisite LLM basics material and connect it to the exercises that follow. Keep this short, since learners have done the prerequisite course.

**Prompts.** Show the four prompting skills from `prompting_skills.md`:
1. Say what your role is and what the AI's role is.
2. Give enough context.
3. Make a specific request.
4. Be precise when you refer to other documents.

**Tokens (2 min)**
- LLMs read and write tokens. A token is about ¾ of an English word.
- Cost, speed, and limits are all counted in tokens.
- A 280-line survey is a few thousand tokens. That fits easily, but a whole repository may not.

**Context (4 min)**
- The **context** is everything the model sees for one answer: the system instructions, the conversation so far, attached files, and anything an agent reads on its own.
- The model knows nothing about your project except what is in its context.
- More context isn't always better. Unrelated files can distract the model or lead it to "discover" answers you didn't intend.
- **In VS Code:** `#file:` or drag-and-drop attaches a file. Ask mode answers questions. Agent mode can read other files and edit them on its own.
- **Rule for today:** use **Ask** mode and attach exactly the file you want reviewed. This makes results more repeatable and stops the AI from changing files.

**Quick poll (1 min):** "Has an AI ever confidently told you something about your own code that was wrong?" Most hands go up. Ask: "What was missing from its context?"

---

## 3. "Vibe" design of a survey (0:18–0:30, 12 min)

**Goal:** experience what an AI produces from a short, vague request, and learn to spot what is missing.

"Vibe" design means asking for a result in a sentence or two and accepting what looks right.

### Exercise (5 min, individually or in pairs)

Use Gemini's "Help me create a form" in Google Forms, or Copilot Chat, or any chatbot. Paste this prompt **exactly as written**:

> Create a customer survey for Wonder Chocolates. They want to know why this is happening, what chocolate offerings have larger demand, and how they compare with competitors.

Skim the result for two minutes.

### Discussion: what's present and what's not (7 min)

Ask: "What did the AI do well? What did it assume? What is missing?" Collect answers on the board in two columns.

**What usually appears**
- Questions that look professional and are grouped by topic
- Rating scales and multiple-choice options
- A thank-you message

**What is usually missing.** Prompt for these if learners don't raise them.

| Gap | Why it matters |
|---|---|
| What "this" means | The prompt never says sales are declining. The AI either guesses or ignores it. Ask: "What did your AI assume?" |
| Mapping questions to the three goals | Without it, you can't tell if the survey answers the business questions |
| Screening (who should answer?) | Non-customers dilute the results |
| Skip logic | Customers who are buying *more* shouldn't be asked why they buy *less* |
| Specific competitors | "Competitors" alone gives answers you can't act on |
| Balanced, fully labeled scales | Unbalanced scales bias the answers |
| Consent and privacy notice | This is an ethics requirement, especially for academics |
| Survey length and respondent burden | Long surveys get abandoned partway through |
| Plan for the data (format, analysis) | The results have to be analyzed later, starting in Episode 3 |

**Key point:** the output was plausible, not wrong. The gaps come from what the prompt didn't say. The AI fills gaps with confident guesses.

---

## 4. Ask AI to critique an existing survey (0:30–0:43, 13 min)

**Goal:** use the four prompting skills to get a focused, useful review, and then judge that review.

### Exercise (6 min, individually)

1. In VS Code, open Copilot Chat and switch to **Ask** mode.
2. Attach `customer_survey_student.md` (type `#file:` and pick it).
3. Paste this prompt:

> **Role:** You are an expert in survey methodology. I am a market researcher at Wonder Chocolates, a chocolate company whose sales are declining.
>
> **Context:** The attached survey, #file:customer_survey_student.md, is meant to answer three questions: (a) why sales are declining, (b) which chocolate offerings are in higher demand, and (c) how Wonder compares with the competitors its customers are considering.
>
> **Request:** Critique the survey. Look for: (1) questions that don't help answer (a), (b), or (c); (2) leading or double-barreled questions; (3) problems with question order or skip logic; (4) length and respondent burden; (5) important topics that are missing.
>
> **Format:** Do not rewrite the survey or edit any files. Give a table of the 8 most important problems, with columns: question number, problem, severity (high/medium/low), suggested fix.

4. While you wait, label each part of the prompt with the prompting skill it uses.

**Point out** how this prompt differs from the vibe prompt:
- It states roles.
- It defines "this" (declining sales).
- It names the file precisely.
- It lists specific criteria.
- It limits what the AI may do (no edits).
- It asks for a format that is easy to compare across learners.

### Discussion (7 min)

1. **Compare.** Have two or three learners share their top three problems. Did everyone get the same list? Why not? (The models are not deterministic, and small prompt changes matter.)
2. **Judge.** For each problem raised, ask the room: "Is it correct? Is it important? Is it specific to *this* survey, or is it generic advice?"
3. **Gaps.** Ask: "What did the AI miss?"

**Instructor answer key.** These are real problems in `customer_survey.md`. Use them to fill gaps in the discussion.

| Question | Problem | Severity |
|---|---|---|
| Q21 | Under-18 respondents are screened out at the **end**, after they have answered everything. Age screening and consent belong at the start. | High |
| Intro, Q22–Q24 | The intro says answers are "confidential", but city + ZIP + age could identify a respondent. There is no consent statement. | High |
| Q8, Q9 | These ask about changes "over the past year", but respondents who last bought 13–24 months ago (Q1) can't judge this. | Medium |
| Q3 → Q4 | Q3 only routes "About the same" to Q5. The routing for "more" is implied in Q4's text, which is easy to get wrong when building the form. | Medium |
| Q4 | "Switched to another brand" is an outcome, not a reason. It overlaps with Section E. | Medium |
| Q7 | "Healthier options (low sugar, vegan, etc.)" combines several attributes in one item (double-barreled). Q17's "Healthier options" is just as vague. | Medium |
| Q14 | Calling the bar "premium" may push price answers up (anchoring). | Low |
| Overall | 25 questions, several of them large grids. That may take more than 10 minutes, so test the length with a pilot. | Medium |
| Missing | Household income, dietary restrictions, how the respondent heard about Wonder, gift vs. self-purchase spending | Low–Medium |

**Common weaknesses of AI critique to name out loud**
- Generic advice that applies to any survey ("keep it short", "pilot test it").
- Suggestions that contradict a deliberate choice. For example, it may call the free-text location fields a flaw, but they are intentional so that Episode 3 has messy data to cleanse.
- Confident claims about question numbers that don't exist or are wrong. Always check against the document.

---

## 5. Summary of insights (0:43–0:50, 7 min)

Go around the room. Each learner (or pair) gives one insight in one sentence. Steer toward these:

1. **Vague prompts give confident guesses.** The AI filled in "this" without asking.
2. **Context is everything.** Naming the goals and attaching the exact file changed the quality of the answer.
3. **Constrain the AI's actions.** Using Ask mode and "do not edit" keeps you in charge of changes.
4. **The AI is a reviewer, not the authority.** Its critique was a mix of sharp, generic, and wrong points. A human still has to judge each one.
5. **Results vary between runs.** For repeatable results, keep the prompt, the context, and the mode the same.

---

## 6. Summary and preview of Episode 3 (0:50–0:55, 5 min)

**Recap**
- Wonder Chocolates and its three business questions are the running example for the course.
- Apply the four prompting skills on every request.
- "Vibe" output is a starting point, not a deliverable.
- AI review is useful when it is focused and when you check its claims.

**Next episode:** we move from reviewing a document to reviewing code. You will finish part of `src/draft_cleanse_survey.py`, which cleanses the city, state, and ZIP fields that this survey collects. Then you will ask the AI to review your changes using the same structured prompting you used today.

**Before Episode 3**
- [ ] Create a new git branch in your copy of the course repository.
- [ ] Open `src/draft_cleanse_survey.py` and read the docstring of `normalize_state`.
- [ ] Look at `data/customer_survey_responses.csv`. Find three rows where the city, state, or ZIP looks wrong.

---

## If you're short on time

- **Cut first:** the quick poll in Segment 2, and the side-by-side comparison in Segment 4.
- **Never cut:** the comparison of the vibe prompt with the structured prompt. It is the main lesson of the episode.
- **If AI tools fail in class:** show printed or screenshot outputs from a practice run and run the discussion from those.
