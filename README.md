# College Attendance Management System (Python)

## Project overview
A desktop application for managing college student records and daily attendance.
It uses Python Tkinter for the graphical interface and SQLite for local storage.

## Features
- Add and delete student records
- Store roll number, name, department and semester
- Mark students Present or Absent for a selected date
- Update an existing attendance entry for the same student and date
- View attendance totals and percentage for each student
- Export attendance records to CSV
- Store data locally in `attendance.db`

## Requirements
- Python 3.9 or later
- Tkinter (included with most standard Python installations)

No third-party Python packages are required.

## How to run
1. Extract the project ZIP.
2. Open a terminal/command prompt in this folder.
3. Run:

   ```bash
   python main.py
   ```

4. Add students in **Student Records**.
5. Open **Mark Attendance**, choose a date, load students, select a student, and click Present or Absent.
6. Open **Attendance Report** to view attendance percentages and export records.

## Database
The application automatically creates `attendance.db` the first time it runs.
Keep this file to preserve student and attendance data. Back it up regularly.

## Limitations / future scope
- This is a local desktop prototype, not a multi-user online college portal.
- Login roles, cloud synchronization, timetable integration, biometric attendance,
  SMS/email alerts and subject-wise attendance can be added in later versions.
