<h1 align="center">🦉 OCrypt</h1>

<p align="center"><b>Modern Encryption and Public-Key Seal</b><br/>
PBKDF2-SHA256 · AES · ChaCha20 · Fernet · RSA key generation · RSA-OAEP seal/open</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Category-OCipher-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Version-1.0-0a0a0a?style=flat-square&labelColor=b30000"/>
</p>

<p align="center"><a href="https://owlsec.org"><b>owlsec.org</b></a></p>

---

> ⚠️ **AUTHORISED USE ONLY** — Use only on systems you own or have explicit written permission to test. Unauthorised use is illegal.

## 📌 Overview

OCrypt provides modern symmetric encryption and public-key sealing for files and text. Passwords are stretched with PBKDF2-SHA256, and seal mode wraps a random AES-256 data key with RSA-OAEP so a public key can protect arbitrary-size content. Keys and exports live under a dedicated data directory rather than the working folder.

## ✨ Features

- Password-based encryption with PBKDF2-SHA256 key stretching
- AES-256-GCM authenticated encryption for local secrets
- RSA-OAEP seal/open for text and files of any size
- Dedicated key and export storage under ~/.local/share/ocrypt
- CLI seal/open paths for automation alongside interactive use
- Clear separation of public seal versus private open operations

## ⚙️ Requirements

- **Linux**
- **Python 3.8+** with `pycryptodome` and `cryptography`

## 📥 Install

```bash
git clone https://github.com/owlsecx/OCrypt.git
cd OCrypt
pip install .          # installs the `OCrypt` command
# or run it without installing:
python3 -m ocrypt
```

## 🚀 Usage

```bash
OCrypt                   # interactive menu
OCrypt --seal-text --public pubkey.pem --text 'secret message'
OCrypt --open-text --private privkey.pem --text '<sealed-blob>'
OCrypt --seal-file --public pubkey.pem --in report.pdf --out report.seal
OCrypt --version
OCrypt --help

# without installing:
python3 -m ocrypt --help
```

## 🗂️ Project layout

A Python package (`ocrypt/`): `deps`, `constants`, `ui`, `banner`, `ciphers`, `modules`, `menu` and `entry_point`.

## 📦 Part of OwlSec Toolkit

275+ original security and privacy tools — [owlsec.org](https://owlsec.org).

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC — [GNU GPL-3.0](LICENSE).
