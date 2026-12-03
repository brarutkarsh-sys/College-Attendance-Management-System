port date, datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

DB_NAME = "attendance.db"

import sqlite3
import csv
from datetime imclass AttendanceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("College Attendance Management System")
        self.root.geometry("1000x650")
        self.root.minsize(850, 550)
        self.conn = sqlite3.connect(DB_NAME)
        self.create_tables()
        self.build_ui()
        self.load_students()
        self.refresh_report()

    def create_tables(self):
        cur = self.conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_no TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                department TEXT NOT NULL,
                semester TEXT NOT NULL
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                attendance_date TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('Present','Absent')),
                UNIQUE(student_id, attendance_date),
                FOREIGN KEY(student_id) REFERENCES students(id)
            )
        """)
        self.conn.commit()

    def build_ui(self):
        heading = ttk.Label(self.root, text="COLLEGE ATTENDANCE MANAGEMENT SYSTEM",
                            font=("Arial", 18, "bold"))
        heading.pack(pady=12)

        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=12, pady=8)

        self.student_tab = ttk.Frame(self.tabs, padding=12)
        self.mark_tab = ttk.Frame(self.tabs, padding=12)
        self.report_tab = ttk.Frame(self.tabs, padding=12)
        self.tabs.add(self.student_tab, text="Student Records")
        self.tabs.add(self.mark_tab, text="Mark Attendance")
        self.tabs.add(self.report_tab, text="Attendance Report")

        self.build_student_tab()
        self.build_mark_tab()
        self.build_report_tab()

    def build_student_tab(self):
        form = ttk.LabelFrame(self.student_tab, text="Add New Student", padding=10)
        form.pack(fill="x", pady=(0, 12))

        self.roll_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.dept_var = tk.StringVar()
        self.sem_var = tk.StringVar()

        fields = [("Roll Number", self.roll_var), ("Student Name", self.name_var),
                  ("Department", self.dept_var), ("Semester", self.sem_var)]
        for i, (label, var) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=0, column=i, padx=5, pady=4, sticky="w")
            ttk.Entry(form, textvariable=var, width=22).grid(row=1, column=i, padx=5, pady=4)

        ttk.Button(form, text="Add Student", command=self.add_student).grid(
            row=1, column=4, padx=10)

        columns = ("roll", "name", "department", "semester")
        self.student_tree = ttk.Treeview(self.student_tab, columns=columns, show="headings", height=15)
        for col, title, width in [
            ("roll", "Roll Number", 150), ("name", "Student Name", 280),
            ("department", "Department", 220), ("semester", "Semester", 120)
        ]:
            self.student_tree.heading(col, text=title)
            self.student_tree.column(col, width=width, anchor="center")
        self.student_tree.pack(fill="both", expand=True)

        ttk.Button(self.student_tab, text="Delete Selected Student",
                   command=self.delete_student).pack(anchor="e", pady=8)

    def build_mark_tab(self):
        top = ttk.Frame(self.mark_tab)
        top.pack(fill="x", pady=8)

        ttk.Label(top, text="Attendance Date (YYYY-MM-DD):").pack(side="left")
        self.date_var = tk.StringVar(value=date.today().isoformat())
        ttk.Entry(top, textvariable=self.date_var, width=15).pack(side="left", padx=8)
        ttk.Button(top, text="Load Students", command=self.load_attendance_students).pack(side="left")

        ttk.Label(self.mark_tab, text="Select a student and mark their attendance:",
                  font=("Arial", 11, "bold")).pack(anchor="w", pady=(12, 5))
        columns = ("roll", "name", "department", "status")
        self.att_tree = ttk.Treeview(self.mark_tab, columns=columns, show="headings", height=14)
        for col, title, width in [
            ("roll", "Roll Number", 150), ("name", "Student Name", 300),
            ("department", "Department", 220), ("status", "Current Status", 150)
        ]:
            self.att_tree.heading(col, text=title)
            self.att_tree.column(col, width=width, anchor="center")
        self.att_tree.pack(fill="both", expand=True)

        buttons = ttk.Frame(self.mark_tab)
        buttons.pack(pady=10)
        ttk.Button(buttons, text="Mark Present", command=lambda: self.set_status("Present")).pack(side="left", padx=6)
        ttk.Button(buttons, text="Mark Absent", command=lambda: self.set_status("Absent")).pack(side="left", padx=6)
        self.load_attendance_students()

    def build_report_tab(self):
        controls = ttk.Frame(self.report_tab)
        controls.pack(fill="x", pady=8)
        ttk.Label(controls, text="Date (YYYY-MM-DD):").pack(side="left")
        self.report_date_var = tk.StringVar(value=date.today().isoformat())
        ttk.Entry(controls, textvariable=self.report_date_var, width=15).pack(side="left", padx=8)
        ttk.Button(controls, text="Show Date Report", command=self.refresh_report).pack(side="left", padx=4)
        ttk.Button(controls, text="Export CSV", command=self.export_csv).pack(side="left", padx=4)

        self.report_summary = ttk.Label(self.report_tab, text="")
        self.report_summary.pack(anchor="w", pady=8)

        columns = ("roll", "name", "department", "present", "absent", "percentage")
        self.report_tree = ttk.Treeview(self.report_tab, columns=columns, show="headings", height=15)
        headings = [
            ("roll", "Roll Number", 130), ("name", "Student Name", 230),
            ("department", "Department", 170), ("present", "Present", 90),
            ("absent", "Absent", 90), ("percentage", "Attendance %", 120)
        ]
        for col, title, width in headings:
            self.report_tree.heading(col, text=title)
            self.report_tree.column(col, width=width, anchor="center")
        self.report_tree.pack(fill="both", expand=True)

    def add_student(self):
        values = [self.roll_var.get().strip(), self.name_var.get().strip(),
                  self.dept_var.get().strip(), self.sem_var.get().strip()]
        if not all(values):
            messagebox.showwarning("Missing information", "Please fill in all student fields.")
            return
        try:
            self.conn.execute(
                "INSERT INTO students (roll_no, name, department, semester) VALUES (?, ?, ?, ?)", values)
            self.conn.commit()
            for var in (self.roll_var, self.name_var, self.dept_var, self.sem_var):
                var.set("")
            self.load_students()
            self.load_attendance_students()
            self.refresh_report()
            messagebox.showinfo("Success", "Student added successfully.")
        except sqlite3.IntegrityError:
            messagebox.showerror("Duplicate roll number", "This roll number already exists.")

    def delete_student(self):
        selected = self.student_tree.selection()
        if not selected:
            messagebox.showwarning("Select student", "Please select a student to delete.")
            return
        item = self.student_tree.item(selected[0])
        roll = item["values"][0]
        if messagebox.askyesno("Confirm deletion", f"Delete student {roll} and their attendance records?"):
            self.conn.execute("DELETE FROM attendance WHERE student_id=(SELECT id FROM students WHERE roll_no=?)", (roll,))
            self.conn.execute("DELETE FROM students WHERE roll_no=?", (roll,))
            self.conn.commit()
            self.load_students()
            self.load_attendance_students()
            self.refresh_report()

    def load_students(self):
        for item in self.student_tree.get_children():
            self.student_tree.delete(item)
        rows = self.conn.execute(
            "SELECT roll_no, name, department, semester FROM students ORDER BY roll_no").fetchall()
        for row in rows:
            self.student_tree.insert("", "end", values=row)

    def valid_date(self, value):
        try:
            datetime.strptime(value, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def load_attendance_students(self):
        attendance_date = self.date_var.get().strip()
        if not self.valid_date(attendance_date):
            messagebox.showerror("Invalid date", "Enter the date in YYYY-MM-DD format.")
            return
        for item in self.att_tree.get_children():
            self.att_tree.delete(item)
        rows = self.conn.execute("""
            SELECT s.roll_no, s.name, s.department,
                   COALESCE(a.status, 'Not Marked')
            FROM students s
            LEFT JOIN attendance a
              ON a.student_id=s.id AND a.attendance_date=?
            ORDER BY s.roll_no
        """, (attendance_date,)).fetchall()
        for row in rows:
            self.att_tree.insert("", "end", values=row)

    def set_status(self, status):
        selected = self.att_tree.selection()
        if not selected:
            messagebox.showwarning("Select student", "Select a student first.")
            return
        attendance_date = self.date_var.get().strip()
        if not self.valid_date(attendance_date):
            messagebox.showerror("Invalid date", "Enter the date in YYYY-MM-DD format.")
            return
        roll = self.att_tree.item(selected[0])["values"][0]
        student_id = self.conn.execute("SELECT id FROM students WHERE roll_no=?", (roll,)).fetchone()[0]
        self.conn.execute("""
            INSERT INTO attendance (student_id, attendance_date, status)
            VALUES (?, ?, ?)
            ON CONFLICT(student_id, attendance_date)
            DO UPDATE SET status=excluded.status
        """, (student_id, attendance_date, status))
        self.conn.commit()
        self.load_attendance_students()
        self.refresh_report()

    def refresh_report(self):
        if not hasattr(self, "report_tree"):
            return
        report_date = self.report_date_var.get().strip()
        if not self.valid_date(report_date):
            return
        for item in self.report_tree.get_children():
            self.report_tree.delete(item)

        rows = self.conn.execute("""
            SELECT s.roll_no, s.name, s.department,
                   SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END),
                   SUM(CASE WHEN a.status='Absent' THEN 1 ELSE 0 END),
                   COUNT(a.id)
            FROM students s
            LEFT JOIN attendance a ON a.student_id=s.id
            GROUP BY s.id
            ORDER BY s.roll_no
        """).fetchall()

        present_today, absent_today = self.conn.execute("""
            SELECT SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END),
                   SUM(CASE WHEN status='Absent' THEN 1 ELSE 0 END)
            FROM attendance WHERE attendance_date=?
        """, (report_date,)).fetchone()
        self.report_summary.config(
            text=f"Report date: {report_date}    |    Present: {present_today or 0}    |    Absent: {absent_today or 0}"
        )
        for roll, name, dept, present, absent, total in rows:
            present, absent, total = present or 0, absent or 0, total or 0
            pct = (present / total * 100) if total else 0
            self.report_tree.insert("", "end",
                values=(roll, name, dept, present, absent, f"{pct:.1f}%"))

    def export_csv(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV files", "*.csv")],
            initialfile="attendance_report.csv")
        if not path:
            return
        rows = self.conn.execute("""
            SELECT s.roll_no, s.name, s.department, a.attendance_date, a.status
            FROM attendance a JOIN students s ON s.id=a.student_id
            ORDER BY a.attendance_date DESC, s.roll_no
        """).fetchall()
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Roll Number", "Student Name", "Department", "Date", "Status"])
            writer.writerows(rows)
        messagebox.showinfo("Export complete", f"Attendance exported to:\n{path}")

    def close(self):
        self.conn.close()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = AttendanceApp(root)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()
