import streamlit as st
import pandas as pd
import re
import io
import time

# -------------------------------
# 🔍 Helper functions
# -------------------------------

def detect_data_structure(data):
    """Classify dataset as structured or unstructured."""
    if isinstance(data, pd.DataFrame):
        return "Structured"
    elif isinstance(data, str):
        return "Unstructured"
    else:
        return "Unknown"

def detect_data_state(source_type):
    """Determine the state of the data."""
    if source_type == "File Upload":
        return "At-Rest"
    elif source_type == "Live Stream" or source_type == "API":
        return "In-Transit"
    elif source_type == "Active Form" or source_type == "User Input":
        return "In-Use"
    else:
        return "Unknown"

def detect_pii(text):
    """Detect common PII patterns."""
    patterns = {
        "Email": r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
        "Phone": r'\+?\d[\d\-\s]{8,}\d',
        "Credit Card": r'\b(?:\d[ -]*?){13,16}\b',
        "SSN": r'\b\d{3}-\d{2}-\d{4}\b',
        "IP Address": r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
        "Date of Birth": r'\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b',
        "Address": r'\d{1,5}\s\w+\s\w+'
    }
    found = {}
    for pii_type, pattern in patterns.items():
        matches = re.findall(pattern, str(text))
        if matches:
            found[pii_type] = matches
    return found

# -------------------------------
# 🎨 Streamlit UI
# -------------------------------
st.set_page_config(page_title="PII Data Classifier", layout="wide")
st.title("🔒 PII Data Classification & Detection App")

st.sidebar.header("📂 Choose Data Source Type")
source_type = st.sidebar.selectbox(
    "Select data source type:",
    ["File Upload", "Live Stream", "API", "Active Form", "User Input"]
)

# -------------------------------
# 📤 Handle input by source type
# -------------------------------
if source_type == "File Upload":
    uploaded_file = st.file_uploader("Upload your dataset", type=["csv", "xlsx", "txt", "json"])

    if uploaded_file:
        file_ext = uploaded_file.name.split(".")[-1]
        try:
            if file_ext == "csv":
                data = pd.read_csv(uploaded_file)
            elif file_ext == "xlsx":
                data = pd.read_excel(uploaded_file)
            elif file_ext == "json":
                data = pd.read_json(uploaded_file)
            else:
                data = uploaded_file.read().decode("utf-8")
        except Exception as e:
            st.error(f"❌ Error reading file: {e}")
            st.stop()

        structure = detect_data_structure(data)
        state = detect_data_state(source_type)

        st.subheader("📊 Data Classification")
        st.write(f"**Data Structure:** {structure}")
        st.write(f"**Data State:** {state}")

        if isinstance(data, pd.DataFrame):
            st.dataframe(data.head())
            text_data = data.astype(str).apply(lambda x: ' '.join(x), axis=1).tolist()
        else:
            text_data = [data]

        st.subheader("🔎 Detected PII Elements")
        pii_results = []
        for row in text_data:
            detected = detect_pii(row)
            if detected:
                pii_results.append(detected)

        if pii_results:
            st.json(pii_results)
        else:
            st.info("✅ No PII detected.")

# -------------------------------
# 🌐 URL INPUT (In-Transit)
# -------------------------------
elif source_type in ["Live Stream", "API"]:
    st.subheader("🌐 Fetch Data from URL (In-Transit)")

    url = st.text_input("Enter dataset URL (CSV, XLSX, TXT, JSON, or text file):")
    fetch_button = st.button("📥 Fetch & Analyze")

    if fetch_button and url:
        try:
            import requests
            response = requests.get(url)
            response.raise_for_status()

            filename = url.split("/")[-1]
            ext = filename.split(".")[-1].lower()

            if ext in ["csv", "txt"]:
                content = io.StringIO(response.text)
            elif ext == "xlsx":
                content = io.BytesIO(response.content)
            elif ext == "json":
                content = io.StringIO(response.text)
            else:
                content = io.StringIO(response.text)

            # Read file
            if ext == "csv":
                data = pd.read_csv(content)
            elif ext == "xlsx":
                data = pd.read_excel(content)
            elif ext == "json":
                data = pd.read_json(content)
            else:
                data = content.read()

            structure = detect_data_structure(data)
            state = detect_data_state(source_type)

            st.subheader("📊 Data Classification")
            st.write(f"**Data Structure:** {structure}")
            st.write(f"**Data State:** {state}")

            # Preview
            if isinstance(data, pd.DataFrame):
                st.dataframe(data.head())
                text_data = data.astype(str).apply(lambda x: ' '.join(x), axis=1).tolist()
            else:
                st.text(data[:500] + ("..." if len(data) > 500 else ""))
                text_data = [data]

            # Detect PII
            st.subheader("🔎 Detected PII Elements")
            pii_results = []
            for row in text_data:
                detected = detect_pii(row)
                if detected:
                    pii_results.append(detected)

            if pii_results:
                st.json(pii_results)
            else:
                st.info("✅ No PII detected.")

        except Exception as e:
            st.error(f"❌ Failed to fetch/analyze URL: {e}")

elif source_type in ["Active Form", "User Input"]:
    st.info("✍️ Simulating data in-use...")
    user_input = st.text_area("Enter or simulate your in-use data here (e.g., name, email, phone):")

    if user_input:
        structure = detect_data_structure(user_input)
        state = detect_data_state(source_type)

        st.write(f"**Data Structure:** {structure}")
        st.write(f"**Data State:** {state}")

        pii_found = detect_pii(user_input)
        st.subheader("🔎 Detected PII Elements")
        st.json(pii_found if pii_found else {"Message": "No PII detected."})
