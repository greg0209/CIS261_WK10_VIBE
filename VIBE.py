#Jose G Morales
#CIS261
#VIBE Coding

import os


DATA_FILE = "student_grades.txt"
ESCAPE = "\x1b"


class ExitRequested(Exception):
    """Signal that the user requested to exit with ESC."""


def calculate_average(test1, test2, test3):
    return (test1 + test2 + test3) / 3


def calculate_grade(average):
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def prompt_text(prompt):
    value = input(prompt).strip()
    if value == ESCAPE or value.casefold() == "esc":
        raise ExitRequested
    return value


def prompt_score(prompt):
    while True:
        value = prompt_text(prompt)
        try:
            score = float(value)
        except ValueError:
            print("Please enter a numeric score from 0 to 100.")
            continue

        if 0 <= score <= 100:
            return score
        print("Scores must be between 0 and 100.")


def add_student(students):
    print("\nAdd a student (enter ESC at any prompt to exit).")
    name = prompt_text("Student name: ")
    student_id = prompt_text("Student ID: ")

    if not name or not student_id:
        print("Name and student ID cannot be blank.")
        return
    if "|" in name or "|" in student_id:
        print("Name and student ID cannot contain the | character.")
        return

    test1 = prompt_score("Test 1 score: ")
    test2 = prompt_score("Test 2 score: ")
    test3 = prompt_score("Test 3 score: ")
    average = calculate_average(test1, test2, test3)

    students.append(
        {
            "name": name,
            "id": student_id,
            "test1": test1,
            "test2": test2,
            "test3": test3,
            "average": average,
            "grade": calculate_grade(average),
        }
    )
    print(f"Added {name} with an average of {average:.2f} ({calculate_grade(average)}).")


def display_students(students):
    if not students:
        print("\nNo student records to display.")
        return

    headers = ("Name", "Student ID", "Test 1", "Test 2", "Test 3", "Average", "Grade")
    rows = [
        (
            student["name"],
            student["id"],
            f'{student["test1"]:.2f}',
            f'{student["test2"]:.2f}',
            f'{student["test3"]:.2f}',
            f'{student["average"]:.2f}',
            student["grade"],
        )
        for student in students
    ]
    widths = [
        max(len(headers[index]), *(len(row[index]) for row in rows))
        for index in range(len(headers))
    ]
    print("\n" + " | ".join(header.ljust(widths[index]) for index, header in enumerate(headers)))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(" | ".join(value.ljust(widths[index]) for index, value in enumerate(row)))


def view_student_record(students):
    student_id = prompt_text("\nEnter the student ID to view: ")
    matches = [student for student in students if student["id"] == student_id]
    if matches:
        display_students(matches)
    else:
        print(f"No student record found for ID '{student_id}'.")


def display_statistics(students):
    if not students:
        print("\nClass statistics are unavailable because there are no student records.")
        return

    highest = max(students, key=lambda student: student["average"])
    lowest = min(students, key=lambda student: student["average"])
    class_average = sum(student["average"] for student in students) / len(students)
    print("\nClass statistics:")
    print(f"Highest average: {highest['average']:.2f} ({highest['name']})")
    print(f"Lowest average:  {lowest['average']:.2f} ({lowest['name']})")
    print(f"Class average:   {class_average:.2f}")


def search_student(students):
    search_name = prompt_text("\nEnter a student name to search for: ").casefold()
    if not search_name:
        print("Search name cannot be blank.")
        return

    matches = [
        student for student in students
        if search_name in student["name"].casefold()
    ]
    if matches:
        display_students(matches)
    else:
        print(f"No students found matching '{search_name}'.")


def load_students():
    students = []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                fields = line.rstrip("\n").split("|")
                if len(fields) != 7:
                    print(f"Skipping invalid record on line {line_number}: expected 7 fields.")
                    continue
                try:
                    test1, test2, test3 = map(float, fields[2:5])
                    float(fields[5])
                except ValueError:
                    print(f"Skipping invalid record on line {line_number}: scores must be numeric.")
                    continue

                name, student_id = fields[:2]
                if (
                    not name
                    or not student_id
                    or not all(0 <= score <= 100 for score in (test1, test2, test3))
                ):
                    print(f"Skipping invalid record on line {line_number}: invalid name, ID, or score.")
                    continue

                average = calculate_average(test1, test2, test3)
                students.append(
                    {
                        "name": name,
                        "id": student_id,
                        "test1": test1,
                        "test2": test2,
                        "test3": test3,
                        "average": average,
                        "grade": calculate_grade(average),
                    }
                )
    except FileNotFoundError:
        print(f"No saved records found. A new {DATA_FILE} will be created when you save.")
    except OSError as error:
        print(f"Could not load student records from {DATA_FILE}: {error}")

    return students


def save_students(students):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            for student in students:
                file.write(
                    f'{student["name"]}|{student["id"]}|'
                    f'{student["test1"]:.2f}|{student["test2"]:.2f}|'
                    f'{student["test3"]:.2f}|{student["average"]:.2f}|'
                    f'{student["grade"]}\n'
                )
    except OSError as error:
        print(f"Could not save student records to {DATA_FILE}: {error}")
        return False
    return True


def show_menu():
    print("\nStudent Grade Manager")
    print("1. Add student record")
    print("2. Save student records")
    print("3. View student record by ID")
    print("4. View all student records")
    print("5. Display class statistics")
    print("6. Search by name")
    print("7. Save and exit")
    print("You can also enter ESC to save and exit.")


def main():
    students = load_students()
    print(f"Loaded {len(students)} student record(s).")

    try:
        while True:
            show_menu()
            choice = prompt_text("Choose an option: ")
            if choice == "1":
                add_student(students)
                save_students(students)
            elif choice == "2":
                if save_students(students):
                    print(f"Records saved to {os.path.abspath(DATA_FILE)}.")
            elif choice == "3":
                view_student_record(students)
            elif choice == "4":
                display_students(students)
            elif choice == "5":
                display_statistics(students)
            elif choice == "6":
                search_student(students)
            elif choice == "7":
                raise ExitRequested
            else:
                print("Please choose a menu number from 1 to 7, or enter ESC to exit.")
    except (ExitRequested, EOFError):
        print("\nSaving student records...")
        if save_students(students):
            print(f"Records saved to {os.path.abspath(DATA_FILE)}.")
        print("Goodbye!")


if __name__ == "__main__":
    main()