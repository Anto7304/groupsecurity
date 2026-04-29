

import base64
import json
from Crypto.PublicKey import RSA
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.Random import get_random_bytes



# ============ STEP 1: GET USER INPUT ============
print("\n Enter your secret message:")
message = input(" ")


# ============ STEP 2: GENERATE RSA KEYS ============
print("\n GENERATING RSA KEYS...")
rsa_key = RSA.generate(2048)

# Extract keys in different formats
private_key_pem = rsa_key.export_key('PEM').decode('utf-8')
public_key_pem = rsa_key.publickey().export_key('PEM').decode('utf-8')

# Get RSA key components (for educational display)
private_key_components = {
    'n': hex(rsa_key.n),
    'e': hex(rsa_key.e),
    'd': hex(rsa_key.d),
    'p': hex(rsa_key.p),
    'q': hex(rsa_key.q)
}

print("  RSA Keys Generated Successfully!")

# ============ STEP 3: GENERATE AES SESSION KEY ============
print("\n     GENERATING AES SESSION KEY...")
aes_key = get_random_bytes(32)  # 256-bit AES key
aes_key_hex = aes_key.hex()
aes_key_b64 = base64.b64encode(aes_key).decode()

print("AES-256 Session Key Generated!")

# ============ STEP 4: ENCRYPT AES KEY WITH RSA ============
print("\n ENCRYPTING AES KEY WITH RSA...")
cipher_rsa = PKCS1_OAEP.new(rsa_key.publickey())
encrypted_aes_key = cipher_rsa.encrypt(aes_key)
encrypted_aes_key_b64 = base64.b64encode(encrypted_aes_key).decode()
encrypted_aes_key_hex = encrypted_aes_key.hex()

print("  AES Key Encrypted with RSA Public Key!")

# ============ STEP 5: ENCRYPT MESSAGE WITH AES-GCM ============
print("\n ENCRYPTING MESSAGE WITH AES-GCM...")
nonce = get_random_bytes(12)  # 96-bit nonce for GCM
cipher_aes = AES.new(aes_key, AES.MODE_GCM, nonce=nonce)
ciphertext, tag = cipher_aes.encrypt_and_digest(message.encode())

ciphertext_b64 = base64.b64encode(ciphertext).decode()
nonce_b64 = base64.b64encode(nonce).decode()
tag_b64 = base64.b64encode(tag).decode()

print("  Message Encrypted Successfully!")

# ============ STEP 6: DISPLAY EVERYTHING ============


print(" ENCRYPTION COMPLETE - OUTPUT")

# Display encrypted message
print("\n ENCRYPTED MESSAGE (Ciphertext):")
print("-" * 70)
print(f"Base64: {ciphertext_b64}")
print(f"Hex:    {ciphertext.hex()[:100]}..." if len(ciphertext.hex()) > 100 else f"Hex:    {ciphertext.hex()}")
print("-" * 70)

print("\n" + "=" * 70)
print("     ALL KEYS REQUIRED FOR DECRYPTION")
print("=" * 70)

# 1. RSA PRIVATE KEY (MOST IMPORTANT)
print("\n RSA PRIVATE KEY (Required - Keep Secret!)")
print("-" * 70)
print(private_key_pem)
print("-" * 70)

# 2. ENCRYPTED AES KEY
print("\n  ENCRYPTED AES KEY (Required - Sent with message)")
print("-" * 70)
print(f"Base64: {encrypted_aes_key_b64}")
print(f"Hex:    {encrypted_aes_key_hex[:100]}..." if len(encrypted_aes_key_hex) > 100 else f"Hex:    {encrypted_aes_key_hex}")
print("-" * 70)

# 3. NONCE (Required for AES-GCM)
print("\n  NONCE (Required - Sent with message)")
print("-" * 70)
print(f"Base64: {nonce_b64}")
print(f"Hex:    {nonce.hex()}")
print("-" * 70)

# 4. AUTHENTICATION TAG (Required for integrity)
print("\n AUTHENTICATION TAG (Required - Sent with message)")
print("-" * 70)
print(f"Base64: {tag_b64}")
print(f"Hex:    {tag.hex()}")
print("-" * 70)

# 5. Original AES Key (For demonstration - would NOT be sent normally)
print("\n  ORIGINAL AES SESSION KEY (For demo only - Keep Secret!)")
print("-" * 70)
print(f"Base64: {aes_key_b64}")
print(f"Hex:    {aes_key_hex}")
print("-" * 70)

# ============ STEP 7: ENCRYPTED PACKAGE (What would be sent) ============
print("\n" + "=" * 70)
print(" COMPLETE ENCRYPTED PACKAGE (What you send to recipient)")
print("=" * 70)

encrypted_package = {
    "encrypted_aes_key_b64": encrypted_aes_key_b64,
    "nonce_b64": nonce_b64,
    "ciphertext_b64": ciphertext_b64,
    "tag_b64": tag_b64
}

print(json.dumps(encrypted_package, indent=2))

# ============ STEP 8: DEMONSTRATE DECRYPTION ============
print("\n" + "=" * 70)
print("DEMONSTRATING DECRYPTION WITH PROVIDED KEYS")
print("=" * 70)



# Decrypt using the private key
cipher_rsa = PKCS1_OAEP.new(rsa_key)  # Using private key
decrypted_aes_key = cipher_rsa.decrypt(encrypted_aes_key)

# Decrypt message
cipher_aes = AES.new(decrypted_aes_key, AES.MODE_GCM, nonce=nonce)
decrypted_message = cipher_aes.decrypt_and_verify(ciphertext, tag)

print("\nDECRYPTION SUCCESSFUL!")
print("-" * 70)
print(f"Original Message: {message}")
print(f" Decrypted Message: {decrypted_message.decode()}")
print("-" * 70)

if message == decrypted_message.decode():
    print("\n VERIFICATION PASSED! Message encrypted and decrypted correctly!")

# ============ STEP 9: SAVE KEYS TO FILES ============
print("\n" + "=" * 70)
print(" SAVING KEYS TO FILES")
print("=" * 70)

# Save RSA keys
with open("rsa_private_key.pem", "w") as f:
    f.write(private_key_pem)
with open("rsa_public_key.pem", "w") as f:
    f.write(public_key_pem)

# Save encrypted package
with open("encrypted_package.json", "w") as f:
    json.dump(encrypted_package, f, indent=2)

# Save all keys in a single file for reference
keys_summary = {
    "rsa_private_key_pem": private_key_pem,
    "encrypted_aes_key_b64": encrypted_aes_key_b64,
    "nonce_b64": nonce_b64,
    "tag_b64": tag_b64,
    "original_aes_key_hex": aes_key_hex  # For demo only
}

with open("all_keys_required_for_decryption.json", "w") as f:
    json.dump(keys_summary, f, indent=2)
