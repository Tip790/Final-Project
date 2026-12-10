# CLAUDE.md

Honors Graduation Tracker: a Django web app for tracking honors students' graduation requirements and staff review of their progress.

## Stack

- Python and Django, managed with **uv**
- Django templates, Tailwind CSS, DaisyUI, HTMX (`django-htmx`)
- pytest with pytest-django; Ruff for linting and formatting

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
