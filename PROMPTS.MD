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

## 2026-12-10 — Committed the reflection, filled out CLAUDE.md from the plan's phases, and pushed

### Prompts
1. Commit and push REFLECTION.MD
2. append CLAUDE.MD as well then commit as "Finished CLAUDE.MD"
3. add some of the most important lines from the other phases to CLAUDE.MD
4. push it
5. now append this to PROMPTS.MD then commit and push as well

### Summary
- **Outcome:** Committed and pushed `REFLECTION.MD` (`fca2e3d`). Added "Key rules" and "Commands" sections to `CLAUDE.md`, and three more lines under Architecture decisions, all drawn from the plan's architectural decisions and phase acceptance criteria. Committed as "Finished CLAUDE.MD" (`13bf6ee`) and pushed. This log entry was committed and pushed too.
- **Deviations:** Prompt 2 asked to commit `CLAUDE.md`, but the file had no changes, so there was nothing to commit. The agent asked what to add and whether to push. Prompt 3 answered the first question. The agent committed without pushing until prompt 4 said to.
- **Sideways:** The new `CLAUDE.md` content brings back the project-structure and feature-specific rules (app names, `tracker/progress.py`, completion never stored, 404 file access, staff with no admin permissions, tests not using seed). These had been removed from the first CLAUDE.md on purpose in the planning session. This time they were added because the user asked for them. The agent checked that the referenced files and the `seed` command exist but didn't run any of the listed commands.

## 2026-12-10 — Implemented Phase 7: admin site, file cleanup on delete, README, and a list-style tracker layout

### Prompts
1. `/implement @prd/honors-graduation-tracker.md  @plans/honors-graduation-tracker.md  implement Phase 7`
2. approved
3. approved, make it pass
4. finish phase 7
5. the manual check passed, but can you change the tracker website to display the requirements as a line with dropdowns to submit, instead of the boxes we have right now.
6. looks way better, continue with the rest of phase 7

### Summary
- **Outcome:** Built one behavior with TDD, RED on an assertion and then GREEN after approval: deleting a student with the admin's bulk "delete selected" action removes their submissions and their uploaded files from storage, and leaves other students' files alone. It is a `post_delete` receiver on `Submission` in `tracker/signals.py` (loaded from `TrackerConfig.ready()`), which deletes the file only after the transaction commits, so it covers CASCADE, bulk deletes and single deletes. Then built the rest normally: admin registrations for `Requirement` (tier and points editable in the list, options inline), `RequirementOption` and `Submission` (filters, search, and the file shown as a link to the authenticated file view rather than a public media URL), plus list columns and filters on the `User` admin. Six more tests in `tracker/tests/test_admin.py` drive the real admin pages: points and tier edits recalculate progress immediately (including a complete student going back to incomplete), requirements and options with submissions can't be deleted, deleting a reviewer keeps their reviews with `reviewed_by` cleared, admins can deactivate students and toggle staff status (with the effect on staff pages), staff can open `/admin/` but get 403 on every model page, and admins can open every admin page. The README now covers setup, seeding, demo accounts, the rules, live recalculation after admin edits, admin protections, file privacy, and the test and lint commands. After the manual check, the tracker grid was redesigned at my request: requirements are now one stacked list of lines (tier, name, progress bar, points, status badge) that drop down to show details, submissions and the per-option submit forms. A small script in `base.html` keeps open lines open across HTMX re-renders, and a line with a form error opens itself (one new test). The staff detail page shares the template, so it got the same layout. `requirement_card.html` was replaced by `requirement_row.html`. 128 tests pass, and `ruff check`, `ruff format --check`, `manage.py check` and the missing-migrations check are clean. The manual browser check passed.
- **Deviations:** I approved the single TDD behavior and its test as proposed, including the agent's view that the other Phase 7 criteria (PROTECT, SET_NULL, live recalculation, staff admin permissions) would pass at once and so weren't TDD candidates. After the manual check passed, I asked for a layout change outside the plan: requirements as lines with dropdowns instead of cards. The agent read this as a vertical list of expandable lines and offered a horizontal timeline or a single option dropdown as alternatives. I accepted the list layout.
- **Sideways:** Nothing failed. The new admin tests were first appended with imports in the middle of the file (`noqa: E402`), which the agent moved to the top before running them. The student withdraw view still deletes its file straight away, so the new receiver's later delete finds nothing; Django ignores the missing file, and the view was left as it was so its approved Phase 3 test still holds. The new layout was checked by tests and by my own look in the browser; the agent did not view it in a browser itself.

