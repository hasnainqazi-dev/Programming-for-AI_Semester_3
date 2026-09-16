
age=int(input("Enter your age: "))
try:
    if age < 0:
        raise ValueError("Age cannot be negative.")
    elif age < 18:
        print("You are a minor.")
    else:
        print("You are an adult.")
except ValueError as e:
    print(f"Error: {e}")
else:
 print("Age:", age)

try:
    numerator = float(input("Numerator: "))
    denominator = float(input("Denominator: "))
    result = numerator / denominator
except ValueError:
    print("Enter numeric values only.")
except ZeroDivisionError:
    print("The denominator cannot be zero.")
else:
    print("Result:", result)