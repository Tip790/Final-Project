# PROMPTS.md — AI Usage Log

This file is the record of AI use on this codebase. At the end of every
agent session, direct the agent to write the session log with this prompt:

> Append a session log to PROMPTS.md at the repo root, under today's date,
> newest entry at the top. Record every prompt I gave you this session, in
> order, including any corrections. End the entry with a short summary:
> the outcome, any places where I deviated from a recommended answer or
> asked follow-up questions, and anything that went sideways.

Two rules:

- Entries are added only by that prompt, never unprompted.
- New entries go at the top. Never rewrite or delete an old entry — the
  log is part of your work, and an honest log of a session that went
  sideways is worth more than a tidy one.

Each entry has this shape:

    ## YYYY-MM-DD — <one-line summary>

    ### Prompts
    1. ...

    ### Summary
    - **Outcome:** what was built and what was kept
    - **Deviations:** recommendations overridden, follow-up questions asked
    - **Sideways:** failures, wrong turns, and how they were caught

## 2026-12-10 — Turned the PRD into a phased implementation plan and wrote the initial CLAUDE.md

### Prompts
1. `/prd-to-plan @prd/honors-graduation-tracker.md`
2. merge 3 and 4 and then give suggestions
3. apply suggestions 3 and 6 then write the plan
4. Create the initial CLAUDE.md for this project. Keep it to about 20-30 lines. Include only: (1) a one-line project description, (2) the approved technology stack and package manager, (3) durable, project-wide architecture decisions already established in the PRD, (4) short pointers to the PRD, plan, and prototypes instead of repeating their details. Do not add commands yet because the project tooling has not been installed or verified. Do not predict project structure, paths, template conventions, URL conventions, or testing commands that do not exist yet. Do not copy business requirements, user stories, implementation phases, rejected alternatives, or detailed feature rules into CLAUDE.md. Do not invent new architectural conventions.
5. This CLAUDE.md is too detailed. Reduce it to about 20-30 lines. Remove feature-specific business rules and anything that predicts commands or project structure. Keep only the project description, technology stack, document pointers, and durable architecture decisions from the PRD.
6. append PROMPTS.MD follow it's instructions

### Summary
- **Outcome:** Broke the PRD into vertical-slice phases and wrote `plans/honors-graduation-tracker.md`, with 7 phases. Its header records the fixed architectural decisions (URLs, models and what happens on delete, roles, HTMX layered on POST-redirect views). Created a 21-line `CLAUDE.md` at the repo root with the description, stack, five architecture decisions, and pointers to the PRD, plan, and prototypes. No Django code was written and nothing was committed.
- **Deviations:**
  - The proposed breakdown had 8 phases. I merged Phase 3 (student submits proof) and Phase 4 (withdraw and secure file access) into one "student submission lifecycle" phase, then asked for further suggestions.
  - Of the six suggestions offered, I accepted two: move "inactive students hidden" (story 45) into the review queue phase, and have the seed command create pending submissions as well as approved ones. I declined the others: splitting Phase 2 into rules-only and UI, moving staff admin-permission checks into Phase 1, watching Phase 3's size, and building the student detail page before the queue.
  - The agent decided on its own, without asking, to add HTMX within each phase rather than in a final phase, and to introduce the `Submission` model in Phase 2. Both were stated in the proposal and not challenged.
- **Sideways:** The first CLAUDE.md went beyond the explicit constraints in prompt 4. It named the `accounts` and `tracker` apps and the location of the progress-rules module (predicting project structure), and included feature-specific rules (completion never stored, authenticated file serving with 404s, staff having no admin permissions, tests not depending on the seed command). I caught this and asked for a reduction. The revised version removed those. It kept "business rules live in plain Python," a broader version of the PRD's progress-rules decision, which was flagged as the one line to cut if only word-for-word PRD decisions are wanted.

## 2026-12-10 — Grilled the Honors Graduation Tracker design, prototyped the progress model, wrote the PRD

### Prompts
1. `/grill-me @project-idea.md`
2. C Hybrid Checklist with rules
3. B and the rules are correct
4. `/prototype Question 3`
5. Let's go with B the Requiremnt Options with counts, but for Tab 3, mixed classes should combine and for Tab 5, the later approvals should stay but be flagged. For Tab 2, make it so Honors Seminars can be taken before The Honors Distinction path.
6. C,Keep as is, I misread
7. go with A, the built in flags
8. go with A but username + password, no email
9. B, and the file rules are fine
10. B with the tier locks,  and yes to reviewed-by fields and feedback
11. B
12. B plus the review queue, and yes to names
13. A
14. A works for now
15. B
16. C
17. B
18. C
19. A
20. `/to-prd`
21. Write this session log to PROMPTS.md according to its instructions.

### Summary
- **Outcome:** Resolved 17 design questions through the grill-me interview, covering the progress model, roles, accounts, submissions, staff tools, data safety, file privacy, HTMX, the many-to-many relationship, seeding, and app layout. Built a throwaway logic prototype at `prototypes/requirement-options-model.html` to test the Requirement → Options model with tiers. Wrote the PRD to `prd/honors-graduation-tracker.md`. No Django code was written and nothing was committed.
- **Deviations:**
  - Q3 (counting rule): chose Requirement → Options as recommended, but changed one rule after using the prototype. Points from different options of the same requirement now combine (1 core class + 1 language course completes the Distinction Path), where I had proposed "any one option meets its own count." The model became points-based.
  - Q4 (Seminars tier): asked for "Seminars before the Distinction Path," which led to a clarifying question. Resolved as "keep as is" (C) after realizing it was a misreading of the Tab 2 walkthrough. My recommendation had been D or C depending on intent.
  - Q6 (sign-up): accepted self sign-up but dropped the email field entirely (username + password only), and declined the school-email rule.
  - Q8 (staff powers): accepted "add credit on behalf of the student" with tier locks applied, and accepted reviewed-by fields and rejection feedback.
  - Q10 (staff dashboard): accepted the recommended trimmed list plus review queue, and added first and last name to sign-up.
  - Q12 (deleting students): accepted cascade delete "for now," suggesting it may be revisited later.
  - All other answers matched the recommendations.
- **Sideways:** In the first prototype, mixed paths did not combine. The user flagged this as wrong for Tab 3, and the prototype's model was reworked to points. The Tab 2 walkthrough also gave a misleading impression that Seminars were blocked by the Distinction Path, when they were only blocked by Intro, which caused a wasted clarification round (Q4). Three behaviors were assumed rather than asked (post-login redirects, graduation calculated rather than stored, default Ruff rules). These are noted in the PRD for the user to correct.