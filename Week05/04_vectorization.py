import numpy as np

# D1: Perform calculations on full arrays
temperatures = np.array([20, 25, 30, 35, 40])
fahrenheit = temperatures * 9 / 5 + 32

marks = np.array([55, 67, 72, 88, 91])
adjusted = np.minimum(marks + 5, 100)

normalized = (marks - marks.min()) / (marks.max() - marks.min())

print("Celsius:", temperatures)
print("Fahrenheit:", fahrenheit)

print("\nOriginal marks:", marks)
print("Adjusted marks:", adjusted)
print("Normalized marks:", normalized)

# D2: Broadcasting ,Add the bonus to every row
scores = np.array([[70, 75, 80],[60, 65, 70],[85, 90, 95]])

bonus = np.array([2, 3, 5])
adjusted_scores = scores + bonus

print("\nScores:\n", scores)
print("Bonus:", bonus)
print("Adjusted scores:\n", adjusted_scores)
