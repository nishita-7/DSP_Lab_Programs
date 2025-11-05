from flask import Flask, render_template, request
import os, tempfile
from scanner import scan_file   # keep your existing scan_file() function

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join(tempfile.gettempdir(), "vuln_uploads")
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route("/", methods=["GET", "POST"])
def index():
    results = None
    if request.method == "POST":
        uploaded = request.files.get("codefile")
        if uploaded and uploaded.filename:
            fpath = os.path.join(app.config['UPLOAD_FOLDER'], uploaded.filename)
            uploaded.save(fpath)
            raw_findings = scan_file(fpath)
            # Make wording friendlier
            results = []
            for f in raw_findings:
                results.append({
                    "severity": f.get("severity", ""),
                    "message": f"Possible issue in {f.get('file')} at line {f.get('line')}: "
                               f"{f.get('description')}.",
                    "code": f.get("code", "")
                })
    return render_template("index.html", results=results)

if __name__ == "__main__":
    app.run(debug=True, port=5001)
