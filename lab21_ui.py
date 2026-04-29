import base64
import json
from flask import Flask, render_template, request, jsonify
from Crypto.PublicKey import RSA
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.Random import get_random_bytes

# Create the Flask application and load static/template folders
app = Flask(__name__, static_folder='static', template_folder='templates')


def generate_encryption_package(message: str) -> dict:
    """Generate RSA and AES encryption output for a given plaintext message."""

    # Generate a new RSA key pair for this encryption session
    rsa_key = RSA.generate(2048)
    private_key_pem = rsa_key.export_key('PEM').decode('utf-8')
    public_key_pem = rsa_key.publickey().export_key('PEM').decode('utf-8')

    # Create a fresh AES-256 session key
    aes_key = get_random_bytes(32)
    aes_key_hex = aes_key.hex()
    aes_key_b64 = base64.b64encode(aes_key).decode()

    # Encrypt the AES key using the RSA public key
    cipher_rsa = PKCS1_OAEP.new(rsa_key.publickey())
    encrypted_aes_key = cipher_rsa.encrypt(aes_key)
    encrypted_aes_key_b64 = base64.b64encode(encrypted_aes_key).decode()
    encrypted_aes_key_hex = encrypted_aes_key.hex()

    # Encrypt the message with AES-GCM using the random nonce
    nonce = get_random_bytes(12)
    cipher_aes = AES.new(aes_key, AES.MODE_GCM, nonce=nonce)
    ciphertext, tag = cipher_aes.encrypt_and_digest(message.encode())

    # Convert ciphertext and authentication values to Base64 for JSON transport
    ciphertext_b64 = base64.b64encode(ciphertext).decode()
    nonce_b64 = base64.b64encode(nonce).decode()
    tag_b64 = base64.b64encode(tag).decode()

    # Decrypt immediately for verification and display purposes
    cipher_rsa_private = PKCS1_OAEP.new(rsa_key)
    decrypted_aes_key = cipher_rsa_private.decrypt(encrypted_aes_key)
    aes_cipher_for_verify = AES.new(decrypted_aes_key, AES.MODE_GCM, nonce=nonce)
    decrypted_message = aes_cipher_for_verify.decrypt_and_verify(ciphertext, tag).decode('utf-8')

    # Build the encrypted package that would be sent to a recipient
    encrypted_package = {
        "encrypted_aes_key_b64": encrypted_aes_key_b64,
        "nonce_b64": nonce_b64,
        "ciphertext_b64": ciphertext_b64,
        "tag_b64": tag_b64,
    }

    # Return all values needed for display and verification
    return {
        "success": True,
        "original_message": message,
        "public_key_pem": public_key_pem,
        "private_key_pem": private_key_pem,
        "aes_key_b64": aes_key_b64,
        "aes_key_hex": aes_key_hex,
        "encrypted_aes_key_b64": encrypted_aes_key_b64,
        "encrypted_aes_key_hex": encrypted_aes_key_hex,
        "nonce_b64": nonce_b64,
        "nonce_hex": nonce.hex(),
        "tag_b64": tag_b64,
        "tag_hex": tag.hex(),
        "ciphertext_b64": ciphertext_b64,
        "ciphertext_hex": ciphertext.hex(),
        "encrypted_package": encrypted_package,
        "decrypted_message": decrypted_message,
        "verification_passed": decrypted_message == message,
    }


@app.route('/')
def index():
    """Render the main UI template."""
    return render_template('lab21.html')


@app.route('/encrypt', methods=['POST'])
def encrypt():
    """Handle AJAX encryption requests from the front-end."""
    data = request.get_json(force=True)
    message = (data.get('message') or '').strip()

    if not message:
        # Return an error if the message field is empty
        return jsonify({"success": False, "error": "Please enter a secret message to encrypt."}), 400

    result = generate_encryption_package(message)
    return jsonify(result)


if __name__ == '__main__':
    # Run the Flask development server on port 5001
    app.run(debug=True, port=5001)