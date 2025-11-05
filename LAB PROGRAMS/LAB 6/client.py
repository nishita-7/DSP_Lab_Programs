import asyncio
import websockets
import ssl
import nacl.utils
from nacl.public import PrivateKey, SealedBox

# --- TLS setup ---
ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE

# --- Generate keys ---
private_key = PrivateKey.generate()
public_key = private_key.public_key

print("📢 Share this public key with your friend:")
print(public_key.encode().hex())

# --- Friend's public key (paste from the other client!) ---
FRIEND_PUBLIC_KEY_HEX = input("Paste friend's public key: ").strip()
friend_public_key = bytes.fromhex(FRIEND_PUBLIC_KEY_HEX)
friend_box = SealedBox(nacl.public.PublicKey(friend_public_key))

async def chat():
    async with websockets.connect("wss://localhost:8765", ssl=ssl_context) as websocket:
        print("✅ Connected to secure server.\n")

        async def send_messages():
            while True:
                msg = input("You: ")
                ciphertext = friend_box.encrypt(msg.encode())
                await websocket.send(ciphertext.hex())

        async def receive_messages():
            async for message in websocket:
                ciphertext = bytes.fromhex(message)
                box = SealedBox(private_key)
                try:
                    plaintext = box.decrypt(ciphertext).decode()
                    print(f"\nFriend: {plaintext}")
                except Exception:
                    print("\n⚠️ Received undecryptable message!")

        await asyncio.gather(send_messages(), receive_messages())

if __name__ == "__main__":
    asyncio.run(chat())
