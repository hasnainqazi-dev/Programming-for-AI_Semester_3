
import csv
import json

# F1. Missing self

# Error: self is missing in __init__ constructor.
# Cause: Without self, we cannot use the object's data properly.
# Fix: Add self in the constructor parameters.

class Student:
    def __init__(self,name,marks):
        self.name = name
        self.marks = marks


student = Student("Ali",[85,90])
print(student.name)
print(student.marks)


# F2. Wrong file mode

# Error: The file is opened in read mode.
# Cause: We cannot write data when the file is in read mode.
# Fix: Open the file in write mode using "w".

with open("students.csv","w",newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["Ali",85])


# F3. Raw object in JSON

# Error: The object cannot be saved directly in JSON.
# Cause: JSON only stores simple data types.
# Fix: Convert the object into a dictionary before saving.

model = {"model_name": "Decision Tree","accuracy": 0.88}

with open("model.json","w",encoding="utf-8") as file:
    json.dump(model,file,indent=4)