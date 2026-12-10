# PRD: Honors Graduation Tracker

## Problem Statement

Honors students must complete five graduation requirements: Intro to Honors Seminar; an Honors Distinction Path (two Honors core classes, a service project, two foreign language courses, or a study abroad / high-impact experience); two Honors Seminar courses; a Mock Interview or Presentation; and an Honors Capstone. Today, students have no single place to see what they have finished and what they still need, and proving completion means emailing staff screenshots and schedules that are easy to lose.

Honors staff have no consolidated view of every student's progress. They cannot quickly see who is waiting for approval, who still needs a particular requirement, or correct a mistake in a student's record. There is also no clear separation of who may change what: students should not be able to see each other's records or undo their own progress, staff should not be able to change the program's requirements, and only administrators should be able to remove students or change requirements.

## Solution

A Django web application, the Honors Graduation Tracker, with three roles:

- **Students** sign up with a username and password and see only their own tracker: five requirement cards showing points earned, lock status, and pending or rejected submissions. A student submits proof (a file, a note, or both) toward a specific way of meeting a requirement. Each submission waits for staff approval. A student can withdraw a submission while it is pending, but can never undo approved progress.
- **Staff** see a review queue of all pending submissions (oldest first) and a searchable, filterable, sortable, paginated list of students. They approve or reject submissions (with optional feedback), undo approvals to correct mistakes, and add credit on a student's behalf for work completed offline.
- **Admins** have every staff power, plus the ability to edit or delete requirements, options, and students through Django's built-in admin site.

Requirements are organized in tiers: Intro must be completed first; the Distinction Path, Seminars, and Interview/Presentation can then be done in any order; Capstone comes last. Requirements are measured in points, so a student can mix ways of meeting a requirement (for example, one core class plus one language course completes the Distinction Path). All tracker updates happen in place with HTMX, without page reloads.

## User Stories

### Accounts and access

1. As a prospective honors student, I want to sign up with a username and password, so that I can start tracking my graduation progress.
2. As a new student, I want to optionally provide my first and last name at sign-up, so that staff can find me by my real name.
3. As a student, I want to be taken directly to my own tracker after logging in, so that I can see my progress immediately.
4. As a staff member, I want to be taken to the review queue after logging in, so that I can start on pending approvals right away.
5. As a student, I want to be unable to view any other student's tracker or files, so that my academic records stay private.
6. As a logged-out visitor, I want to be redirected to the login page when I try to access any tracker page, so that no data is exposed without authentication.
7. As a sign-up user, I want clear validation errors (for example, a taken username or a weak password), so that I can fix my input and finish registering.

### Student tracker

8. As a student, I want to see all five requirements as cards on one page, so that I know what is done and what is left.
9. As a student, I want each card to show the points I have earned out of the points needed, so that I can see partial progress (for example, 1 of 2 seminars).
10. As a student, I want to see which ways (options) can satisfy each requirement and what each is worth, so that I can choose the path that fits me.
11. As a student, I want locked requirements to show that they are locked and what I must finish first, so that I understand the order of the program.
12. As a student, I want to see when I have completed all requirements, so that I know I am cleared to graduate.
13. As a student, I want points from different options of the same requirement to combine, so that one core class plus one language course completes the Distinction Path.

### Submitting proof

