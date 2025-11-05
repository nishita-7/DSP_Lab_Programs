from flask import Flask, render_template, request
import base64, re

app = Flask(__name__)

# ------------------ Obfuscation Functions ------------------

def rename_variables(code):
    """Rename variables and functions to generic names."""
    words = set(re.findall(r'\b[A-Za-z_][A-Za-z0-9_]*\b', code))
    obf = code
    counter = 1
    skip = {'def','return','print','lambda','for','in','if','else','while',
            'import','from','as','class'}
    for w in words:
        if w not in skip:
            obf = re.sub(rf'\b{w}\b', f'var{counter}', obf)
            counter += 1
    return obf

def base64_encode(code):
    """Encode entire code in Base64."""
    enc = base64.b64encode(code.encode()).decode()
    return f"import base64\nexec(base64.b64decode('{enc}'))"

def lambda_obfuscation(code):
    """Convert simple functions with return statements to lambdas."""
    pattern = r'def\s+(\w+)\(.*?\):\s*return\s+(.+)'
    out = code
    for name, expr in re.findall(pattern, code):
        out += f"\n{name}_lambda = lambda: {expr}"
    return out

def string_encryption(code):
    """Encrypt all string literals using Base64."""
    def repl(m):
        s = m.group(1)
        enc = base64.b64encode(s.encode()).decode()
        return f"base64.b64decode('{enc}').decode()"
    return "import base64\n" + re.sub(r"'([^']*)'", repl, code)

def control_flow_flatten(code):
    """Wrap code in an always-true opaque condition."""
    opaque = "if (1 * 3) % 3 == 0 and 2**3 % 2 == 0:\n"
    indented = "\n".join("    "+line for line in code.splitlines())
    return opaque + indented

# Mapping button values to functions
METHODS = {
    "rename": rename_variables,
    "base64": base64_encode,
    "lambda": lambda_obfuscation,
    "string": string_encryption,
    "control": control_flow_flatten,
}

# ------------------ Flask Routes ------------------

@app.route("/", methods=["GET", "POST"])
def index():
    input_code = ""
    obfuscated = ""
    method = ""

    if request.method == "POST":
        method = request.form.get("method")
        # Read pasted code
        if "code_input" in request.form and request.form["code_input"].strip():
            input_code = request.form["code_input"]
        # Read uploaded file
        elif "file_input" in request.files and request.files["file_input"]:
            file = request.files["file_input"]
            input_code = file.read().decode("utf-8")

        # Apply obfuscation if valid
        if input_code and method in METHODS:
            obfuscated = METHODS[method](input_code)

    return render_template(
        "obfuscation_file.html",
        input_code=input_code,
        obfuscated=obfuscated,
        chosen=method
    )

if __name__ == "__main__":
    app.run(debug=True, port=5003)
