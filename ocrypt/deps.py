import argparse
import base64
import hashlib
import json
import math
import os
import secrets
import string
import sys
import uuid
from datetime import datetime
from getpass import getpass
from pathlib import Path

try:
    from Crypto.Cipher import AES, DES, DES3, ChaCha20, PKCS1_OAEP
    from Crypto.Hash import SHA256
    from Crypto.PublicKey import RSA
    from Crypto.Random import get_random_bytes
    from Crypto.Util.Padding import pad, unpad
    PYCRYPTO = True
except ImportError:
    try:
        from Cryptodome.Cipher import AES, DES, DES3, ChaCha20, PKCS1_OAEP
        from Cryptodome.Hash import SHA256
        from Cryptodome.PublicKey import RSA
        from Cryptodome.Random import get_random_bytes
        from Cryptodome.Util.Padding import pad, unpad
        PYCRYPTO = True
    except ImportError:
        PYCRYPTO = False
        AES = DES = DES3 = ChaCha20 = PKCS1_OAEP = SHA256 = RSA = None
        get_random_bytes = pad = unpad = None

try:
    from cryptography.fernet import Fernet, InvalidToken
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    CRYPTOGRAPHY = True
except ImportError:
    CRYPTOGRAPHY = False
    Fernet = InvalidToken = hashes = PBKDF2HMAC = None
