We are creating a new Django Application called Honors Graduation Tracker, it is meant to track users' progress towards graduation and what they still have to do across the tasks of: 1. Intro to Honors Seminar, 2. two additonal Honors core classes or a service project or  two foreign lanague or a single study abroad/high imapct experience. 3. Two Honors Seminar Courses 4. A Mock Interview or Presentation and finally 5. A Honors Capstone course.

Business Requirements:
•	Students: Following Authentication, Students access their own progress tracker and can submit a file or just send a request to proceed to the next step on their way to fulfill their graduation requirements (Staff must authorize the final change). Students cannot access or edit another student’s progress tracker as they are not authorized. Once a step is advanced forward, students cannot go back or request to go back on the site, they will need to meet with staff to change it.
•	Staff: Following Authentication, Staff will see every student and their respective progress tracker, they must approve a student’s changes so they can move to the next step, they can also edit any student’s progress (forward and backwards) if any errors were made, they cannot delete a student or delete/edit graduation requirements.
•	Admins/Superuser: Admins have all the Authorization of Staff but can delete/edit student information or graduation requirements in case any errors occur during the process or a student drops out of the honor’s program.

Technology Requirements:
•	File Uploads: This could be done to insert screenshots/files for visual proof that a task has been done, since most requirements can easily be proven with emails or class schedules students could upload the screenshots/files that way instead of needing to send an email. This could also be used as a way for the student to “prove” that they can continue a step on their plan.
•	HTMX: This will be used so that if a student or staff updates progress on a plan the website wouldn’t have to reload which is basic quality of life, so the tracker updates easily for the users.
•	Authentication: This will be used to separate who can edit what, student’s can only see their own tracker and move it by themselves, staff can see every student’s tracker and edit them as necessary, and a Superuser/Admin can edit or change the requirements if any of them change. Authentication will ensure that someone won’t accidentally gain access to all this information either.
•	Authorization: I mentioned this in Authentication but they authorization will be split between three different types of users, Students, Staff, and Admin. This will prevent students from editing other student’s progress and keep staff from accidentally changing a graduation requirement without Admin approval.
•	Data Models:	Models include at least one one-to-many and one many-to-many relationship that support the application’s purpose.
•	The Rest of The Requirements: Validated Data Entry will be used to add buttons to edit, delete, or add, requirements or a student’s submission of completion to move on to the next step in the process. Staff will be able to search, sort, filter, and paginate through their list of students so it will be easier to find the specific student they are looking for, or how many students are still at a certain requirement instead of digging through one long page of names. Pagination also helps separate the pages for better storage and display of data. We will also restrict certain changes, like students opening other student’s sites, preventing students from going back a requirement they have already done, and leaving any change a student does pending for staff manual approval.We will use Pytest and Ruff to lint and test the code for errors.
Django, 
uv, 
Python, 
DaisyUI and Tailwind,  
HTMX, 
Pytest, and Ruff 

