#!/usr/bin/env python3
# ============================================================
# PROJECT    : OWL OS PROJECT
# TOOL       : OCrypt
# CATEGORY   : OCipher
# DEVELOPER  : khaled.s.haddad
# WEBSITE    : owlsec.org
# YEAR       : 2026
# VERSION    : 2.0.0
# ============================================================
# Modern encryption. Passwords are stretched with PBKDF2-SHA256.
# Keys and exports go under ~/.local/share/ocrypt, not the working
# directory. Seal wraps a random AES-256 key with RSA-OAEP so a
# public key can protect a message or a file of any size.

from .entry_point import main_guard as main
