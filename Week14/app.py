from pathlib import Path
import joblib
import streamlit as st
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

st.title("Handwritten Digit Classifier")
st.write("Choose a held-out digit image and click Predict digit.")

# Load the trusted Pipeline saved by training.py.
WEEK = Path(__file__).resolve().parent
print(f"Loading model from {WEEK}")
model_path = WEEK / "digit_pipeline.joblib"
if not model_path.exists():
    st.error("Run training.py first to create digit_pipeline.joblib.")
    st.stop()
pipeline = joblib.load(model_path)

# Recreate the same held-out examples as Week 13.
digits = load_digits()
X = digits.images.reshape(len(digits.images), -1)
y = digits.target
X_dev, X_test, y_dev, y_test = train_test_split(
    X, y, test_size=0.20, stratify=y, random_state=42
)

# Display one image. This division changes only its display.
index = st.number_input("Held-out image index", 0, len(X_test) - 1, 0, 1)
one_image = X_test[index].reshape(8, 8)
st.image(one_image / 16, width=256)

# Use the familiar Week 13 prediction steps.
if st.button("Predict digit"):
    one_row = one_image.reshape(1, -1)
    predicted_digit = int(pipeline.predict(one_row)[0])
    st.success(f"Predicted digit: {predicted_digit}")
    st.write("Recorded label:", int(y_test[index]))

st.caption("Teaching demo using held-out Digits images. Predictions can be wrong.")