import numpy as np

marks = np.array([78, 85, 91, 66, 88])
matrix = np.arange(12).reshape(3, 4)
images = np.zeros((2, 4, 4))
identity = np.eye(4)
values = np.linspace(0, 1, 10)

arrays = {"marks": marks,"matrix": matrix,"images": images,"identity": identity,"values": values}

for name, array in arrays.items():
    print(f"\n{name}:")
    print(array)
    print("shape:", array.shape)
    print("ndim:", array.ndim)
    print("size:", array.size)
    print("dtype:", array.dtype)

# marks.shape is (5,) because it contains 5 values in a single dimension.
# matrix.shape is (3, 4) because it contains 3 rows with 4 values in each row.

print("\nTest matrix.size:", matrix.size)
print("Test images.ndim:", images.ndim)
