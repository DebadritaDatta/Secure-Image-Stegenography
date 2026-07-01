# crypto_utils.py
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Hash import SHA256


def generate_aes_key(length: int = 32) -> bytes:
    """Generate a random AES key (default 256-bit)."""
    return get_random_bytes(length)


def aes_encrypt(message: str, key: bytes) -> bytes:
    """
    Encrypt a text message with AES-GCM.

    Returns a single bytes blob: nonce + tag + ciphertext
    """
    cipher = AES.new(key, AES.MODE_GCM)
    ciphertext, tag = cipher.encrypt_and_digest(message.encode("utf-8"))
    return cipher.nonce + tag + ciphertext


def aes_decrypt(blob: bytes, key: bytes) -> str | None:
    """
    Decrypt AES-GCM blob (nonce + tag + ciphertext).
    Returns plaintext string, or None if verification fails.
    """
    nonce = blob[:16]
    tag = blob[16:32]
    ciphertext = blob[32:]

    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    try:
        pt = cipher.decrypt_and_verify(ciphertext, tag)
        return pt.decode("utf-8", errors="replace")
    except Exception:
        return None


# ---------- Password-based protection for RSA-encrypted AES keys ----------

SALT_SIZE = 16  # bytes


def _derive_password_key(password: str, salt: bytes, length: int = 32) -> bytes:
    """
    Derive a strong key from user password using PBKDF2-HMAC-SHA256.
    """
    return PBKDF2(
        password.encode("utf-8"),
        salt,
        dkLen=length,
        count=200_000,
        hmac_hash_module=SHA256,
    )


def password_encrypt(data: bytes, password: str) -> bytes:
    """
    Encrypt arbitrary bytes using password-derived AES-GCM.

    Returns: salt (16) + nonce(16) + tag(16) + ciphertext
    """
    salt = get_random_bytes(SALT_SIZE)
    key = _derive_password_key(password, salt)

    cipher = AES.new(key, AES.MODE_GCM)
    ciphertext, tag = cipher.encrypt_and_digest(data)

    return salt + cipher.nonce + tag + ciphertext


def password_decrypt(blob: bytes, password: str) -> bytes | None:
    """
    Decrypt blob produced by password_encrypt.
    Returns original bytes or None if password is wrong / data corrupted.
    """
    if len(blob) < SALT_SIZE + 16 + 16:
        return None

    salt = blob[:SALT_SIZE]
    nonce = blob[SALT_SIZE:SALT_SIZE + 16]
    tag = blob[SALT_SIZE + 16:SALT_SIZE + 32]
    ciphertext = blob[SALT_SIZE + 32:]

    key = _derive_password_key(password, salt)

    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    try:
        data = cipher.decrypt_and_verify(ciphertext, tag)
        return data
    except Exception:
        return None
