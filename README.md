# 👻 GhostByte

**GhostByte** is a secure image steganography web application built with **Flask** that combines **AES-256 encryption**, **RSA-2048 key encryption**, and **LSB (Least Significant Bit) image steganography** to securely hide confidential messages inside digital images.

The application also provides user authentication, password-protected encryption keys, and a modern web interface for secure message embedding and extraction.

---

# ✨ Features

- 🔐 AES-256 encryption for protecting secret messages
- 🔑 RSA-2048 encryption for secure AES key exchange
- 🖼️ LSB image steganography for hiding encrypted data inside images
- 👤 User authentication using Flask and SQLite
- 🔒 Password-protected encryption key files
- 📤 Encode messages into PNG, JPG, and BMP images
- 📥 Decode hidden messages from stego images
- 🧹 Automatic cleanup of uploaded files
- 🎨 Modern Flask-based web interface

---

# 🛠️ Technologies Used

- Python
- Flask
- SQLite
- HTML5
- CSS3
- Pillow
- PyCryptodome
- APScheduler

---

# 📂 Project Structure

```
Secure-Image-Steganography/
│
├── app.py
├── crypto_utils.py
├── rsa_utils.py
├── stego_utils.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── static/
│   └── style.css
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── encode.html
│   ├── encode_result.html
│   ├── decode.html
│   └── decrypted.html
│
├── uploads/
├── logs/
└── rsa_keys/
```

---

# 🚀 Installation

Clone the repository:

```bash
git clone https://github.com/DebadritaDatta/Secure-Image-Steganography.git
```

Navigate to the project folder:

```bash
cd Secure-Image-Steganography
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment:

### Windows

```bash
venv\Scripts\activate
```

### Linux / macOS

```bash
source venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Install APScheduler:

```bash
pip install APScheduler
```

Run the application:

```bash
python app.py
```

Open your browser and visit:

```
http://127.0.0.1:5000
```

---

# 📖 How to Use

1. Register a new account.
2. Log in to the application.
3. Upload a cover image.
4. Enter the secret message.
5. Provide a password to protect the encryption key.
6. Download the generated stego image and encrypted key file.
7. To retrieve the message, upload the stego image and encrypted key, then enter the password.

---

# 🔐 Security Features

- AES-256 encryption for message confidentiality
- RSA-2048 encryption for secure key protection
- Password-protected encryption key files
- Secure password hashing for user authentication
- LSB steganography for concealed communication
- Session-based authentication

---

# 📸 Screenshots

You can add screenshots of:

- 🏠 Home Page
- 🔑 Login Page
- 📝 Encode Page
- 📥 Decode Page
- ✅ Result Page

---

# 🔮 Future Improvements

- Drag-and-drop image upload
- Image preview before encoding
- Dark and Light theme support
- Stronger password policy
- Multi-image support
- Support for larger encrypted payloads
- Image integrity verification
- Email-based user verification

---

# 👩‍💻 Author

**Debadrita Datta**

B.Tech Computer Science & Engineering  
ICFAI University, Tripura

GitHub: https://github.com/DebadritaDatta