## 2026-12-10 — Implemented Phase 6: staff student list (search, filters, sort, pagination, HTMX)

### Prompts
1. `/implement @prd/honors-graduation-tracker.md  @plans/honors-graduation-tracker.md implement phase 6`
2. yes, approved
3. approve, make it pass
4. approve, continue to behavior 2
5. approve, make it pass
6. approve, continue to behavior 3
7. approve, make it pass
8. finish phase 6
9. manual check passed, write PROMPTS.md then commit to github

### Summary
- **Outcome:** Built three behaviors with TDD, each RED on an assertion and then GREEN after approval: (1) `/staff/students/` lists only active, non-staff users (default username A–Z) and `?q=` matches username, first name or last name, ignoring case; (2) `?pending=1` keeps students with a pending submission and `?missing=<requirement pk>` keeps students who have not completed that requirement, alone and combined with search, with completion worked out from approved points by the new `completed_requirements_by_student()` in `tracker/progress.py` (mixed options combine; undone, rejected and pending work counts for nothing; a locked requirement still counts as missing); (3) `?sort=progress` orders by requirements completed, most first, with ties A–Z. Then built the rest normally: the page with a search box, "Missing requirement" and "Sort by" dropdowns, a "Has pending submissions" checkbox, Apply and Clear; a results partial with a student count, name, username, an "N of 5" progress bar, a pending-count badge, links to the student detail page, and an empty state; 20 per page with Previous/Next links built by Django's `{% querystring %}` so search, filter and sort are kept; HTMX on the form (300 ms after typing, on any change, or on submit) and on page links that swaps only `#student-results` and pushes the URL; the full page for HTMX history-restore requests and `Vary: HX-Request`; bad `missing`, `sort` and `page` values are ignored; and a "Students" link in the staff nav. Tests cover access (login redirect, student 403, admin allowed), pagination and kept parameters, page contents, the HTMX partial, and a rules test checking the bulk count against each student's tracker. 120 tests pass, and `ruff check`, `ruff format --check`, `manage.py check` and the missing-migrations check are clean. The manual browser check passed.
- **Deviations:** None from the recommendations. I approved all three behaviors and tests as proposed, including the agent's choices of the `pending=1` and `missing=<pk>` parameter names, that a locked requirement counts as missing, and that progress sort puts the most complete students first (the agent offered least complete first as the alternative).
- **Sideways:** Nothing failed. Before the first test the agent added a stub URL, view and template so the test would fail on an assertion rather than `NoReverseMatch`. The "missing" filter and progress sort run in Python over every matching active student, which the agent noted as an acceptable trade-off for the program's size. The seed has only one demo student, so the manual check needed a shell one-liner to create 25 extra students for pagination and sorting. `ruff format` reformatted one file.

## 2026-12-10 — Implemented Phase 5: staff student detail and corrections (undo, add credit, out-of-order flags)

### Prompts
1. `/implement @prd/honors-graduation-tracker.md  @plans/honors-graduation-tracker.md  implement Phase 5`
2. yes, approved
3. approve
4. approve, continue to behavior 2
5. approve, make it pass
6. approve, continue to behavior 3
7. approve
8. continue with the rest of phase 5
9. manual check passed, write PROMPTS.md then commit to github

