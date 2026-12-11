# CLAUDE.md

Honors Graduation Tracker: a Django web app for tracking honors students' graduation requirements and staff review of their progress.

## Stack

- Python 3.14 and Django 6.1, managed with **uv** (dependencies in `pyproject.toml`, locked in `uv.lock`)
- SQLite database for development
- Django templates; Tailwind CSS v4 and DaisyUI 5 loaded from a CDN (no front-end build step)
- HTMX via `django-htmx` (middleware plus its bundled script)
- pytest with pytest-django; Ruff with default rules for linting and formatting (config in `pyproject.toml`)

## Architecture decisions

- Custom user model extending `AbstractUser`, created before the first migration.
- Roles use Django's built-in flags only: Student (regular user), Staff (`is_staff`), Admin (`is_superuser`).
- Admin-only management is done through Django's built-in admin site.
- Business rules live in plain Python with no request or template dependencies.
- Views are built as standard form views that redirect after POST first; HTMX is layered on top.
- Two apps: `accounts` (user model, sign-up, login, role redirect) and `tracker` (requirements, options, submissions, progress rules, all student and staff views).
- Progress rules live in `tracker/progress.py` and are the main target of unit tests.
- Completion is never stored. It is always calculated from approved submissions and the current requirement settings, so admin rule edits take effect immediately.

## Key rules

- The student tracker (`/tracker/`) takes the student from `request.user`, never from the URL.
- Staff views require `is_staff`. Staff can log into the admin site but have no model permissions there.
- Submission statuses: pending, approved, rejected, undone. Only the owner can withdraw, and only while pending (this deletes the file).
- Students can't submit to a locked tier, a complete requirement, or one already at its point target (counting pending).
- Approving or adding staff credit is refused in a locked tier. Staff credit requires a note.
- After an undo, requirements with approved work in a re-locked tier are flagged as out of order.
- Uploads: PDF, PNG, JPG or JPEG, up to 5 MB, stored under random names. Served only through the authenticated file view: owner and staff get the file, everyone else gets a 404.
- Inactive students are hidden from every staff page (queue and student list).
- Deleting a requirement or option with submissions is blocked (PROTECT). Deleting a student removes their submissions and files. Deleting a reviewer keeps their submissions with `reviewed_by` cleared.
- HTMX partials: tracker actions re-render the whole grid, queue actions remove the row, student list controls swap the results table.

## Commands

- `uv run python manage.py migrate`, then `uv run python manage.py seed` (idempotent: requirements, options, demo accounts, sample submissions)
- `uv run python manage.py runserver`
- `uv run pytest` (tests build their own data with fixtures, not the seed command)
- `uv run ruff check` and `uv run ruff format`

## References

- PRD: `prd/honors-graduation-tracker.md`
- Plan: `plans/honors-graduation-tracker.md`
- Prototypes: `prototypes/` (reference only; do not promote into production code)
