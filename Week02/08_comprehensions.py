values = []
for number in range(1, 6):
 values.append(number ** 2)
values_comp=[number**2 for number in range(1,6)]
print(values)
print(values_comp)

values_comp=[number ** 2 for number in range(1, 20)]
print(values_comp)

evens=[n for n in range(1,51) if n%2==0]
odds=[n for n in range(1,51) if n%2!=0]

print("Even numbers:",evens)
print("Odd numbers:",odds)
