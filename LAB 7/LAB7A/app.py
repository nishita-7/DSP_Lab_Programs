from flask import Flask, render_template, request
import hashlib

app = Flask(__name__)

# Function to hash strings
def hash_string(text):
    return {
        'MD5': hashlib.md5(text.encode()).hexdigest(),
        'SHA1': hashlib.sha1(text.encode()).hexdigest(),
        'SHA256': hashlib.sha256(text.encode()).hexdigest(),
        'SHA512': hashlib.sha512(text.encode()).hexdigest()
    }

# Function to hash files
def hash_file(file):
    md5 = hashlib.md5()
    sha1 = hashlib.sha1()
    sha256 = hashlib.sha256()
    sha512 = hashlib.sha512()
    
    for chunk in iter(lambda: file.read(4096), b""):
        md5.update(chunk)
        sha1.update(chunk)
        sha256.update(chunk)
        sha512.update(chunk)
    
    # Reset file pointer so it can be read again if needed
    file.seek(0)
    
    return {
        'MD5': md5.hexdigest(),
        'SHA1': sha1.hexdigest(),
        'SHA256': sha256.hexdigest(),
        'SHA512': sha512.hexdigest()
    }

@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    input_type = None
    if request.method == "POST":
        if "string_input" in request.form and request.form["string_input"]:
            text = request.form["string_input"]
            result = hash_string(text)
            input_type = f"String: {text}"
        elif "file_input" in request.files and request.files["file_input"]:
            file = request.files["file_input"]
            result = hash_file(file)
            input_type = f"File: {file.filename}"
    
    return render_template("index.html", result=result, input_type=input_type)

if __name__ == "__main__":
    app.run(debug=True, port=5002)
