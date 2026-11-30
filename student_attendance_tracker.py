import json
import os
from datetime import date, datetime

DATA_FILE = "attendance_data.json"
LOW_ATTENDANCE_LIMIT = 75.0

#creating class
class Student:
    """Stores one student's identity and attendance history."""

    def __init__(self, roll_no, name, attendance=None):
        self.roll_no = str(roll_no).strip()
        self.name = str(name).strip()
        self.attendance = attendance if attendance is not None else {}

    def total_classes(self):
        return len(self.attendance)

    def present_count(self):
        return sum(1 for status in self.attendance.values() if status == "Present")

    def percentage(self):
        total = self.total_classes()
        if total == 0:
            return 0.0
        return (self.present_count() / total) * 100


class AttendanceTracker:
    """Manages students, daily attendance, reports and JSON persistence."""

    def __init__(self, filename=DATA_FILE):
        self.filename = filename
        self.students = {}
        self.load_data()

    def load_data(self):
        if not os.path.exists(self.filename):
            self.students = {}
            return
        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                data = json.load(file)
            self.students = {
                roll: Student(item["roll_no"], item["name"], item.get("attendance", {}))
                for roll, item in data.items()
            }
        except (json.JSONDecodeError, OSError, KeyError, TypeError):
            print("Warning: data file could not be read. Starting with an empty list.")
            self.students = {}

    def save_data(self):
        data = {
            roll: {
                "roll_no": student.roll_no,
                "name": student.name,
                "attendance": student.attendance
            }
            for roll, student in self.students.items()
        }
        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

    def add_student(self, roll_no, name):
        roll_no = str(roll_no).strip()
        name = str(name).strip()
        if not roll_no or not name:
            return False, "Roll number and name cannot be empty."
        if roll_no in self.students:
            return False, "A student with this roll number already exists."
        self.students[roll_no] = Student(roll_no, name)
        self.save_data()
        return True, "Student added successfully."

    def mark_attendance(self, roll_no, status, attendance_date=None):
        roll_no = str(roll_no).strip()
        status = status.title().strip()
        if roll_no not in self.students:
            return False, "Student not found."
        if status not in ("Present", "Absent"):
            return False, "Status must be Present or Absent."
        day = attendance_date or date.today().isoformat()
        try:
            datetime.strptime(day, "%Y-%m-%d")
        except ValueError:
            return False, "Date must be in YYYY-MM-DD format."
        self.students[roll_no].attendance[day] = status
        self.save_data()
        return True, f"Attendance saved: {status} on {day}."

    def attendance_report(self, roll_no):
        student = self.students.get(str(roll_no).strip())
        if student is None:
            return None
        return {
            "name": student.name,
            "roll_no": student.roll_no,
            "present": student.present_count(),
            "total": student.total_classes(),
            "percentage": student.percentage(),
            "eligible": student.percentage() >= LOW_ATTENDANCE_LIMIT
        }

    def show_all_students(self):
        return sorted(self.students.values(), key=lambda student: student.roll_no)

    def low_attendance_students(self):
        return [
            student for student in self.show_all_students()
            if student.total_classes() > 0 and student.percentage() < LOW_ATTENDANCE_LIMIT
        ]


def read_non_empty(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input cannot be empty. Please try again.")


def display_menu():
    print("\\n========== STUDENT ATTENDANCE TRACKER ==========")
    print("1. Add student")
    print("2. Mark attendance")
    print("3. View all students")
    print("4. View individual attendance report")
    print("5. View students below 75% attendance")
    print("6. Exit")


def main():
    tracker = AttendanceTracker()
    while True:
        display_menu()
        choice = input("Enter your choice (1-6): ").strip()

        if choice == "1":
            roll = read_non_empty("Enter roll number: ")
            name = read_non_empty("Enter student name: ")
            success, message = tracker.add_student(roll, name)
            print(message)

        elif choice == "2":
            roll = read_non_empty("Enter roll number: ")
            status = input("Enter status (Present/Absent): ").strip()
            day = input("Enter date (YYYY-MM-DD) or press Enter for today: ").strip()
            success, message = tracker.mark_attendance(roll, status, day or None)
            print(message)

        elif choice == "3":
            students = tracker.show_all_students()
            if not students:
                print("No students have been added yet.")
            else:
                print("\\nROLL NO.\\tNAME\\t\\tPRESENT/TOTAL\\tPERCENTAGE")
                for student in students:
                    print(
                        f"{student.roll_no}\\t\\t{student.name}\\t\\t"
                        f"{student.present_count()}/{student.total_classes()}\\t\\t"
                        f"{student.percentage():.2f}%"
                    )

        elif choice == "4":
            roll = read_non_empty("Enter roll number: ")
            report = tracker.attendance_report(roll)
            if report is None:
                print("Student not found.")
            else:
                print(f"Name: {report['name']}")
                print(f"Roll number: {report['roll_no']}")
                print(f"Present: {report['present']} out of {report['total']}")
                print(f"Attendance: {report['percentage']:.2f}%")
                print("Eligibility:", "Eligible" if report["eligible"] else "Below 75%")

        elif choice == "5":
            low_students = tracker.low_attendance_students()
            if not low_students:
                print("No students are currently below 75% (with recorded classes).")
            else:
                print("\\nStudents below 75% attendance:")
                for student in low_students:
                    print(f"{student.roll_no} - {student.name}: {student.percentage():.2f}%")

        elif choice == "6":
            print("Thank you for using Student Attendance Tracker.")
            break

        else:
            print("Invalid choice. Enter a number from 1 to 6.")


if __name__ == "__main__":
    main()
