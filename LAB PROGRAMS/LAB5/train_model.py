import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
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
# Load dataset
# -----------------------------
df = pd.read_csv("URL dataset.csv")  # Update path if needed
feature_data = df["url"].apply(lambda x: pd.Series(extract_features(x)))
df = pd.concat([df, feature_data], axis=1)

df["label"] = df["type"].map({"legitimate": 0, "phishing": 1})
X = df.drop(columns=["url", "type", "label"])
y = df["label"]

# Train-test split (optional)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

# -----------------------------
# Train model
# -----------------------------
model = RandomForestClassifier(
    n_estimators=50,    # smaller for faster training
    max_depth=10,
    class_weight="balanced",
    random_state=42
)
model.fit(X_train, y_train)

# -----------------------------
# Save the trained model
# -----------------------------
joblib.dump(model, "phishing_model.pkl")
print("Model trained and saved as phishing_model.pkl")