14. As a student, I want to submit proof toward a specific option of an unlocked requirement, so that staff can approve my progress.
15. As a student, I want to attach a PDF, PNG, JPG, or JPEG file up to 5 MB, so that I can show screenshots, schedules, or saved emails as proof.
16. As a student, I want to submit a note instead of a file when I have no document, so that I can still request approval with context.
17. As a student, I want the form to reject a submission that has neither a file nor a note, so that staff always receive something they can act on.
18. As a student, I want to be prevented from submitting to a locked requirement, with an explanation, so that I follow the program order.
19. As a student, I want to be prevented from submitting to a requirement that is already complete, so that I do not create unnecessary work for staff.
20. As a student, I want to be prevented from submitting more points than a requirement needs while submissions are pending, so that I do not flood the review queue.
21. As a student, I want my tracker to update in place after I submit, so that I can see my pending submission without a page reload.
22. As a student, I want to withdraw a pending submission, so that I can fix a mistake such as uploading the wrong file.
23. As a student, I want to be unable to withdraw approved or rejected submissions, so that completed progress can only be changed by staff.
24. As a student, I want to see staff feedback on a rejected submission, so that I know what to fix before resubmitting.
25. As a student, I want to submit again after a rejection, so that I can still complete the requirement.

### Staff review

26. As a staff member, I want a review queue listing every pending submission from all students, oldest first, so that I handle the longest-waiting requests first.
27. As a staff member, I want to open a submission's uploaded file from the queue or a student's tracker, so that I can verify the proof.
28. As a staff member, I want to approve a pending submission, so that the student's progress moves forward.
29. As a staff member, I want to reject a pending submission with optional feedback, so that the student knows why and can resubmit.
30. As a staff member, I want the review queue row to disappear in place after I act, so that I can move quickly through the queue.
31. As a staff member, I want each reviewed submission to record who reviewed it and when, so that there is accountability for every decision.
32. As a staff member, I want to be unable to approve a pending submission in a tier that is currently locked, so that the program order stays consistent.

### Staff corrections

33. As a staff member, I want to view any student's tracker, so that I can review their full progress.
34. As a staff member, I want to undo an approval, so that I can move a student backward when a mistake was made.
35. As a staff member, I want to add credit on a student's behalf with a required note, so that I can record work completed offline (such as an in-person mock interview).
36. As a staff member, I want added credit to obey tier locks, so that corrections cannot break the program order.
37. As a staff member, I want requirements that keep approved work after an earlier approval is undone to be clearly flagged, so that I can see and resolve out-of-order progress.
38. As a staff member, I want the whole tracker to update in place after any change, so that newly locked or unlocked requirements are shown correctly without a reload.

### Staff student list

39. As a staff member, I want to search students by username, first name, or last name, so that I can quickly find a specific student.
40. As a staff member, I want to filter students who have pending submissions, so that I can see who is waiting on staff.
41. As a staff member, I want to filter students who are missing a specific requirement, so that I can see how many still need it.
42. As a staff member, I want to sort students by username or by progress, so that I can scan the list in a useful order.
43. As a staff member, I want the list paginated at 20 students per page, with search, filter, and sort preserved across pages, so that long lists stay manageable.
44. As a staff member, I want the list to update as I type or change filters, without a page reload, so that finding students is fast.
45. As a staff member, I want deactivated students hidden from my lists and queue, so that students who have left the program do not clutter my work.
46. As a staff member, I want to be unable to delete students or edit requirements, so that I cannot accidentally change the program.

### Admin

47. As an admin, I want all staff abilities, so that I can also review and correct progress.
48. As an admin, I want to edit requirements and options (names, tiers, points), so that the tracker reflects program changes.
49. As an admin, I want to be blocked from deleting a requirement or option that has submissions, so that students' proof is never lost by accident.
50. As an admin, I want progress to recalculate immediately from the current rules after I edit a requirement, so that every tracker matches the program as it is now.
51. As an admin, I want to delete a student who has left the program, along with their submissions and uploaded files, so that no orphaned data remains.
52. As an admin, I want to deactivate a student instead of deleting them, so that a student who might return keeps their history.
53. As an admin, I want to grant or remove staff status, so that I can manage who reviews submissions.
54. As an admin, I want deleting a staff account to keep the submissions they reviewed (with the reviewer cleared), so that students' progress is never damaged.

### Setup and quality

