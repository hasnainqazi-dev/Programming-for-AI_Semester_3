food_price = float(input("Enter food price: "))
tax_percent = float(input("Enter tax percentage: "))
discount_percent = float(input("Enter discount percentage: "))
service_charge = float(input("Enter fixed service charge: "))

amount_after_tax = food_price + (food_price * tax_percent / 100)
amount_after_discount = amount_after_tax - (amount_after_tax * discount_percent / 100)
final_bill = amount_after_discount + service_charge

print("Final bill:", round(final_bill, 2))