### Summary
- **Outcome:** Built three behaviors with TDD, each RED on an assertion and then GREEN after approval: (1) the rules module flags a requirement as out of order when its tier is locked again but it still has approved points (`out_of_order` on `RequirementProgress`, set in `apply_tier_locks()`); (2) staff undo of an approved submission at `/staff/submissions/<pk>/undo/` sets it to `undone`, records `reviewed_by` and `reviewed_at`, keeps existing feedback, redirects to the student's detail page, and the student's points and locks recalculate; anything not approved is a 404; (3) add credit at `/staff/students/<pk>/credit/` creates an approved, `staff_credit` submission with a required note and the reviewer recorded, and is refused with a reason in a locked tier (`can_add_credit` in `tracker/progress.py`). Then built the rest normally: the staff detail page `/staff/students/<pk>/` (403 for students, 404 for inactive students and staff accounts) showing the same grid with Approve/Reject, Undo approval, a per-card credit form on unlocked cards, a "Staff credit" badge and staff-only out-of-order warnings; approve and reject now return to the detail page (or its re-rendered grid with HTMX) when posted with `return_to=student`, and a refused approval there shows the reason above the grid; queue rows link to the student's detail page. `can_approve` and `can_add_credit` share one `staff_tier_check()`. 103 tests pass, and `ruff check`, `ruff format --check`, `manage.py check` and the missing-migrations check are clean. The manual browser check passed.
- **Deviations:** None from the recommendations. I approved all three behaviors and tests as proposed, including the agent's choices that out-of-order means "locked with any approved points" (so a half-done Seminars requirement is flagged too), that undo redirects to the student detail page and keeps feedback, that refused credit re-renders the page with a 200 rather than redirecting, and that credit is not refused for an already-complete requirement.
- **Sideways:** Behavior 2's first run failed on scaffolding (`NoReverseMatch`), and the agent had also written two test functions for one behavior, breaking the one-test rule; it folded the 404 check into the single test and added a stub view before getting a real RED. For behavior 3 the agent added the stub URL and view before the first run to avoid the same `NoReverseMatch`. Ruff flagged four `[...][0]` template checks in the new tests (RUF015), which were rewritten as `response.templates[0].name`; `ruff format` reformatted 3 files. Out-of-order warnings show to staff only, and undoing seeded data then re-running `seed` recreates the approved Intro (the known Phase 2 seed-matching behavior).

## 2026-12-10 — Implemented Phase 4: staff review queue (approve, reject, tier-lock refusal, feedback)

### Prompts
1. `/implement @prd/honors-graduation-tracker.md  @plans/honors-graduation-tracker.md  implement Phase 4`
2. approved, continue
3. approved, continue
4. approve, continue to behavior 2
5. make it pass
6. continue
7. approve, make it pass
8. continue with the rest of phase 4
9. make sure staff feedback on approval shows to the student as well
10. manual check passed, write PROMPTS.md then commit to github

### Summary
- **Outcome:** Built three behaviors with TDD, each RED on an assertion and then GREEN after approval: (1) `/staff/queue/` lists only pending submissions from active students, oldest first; (2) approve and reject set the status and record `reviewed_by` and `reviewed_at`, and reject saves optional feedback; (3) approving in a locked tier is refused with a plain-language reason naming the blockers, and the same submission becomes approvable once lower tiers are complete. The lock rule is `can_approve()` in `tracker/progress.py` (with a shared `requirement_progress()` helper that `can_submit` now uses). Then built the rest normally: a queue table (student, requirement/option/points/tier, date, note, file link, one feedback box with Approve and Reject buttons, an empty state); POST-redirect fallbacks, with Django messages now shown in `base.html`; HTMX that removes the row in place on success and keeps the row with the reason on a refused approval; only pending submissions can be reviewed (others 404); students get 403, logged-out visitors go to login, GET gives 405. Tests also cover the student seeing rejection feedback and resubmitting afterward. 76 tests pass, and `ruff check`, `ruff format --check`, `manage.py check` and the missing-migrations check are clean. The manual browser check passed.
- **Deviations:** I approved all three behaviors and tests as proposed, including the agent's choices that a refused approval redirects with a flash message (not an error status) and that reject is allowed in any tier. After the build, I asked for staff feedback on approvals to show to the student too, which goes beyond the PRD (it only mentions rejection feedback). Approve now saves optional feedback, the queue row shares one feedback box between both buttons, and approval feedback shows in green on the student's card (rejection stays red). This changed what behavior 2's approved test asserts (feedback saved instead of empty); the agent made the change on my direct request rather than sending it back for a separate re-approval.
- **Sideways:** On behavior 1 and behavior 2 the first run failed on scaffolding (`KeyError` for a missing context key, then `NoReverseMatch` for missing URLs), not an assertion; the agent added an empty context list and stub views and re-ran to get a real RED. Behavior 3's test first had a misleading comment ("Intro is still pending" when no Intro submission existed) and two awkward setup loops; both were tidied before the test was shown. The manual check for a locked-tier refusal needs a shell one-liner, because students can't submit to locked tiers and the admin site isn't set up until Phase 7. `ruff format` reformatted one file.

