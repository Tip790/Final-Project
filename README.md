# Honors Graduation Tracker

CIDM 3312 Final Project. A Django web app where honors students track their five
graduation requirements and submit proof, and honors staff review submissions,
correct records, and find students who need attention.

- **Students** sign up, see their own tracker, submit proof (a file, a note, or
  both) and withdraw pending submissions.
- **Staff** (`is_staff`) use the review queue, the student list (search, filter,
  sort, pagination), and each student's tracker to approve, reject, undo approvals
  and add credit.
- **Admins** (`is_superuser`) have every staff power, plus Django's admin site at
  `/admin/` for editing requirements and options, deactivating or deleting
  students, and granting or removing staff status.

## Stack

Python 3.14, Django 6.1, SQLite, Django templates with Tailwind CSS and DaisyUI
from a CDN (no front-end build step), HTMX through `django-htmx`, pytest with
pytest-django, and Ruff. Dependencies are managed with [uv](https://docs.astral.sh/uv/).

## Setup

```sh
uv sync                              # install dependencies into .venv
uv run python manage.py migrate      # create the SQLite database
uv run python manage.py seed         # requirements, options, demo accounts, samples
uv run python manage.py runserver    # http://127.0.0.1:8000/
```

If `uv sync` fails with a TLS certificate error behind a school or corporate
network, rerun it with `uv sync --system-certs`.

The `seed` command is safe to run more than once: it uses get-or-create, so it
never makes duplicates and never overwrites requirements or accounts that an
admin has edited.

## Demo accounts

All three use the password `honors-demo-pass`.

| Username | Role | Lands on |
|---|---|---|
| `student` | Student | `/tracker/`: Intro and one Distinction Path class approved, two submissions pending |
| `staff` | Staff | `/staff/queue/` with the two pending submissions |
| `admin` | Admin | `/staff/queue/`; also has `/admin/` |

New sign-ups at `/accounts/signup/` are Students.

## Requirements and rules

| Requirement | Tier | Points needed | Options (points each) |
|---|---|---|---|
| Intro to Honors Seminar | 1 | 1 | Intro to Honors Seminar course (1) |
| Honors Distinction Path | 2 | 2 | Honors core class (1), Foreign language course (1), Service project (2), Study abroad / high-impact experience (2) |
| Honors Seminar Courses | 2 | 2 | Honors Seminar course (1) |
| Mock Interview or Presentation | 2 | 1 | Mock interview (1), Presentation (1) |
| Honors Capstone | 3 | 1 | Honors Capstone course (1) |

- Each approved submission earns its option's points, and points from different
  options of one requirement combine.
- A tier unlocks when every requirement in the lower tiers is complete.
  Students can't submit to, and staff can't approve or credit, a locked tier.
- Undoing an approval can lock a tier again. Approved work already in that tier
  stays approved but is flagged as out of order for staff.
- All of these rules live in `tracker/progress.py`.

### Admin edits recalculate progress immediately

Completion is never stored. Every tracker, list and count is calculated from
approved submissions and the **current** requirement settings. When an admin
changes a requirement's points needed or tier, or an option's points, every
student's progress changes on their next page load.

This means an edit can move a student who was complete back to incomplete. For
example, raising the Distinction Path from 2 to 3 points makes a student with
two approved core classes incomplete again, and it can lock their Capstone
until they earn the extra point. This is intended: the tracker always reflects
the program as it is now. Approved submissions are never changed by these edits.

### What the admin site protects

- A requirement or option that has any submissions can't be deleted. The admin
  shows the protected submissions instead.
- Deleting a student deletes their submissions and their uploaded files.
  To keep a student's history, uncheck **Active** instead. Inactive students
  disappear from the review queue, the student list and student pages.
- Deleting a staff account keeps every submission they reviewed, with the
  reviewer cleared.
- Staff accounts can log in to `/admin/` but have no model permissions there,
  so they can't view, edit or delete anything.

## Uploaded files

Proof files (PDF, PNG, JPG or JPEG, up to 5 MB) are saved under random names in
`media/` (git-ignored). They are never served from a public URL. The file view at
`/submissions/<pk>/file/` returns them only to the owning student and to staff.
Anyone else gets a 404.

## Tests and linting

```sh
uv run pytest                    # full test suite
uv run ruff check .              # lint
uv run ruff format --check .     # formatting (drop --check to fix)
uv run python manage.py check
uv run python manage.py makemigrations --check --dry-run
```

Tests build their own data with fixtures and don't depend on the seed command.
