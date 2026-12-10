# Research: Existing Graduation / Degree-Progress Trackers

> Question: What patterns do existing degree-audit and honors-requirement trackers share, and which of them fit the Honors Graduation Tracker as scoped in `prd/honors-graduation-tracker.md` and `plans/honors-graduation-tracker.md`?
>
> Researched: 2026-12-10. Sources are vendor help centers and admin guides, official university help pages for these tools, and open-source code and READMEs. Where a vendor's own docs are behind a login, the university help page for that tool is cited instead, and the text says so.

## Summary

Commercial degree audits (Ellucian Degree Works, Stellic, CollegeSource uAchieve, Workday Student) share a core design. Requirements are rules with a target count or number of credits. A student's record is evaluated against those rules, and the result is shown as a per-requirement status (complete / in progress / still needed) plus an overall progress indicator. On top of that core, each product adds a **staff exception/override layer**: waive, substitute, or force-complete a requirement for one student. Overrides are limited to authorized roles, need a written justification, often go through an approval workflow, and are flagged on the student's audit. Notes, notifications, what-if planning, and plan sign-off are common extras.

Honors-college trackers look different. Most of their requirements are experiences rather than courses, so they rely on **student self-reporting with evidence** (reporting forms, uploaded certificates, reflections, portfolios) and staff review. That is the workflow this project is built around.

The PRD already matches the strongest shared patterns: points-based requirements, combined options, pending/approved/rejected review with reviewer and timestamp, staff-added credit with a required note, and live recalculation. The best additions use data the app **already stores**: a clear status legend and overall progress bar, visibly flagged staff credit and undone items, "what counts as proof" guidance, and a remaining-points hint. What-if planning, multi-step approvals, notifications by email, advisor notes, and plan sign-off are either excluded by the PRD or not needed for one fixed five-requirement program.

## Trackers reviewed

| Tracker | Type | Primary sources used | Notes on sourcing |
|---|---|---|---|
| Ellucian Degree Works (now called "degree auditing" in Ellucian Student) | Commercial degree audit + planner | Ellucian product page [E1]; university help pages: Montana State [MSU1][MSU2], SUNY Cortland [COR], Western Washington [WWU] | Ellucian's user guides need a customer login, so behavior is cited from official university help pages for the product. |
| Stellic | Commercial audit, planner, advising | Stellic Help Center articles [S1][S2][S3][S4]; university pages: UNK [UNK1][UNK2], CMU [CMU], FSU [FSU] | `learn.stellic.com` redirects to a login, so the public Intercom help-center articles were used. |
| CollegeSource uAchieve (DARS) | Commercial degree audit | University help pages: Illinois [ILL], Ohio State [OSU] | No public CollegeSource product doc was found. The search snippet for CollegeSource's Planner came from a third-party listing (SourceForge), so it is **not** relied on here. |
| Workday Student (Academic Progress) | SIS-embedded audit | Workday Administrator Guide [W1][W2]; University of Maryland [UMD] | Workday's admin guide is public. |
| EAB Navigate | Student-success / advising CRM | University at Albany user guide [ALB] | EAB's help center is not public. The Albany guide covers notes, alerts and cases, but **not** degree-progress features, so Navigate is used only for the notes and alerts trends. |
| Coursedog | Curriculum / scheduling / planning | None found | Searches turned up no public Coursedog documentation on degree audits or planners. **Not reviewed**, and no claims are made about it. |
| Honors-college requirement tracking (RIT, UNL, UW, USU, UF, UNC Charlotte, Clemson) | Institutional processes / portals | Each program's official page [RIT][UNL][UW][USU][UF][UNCC][CLEM] | These are process descriptions, not software docs. BYU's page links to an "Honors Tracker" [BYU], but no public description of it was found. |
| Penn Labs: Penn Degree Plan (`pennlabs/penn-courses`) | Open source (Django) | `backend/degree/models.py` [PENN] | Pinned to commit `c9d3946`. Closest in stack to this project (Django). |
| GraduateNU (`sandboxnu/graduatenu`) | Open source plan-of-study tool | README [GNU] | The README describes the purpose and setup only. |
| Gobbldygook (`hawkrives/gobbldygook`) | Open source degree checker | README [GOB] | St. Olaf; checks whether a plan can graduate. |