## 2026-12-10 — Implemented Phase 3: student submission lifecycle (submit, withdraw, secure file access)

### Prompts
1. `/implement @prd/honors-graduation-tracker.md  @plans/honors-graduation-tracker.md  implement Phase 3`
2. yes, approved
3. approve, make it pass
4. approve, continue to behavior 2
5. approve, keep 404, make it pass
6. move to behavior 3
7. what qualifies as a note-only submission in this case?
8. can we write the test to let note-only submission not return 404?
9. (answer to the agent's multiple-choice question about what a note-only submission's file URL should return) The note-only submission should go through and not fail if it doesn't have an attached file
10. I see, approve the test
11. continue with the rest of phase 3
12. manual check passed, write PROMPTS.md then commit to github

### Summary
- **Outcome:** Built three behaviors with TDD, each RED on an assertion and then GREEN after approval: (1) `can_submit` in `tracker/progress.py` refuses a locked tier (naming the blockers), a complete requirement, or a requirement whose approved plus pending points already reach the target, each with a plain-language reason; (2) a student can withdraw only their own pending submission, which deletes the row and its file, and every other withdraw (approved, rejected, undone, or another student's) is a 404; (3) the file view at `/submissions/<pk>/file/` serves the file to its owner and staff, gives a 404 to other students and to submissions with no file, and sends logged-out visitors to login. Then built the rest normally: random upload names and PDF/PNG/JPG/JPEG plus 5 MB validators on the model (migration `0002`), a `SubmissionForm` requiring a file or a note, the submit view, HTMX grid re-renders for submit and withdraw with POST-redirect fallbacks, and cards showing "+N pending", a "Pending review" badge, the student's submissions (status, note, file link, feedback, Withdraw on pending ones), one submit form per option, and the reason when a card can't take submissions. `MEDIA_ROOT` was added (with `media/` gitignored) and an autouse fixture keeps test uploads in a temp folder. 56 tests pass, and `ruff check`, `ruff format --check`, `manage.py check` and the missing-migrations check are clean. The manual browser check passed.
- **Deviations:** I approved all three behaviors and tests, and kept 404 (rather than 403) for every refused withdraw. On behavior 3 I asked what "note-only submission" meant and whether it could avoid a 404, because I read the 404 as the submission itself failing. The agent explained that submitting a note-only proof works (PRD story 16) and that the 404 applies only to the file-download URL, which has nothing to serve, so I kept the test as written. At the agent's suggestion, the note-only case in the test was given a real note so its data matched its name; the assertions did not change.
- **Sideways:** The agent's first description of the note-only case didn't make clear that the 404 was from the download URL, not from submitting, which caused two rounds of clarification; the test's `note_only` submission also had no note at first. A test written during the normal build caught a real bug: a refused submission (such as one posted to a now-locked requirement) had nowhere to show its reason, because a refused card renders no form. The reason now shows in an alert above the grid. An edit script failed at first because a bare `python` isn't on PATH and was rerun with `uv run python`. `ruff format` reformatted 3 files.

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