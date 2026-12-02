"""
Student Management System
Course: Computational Thinking and Programming (2026CSAE100)
Bennett University - School of CSET
"""
import json
import os

DATA_FILE = "students.json"
SUBJECTS = {"Maths": 4, "Physics": 3, "Programming": 4, "English": 2}  # subject: credits
PASS_MARK = 40
MIN_ATTENDANCE = 75.0

students = {}  # roll -> {"name", "dept", "marks": {subject: score}, "attendance": [P/A]}


# ---------- File handling ----------
def load_data():
    global students
    try:
        with open(DATA_FILE, "r") as f:
            students = json.load(f)
        print(f"Loaded {len(students)} record(s) from {DATA_FILE}.")
    except FileNotFoundError:
        students = {}
    except json.JSONDecodeError:
        print("Data file is corrupted. Starting with empty records.")
        students = {}


def save_data():
    try:
        with open(DATA_FILE, "w") as f:
            json.dump(students, f, indent=4)
    except OSError as e:
        print("Could not save data:", e)


# ---------- Input helpers (exception handling) ----------
def read_marks(prompt):
    while True:
        try:
            value = float(input(prompt))
            if 0 <= value <= 100:
                return value
            print("Marks must be between 0 and 100.")
        except ValueError:
            print("Invalid number. Please try again.")


# ---------- Computation ----------
def percentage(s):
    total = sum(s["marks"][sub] * cr for sub, cr in SUBJECTS.items() if sub in s["marks"])
    credits = sum(cr for sub, cr in SUBJECTS.items() if sub in s["marks"])
    return total / credits if credits else 0.0


def attendance_percent(s):
    a = s["attendance"]
    return a.count("P") / len(a) * 100 if a else 0.0


def get_grade(p):
    if p >= 90: return "A+"
    if p >= 80: return "A"
    if p >= 70: return "B"
    if p >= 60: return "C"
    if p >= PASS_MARK: return "D"
    return "F"


def has_passed(s):
    return bool(s["marks"]) and all(m >= PASS_MARK for m in s["marks"].values())


def standing(s):
    p, att = percentage(s), attendance_percent(s)
    notes = []
    if not has_passed(s):
        notes.append("Academic Probation")
    if s["attendance"] and att < MIN_ATTENDANCE:
        notes.append("At-Risk (Low Attendance)")
    if p >= 85 and has_passed(s) and att >= MIN_ATTENDANCE:
        notes.append("Dean's List")
    return ", ".join(notes) if notes else "Good Standing"


# ---------- Features ----------
def add_student():
    roll = input("Enter Roll Number: ").strip().upper()
    if not roll:
        print("Roll number cannot be empty.")
        return
    if roll in students:
        print("A student with this roll number already exists.")
        return
    name = input("Enter Name: ").strip().title()
    dept = input("Enter Department: ").strip().upper()
    students[roll] = {"name": name, "dept": dept, "marks": {}, "attendance": []}
    print("Student added successfully!")
    save_data()


def print_table(rows):
    if not rows:
        print("No records found.")
        return
    print(f"\n{'Roll':<12}{'Name':<18}{'Dept':<8}{'Percent':>8}{'Grade':>7}{'Attend%':>9}")
    print("-" * 62)
    for roll, s in rows:
        print(f"{roll:<12}{s['name']:<18}{s['dept']:<8}"
              f"{percentage(s):>8.2f}{get_grade(percentage(s)):>7}{attendance_percent(s):>9.1f}")
    print()


def view_students():
    print_table(sorted(students.items()))


def search_student():
    key = input("Search by (1) Roll  (2) Name  (3) Department: ").strip()
    if key not in ("1", "2", "3"):
        print("Invalid option.")
        return
    term = input("Enter search text: ").strip().lower()
    if key == "1":
        found = [(r, s) for r, s in students.items() if term == r.lower()]
    elif key == "2":
        found = [(r, s) for r, s in students.items() if term in s["name"].lower()]
    else:
        found = [(r, s) for r, s in students.items() if term == s["dept"].lower()]
    print_table(found)


