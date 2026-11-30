"""Student Record and Academic Management System - Unit 3
Modular console program with permanent JSON storage and error handling.
The file students.json is created beside this Python program when first saved.
"""

import json
from pathlib import Path

DATA_FILE = Path(__file__).with_name("students.json")


def load_students():
    """Load saved records; return an empty dictionary if no data exists yet."""
    if not DATA_FILE.exists():
        return {}
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, dict):
            raise ValueError("The saved data must be a dictionary.")
        return data
    except (json.JSONDecodeError, OSError, ValueError) as error:
        print(f"Could not load saved records: {error}")
        print("Starting with an empty record list. The original file is left unchanged.")
        return {}


def save_students(students):
    """Save records safely to a temporary file, then replace the data file."""
    temporary_file = DATA_FILE.with_suffix(".tmp")
    try:
        with temporary_file.open("w", encoding="utf-8") as file:
            json.dump(students, file, indent=4, ensure_ascii=False)
        temporary_file.replace(DATA_FILE)
        return True
    except OSError as error:
        print(f"Could not save records: {error}")
        try:
            temporary_file.unlink(missing_ok=True)
        except OSError:
            pass
        return False


def read_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Please enter a value; it cannot be blank.")


def read_number(prompt, minimum, maximum):
    while True:
        try:
            value = float(input(prompt))
            if minimum <= value <= maximum:
                return value
            print(f"Enter a number from {minimum} to {maximum}.")
        except ValueError:
            print("That was not a valid number. Try again.")


def calculate_average(marks):
    return sum(marks) / len(marks) if marks else 0.0


def calculate_grade(average):
    if average >= 90:
        return "A+"
    if average >= 80:
        return "A"
    if average >= 70:
        return "B"
    if average >= 60:
        return "C"
    if average >= 50:
        return "D"
    return "F"


def enter_subjects_and_marks():
    subject_count = int(read_number("Number of subjects (1-10): ", 1, 10))
    subjects = []
    marks = []
    for index in range(subject_count):
        subjects.append(read_text(f"Subject {index + 1}: "))
        marks.append(read_number(f"Mark for {subjects[-1]} (0-100): ", 0, 100))
    return subjects, marks


def add_student(students):
    print("\n--- Add Student ---")
    roll = read_text("Roll number: ")
    if roll in students:
        print("A student with that roll number already exists.")
        return

    name = read_text("Name: ")
    department = read_text("Department: ")
    registration = read_text("Registration number: ")
    date_of_birth = read_text("Date of birth (YYYY-MM-DD): ")
    address = read_text("Address: ")
    email = read_text("Email ID: ")
    subjects, marks = enter_subjects_and_marks()
    attendance = read_number("Attendance percentage (0-100): ", 0, 100)
    clubs = [club.strip() for club in input("Clubs (comma-separated, optional): ").split(",") if club.strip()]

    students[roll] = {
        "registration": registration,
        "name": name,
        "department": department,
        "date_of_birth": date_of_birth,
        "address": address,
        "email": email,
        "subjects": subjects,
        "marks": marks,
        "attendance": attendance,
        "clubs": sorted(set(clubs)),
    }
    if save_students(students):
        print("Student added and saved.")
    else:
        print("Student was added in this session but could not be saved.")


def display_student(roll, student):
    average = calculate_average(student.get("marks", []))
    print(f"\nRoll number   : {roll}")
    print(f"Registration  : {student.get('registration', '')}")
    print(f"Name          : {student.get('name', '')}")
    print(f"Department    : {student.get('department', '')}")
    print(f"Date of birth : {student.get('date_of_birth', '')}")
    print(f"Address       : {student.get('address', '')}")
    print(f"Email         : {student.get('email', '')}")
    print("Subjects and marks:")
    for subject, mark in zip(student.get("subjects", []), student.get("marks", [])):
        print(f"  {subject}: {mark:g}")
    print(f"Average       : {average:.2f}")
    print(f"Grade         : {calculate_grade(average)}")
    print(f"Attendance    : {student.get('attendance', 0):.1f}%")
    print("Clubs         : " + (", ".join(student.get("clubs", [])) or "None"))


def search_student(students):
    roll = input("Roll number to search: ").strip()
    if roll in students:
        display_student(roll, students[roll])
    else:
        print("Student not found.")


def update_student(students):
    roll = input("Roll number to update: ").strip()
    if roll not in students:
        print("Student not found.")
        return
    student = students[roll]
    print("Press Enter to keep the current value.")
    for key, label in (("name", "Name"), ("department", "Department"),
                       ("registration", "Registration number"),
                       ("date_of_birth", "Date of birth"),
                       ("address", "Address"), ("email", "Email")):
        value = input(f"{label} [{student.get(key, '')}]: ").strip()
        if value:
            student[key] = value

    if input("Update subjects and marks? (y/n): ").strip().lower() == "y":
        student["subjects"], student["marks"] = enter_subjects_and_marks()
    student["attendance"] = read_number("Attendance percentage (0-100): ", 0, 100)
    club_text = input("Clubs (comma-separated; Enter clears clubs): ")
    student["clubs"] = sorted({club.strip() for club in club_text.split(",") if club.strip()})
    if save_students(students):
        print("Record updated and saved.")


def delete_student(students):
    roll = input("Roll number to delete: ").strip()
    if roll not in students:
        print("Student not found.")
        return
    del students[roll]
    if save_students(students):
        print("Record deleted and saved.")


def display_all(students):
    if not students:
        print("No student records are available.")
        return
    for roll, student in students.items():
        display_student(roll, student)
        print("-" * 40)


def show_reports(students):
    if not students:
        print("No records available for reports.")
        return
    departments = sorted({student.get("department", "") for student in students.values()})
    print(f"Total students: {len(students)}")
    print("Departments: " + ", ".join(departments))
    for department in departments:
        print(f"\n{department} department:")
        for roll, student in students.items():
            if student.get("department", "").casefold() == department.casefold():
                print(f"  {roll} - {student.get('name', '')}")
    top_roll, top_student = max(students.items(), key=lambda item: calculate_average(item[1].get("marks", [])))
    top_average = calculate_average(top_student.get("marks", []))
    print(f"\nHighest scorer: {top_student.get('name', '')} ({top_roll}) - "
          f"{top_average:.2f}, Grade {calculate_grade(top_average)}")


def main():
    students = load_students()
    print(f"Loaded {len(students)} saved student record(s).")
    while True:
        print("\n===== Student Record Management System =====")
        print("1. Add student")
        print("2. Search student")
        print("3. Update student")
        print("4. Delete student")
        print("5. Display all records")
        print("6. Reports")
        print("7. Exit")
        choice = input("Choose an option (1-7): ").strip()
        try:
            if choice == "1":
                add_student(students)
            elif choice == "2":
                search_student(students)
            elif choice == "3":
                update_student(students)
            elif choice == "4":
                delete_student(students)
            elif choice == "5":
                display_all(students)
            elif choice == "6":
                show_reports(students)
            elif choice == "7":
                print("Goodbye!")
                break
            else:
                print("Choose a menu option from 1 to 7.")
        except (EOFError, KeyboardInterrupt):
            print("\nInput cancelled. Returning to the menu.")
        except (KeyError, TypeError) as error:
            print(f"A record could not be processed: {error}")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nProgram closed.")
