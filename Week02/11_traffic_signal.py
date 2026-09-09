density=input("Enter traffic density (low, medium, high): ").strip().lower()
emergency=input("Is an emergency vehicle present? (yes/no): ").strip().lower()

if density=="low":
    green_time = 20
elif density=="medium":
    green_time = 40
elif density=="high":
    green_time=60
else:
    print("Invalid density level entered.")
    green_time=None

if green_time is not None:
    if emergency=="yes":
        print("Emergency override: route receives immediate green.")
    else:
        print("Green light time:", green_time, "seconds")

