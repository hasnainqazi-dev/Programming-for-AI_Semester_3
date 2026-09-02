# Part E - Debugging (15 minutes)

# ---------------------------------------------------------
# E1. Broken string
# ---------------------------------------------------------
# Original (broken) code:
#     print("Hello)
#
# Error: SyntaxError: unterminated string literal
#
# Explanation: The opening double quote before "Hello" is never closed,
# so Python cannot tell where the string ends. Every string must start
# and end with a matching quote character.
#
# Correction:
print("Hello")


# ---------------------------------------------------------
# E2. Text and number
# ---------------------------------------------------------
# Original (broken) code:
#     age = input("Enter age: ")
#     print(age + 5)
#
# Error: TypeError: can only concatenate str (not "int") to str
#
# Explanation: input() always returns a string, even if the user types
# digits. Adding an int (5) directly to a str is not allowed in Python,
# so the value must first be converted to a number with int().
#
# Correction:
age = input("Enter age: ")
print(int(age) + 5)
