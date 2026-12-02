from pathlib import Path
import joblib
import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, confusion_matrix

# Use the same data and representation as Week 13.
digits = load_digits()
X = digits.images.reshape(len(digits.images), -1)
y = digits.target

# Keep 20% of the images outside model fitting.
X_dev, X_test, y_dev, y_test = train_test_split(
    X, y, test_size=0.20, stratify=y, random_state=42
)

# Reuse the Week 13 scaler and linear SVM.
pipeline = Pipeline([
    ("scale", StandardScaler()),
    ("svm", SVC(kernel="linear", C=1.0)),
])
pipeline.fit(X_dev, y_dev)

# Evaluate the fitted Pipeline on the held-out images.
predicted = pipeline.predict(X_test)
print("Test accuracy:", accuracy_score(y_test, predicted))
cm = confusion_matrix(y_test, predicted)
print("Confusion matrix:")
print(cm)

# Save beside this Python file, so the app can load it.
WEEK = Path(__file__).resolve().parent
model_path = WEEK / "digit_pipeline.joblib"
joblib.dump(pipeline, model_path)

# Reload our own saved file and verify its predictions.
loaded = joblib.load(model_path)
assert np.array_equal(predicted, loaded.predict(X_test))
print("Saved Pipeline:", model_path)
print("Reload check passed.")