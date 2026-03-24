"""
scanner.py  –  Core vulnerability scanner
Import scan_file or scan_directory to use.
"""
import os, re, sys
from typing import List, Dict

# --- Vulnerability rules ---
RULES = [
    {
        "id": "PY_EVAL",
        "pattern": re.compile(r"\beval\s*\("),
        "description": "Use of eval() is dangerous",
        "severity": "HIGH",
        "languages": ["py"],
    },
    {
        "id": "PY_PICKLE",
        "pattern": re.compile(r"pickle\.(load|loads)"),
        "description": "Unsafe deserialization with pickle",
        "severity": "CRITICAL",
        "languages": ["py"],
    },
    {
        "id": "PY_SUBPROCESS_SHELL",
        "pattern": re.compile(r"subprocess\..*\(.*shell\s*=\s*True"),
        "description": "subprocess with shell=True may allow command injection",
        "severity": "HIGH",
        "languages": ["py"],
    },
    {
        "id": "JS_INNERHTML",
        "pattern": re.compile(r"\.innerHTML\s*="),
        "description": "Assignment to innerHTML may lead to XSS",
        "severity": "HIGH",
        "languages": ["js"],
    },
    {
        "id": "JS_EVAL",
        "pattern": re.compile(r"\beval\s*\("),
        "description": "Use of eval() in JavaScript is dangerous",
        "severity": "HIGH",
        "languages": ["js"],
    },
    {
        "id": "C_INSECURE_FUNCS",
        "pattern": re.compile(r"\b(gets|strcpy|strcat|sprintf)\s*\("),
        "description": "Use of unsafe C string functions",
        "severity": "HIGH",
        "languages": ["c", "cpp"],
    },
    {
        "id": "PHP_UNSERIALIZE",
        "pattern": re.compile(r"unserialize\s*\("),
        "description": "PHP unserialize on untrusted data",
        "severity": "CRITICAL",
        "languages": ["php"],
    },
    {
        "id": "SECRET_AWS_KEY",
        "pattern": re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b"),
        "description": "Possible AWS Access Key detected",
        "severity": "HIGH",
        "languages": ["*"],
    },
]

# --- Extension → language mapping ---
EXT_TO_LANG = {
    ".py": "py",
    ".js": "js",
    ".c": "c",
    ".cpp": "cpp",
    ".php": "php",
}

def detect_language(filename: str) -> str:
    ext = os.path.splitext(filename)[1].lower()
    return EXT_TO_LANG.get(ext)

def scan_file(filepath: str) -> List[Dict]:
    """Scan a single file and return findings."""
    findings: List[Dict] = []
    lang = detect_language(filepath)
    if not lang:
        return findings

    try:
        with open(filepath, encoding="utf-8", errors="ignore") as f:
            for lineno, line in enumerate(f, start=1):
                for rule in RULES:
                    if lang not in rule["languages"] and "*" not in rule["languages"]:
                        continue
                    if rule["pattern"].search(line):
                        findings.append({
                            "file": filepath,
                            "line": lineno,
                            "rule_id": rule["id"],
                            "description": rule["description"],
                            "severity": rule["severity"],
                            "code": line.strip(),
                        })
    except Exception as e:
        print(f"[!] Could not read {filepath}: {e}", file=sys.stderr)
    return findings

def scan_directory(root: str) -> List[Dict]:
    """Recursively scan a directory for all supported files."""
    all_findings: List[Dict] = []
    for dirpath, _, files in os.walk(root):
        for fname in files:
            fpath = os.path.join(dirpath, fname)
            all_findings.extend(scan_file(fpath))
    return all_findings
