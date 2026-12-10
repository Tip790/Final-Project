# Plan: Honors Graduation Tracker

> Source PRD: `prd/honors-graduation-tracker.md`

## Architectural decisions

Durable decisions that apply across all phases:

- **Project**: Django project managed with uv. One project configuration package plus two apps: `accounts` and `tracker`.
- **Owning apps**:
  - `accounts`: custom user model, sign-up, login, logout, post-login redirect.
  - `tracker`: requirements, options, submissions, the progress-rules module, and all student and staff views.
- **URLs** (named, app-namespaced, integer pks):
  - `/` redirects by role: Students go to `tracker:my_tracker`, Staff and Admins go to the review queue.
  - `/accounts/signup/`, `/accounts/login/`, `/accounts/logout/` (`accounts:` namespace).
  - `/tracker/` is the logged-in student's own tracker. The student comes from `request.user`, never from the URL.
  - `/tracker/options/<pk>/submit/` submits proof toward an option.
  - `/tracker/submissions/<pk>/withdraw/` withdraws a pending submission.
  - `/submissions/<pk>/file/` is the authenticated file download.
  - `/staff/queue/` is the review queue.
  - `/staff/students/` is the student list (search, filter, sort, pagination by query parameters).
  - `/staff/students/<pk>/` is a student's tracker with staff actions.
  - `/staff/students/<pk>/credit/` adds credit on a student's behalf.
  - `/staff/submissions/<pk>/approve/`, `/staff/submissions/<pk>/reject/`, `/staff/submissions/<pk>/undo/` are the staff actions.
  - `/admin/` is Django's admin site.
- **Models**:
  - `User` (accounts): extends `AbstractUser` and is created before the first migration. First and last name are optional.
  - `Requirement`: name, description, `tier` (int), `points_needed` (int).
  - `RequirementOption`: FK to `Requirement` (one-to-many), name, `points` (int). M2M to `User` through `Submission`.
  - `Submission` (the through model): FK student (CASCADE), FK option (PROTECT), optional file, optional note, status (pending / approved / rejected / undone), optional feedback, `reviewed_by` (FK user, nullable, SET_NULL), `reviewed_at`, created timestamp, and a staff-credit marker. The same student and option may appear more than once.
  - `Requirement` → `RequirementOption` is PROTECT when submissions exist.
  - Completion is never stored. It is always calculated from approved submissions and the current requirement settings.
