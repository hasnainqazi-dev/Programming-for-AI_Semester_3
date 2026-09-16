import student_utils

assert student_utils.calculate_grade(85) == "A"
assert student_utils.calculate_grade(49) == "F"
assert student_utils.calculate_average([60, 70, 80]) == 70
print("All assertion checks passed.")