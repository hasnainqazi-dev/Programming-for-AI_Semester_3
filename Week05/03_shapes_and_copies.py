import numpy as np

# C1: Working with a view
original = np.array([10, 20, 30, 40, 50])
view = original[1:4]
view[0] = 999

print("After changing view:")
print("view:", view)
print("original:", original)
# A view uses the same memory, so changing it also changes the original array.

# C2: Working with a copy
independent = original[1:4].copy()
independent[0] = 555

print("\nAfter changing independent copy:")
print("independent:", independent)
print("original:", original)
# A copy has its own memory, so changing it does not affect the original array.

# C3: Changing array shapes
values = np.arange(1, 13)

reshaped = values.reshape(3, 4)
transposed = reshaped.T
flattened = reshaped.flatten()

print("\nOriginal:", values, "shape:", values.shape)
print("Reshaped:\n", reshaped, "shape:", reshaped.shape)
print("Transposed:\n", transposed, "shape:", transposed.shape)
print("Flattened:", flattened, "shape:", flattened.shape)

# Join two 2x2 arrays
a = np.array([[1, 2], [3, 4]])
b = np.array([[5, 6], [7, 8]])

vertical = np.vstack((a, b))
horizontal = np.hstack((a, b))

print("\nVertical combine:\n", vertical, "shape:", vertical.shape)
print("Horizontal combine:\n", horizontal, "shape:", horizontal.shape)

# Divide the array into 3 equal parts
parts = np.split(np.arange(12), 3)

print("\nSplit parts:")
for part in parts:
    print(part, "shape:", part.shape)
