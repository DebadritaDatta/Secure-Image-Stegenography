# 👻 GhostByte

GhostByte is a secure image steganography web application built with Flask. It combines AES-256 encryption, RSA key encryption, and LSB image steganography to securely hide confidential messages inside images.

---

## Features

- 🔐 AES-256 encryption for secret messages
- 🔑 RSA encryption for secure AES key exchange
- 🖼️ LSB image steganography
- 👤 User authentication using Flask and SQLite
- 🔒 Password-protected encryption keys
- 📤 Encode messages into PNG, JPG, and BMP images
- 📥 Decode hidden messages from stego images
- 🧹 Automatic cleanup of uploaded files

---

## Technologies Used

- Python
- Flask
- SQLite
- HTML
- CSS
- Pillow
- PyCryptodome

---

## Project Structure

```
ImageStagoHybrid/
│
├── app.py
├── crypto_utils.py
├── rsa_utils.py
├── stego_utils.py
├── requirements.txt
│
├── templates/
├── static/
├── uploads/
├── logs/
└── rsa_keys/
```

---

## Installation

```bash
git clone <repository-url>
cd ImageStagoHybrid

python -m venv venv

# Windows
venv\Scripts\activate

pip install -r requirements.txt
pip install APScheduler

python app.py
```

---

## Usage

1. Register an account.
2. Login.
3. Upload an image.
4. Enter a secret message.
5. Enter a password.
6. Download the generated stego image and encrypted key.
7. Decode the image using the encrypted key and password.

---

## Security

- AES-GCM encryption
- RSA-2048 key protection
- Password-based key encryption
- Secure password hashing
- Session management

---

## Future Improvements

- Drag-and-drop image upload
- Image preview
- Dark/Light theme
- Stronger password policy
- Multi-image support