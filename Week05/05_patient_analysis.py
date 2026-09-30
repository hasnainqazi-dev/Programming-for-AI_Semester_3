import numpy as np

patient_data = np.array([[101, 45, 38.5, 100, 92],[102, 23, 36.8, 75, 98],[103, 67, 39.1, 110, 89],[104, 54, 37.0, 80, 96],
[105, 34, 38.0, 95, 93],[106, 72, 36.5, 70, 97],], dtype=float)

print("Shape:", patient_data.shape)
print("Dimensions:", patient_data.ndim)
print("Size:", patient_data.size)
print("Data type:", patient_data.dtype)

# Separate patient IDs from the medical data
patient_ids = patient_data[:, 0].astype(int)
clinical_features = patient_data[:, 1:]

print("\nPatient IDs:", patient_ids)
print("Clinical features:\n", clinical_features)

# Find the average age of all patients
average_age = np.mean(patient_data[:, 1])
print("\nAverage age:", average_age)

# Find the average of each clinical feature
feature_means = np.mean(clinical_features, axis=0)
print("Mean [age, temperature, heart rate, oxygen]:", feature_means)

# Select patients who are older than 60
older_than_60 = patient_data[patient_data[:, 1] > 60]
print("\nPatients older than 60:\n", older_than_60)

# Select patients with temperature above 38 C
hotter_than_38 = patient_data[patient_data[:, 2] > 38]
print("\nPatients hotter than 38 C:\n", hotter_than_38)

# Select patients with oxygen level below 94%
below_94_oxygen = patient_data[patient_data[:, 4] < 94]
print("\nPatients below 94% oxygen:\n", below_94_oxygen)

# High-risk: temperature > 38 and oxygen < 94 ( using temperature and oxygen level)
high_risk_mask = (patient_data[:, 2] > 38) & (patient_data[:, 4] < 94)
high_risk_count = np.sum(high_risk_mask)
high_risk_ids = patient_ids[high_risk_mask]

print("\nHigh-risk count:", high_risk_count)
print("High-risk IDs:", high_risk_ids)

# Min-max normalize only clinical features (between 0 and 1)
feature_min = clinical_features.min(axis=0)
feature_max = clinical_features.max(axis=0)

normalized_features = ((clinical_features - feature_min) /(feature_max - feature_min))

print("\nNormalized clinical features:\n", normalized_features)
print("Normalized shape:", normalized_features.shape)
print("All values between 0 and 1:",np.all((normalized_features >= 0) & (normalized_features <= 1)))

# Check that the original data is still unchanged
print("Original patient_data unchanged:", patient_data[0])

# Save the original patient data and load it again
np.save("week05/data/patient_data.npy", patient_data)
loaded_npy = np.load("week05/data/patient_data.npy")

# Save the normalized data as a CSV file and load it again
np.savetxt("week05/output/normalized_features.csv",normalized_features,delimiter=",",fmt="%.4f")
loaded_csv = np.loadtxt("week05/output/normalized_features.csv",delimiter=",")

print("\n.npy round trip:", np.array_equal(patient_data, loaded_npy))
print("CSV round trip:", np.allclose(normalized_features, loaded_csv, atol=0.0001))
