usd = float(input("Enter amount in USD: "))
rate = float(input("Enter exchange rate (local currency per USD): "))

converted_amount = usd * rate

print("Converted amount:", round(converted_amount, 2))