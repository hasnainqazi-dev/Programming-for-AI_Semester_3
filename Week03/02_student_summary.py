from student_utils import calculate_average, calculate_grade, format_summary

name = "Ali"
marks = [78, 86, 91]
average = calculate_average(marks)
grade = calculate_grade(average)
summary = format_summary(name, average, grade)
print(summary)
'''
import student_utils
name = "Ali"
marks = [78, 86, 91]
average = student_utils.calculate_average(marks)
grade = student_utils.calculate_grade(average)
summary = student_utils.format_summary(name, average, grade)
print(summary)
'''