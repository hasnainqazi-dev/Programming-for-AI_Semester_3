from student_toolkit import generate_summary, parse_marks, save_report

name = input("Enter student name: ")
marks_text = input("Enter marks separated by commas: ")

try:
    marks = parse_marks(marks_text)

    report = generate_summary(name, marks)

    print("\nStudent Report")
    print(report)

    save_report("student_report.txt", report)

    print("\nReport saved to student_report.txt")

except ValueError as error:
    print("Invalid marks:", error)