55. As a developer or grader, I want a single seed command that creates the requirements, options, and demo student, staff, and admin accounts, so that I can explore every role immediately on a fresh database.
56. As a developer, I want the seed command to be safe to run more than once, so that it never creates duplicates.
57. As a developer, I want every form to work without JavaScript as a normal submit-and-redirect, so that the app is robust and views are straightforward to test.
58. As a developer, I want the progress rules tested with pytest and the code linted with Ruff, so that the rules stay correct as the app grows.

## Implementation Decisions

### Project structure

- A Django project managed with uv, with three parts: a project configuration package, an `accounts` app (custom user model, sign-up and login), and a `tracker` app (requirements, options, submissions, and all student and staff views).
- All progress rules live in one plain Python module inside the tracker app with no request or template dependencies: points earned per requirement, requirement completion, tier unlock status and blockers, whether a student can submit to an option (with a reason when not), out-of-order detection, and overall graduation status. Views call this module; it is the main target of unit tests.
- Front end: Django templates styled with Tailwind CSS and DaisyUI, with HTMX via the `django-htmx` package.

### Roles and authentication

- Custom user model extending Django's `AbstractUser`, created before the first migration, with optional first and last name.
- Roles use Django's built-in flags: a regular user is a Student, `is_staff` means Staff, and `is_superuser` means Admin. No groups or custom role field.
- Admin-only powers (editing or deleting requirements, options, and students; granting staff status; deactivating users) are provided through Django's built-in admin site. Staff accounts can log into the admin site but have no model permissions there.
- Self-registration with username and password only (no email), based on Django's user creation form plus optional first and last name. New users are Students.
- After login, Students are redirected to their own tracker and Staff/Admins to the review queue. The student tracker URL identifies the student from the logged-in user, not from an ID in the URL.
- Staff views require `is_staff`. A Student requesting a staff page or another student's data is refused.

### Data model

- **Requirement**: name, description, `tier` (integer), `points_needed` (integer).
- **RequirementOption**: belongs to one Requirement (one-to-many), with name and `points` (points earned per approved submission). Declares a many-to-many to users through Submission, so student-option links are an explicit many-to-many. The same student-option pair may appear more than once (for example, two seminars).
- **Submission** (the through model): student, option, optional file, optional note, status (pending, approved, rejected, or undone), optional staff feedback, `reviewed_by` (staff user, nullable), `reviewed_at`, created timestamp, and a marker for credit added by staff on a student's behalf.
- Deletion rules: deleting an option or requirement that has submissions is blocked (PROTECT). Deleting a student deletes their submissions (CASCADE) and their uploaded files from storage. Deleting a reviewer clears `reviewed_by` (SET_NULL).
- Completion is never stored. It is always calculated from approved submissions and the current requirement settings, so admin edits apply immediately to everyone.

### Initial data

| Requirement | Tier | Points needed | Options (points each) |
|---|---|---|---|
| Intro to Honors Seminar | 1 | 1 | Intro to Honors Seminar course (1) |
| Honors Distinction Path | 2 | 2 | Honors core class (1), Foreign language course (1), Service project (2), Study abroad / high-impact experience (2) |
| Honors Seminar Courses | 2 | 2 | Honors Seminar course (1) |
| Mock Interview or Presentation | 2 | 1 | Mock interview (1), Presentation (1) |
| Honors Capstone | 3 | 1 | Honors Capstone course (1) |

- Loaded by an idempotent management command (using get-or-create) that also creates demo Student, Staff, and Admin accounts and sample submissions. Setup steps are documented in the README.

### Progress rules

- A requirement's points are the sum of each approved submission's option points. Points from different options of the same requirement combine. A requirement is complete when its points reach `points_needed`.
- A tier is unlocked when every requirement in all lower tiers is complete.
- A student may submit to an option only if its tier is unlocked, its requirement is not already complete, and the requirement's approved plus pending points are below `points_needed`. Otherwise, the student sees a plain-language reason.
- Staff may approve a pending submission only if its tier is currently unlocked. Staff-added credit also obeys tier locks.
- Undoing an approval sets the submission to "undone". Later approved work in tiers that become locked again stays approved but is flagged as out of order. Pending submissions in those tiers cannot be approved until the tier unlocks.
- The student is cleared to graduate when all requirements are complete. This is calculated, not a separate stored or certified state.

