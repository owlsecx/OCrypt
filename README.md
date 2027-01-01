<h1 align="center">🦉 OCrypt</h1>

<p align="center"><b>Modern Encryption and Public-Key Seal</b><br/>
PBKDF2-SHA256 · AES · ChaCha20 · Fernet · RSA key generation · RSA-OAEP seal/open</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000" alt="Platform Linux"/>
  <img src="https://img.shields.io/badge/Category-OCipher-0a0a0a?style=flat-square&labelColor=b30000" alt="Category OCipher"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000" alt="License GPL-3.0-only"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-2.0.0-0a0a0a?style=flat-square&labelColor=b30000" alt="Version 2.0.0"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/OCrypt/releases/tag/v2.0.0"><b>⬇️ Download v2.0.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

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
- **CLI key generation** — `--gen-rsa --bits 2048|3072|4096` writes a PEM keypair, so
  the whole seal/open workflow is scriptable without the interactive menu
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

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/OCrypt/issues).

See [TRUST.md](https://github.com/owlsecx/owl-os/blob/main/TRUST.md) for release verification and licensing information.

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC — [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
