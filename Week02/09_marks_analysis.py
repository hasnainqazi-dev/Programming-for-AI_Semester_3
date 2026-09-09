marks=[78, 65, 92, 85, 48, 91]
passing_marks = [mark for mark in marks if mark>=50]
failing_marks = [mark for mark in marks if mark<50]
class_average = sum(marks)/len(marks)
highest_mark = max(marks)
lowest_mark = min(marks)
print("Passing:", passing_marks)
print("Failing:", failing_marks)
print("Average:", class_average)
print("Highest:", highest_mark)
print("Lowest:", lowest_mark)