## Common trends

### 1. Requirements as rules with a target count or credits, often nested

- Penn Degree Plan models each requirement as a `Rule` with `num` ("The minimum number of courses or subrules required for this rule") or `credits` ("The minimum number of CUs required"), plus a `parent` foreign key that forms a tree of sub-rules [PENN, `Rule` class].
- Workday's progress report shows units remaining. Santa Clara's guide describes a "Remaining" column of units still needed, and institutional policy decides whether one registration can be shared between requirements. *Unverified: both points come from search-result snippets of a Santa Clara guide and a Workday reference page, not pages fetched for this note (see [W1] caveat).*
- Gobbldygook takes "areas of study… the courses you *have* taken and are *planning* to take, and it tells you if you can graduate or not" [GOB].
- Honors programs often use points. RIT requires "15 honors points" split into categories (3 Gen Ed, 3 Discipline, 9 Other) [RIT]. UF requires 8 Academic Points and 6 Enrichment Points across milestones [UF].

**Relevance:** The PRD's `Requirement.points_needed` with `RequirementOption.points` is a flat, one-level version of the same "target count/credits" rule. RIT's points-by-category structure is close to it. Nested rule trees and double-counting limits (Penn's `share_targets`, `DoubleCountRestriction` [PENN]) solve course-catalog problems this project doesn't have.

### 2. Status legend plus an overall progress indicator

- Degree Works audits mark completed items "as a green checked circle" and in-progress items "as a blue half circle". Cortland's page says the progress bars are "a general guideline on your degree progress", tracking the percent of requirements and credits [COR].
- Workday requirement statuses are Satisfied ("The requirement has been completed by the student"), In-Progress ("A student is working toward a requirement"), and Not-Satisfied ("A student has not started or completed any criteria…") [UMD].
- Stellic flags a pending exception request on the requirement and labels denied ones "Denied" [UNK1].

**Relevance:** The app already computes every input needed for a three-state legend (complete / pending review / still needed) plus "locked", and for an overall X-of-5 indicator.

### 3. What-if and planning

- Degree Works: advisors "evaluate alternative academic programs by applying completed, in-progress, and future coursework" to a hypothetical audit [MSU1]. Look Ahead "is now integrated into the what-if feature and is now called 'Future Classes'" [COR]. Ellucian markets auto-adjusting plans with cost and timeline views [E1].
- uAchieve: advisors can "run a different program by clicking **Select a Different Program**" and include "What If Courses" [ILL].
- Stellic: degree templates pre-populate a planner, and advisors can "try on a student" to test an audit [CMU].
- GraduateNU's stated aim is to let students "customize their plan of study" [GNU].

**Relevance:** Low. There is one fixed program with no alternative majors or catalogs to try. The useful part that remains is a "what would finish this requirement" hint (see recommendations).

### 4. Exceptions / overrides: waive, substitute, force complete

- Degree Works exception types include Also Allow, Apply Here, Substitute, **Force Complete** ("Mark a requirement complete when no other exception will work"), and Remove Course/Change Limit. Only trained "Exception Managers" can enter them, and each needs "a clear description that includes the approval" [MSU2].
- Workday override types include Add Course, Substitute Course, and **Waive Requirement**. Submitting one "Initiates the Academic Requirement Override Event business process", and the report then shows "**Override Assigned**" next to the requirement. Overrides can be edited or removed. Access needs a specific security domain [W2].
- Stellic: "You must provide a justification for any exception before saving". Exceptions apply to one student, and users with permission "can undo (remove) them" [S3].
- uAchieve (Ohio State's manual) lists Requirement Complete, Waive Requirement, Course Substitution, and more [OSU].
- Penn Degree Plan stores `waived_rules` on a plan: "A waived rule is satisfied without any course" [PENN].

**Relevance:** High. The PRD's "add credit on a student's behalf with a required note" is this project's version of Force Complete / manual satisfaction. Every vendor makes overrides **visibly distinct** on the student's audit and **reversible**.

### 5. Request → review → decision workflow with statuses and accountability

- Stellic: admins with permission are notified of a request and can accept or reject it. Statuses are pending, approved, and rejected, and a rejected request "can be revised per the parameters indicated in the rejection justification". Multi-step workflows are optional [S2]. The requester is notified of the outcome [S1].
- UNK (Stellic): "If denying the request, a justification is required". Decisions are timestamped and identify the decision-maker. Chairs filter by "Needs My Review" [UNK1].
- Workday routes overrides through a configurable business process [W2].

**Relevance:** High, and already in the PRD: pending/approved/rejected/undone, `reviewed_by`, `reviewed_at`, and feedback. The one difference is that UNK *requires* a justification on denial, while the PRD makes rejection feedback optional.

### 6. Notes and audit trail

- WWU (Degree Works): notes let "all users viewing the student's Degree Works worksheet – including the student – … see who requested the exception". Departmental users "do not have access to edit or delete them" [WWU].
- Cortland: "Your advisor has the ability to leave Notes on your record to document your advisement" [COR].
- Navigate: notes default to "viewed by other faculty and staff only" and can be limited "to you and/or the student". "Appointment summaries are not shared with the student" [ALB].
- Stellic (FSU): some notes are generated automatically "when an exception or course substitution is approved". Visibility to students is set per note [FSU].

**Relevance:** Medium. The common thread is that a record of a decision (who, when, why) is **visible to the student and can't be edited**. The PRD has that for each submission through feedback and the staff note. A free-form notes feature and full history logs are out of scope.

### 7. Notifications

- Stellic: an in-app "notification bell", email "within 5 minutes" for advisor plan changes and new visible notes, and optional daily digests [UNK2]. Advisors are notified of review requests, and students when a plan is marked reviewed [S4].
- Navigate: alerts go "directly to the student's advisor for follow-up", with open and closed cases [ALB].

**Relevance:** Email is out of scope per the PRD. In-page indicators (counts or badges) give part of the benefit without email.

### 8. Student self-reporting with evidence (honors programs)

- RIT: separate reporting forms for each activity type, each with its own evidence. A certificate needs "an electronic copy of the certificate", a VIP needs a written report, and honors options need proposals approved "within the first two weeks of the semester". Students check status under "My Record" [RIT].
- UNL: a pre-approval form submitted "prior to the start of your experience" with "documentation that confirms participation", then Canvas reflection modules [UNL].
- UW: "Students must submit their critical reflection forms to Honors via their Honors portal", with artifacts in a Drive folder shared with staff [UW].
- UF: points documentation is submitted in the Honors Cohort on Canvas, and "Late / incomplete submissions or applications will not be reviewed" [UF].
- UNC Charlotte: thesis PDFs go through DocuSign with required file names and multi-party sign-off, and "DegreeWorks will be updated" afterward [UNCC].
- USU: an advisor-reviewed portfolio with "final approval" from a departmental honors advisor [USU].
- Clemson: a one-time "Honors Distinction Verification Form", with verification by email "within 6 weeks" [CLEM].

**Relevance:** Very high. This is the problem the PRD sets out to solve (emailed screenshots). The useful refinement from RIT is to tell students **what kind of proof each option expects**.

### 9. Staff work queues, cohort search, and reports

- Stellic: "Needs My Review" filter, searches for "Any pending exception requests", saved searches as reports, and "Exception Insights" for program-level exception data [UNK1][S2].
- Navigate: advanced student search with "various attributes", bulk messaging, and dashboards [ALB].
- Degree Works (Montana State): recurring exceptions should go to the Degree Works team for a curriculum update [MSU2].

**Relevance:** High, and already in the PRD as the review queue and the searchable, filterable student list. Saved reports and exports are later ideas.

### 10. Plan or audit sign-off that resets on change

- Stellic plan review: the advisor clicks "**Mark as Reviewed**". If the student then edits the plan, it "will revert back to an unreviewed state" and the advisor sees "Unreviewed Changes" [S4].
- Degree Works plans are marked Active/Locked by advisors (seen across university guides; not separately verified against Ellucian docs).

**Relevance:** A formal sign-off is out of scope per the PRD. The *revert-on-change* idea is similar to the PRD's out-of-order flag: when the underlying facts change, the UI marks the earlier state for a fresh look.

### 11. When progress is recalculated

- Workday re-evaluates on events and nightly. After changes to requirements, "you must manually launch the academic process evaluation" [W1].
- Penn Degree Plan stores a cached `SatisfactionStatus` (`satisfied`, `last_checked`) for each plan and rule [PENN].
- Cortland notes that progress circles reach 100% only after final grades post [COR].

**Relevance:** The PRD's "completion is never stored" avoids the stale-cache and manual-re-run problems these systems document. At this project's scale it is the simpler and more correct choice.

## Recommendations for this project

Fit key: **Adopt now** = fits the PRD and plan with no new models or scope; **Consider later** = useful, but would add scope or change a PRD decision; **Out of scope** = excluded by the PRD or not relevant.

| # | Trend | Recommendation | Fit | PRD / plan mapping |
|---|---|---|---|---|
| 1 | Rules with target counts (T1) | Keep the flat `points_needed` / option `points` model. Don't add nested rule trees or double-counting rules. | Adopt now (already decided) | Data model, Progress rules; Phase 2 |
| 2 | Status legend + progress indicator (T2) | Give each card one consistent status badge: **Complete / Pending review / Needed / Locked**. Show an overall "N of 5 complete" bar above the grid, using DaisyUI badges and `progress`/`radial-progress`. Everything is derived in the rules module. | Adopt now | Stories 8, 9, 11, 12; Phase 2 grid; Phase 6 "sort by progress" reuses the same count |
| 3 | Remaining-points hint (T3, the small useful part of what-if) | Have the rules module return "points still needed" for each requirement, so the card can say "1 more point: any of Honors core class, Foreign language course". Pure function, easy to test. | Adopt now | Stories 9, 10, 13; rules module |
| 4 | What-if / multi-program planning, term planners (T3) | Not applicable: one fixed program, no catalogs or majors. | Out of scope | n/a |
| 5 | Overrides visibly distinct and reversible (T4) | Show staff-added credit with a clear "Added by staff" badge, the staff note, reviewer and date on both the student and staff views (like Workday's "Override Assigned"). Show undone submissions as "Undone by X on date" in the staff detail. Uses the existing `staff-credit` marker, `reviewed_by`, and `reviewed_at`. | Adopt now | Stories 31, 34, 35; Phase 5 |
| 6 | Waive / substitute exception types (T4) | Don't add a separate "waive" status. "Add credit with a required note" already covers the Force Complete case. Revisit only if the program needs waivers that award no points. | Out of scope (consider later only on real need) | PRD data model; would add a new status |
| 7 | Review workflow + accountability (T5) | Already in place. Keep feedback **optional** as the PRD decides, but put a feedback textarea with a prompt next to Reject, since UNK and Stellic show students rely on the reason to revise. | Adopt now (UI only) | Stories 24, 29, 31; Phase 4 |
| 8 | Required justification on rejection (T5) | Making feedback mandatory would change a PRD decision. | Consider later | Story 29 |
| 9 | Multi-step / chained approvals (T5) | Single-step staff approval is enough for one office. | Out of scope | Roles section |
| 10 | Immutable, student-visible decision record (T6) | Already met by not letting students edit approved, rejected, or undone submissions and by showing feedback to students. Don't let staff edit feedback after the fact through the app (staff have no model permissions in admin). | Adopt now (already decided) | Stories 23, 24; PRD "Staff editing raw submission fields" out of scope |
| 11 | Free-form advisor notes, full history logs (T6) | Explicitly excluded. | Out of scope | PRD Out of Scope: audit logs, advisor assignment |
| 12 | Notifications (T7) | No email. A cheap in-app substitute is a pending-count badge on the staff "Review queue" nav link, plus a "recently reviewed" highlight on the student's cards (e.g. reviewed in the last 7 days, computed from `reviewed_at`). | Consider later (badge is near-free; in-app notification records would be new scope) | PRD Out of Scope: email |
| 13 | Evidence guidance per option (T8) | Use `Requirement.description` (already in the model, seeded by the command) to say what proof is accepted, e.g. "Upload your unofficial transcript or schedule showing the course". Per-option help text would need a new field, so leave it for later. | Adopt now (description) / Consider later (option field) | Stories 10, 14 to 16; seed command, Phase 2 |
| 14 | Pre-approval before an experience (T8, RIT/UNL) | Would add a second submission type and lifecycle. | Out of scope | n/a |
| 15 | Work queue + cohort filters (T9) | Already planned: oldest-first queue, "has pending" and "missing requirement X" filters. They match Stellic's "Needs My Review" and pending-request searches. | Adopt now (already planned) | Stories 26, 40, 41; Phases 4 and 6 |
| 16 | Saved reports / exports, exception analytics (T9) | A CSV export of the student list, or a count of staff-added credits per option (Montana State's "recurring exceptions → curriculum update" signal), would help staff later. | Consider later | n/a |
| 17 | Sign-off / Mark as Reviewed (T10) | Excluded. The out-of-order flag already covers "facts changed, look again". | Out of scope | PRD Out of Scope: certification or sign-off |
| 18 | Live recalculation (T11) | Keep "completion is never stored". The vendors' docs show the costs of the alternative (manual re-runs, stale caches). Explain this in the README as planned. | Adopt now (already decided) | Story 50; Phase 7 README |

### Top recommendations (in priority order)

1. **Status legend + overall progress bar** (row 2): the most common UI pattern across Degree Works, Workday and Stellic. Purely presentational, built on rules-module output.
2. **Visibly flag staff credit and undone items with who and when** (row 5): every vendor marks overrides on the student's audit. The fields already exist.
3. **Remaining-points hint from the rules module** (row 3): the part of what-if worth having here. Easy to unit test.
4. **Evidence guidance in requirement descriptions** (row 13): borrowed from RIT's evidence rules for each activity type. It cuts down rejections and resubmissions.
5. **Pending-count badge on the staff nav** (row 12): a no-email stand-in for notifications. It is one computed query and needs no new model.

## Sources

- [E1] Ellucian, "Ellucian Degree Works" product page: https://www.ellucian.com/solutions/ellucian-degree-works
- [MSU1] Montana State University, Degree Works for Staff and Faculty: https://www.montana.edu/degreeworks/staffandfaculty.html
- [MSU2] Montana State University, Degree Works Exceptions: https://www.montana.edu/degreeworks/staffandfaculty_pages/exceptions.html
- [COR] SUNY Cortland, Degree Works for Students: https://www2.cortland.edu/offices/srrs/degreeworks/for-students
- [WWU] Western Washington University, Notes in Degree Works: https://registrar.wwu.edu/degree-works/notes
- [S1] Stellic Help Center, "Advisors Requesting an Exception": https://intercom.help/stellic-inc/en/articles/9048024
- [S2] Stellic Help Center, "Approving Exceptions on Student Audits": https://intercom.help/stellic-inc/en/articles/9048022
- [S3] Stellic Help Center, "Making Exceptions on Student Audits": https://intercom.help/stellic-inc/en/articles/9048023
- [S4] Stellic Help Center, "Using the Review Feature for Student Plans": https://intercom.help/stellic-inc/en/articles/9048030
- [UNK1] University of Nebraska at Kearney, Stellic Exceptions & Substitutions: https://www.unk.edu/offices/registrar/stellic/stellic-advisor-resources1/stellic-exceptions-substitutions.php
- [UNK2] University of Nebraska at Kearney, Messaging in Stellic: https://www.unk.edu/offices/registrar/stellic/stellic-student-resources/messaging-in-stellic.php
- [CMU] Carnegie Mellon University, Stellic FAQs: https://www.cmu.edu/es/stellic/faqs.html
- [FSU] Florida State University, Notes on Students (Stellic): https://stellic.fsu.edu/node/16
- [ILL] University of Illinois, uAchieve Self-Service Documentation for Advisors: https://registrar.illinois.edu/faculty-staff/reporting-and-data-access/degree-audit-reporting-system/u-achieve-selfservice-documentation-for-advisors/
- [OSU] Ohio State University, Degree Audit Exception Manual: https://registrar.osu.edu/staff-resources/degree-audit-facultystaff/degree-audit-exception-manual/
- [W1] Workday Administrator Guide, "Steps: Evaluate Academic Progress": https://doc.workday.com/admin-guide/en-us/student/academic-advising/academic-requirements/academic-progress-evaluation/steps--evaluate-academic-progress.html (the "Remaining" column and the shared-registrations policy came from search snippets of Santa Clara's guide and a Workday reference page; treat them as unverified)
- [W2] Workday Administrator Guide, "Override Academic Requirements": https://doc.workday.com/admin-guide/en-us/student/academic-advising/academic-requirements/academic-requirements-overrides/usv1518476391066.html
- [UMD] University of Maryland, Workday Student Academic Requirements: https://elevate.umd.edu/workday-student-resources/learning-hub/academic-planning-advising-tools/academic-requirements
- [ALB] University at Albany, EAB Navigate User Guide: https://www.albany.edu/undergraduate-education/faculty-staff/eab-navigate-user-guide
- [RIT] Rochester Institute of Technology, Honors Points: https://rit.edu/honors/honors-points
- [UNL] University of Nebraska–Lincoln, Honors Experience Pre-Approval Form: https://honors.unl.edu/honors-experience-pre-approval-form
- [UW] University of Washington Honors Program, Portfolio: https://honors.uw.edu/reqs/portfolio
- [USU] Utah State University, Honors Portfolio: https://www.usu.edu/honors/about/honors-portfolio
- [UF] University of Florida Honors, Completion Overview: https://www.honors.ufl.edu/academics/program-requirements
- [UNCC] UNC Charlotte Honors College, Graduation Process: https://honorscollege.charlotte.edu/current-honors-students/graduation-process/
- [CLEM] Clemson University Honors College, Graduation: https://www.clemson.edu/cuhonors/current-students/graduation.html
- [BYU] BYU Honors, Requirements (links to an "Honors Tracker" that is not publicly described): https://honors.byu.edu/requirements
- [PENN] Penn Labs, `penn-courses` `backend/degree/models.py` at commit c9d3946: https://github.com/pennlabs/penn-courses/blob/c9d394635ebbad656d88bd2ed8b986dd24b5f516/backend/degree/models.py
- [GNU] sandboxnu/graduatenu README: https://github.com/sandboxnu/graduatenu
- [GOB] hawkrives/gobbldygook README: https://github.com/hawkrives/gobbldygook

### Gaps and caveats

- **Coursedog:** no public primary documentation found. Not reviewed.
- **CollegeSource uAchieve Planner:** the only product description found was a third-party listing (SourceForge). Not used.
- **Degree Works plan Active/Locked behavior** (T10) is described in many university guides surfaced by search, but none was fetched and checked for this note. Treat it as unverified.
- **Ellucian, Stellic (learn.stellic.com) and EAB** keep their full user docs behind customer logins. University help pages describe how each institution configured the tool, and that varies by campus.