### Submissions and forms

- The submission form requires at least one of a file or a note (cross-field validation).
- Allowed file types are PDF, PNG, JPG, and JPEG, validated by extension and with a 5 MB size limit.
- Uploaded files get random, unguessable names.
- Students may withdraw (delete) only their own pending submissions, which also removes the file. Approved, rejected, and undone submissions cannot be withdrawn or edited by students.
- Rejection takes optional feedback that is shown to the student. Approve, reject, undo, and add-credit actions record `reviewed_by` and `reviewed_at`.
- "Add credit on behalf of a student" creates an already-approved submission with a required note.

### File access

- Uploaded files are not served from public media URLs. They are served through an authenticated view that returns the file only to the owning student, Staff, or Admins. Anyone else gets a 404, so the app does not confirm the file exists.

### Staff pages

- **Review queue**: all pending submissions from active students, oldest first, with approve and reject (with feedback) actions. Acting on a row removes it in place.
- **Student list**: active students only. Search matches username, first name, or last name. Filters are "has pending submissions" and "missing requirement: [choose one]". Sort by username (A–Z) or progress (requirements completed). Paginated at 20 per page, with query parameters preserved across pages.
- **Student detail**: the same tracker grid the student sees, plus staff actions (approve, reject, undo, add credit) and out-of-order flags.

### HTMX behavior

- Every interaction is first built as a normal Django form view that redirects after POST. HTMX is layered on top: when the request comes from HTMX, the view returns a partial template instead of redirecting.
- Student submit and withdraw, and staff approve, reject, undo, and add credit on a tracker page, re-render the whole tracker grid, so lock and unlock changes on other cards always show correctly.
- Review queue actions swap or remove the affected row.
- Student list search, filters, sort, and pagination swap only the results table, triggered as the user types or changes a control.

### Tooling

- pytest with pytest-django. Tests build their own data with fixtures and do not depend on the seed command. Ruff is used for linting and formatting with default rules.

## Out of Scope

- Email of any kind (sign-up confirmation, password reset by email, notifications to students or staff).
- Staff approval of new accounts, and restricting sign-up to school email addresses.
- A "retire / inactive" flag for requirements or options. Rule changes apply live; retiring is a possible future improvement.
- Prerequisite rules more specific than tiers (for example, "Interview needs only Intro").
- Students editing or replacing a pending submission (withdraw only).
- Staff editing raw submission fields, deleting students, or editing requirements outside Django admin permissions.
- A formal graduation certification or sign-off step, and a "status" category filter on the student list.
- Advisor assignment or any staff-to-student relationship.
- Full audit or history logs beyond `reviewed_by`, `reviewed_at`, feedback, and the staff-credit note.
- Production deployment, cloud file storage, and virus scanning of uploads.

## Further Notes

- The progress model was validated with a throwaway logic prototype that walks through the happy path, attempts to skip ahead, mixed paths combining, partial progress with rejection, and staff moving a student backward. It is kept for reference only, in the repository's prototypes folder, and must not be promoted into production code.
- The most valuable tests are on the progress-rules module (points combining, tier locking, submit eligibility, out-of-order flags after an undo) and on authorization (a student getting a 404 for another student's tracker data and files, a student being unable to withdraw approved work, a student being refused staff pages, and inactive students being hidden from staff lists).
- Admin edits to points or tiers can change a previously complete student back to incomplete. This is intended behavior and should be explained in the README.
- The many-to-many requirement is met explicitly by the option-to-student relationship through Submission. The one-to-many requirement is met by Requirement to RequirementOption, as well as by student to Submission.
