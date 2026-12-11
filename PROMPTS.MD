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

## 2026-12-10 — Implemented Phase 2: models, progress rules, read-only student tracker, and seed command

### Prompts
1. `/implement @prd/honors-graduation-tracker.md @plans/honors-graduation-tracker.md phase 2`
2. yes, approved
3. continue
4. approve, continue to behavior 2
5. make it pass!
6. approve, continue to behavior 3
7. make it pass as written
8. keep as is, continue with the rest of phase 2
9. manual check passed, write PROMPTS.md then commit to github

### Summary
- **Outcome:** Added the `Requirement`, `RequirementOption` and `Submission` models, with the option-to-user many-to-many through `Submission`, PROTECT on options and requirements, CASCADE on student and SET_NULL on reviewer. Added the progress-rules module `tracker/progress.py`. Built three behaviors with TDD, each RED on an assertion and then GREEN after approval: (1) points from different options of one requirement combine and only approved submissions count, (2) a tier is locked until every lower-tier requirement is complete, with the incomplete ones named as blockers, and (3) running the `seed` command twice creates no duplicates. Then built the rest normally: completed count and cleared-to-graduate status in the rules module; the `/tracker/` page with an "N of 5 complete" bar, five requirement cards (status badge, points X / Y, options with point values, "Finish first" blockers) and a cleared-to-graduate banner, with the grid in reusable partials; and seed contents (PRD requirement table, demo `student`/`staff`/`admin` accounts with password `honors-demo-pass`, two approved and two pending samples, no overwriting of admin edits). Tracker tests now share a `program` fixture and `submit` helper in `tracker/tests/conftest.py`. 38 tests pass, and `ruff check`, `ruff format --check`, `manage.py check` and the missing-migrations check are clean. The manual browser check passed.
- **Deviations:** None from the recommendations. I approved all three TDD behaviors and tests as proposed. When offered, I kept blockers as requirement names rather than model objects, and kept the seed test at exactly 3 users (one demo student) rather than adding extra demo students for Phase 6. I also kept the seed's submission matching as (student, option, status, note), knowing that a seeded pending submission approved by staff will be recreated as a new pending copy on the next seed.
- **Sideways:** Ruff's default rules flagged implicit string concatenation in the seed descriptions (ISC004) and mutable list attributes in model `Meta` classes (RUF012). These were fixed by adding parentheses and switching to tuples. The tuple change made Django detect a no-op `0002` migration, so the uncommitted `0001_initial.py` was deleted and regenerated instead. A PowerShell `Set-Content -Encoding` call failed partway through a multi-file edit and was redone with the Edit tool. A shell smoke test of `/tracker/` first returned 400 because the test client's `testserver` host isn't in `ALLOWED_HOSTS` outside pytest, and was rerun with a `localhost` host header.

## 2026-12-10 — Implemented Phase 1: project skeleton, accounts, role redirects, and staff access control

### Prompts
1. `/implement @prd/honors-graduation-tracker.md  @plans/honors-graduation-tracker.md  implement Phase 1`
2. yes, approved
3. approve, continue
4. keep is_staff, continue to behavior 2
5. approve, keep 403, continue
6. continue with the rest of phase 1
7. write the PROMPTS.MD then commit to github

### Summary
- **Outcome:** Set up the Django 6.1.4 project with uv (`config` package, `accounts` and `tracker` apps), with the custom `accounts.User` as the first migration. Built two behaviors with TDD, each RED on an assertion and then GREEN after approval: (1) login and `/` send Students to `/tracker/` and Staff/Admins to `/staff/queue/`, and (2) a `staff_required` decorator that sends logged-out visitors to login and gives non-staff users a 403. Then built the rest of the phase normally: sign-up with optional first and last name and no email, Django login and logout, login-required `/tracker/`, placeholder tracker and queue pages, and a base layout with DaisyUI and Tailwind from a CDN plus HTMX from django-htmx's own copy. Added pytest-django and Ruff config in `pyproject.toml`. 16 tests pass, and `ruff check`, `ruff format --check`, `manage.py check`, and the missing-migrations check are all clean.
- **Deviations:** None from the recommendations. I approved both TDD behaviors and both tests as proposed. When asked, I kept the role check as `is_staff` only, so a superuser without `is_staff` would be treated as a Student. I also kept 403 rather than 404 for Students on staff pages. Step 5 asked for confirmation that the manual browser check passed; I didn't state that it passed, and asked for the log and the commit instead.
- **Sideways:** The first `uv add` failed with a TLS certificate error from PyPI ("invalid peer certificate: UnknownIssuer") and was rerun with `--system-certs`. Ruff flagged unused imports in the stub `tracker/models.py` and `tracker/admin.py` that `startapp` created; they were replaced with placeholder docstrings. The `ruff format` pass reformatted 9 files, including the generated `settings.py` and `manage.py`.

## 2026-12-10 — Researched existing graduation trackers and how their common patterns fit the project

### Prompts
1. `/research Find graduation trackers and find common trends among them and how they might benefit the project.`
2. Append to PROMPTS.MD then commit and push to github

### Summary
- **Outcome:** A background agent read the PRD and plan, then reviewed Degree Works, Stellic, uAchieve, EAB Navigate, Workday Student, eight honors programs' requirement pages, and open-source degree-audit code (Penn Labs, GraduateNU, Gobbldygook) against primary sources. It wrote `research/graduation-trackers.md` (new `research/` folder, since the repo had no notes convention) with cited trends and recommendations marked adopt now / consider later / out of scope. Top recommendations, all fitting the PRD with no new models: a per-card status badge plus an "N of 5 complete" bar, flagging staff credit and undo on the tracker, a "points still needed" hint from the rules module, proof guidance in requirement descriptions, and a pending-count badge on the staff queue link. Committed together with the previous session's uncommitted `CLAUDE.md` and log entry, and pushed to GitHub.
- **Deviations:** None. No recommendations were adopted into the PRD or plan yet; the note is reference only. Requiring rejection feedback was listed as "consider later" because it would change a PRD decision.
- **Sideways:** Some sources could not be verified at the primary level: Coursedog has no public docs (not reviewed), Ellucian/Stellic/EAB user guides sit behind logins (university help pages used instead), and a few Workday and Degree Works details came only from search snippets. These gaps are marked in the note. When logging this session, the agent ran the commit and push in parallel with the log edit; the edit failed on a whitespace mismatch, so the first commit went out without this entry and it was pushed in a follow-up commit.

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