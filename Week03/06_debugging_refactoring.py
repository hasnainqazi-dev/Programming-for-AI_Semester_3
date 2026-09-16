# G1 - Missing colon

# Error: Missing colon after the function definition.
# Cause: Python function definitions must end with a colon.
# Fix: Add a colon after average(a, b).

def average(a, b):
    return (a + b) / 2

print("Average:", average(10, 20))


# G2 - Returning printed output

# Error: The function returns print(number * 2).
# Cause: print() displays the value but returns None.
# Fix: Return number * 2 directly.

def double(number):
    return number * 2

print("Double:", double(5))


# G3 - Silent failure

# Error: The except block uses pass and gives no error message.
# Cause: Invalid input causes ValueError, but the error is silently ignored.
# Fix: Catch ValueError and tell the user to enter a valid integer.

try:
    age = int(input("Age: "))
    print("Age:", age)
except ValueError:
    print("Please enter a valid integer for age.")


# G4 - Refactoring challenge

# Error: The same grade-checking logic is repeated for every student.
# Cause: Separate if-elif-else statements are used for each student.
# Fix: Create one calculate_grade(mark) function and reuse it.

def calculate_grade(mark):
    if mark >= 85:
        return "A"
    elif mark >= 70:
        return "B"
    else:
        return "below B"


ali_mark = 88
sara_mark = 73
hamza_mark = 62

print("Ali:", calculate_grade(ali_mark))
print("Sara:", calculate_grade(sara_mark))
print("Hamza:", calculate_grade(hamza_mark))