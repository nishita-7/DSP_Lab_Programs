from cryptography.fernet import Fernet
import hashlib
import time
import threading

# ---------------- CONFIDENTIALITY ----------------
# Generate a secret key for encryption
key = Fernet.generate_key()
cipher = Fernet(key)

def confidentiality_demo():
    print("\n--- CONFIDENTIALITY DEMO ---")
    message = "Top Secret Data: Project X Launch Tomorrow"
    print("Original Message:", message)

    # Encrypt the message
    encrypted = cipher.encrypt(message.encode())
    print("Encrypted Message:", encrypted)

    # Decrypt the message
    decrypted = cipher.decrypt(encrypted).decode()
    print("Decrypted Message:", decrypted)

# ---------------- INTEGRITY ----------------
def integrity_demo():
    print("\n--- INTEGRITY DEMO ---")
    data = "Transaction amount = 5000"
    # Generate hash
    hash_value = hashlib.sha256(data.encode()).hexdigest()
    print("Original Data:", data)
    print("Original Hash:", hash_value)

    # Attacker tampers data
    tampered_data = "Transaction amount = 9000"
    tampered_hash = hashlib.sha256(tampered_data.encode()).hexdigest()

    print("\nTampered Data:", tampered_data)
    print("Tampered Hash:", tampered_hash)

    if hash_value == tampered_hash:
        print("Data is safe ✅")
    else:
        print("Tampering detected ❌")

# ---------------- AVAILABILITY ----------------
server_up = True

def server():
    global server_up
    while server_up:
        print("✅ Server is running and available...")
        time.sleep(1)

def availability_demo():
    print("\n--- AVAILABILITY DEMO ---")
    global server_up
    t = threading.Thread(target=server)
    t.start()

    # Simulate DoS attack (server crash after 3 sec)
    time.sleep(3)
    print("⚠️ DoS Attack Happened! Server unavailable ❌")
    server_up = False
    t.join()

# ---------------- MAIN ----------------
if __name__ == "__main__":
    confidentiality_demo()
    integrity_demo()
    availability_demo()
