import streamlit as st
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization

# -------------------------
# Generate RSA keys (cached)
# -------------------------
@st.cache_resource
def generate_keys():
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )
    public_key = private_key.public_key()
    return private_key, public_key

private_key, public_key = generate_keys()

# -------------------------
# Helper function to read file content
# -------------------------
def get_file_bytes(file):
    return file.read()

# -------------------------
# Streamlit UI
# -------------------------
st.title("Digital Signature Generator & Verifier")

menu = ["Generate Signature", "Verify Signature"]
choice = st.sidebar.selectbox("Menu", menu)

# -------------------------
# Generate Signature
# -------------------------
if choice == "Generate Signature":
    st.header("Generate Digital Signature")

    input_type = st.radio("Sign a", ["Text", "File"])

    if input_type == "Text":
        message = st.text_area("Enter your message here:")
        if st.button("Generate Signature for Text"):
            if not message:
                st.warning("Please enter a message to sign!")
            else:
                signature = private_key.sign(
                    message.encode(),
                    padding.PSS(
                        mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=padding.PSS.MAX_LENGTH
                    ),
                    hashes.SHA256()
                )
                st.success("Digital Signature generated successfully!")
                st.code(signature.hex())
                st.download_button(
                    label="Download Signature",
                    data=signature,
                    file_name="signature.sig"
                )

    elif input_type == "File":
        file = st.file_uploader("Upload a file to sign")
        if file:
            if st.button("Generate Signature for File"):
                file_bytes = get_file_bytes(file)
                signature = private_key.sign(
                    file_bytes,
                    padding.PSS(
                        mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=padding.PSS.MAX_LENGTH
                    ),
                    hashes.SHA256()
                )
                st.success(f"Digital Signature generated for file {file.name}!")
                st.code(signature.hex())
                st.download_button(
                    label="Download Signature",
                    data=signature,
                    file_name=f"{file.name}.sig"
                )

# -------------------------
# Verify Signature
# -------------------------
if choice == "Verify Signature":
    st.header("Verify Digital Signature")

    input_type = st.radio("Verify for", ["Text", "File"])

    signature_file = st.file_uploader("Upload the signature file (.sig)")

    if input_type == "Text":
        message = st.text_area("Enter the original message:")
        if st.button("Verify Signature for Text"):
            if not message or not signature_file:
                st.warning("Please provide both message and signature file!")
            else:
                signature_bytes = signature_file.read()
                try:
                    public_key.verify(
                        signature_bytes,
                        message.encode(),
                        padding.PSS(
                            mgf=padding.MGF1(hashes.SHA256()),
                            salt_length=padding.PSS.MAX_LENGTH
                        ),
                        hashes.SHA256()
                    )
                    st.success("Signature is VALID ✅")
                except Exception as e:
                    st.error("Signature verification FAILED ❌")

    elif input_type == "File":
        file = st.file_uploader("Upload the original file")
        if file and signature_file:
            if st.button("Verify Signature for File"):
                file_bytes = get_file_bytes(file)
                signature_bytes = signature_file.read()
                try:
                    public_key.verify(
                        signature_bytes,
                        file_bytes,
                        padding.PSS(
                            mgf=padding.MGF1(hashes.SHA256()),
                            salt_length=padding.PSS.MAX_LENGTH
                        ),
                        hashes.SHA256()
                    )
                    st.success(f"Signature is VALID for file {file.name} ✅")
                except Exception as e:
                    st.error(f"Signature verification FAILED for file {file.name} ❌")
