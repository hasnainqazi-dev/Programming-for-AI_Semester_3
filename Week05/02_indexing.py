import numpy as np

data = np.array([[10, 20, 30, 40],[50, 60, 70, 80],[90, 100, 110, 120],[130, 140, 150, 160],])

# Get the first row, which has 4 values
first_row = data[0]
print("First row:", first_row, "shape:", first_row.shape)

# Get the last column, which has 4 values
last_column = data[:, -1]
print("Last column:", last_column, "shape:", last_column.shape)

# Get the center 2 by 2 part of the array
middle_block = data[1:3, 1:3]
print("Middle 2x2 block:\n", middle_block, "shape:", middle_block.shape)

# Get every second row from the array
every_second_row = data[::2]
print("Every second row:\n", every_second_row, "shape:", every_second_row.shape)

# Get all values that are more than 75
greater_than_75 = data[data > 75]
print("Values > 75:", greater_than_75, "shape:", greater_than_75.shape)

# Get all values that are exactly divisible by 20
divisible_by_20 = data[data % 20 == 0]
print("Values divisible by 20:", divisible_by_20, "shape:", divisible_by_20.shape)

# Get values that are more than 50 but less than 130
selected = data[(data > 50) & (data < 130)]
print("Values > 50 and < 130:", selected)
