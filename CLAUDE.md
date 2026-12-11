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

## References

- PRD: `prd/honors-graduation-tracker.md`
- Plan: `plans/honors-graduation-tracker.md`
- Prototypes: `prototypes/` (reference only; do not promote into production code)
