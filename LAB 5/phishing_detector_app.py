import pandas as pd
import streamlit as st
import joblib

# -----------------------------
# Feature extraction
# -----------------------------
def extract_features(url):
    features = {}
    features["url_length"] = len(url)
    features["num_digits"] = sum(c.isdigit() for c in url)
    features["num_special"] = sum(not c.isalnum() for c in url)
    features["has_https"] = 1 if "https" in url else 0
    features["has_at"] = 1 if "@" in url else 0
    features["has_hyphen"] = 1 if "-" in url else 0
    features["num_subdirs"] = url.count("/")
    features["num_dots"] = url.count(".")
    return features

# -----------------------------
# Load pre-trained model
# -----------------------------
model = joblib.load("phishing_model.pkl")

# -----------------------------
# Streamlit UI
# -----------------------------
st.title("Phishing Website Detection")
st.write("Enter a website URL to check if it is legitimate or phishing.")

user_url = st.text_input("Enter Website URL", "")

if st.button("Check URL"):
    if user_url.strip() == "":
        st.warning("Please enter a valid URL!")
    else:
        features = extract_features(user_url)
        features_df = pd.DataFrame([features])
        prediction = model.predict(features_df)[0]
        
        if prediction == 0:
            st.markdown(
                f'<div style="padding: 10px; color: white; background-color: green; border-radius: 5px;">✅ Legitimate URL</div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                f'<div style="padding: 10px; color: white; background-color: red; border-radius: 5px;">⚠️ Phishing URL</div>',
                unsafe_allow_html=True
            )
