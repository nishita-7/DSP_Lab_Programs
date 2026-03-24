# Cybersecurity Lab Exercises

A collection of hands-on cybersecurity labs covering core concepts like cryptography, network security, malware analysis, and data privacy — implemented in Python.

---

## Labs

### Lab 1 — CIA Triad Simulations
Simulations demonstrating the three pillars of information security:
- **Confidentiality** — encrypting data to prevent unauthorised access
- **Integrity** — hashing to detect tampering
- **Availability** — simulating DoS conditions and defences

### Lab 2 — Dictionary Attack & Password Analysis
Python-based dictionary attack tool with:
- Brute-force simulation (plaintext + hash cracking)
- Password strength checker (weak / medium / strong)
- Real-time progress bar
- Export analyzed passwords and reports as `.txt` / `.csv`
- Supports passwords of 4+ characters

### Lab 3 — Virus Simulation Tool
A safe, educational malware behaviour simulator to understand:
- How viruses self-replicate and spread
- Common malware patterns
- Detection and prevention techniques

> ⚠️ Strictly educational. No real malicious code.

### Lab 4 — Vulnerability Analyser
Static source code scanner that detects common security vulnerabilities and bad coding patterns across multiple programming languages — SQL injection, hardcoded credentials, insecure imports, and more.

### Lab 5 — Phishing Website Detection (ML)
A machine learning classifier trained on phishing and legitimate URLs:
- Feature engineering: URL length, `@` symbol, HTTPS, subdomains, etc.
- Model: scikit-learn classifier
- Evaluates with accuracy, precision, recall

### Lab 6 — Secure Messaging App (TLS + E2EE)
A real-time messaging application between two devices with:
- **TLS** for securing the client-server channel
- **End-to-End Encryption (E2EE)** so the server never sees plaintext
- Sequence diagram documenting the protocol flow

### Lab 7 — Hash Functions & Obfuscation
- SHA-256 and MD5 implementation using Python's `hashlib`
- Accepts string or file input, outputs hash value
- Obfuscation script that hides a Python function's logic

### Lab 8 — Digital Signatures, Authentication & Authorization
- RSA digital signature generation and verification (`cryptography` library)
- Flask web app with login, JWT-based authentication and API authorisation
- Case study: digital signatures in e-commerce and banking

### Lab 9 — PII Classification & Anonymisation
- Script to classify data by type (structured/unstructured), state (at-rest, in-transit, in-use), and highlight PII elements
- k-Anonymity implementation on a sample healthcare dataset
- Re-identification risk evaluation before and after anonymisation

### Lab 10 — GDPR vs DPDP Act 2023 Case Study
- Comparative analysis of GDPR and India's Digital Personal Data Protection Act 2023
- Roles: Data Protection Officer (DPO), Data Fiduciary, Data Principal
- Mock incident report format

---

## Structure

```
├── Lab1_CIA_Triad/
├── Lab2_Dictionary_Attack/
├── Lab3_Virus_Simulation/
├── Lab4_Vulnerability_Analyser/
├── Lab5_Phishing_Detection/
├── Lab6_Secure_Messaging/
├── Lab7_Hash_Obfuscation/
├── Lab8_Digital_Signatures/
├── Lab9_PII_Anonymisation/
└── Lab10_GDPR_DPDP/
```

---

## Tech

Python · scikit-learn · Flask · cryptography · hashlib · TLS · JWT

---

*Academic lab exercises — all simulations are strictly educational and non-malicious.*
