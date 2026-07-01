# rsa_utils.py
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
import base64
import os

KEY_FOLDER = "rsa_keys"
os.makedirs(KEY_FOLDER, exist_ok=True)

def generate_keys():
    key = RSA.generate(2048)
    private_key = key.export_key()
    public_key = key.publickey().export_key()

    with open(os.path.join(KEY_FOLDER, "private.pem"), "wb") as f:
        f.write(private_key)
    with open(os.path.join(KEY_FOLDER, "public.pem"), "wb") as f:
        f.write(public_key)

def load_keys():
    with open(os.path.join(KEY_FOLDER, "private.pem"), "rb") as f:
        private_key = RSA.import_key(f.read())
    with open(os.path.join(KEY_FOLDER, "public.pem"), "rb") as f:
        public_key = RSA.import_key(f.read())
    return private_key, public_key

def rsa_encrypt_key(aes_key: bytes, public_key) -> bytes:
    cipher = PKCS1_OAEP.new(public_key)
    return cipher.encrypt(aes_key)

def rsa_decrypt_key(enc: bytes, private_key) -> bytes:
    cipher = PKCS1_OAEP.new(private_key)
    return cipher.decrypt(enc)