- **Roles**: Student is a regular user, Staff is `is_staff`, Admin is `is_superuser`. No groups or custom role field. Staff views require `is_staff`. Admin-only powers live in Django's admin site. Staff can log in there but have no model permissions.
- **Progress rules**: one plain Python module in `tracker` with no request or template dependencies. It is the main target of unit tests.
- **Files**: random, unguessable file names. PDF, PNG, JPG and JPEG only, up to 5 MB. Never served from public media URLs; anyone other than the owner or staff gets a 404.
- **Interaction pattern**: every action is first a normal POST-redirect form view. HTMX (`django-htmx`) is layered on top and returns a partial when the request comes from HTMX. Tracker actions re-render the whole grid. Queue actions swap or remove a row. Student list controls swap the results table.
- **Front end**: Django templates, Tailwind CSS, DaisyUI.
- **Tooling**: pytest with pytest-django (tests build their own data with fixtures and don't use the seed command). Ruff with default rules.

---

## Phase 1: Project skeleton and accounts

**User stories**: 1, 2, 3, 4, 6, 7, 58

### What to build

A running Django project with the custom user model in place before any migration. A visitor can sign up with a username, password and optional first and last name, then log in and log out. After login, Students land on a placeholder `/tracker/` page and Staff land on a placeholder `/staff/queue/` page. Every tracker and staff page redirects logged-out visitors to login, and staff pages refuse Students. A base layout loads Tailwind, DaisyUI and HTMX. pytest and Ruff are set up and pass.

### Acceptance criteria

- [ ] Project runs with uv. The custom user model is the initial migration.
- [ ] Sign-up creates a Student with an optional first and last name and shows validation errors for a taken username or a weak password.
- [ ] Login sends Students to `/tracker/` and Staff or Admins to `/staff/queue/`. `/` redirects the same way.
- [ ] Logged-out requests to tracker or staff URLs redirect to login.
- [ ] A Student requesting a staff URL is refused.
- [ ] Base template includes Tailwind, DaisyUI and HTMX.
- [ ] `pytest` and `ruff check` both pass, with tests for sign-up, the login redirects and access control.

---

## Phase 2: Read-only student tracker

**User stories**: 8, 9, 10, 11, 12, 13, 55, 56

### What to build

The `Requirement`, `RequirementOption` and `Submission` models, and the progress-rules module covering points earned per requirement (points from different options combine), completion, tier unlock status with blockers, and overall graduation status. `/tracker/` shows the student five requirement cards: points earned out of points needed, the available options and their point values, lock status with what must be finished first, and a "cleared to graduate" banner once everything is complete. An idempotent seed command creates the initial requirements and options, demo Student, Staff and Admin accounts, and sample submissions. The samples include approved ones (so partial progress shows) and **pending ones** (so later staff phases have data to demo).

### Acceptance criteria

- [ ] Models and migrations match the architectural decisions, including the M2M from option to user through `Submission`.
- [ ] Rules module unit tests cover combined points (one core class plus one language completes Distinction Path), completion, tier locking and blockers, and graduation status.
- [ ] Tracker shows all five cards with points X / Y, options with point values, lock status and blockers.
- [ ] A student with every requirement complete sees the cleared-to-graduate indicator.
- [ ] Seed command creates the initial data table from the PRD, the demo accounts, and both approved and pending sample submissions.
- [ ] Running the seed command twice creates no duplicates.

---

## Phase 3: Student submission lifecycle

**User stories**: 5, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 57

### What to build

A student can submit proof toward a specific option from their tracker: a file, a note, or both. The form rejects an empty submission, bad file types and files over 5 MB, and stores files under random names. The rules module decides whether the student may submit (tier unlocked, requirement not complete, approved plus pending points below the target) and gives a plain-language reason when they can't. Pending submissions appear on their card. The student can withdraw their own pending submissions, which deletes the file. Approved, rejected and undone submissions can't be withdrawn. Files are served only through the authenticated file view: the owner and staff get the file, anyone else gets a 404. Each action works without JavaScript and, through HTMX, re-renders the whole tracker grid in place.

### Acceptance criteria

- [ ] Submission requires a file or a note. Only PDF, PNG, JPG and JPEG up to 5 MB are accepted. Stored file names are random.
- [ ] Submitting to a locked requirement, a complete requirement, or one already at its point target (counting pending) is refused with a plain-language reason. Rules module tests cover each case.
- [ ] Pending submissions show on the card.
- [ ] A student can withdraw their own pending submission, and the file is removed from storage.
- [ ] Withdrawing an approved, rejected or undone submission, or another student's submission, is refused.
- [ ] The file view returns the file to the owner and to staff, and a 404 to other students.
- [ ] Without HTMX, submit and withdraw POST and redirect. With HTMX, they return the re-rendered tracker grid.

---

## Phase 4: Staff review queue

**User stories**: 24, 25, 26, 27, 28, 29, 30, 31, 32, 45

### What to build

`/staff/queue/` lists every pending submission from **active** students, oldest first, with a link to each uploaded file. Staff can approve, or reject with optional feedback. Both actions record `reviewed_by` and `reviewed_at`. Approval is refused when the submission's tier is currently locked. The student then sees approved progress, or a rejected submission with its feedback, and can submit again after a rejection. Deactivated students never appear in the queue. With HTMX, each action removes the row in place.

### Acceptance criteria

- [ ] Queue shows only pending submissions from active students, oldest first, with file links.
- [ ] Approve and reject set the status and record `reviewed_by` and `reviewed_at`. Reject stores the optional feedback.
- [ ] Approving a pending submission in a locked tier is refused.
- [ ] The student's tracker shows rejection feedback, and the student can resubmit afterward.
- [ ] Submissions from inactive students are hidden from the queue (tested).
- [ ] Without HTMX, actions POST and redirect to the queue. With HTMX, the row is removed in place.
- [ ] Students are refused all queue URLs.

---

## Phase 5: Staff student detail and corrections

**User stories**: 33, 34, 35, 36, 37, 38

### What to build

`/staff/students/<pk>/` shows the same tracker grid the student sees, plus staff actions: approve and reject pending submissions, undo an approval (status becomes "undone"), and add credit on the student's behalf (an already-approved, staff-marked submission with a required note). Added credit obeys tier locks. After an undo, the rules module flags requirements that still have approved work in tiers that are now locked again, and the grid shows those out-of-order flags. Every action re-renders the whole grid through HTMX so lock changes appear on every card.

### Acceptance criteria

- [ ] Staff can view any active student's tracker with staff actions. Students are refused.
- [ ] Undo sets status to "undone" and records `reviewed_by` and `reviewed_at`. The student's points and locks recalculate.
- [ ] Add credit requires a note, creates an approved staff-credit submission, records the reviewer, and is refused in a locked tier.
- [ ] Rules module tests cover out-of-order detection after an undo. The grid shows those flags.
- [ ] Pending submissions in a re-locked tier can't be approved.
- [ ] Without HTMX, actions POST and redirect. With HTMX, they return the re-rendered grid.

---

## Phase 6: Staff student list

**User stories**: 39, 40, 41, 42, 43, 44

### What to build

`/staff/students/` lists active students with their progress, each linking to their detail page. Staff can search by username, first name or last name, filter by "has pending submissions" or "missing requirement: [choose one]", and sort by username (A–Z) or progress (requirements completed). The list shows 20 per page, and search, filter and sort are kept in the query string across pages. Hiding inactive students reuses the filtering from Phase 4. With HTMX, typing or changing a control swaps only the results table.

### Acceptance criteria

- [ ] Only active students are listed.
- [ ] Search matches username, first name or last name.
- [ ] "Has pending" and "missing requirement X" filters work, alone and combined with search.
- [ ] Sort by username and by progress both work.
- [ ] 20 per page. Pagination links keep the search, filter and sort parameters.
- [ ] Without HTMX, the page works as a GET form. With HTMX, only the results table is swapped as the user types or changes a control.

---

## Phase 7: Admin site and README

**User stories**: 46, 47, 48, 49, 50, 51, 52, 53, 54

### What to build

Register `Requirement`, `RequirementOption`, `Submission` and `User` in Django's admin site. Admins can edit requirement and option names, tiers and points, and progress recalculates immediately because completion is never stored. Deleting a requirement or option that has submissions is blocked. Deleting a student removes their submissions and uploaded files from storage. Deleting a staff reviewer keeps their reviewed submissions with the reviewer cleared. Admins can deactivate students and grant or remove staff status. Staff can log into the admin site but have no model permissions there. The README documents setup (uv, migrate, seed, run, test, lint), the demo accounts, and the fact that admin rule edits can move a complete student back to incomplete.

### Acceptance criteria

- [ ] Admins can edit requirements and options. A student's tracker reflects the new points or tiers immediately (tested).
- [ ] Deleting a requirement or option with submissions is blocked.
- [ ] Deleting a student deletes their submissions and their files from storage (tested).
- [ ] Deleting a reviewer leaves their submissions intact with `reviewed_by` cleared.
- [ ] Admins can deactivate users and toggle `is_staff`. Deactivated students disappear from staff pages.
- [ ] Staff accounts can open the admin site but can't view, edit or delete any model.
- [ ] README covers setup, the seed command, demo accounts, running tests and Ruff, and live recalculation after rule changes.
