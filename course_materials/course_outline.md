# AI-Assisted Python Programming: Course Outline

This document provides brief descriptions of the content of episodes (a teaching session lasting about 1 hour). Each numbered bullet is an episode.  

1. Course introduction and old school software engineering
   1. Course learning objectives.
   2. AI/ML background
      1. History
      2. Key concepts in neural networks
      3. Capabilities and limitations of LLMs
      4. AI ethics
   3. Old school software engineering
      1. Agile programming: specify, implement/test, evaluate
      2. Documentation: overall spec, module, function/method
      3. Design
      4. Tests

2. Running Example and AI Warmup
   1. Overview of "Wonder Chocolates"
   2. Review of LLM basics: prompts, tokens, contexxt
   3. "Vibe" design from Google forms.
      1. Discuss what's present and what's not
   4. Review an existing survey
      1. Ask AI to crtique @customer_survey.md
   5. Summary of insights
   6. Summary

3. AI Code Review and AI Pair Programming
   1. Setup
      1. Set up in VSCode
      2. ``git`` best practices (e.g., separate branch; use diff)
   2. Orientation on draft_clean_survey.py
      1. Structure
      2. Flow
      3. ``normalize_state``
      4. debugger
   3. Exercises
      1. Write code for "TODO 1" and "TODO 2" in ``normalize_state``.
      2. Try running the program: ``python -m src.draft_clean_survey``
      3. Any errors? What fixes required.
      4. AI code review: "Please review my changes to @draft_clean_state.py"
      5. Try running the program: ``python -m src.draft_clean_survey``
      6. Repond to the recommendations
      7. Ask AI to fix the remaining TODOs.

4. AI-Assisted implementation of unit tests
   1. Theory of software testing
      1. A test is a boolean evaluation that is False if there is an error
      2. Write 2 tests for the correctness of state names
      3. Testing with pytest
      4. Considerations for tests: coverage, not "brittle", robust (not "flakey"), computationally efficient
   2. AI generation of tests
      1. AI tests for ``normalize_state``. 
   3. Issues with AI generated tests

5. Assisted small feature implementation
   1. Scope: function/method or small refactor
   2. Problem: Two level CSV file: (a) question, (b) count of each response and none
   3. Write a python application that takes as arguments the input and output file and provides status update on progress
   4. Have AI review your implementation
   5. AI writes tests

6. Assists for large feature: Part 1
   1. Scope: Sentiment analysis of customer comments with colorized plot of trend by state in the US
      1. What is sentiment analysis and how it works programmatically.
      2. Aggregating sentimemnt, like across zipcodes
      3. Why do sentiment analysis algorithmically instead of via LLM: (a) deterministic, (b) cost, (c) pedagogy.
   2. Application: point to directory of survey results
   3. Write specification
      1. What we want
      2. Requirements in terms of dependencies
   4. Review for: completeness, ambiguities, consistency

7. Assists for large features: Part 2
   1. Write a plan and review
   2. Execute each step of the plan.
   3. Uses of specifications: documentation, refactoring, sustainability

8. Using the specification
   1. Documentation
   2. Refactoring
   3. Sustainability

9. Course review
   1. Summary
   2. What's next: Skills, Agents