def update_student():
    roll = input("Enter Roll Number to update: ").strip().upper()
    if roll not in students:
        print("Student not found!")
        return
    s = students[roll]
    new_name = input(f"New name [{s['name']}] (Enter to keep): ").strip()
    new_dept = input(f"New department [{s['dept']}] (Enter to keep): ").strip()
    if new_name:
        s["name"] = new_name.title()
    if new_dept:
        s["dept"] = new_dept.upper()
    print("Record updated.")
    save_data()


def delete_student():
    roll = input("Enter Roll Number to delete: ").strip().upper()
    if roll in students:
        if input(f"Delete {students[roll]['name']}? (y/n): ").lower() == "y":
            del students[roll]
            print("Record deleted.")
            save_data()
        else:
            print("Deletion cancelled.")
    else:
        print("Student not found!")


def enter_marks():
    roll = input("Enter Roll Number: ").strip().upper()
    if roll not in students:
        print("Student not found!")
        return
    for sub in SUBJECTS:
        students[roll]["marks"][sub] = read_marks(f"Marks in {sub} (0-100): ")
    print("Marks saved.")
    save_data()


def mark_attendance():
    roll = input("Enter Roll Number: ").strip().upper()
    if roll not in students:
        print("Student not found!")
        return
    days = input("Enter attendance string (P/A for each day, e.g. PPAPP): ").strip().upper()
    if not days or any(c not in "PA" for c in days):
        print("Invalid input. Use only P and A.")
        return
    students[roll]["attendance"].extend(days)
    print(f"Attendance now {attendance_percent(students[roll]):.1f}%.")
    save_data()


def build_report(roll):
    s = students[roll]
    p = percentage(s)
    lines = ["=" * 40, "          REPORT CARD", "=" * 40,
             f"Roll No    : {roll}", f"Name       : {s['name']}", f"Department : {s['dept']}",
             "-" * 40, f"{'Subject':<14}{'Credits':>8}{'Marks':>8}"]
    for sub, cr in SUBJECTS.items():
        lines.append(f"{sub:<14}{cr:>8}{s['marks'].get(sub, 0):>8.1f}")
    lines += ["-" * 40, f"Percentage : {p:.2f}%", f"Grade      : {get_grade(p)}",
              f"Result     : {'PASS' if has_passed(s) else 'FAIL'}",
              f"Attendance : {attendance_percent(s):.1f}%", f"Standing   : {standing(s)}",
              "=" * 40]
    return "\n".join(lines)


def generate_report():
    roll = input("Enter Roll Number for Report Card: ").strip().upper()
    if roll not in students:
        print("Student not found!")
        return
    if not students[roll]["marks"]:
        print("No marks entered for this student yet.")
        return
    report = build_report(roll)
    print("\n" + report)
    if input("Export to text file? (y/n): ").lower() == "y":
        with open(f"report_{roll}.txt", "w") as f:
            f.write(report)
        print(f"Saved as report_{roll}.txt")


def filter_students():
    print("1. Passed  2. Failed  3. Above a percentage")
    c = input("Choose: ").strip()
    if c == "1":
        print_table([(r, s) for r, s in sorted(students.items()) if has_passed(s)])
    elif c == "2":
        print_table([(r, s) for r, s in sorted(students.items()) if s["marks"] and not has_passed(s)])
    elif c == "3":
        try:
            t = float(input("Minimum percentage: "))
        except ValueError:
            print("Invalid number.")
            return
        print_table([(r, s) for r, s in sorted(students.items()) if percentage(s) >= t])
    else:
        print("Invalid option.")


# ---------- Main menu ----------
MENU = """
===== STUDENT MANAGEMENT SYSTEM =====
1. Add Student
2. View All Students
3. Search Student
4. Update Student
5. Delete Student
6. Enter Marks
7. Mark Attendance
8. Generate Report Card
9. Filter (Pass/Fail/Percentage)
0. Exit"""

ACTIONS = {"1": add_student, "2": view_students, "3": search_student, "4": update_student,
           "5": delete_student, "6": enter_marks, "7": mark_attendance,
           "8": generate_report, "9": filter_students}


def main():
    load_data()
    while True:
        print(MENU)
        choice = input("Enter choice: ").strip()
        if choice == "0":
            save_data()
            print("Data saved. Goodbye!")
            break
        action = ACTIONS.get(choice)
        if action:
            action()
        else:
            print("Invalid input! Try again.")


if __name__ == "__main__":
    main()
