import numpy as np

# F1
# Error: The shapes of a and b are different, so they cannot be added.
# Cause: NumPy cannot match 4 columns with 2 columns.
# Fix: Make both arrays the same shape before adding them.

a = np.ones((3, 4))
b = np.ones((3, 2))

b_fixed = np.ones((3, 4))
result = a + b_fixed

print("F1 corrected result shape:", result.shape)


# F2
# Error: 'and' does not work with NumPy array conditions.
# Cause: The condition needs to be checked for every value in the array.
# Fix: Use & and put each condition inside parentheses.

values = np.array([10, 20, 30, 40])
selected = values[(values > 15) & (values < 35)]

print("\nF2 selected:", selected)


# F3
# Error: axis=0 gives the average of each column.
# Cause: We want the average of each row for every student.
# Fix: Use axis=1 to calculate row averages.

scores = np.array([[70, 80, 90],[60, 75, 85]])

student_averages = np.mean(scores, axis=1)

print("\nF3 student averages:", student_averages)
