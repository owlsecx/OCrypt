from .deps import AES, CRYPTOGRAPHY, ChaCha20, DES, DES3, Fernet, InvalidToken, PBKDF2HMAC, PKCS1_OAEP, PYCRYPTO, Path, RSA, SHA256, base64, get_random_bytes, hashes, json, os, pad, secrets, unpad
from .banner import get_stamp
from .constants import KDF_ITERATIONS, OCryptError
from .ui import _chmod, _secret_dir, b64d, b64e, derive_key, need_password, normalize_blob, parse_payload

def _need_crypto():
    if not PYCRYPTO:
        raise OCryptError("pycryptodome is not installed.")


def _payload_blob(payload):
    return base64.b64encode(json.dumps(payload).encode("utf-8")).decode("ascii")


def aes_cbc_encrypt(text, password):
    _need_crypto()
    need_password(password)
    salt = get_random_bytes(16)
    iv = get_random_bytes(16)
    key = derive_key(password, salt, 32)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(pad(text.encode("utf-8"), AES.block_size))
    payload = {"salt": b64e(salt), "iv": b64e(iv), "ciphertext": b64e(ciphertext)}
    return _payload_blob(payload)


def aes_cbc_decrypt(blob, password):
    _need_crypto()
    need_password(password)
    payload = parse_payload(blob)
    try:
        salt = b64d(payload["salt"])
        iv = b64d(payload["iv"])
        ciphertext = b64d(payload["ciphertext"])
        key = derive_key(password, salt, 32)
        cipher = AES.new(key, AES.MODE_CBC, iv)
        return unpad(cipher.decrypt(ciphertext), AES.block_size).decode("utf-8")
    except (KeyError, ValueError, UnicodeDecodeError) as exc:
        raise OCryptError("Decryption failed — wrong password or corrupted data.") from exc


def aes_gcm_encrypt(text, password):
    _need_crypto()
    need_password(password)
    salt = get_random_bytes(16)
    nonce = get_random_bytes(16)
    key = derive_key(password, salt, 32)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    ciphertext, tag = cipher.encrypt_and_digest(text.encode("utf-8"))
    payload = {
        "salt": b64e(salt),
        "nonce": b64e(nonce),
        "tag": b64e(tag),
        "ciphertext": b64e(ciphertext),
    }
    return _payload_blob(payload)


def aes_gcm_decrypt(blob, password):
    _need_crypto()
    need_password(password)
    payload = parse_payload(blob)
    try:
        salt = b64d(payload["salt"])
        nonce = b64d(payload["nonce"])
        tag = b64d(payload["tag"])
        ciphertext = b64d(payload["ciphertext"])
        key = derive_key(password, salt, 32)
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        return cipher.decrypt_and_verify(ciphertext, tag).decode("utf-8")
    except KeyError as exc:
        raise OCryptError("Corrupted payload — missing required fields.") from exc
    except (ValueError, UnicodeDecodeError) as exc:
        raise OCryptError("Authentication FAILED — wrong password or data tampered.") from exc


def _block_encrypt(factory, text, password, key_len, salt_len, iv_len):
    _need_crypto()
    need_password(password)
    last = None
    for _ in range(8):
        salt = get_random_bytes(salt_len)
        iv = get_random_bytes(iv_len)
        key = derive_key(password, salt, key_len)
        try:
            cipher = factory.new(key, factory.MODE_CBC, iv)
        except ValueError as exc:
            last = exc
            continue
        ciphertext = cipher.encrypt(pad(text.encode("utf-8"), factory.block_size))
        payload = {"salt": b64e(salt), "iv": b64e(iv), "ciphertext": b64e(ciphertext)}
        return _payload_blob(payload)
    raise OCryptError("Could not derive a key for this cipher.") from last


def _block_decrypt(factory, blob, password, key_len):
    _need_crypto()
    need_password(password)
    payload = parse_payload(blob)
    try:
        salt = b64d(payload["salt"])
        iv = b64d(payload["iv"])
        ciphertext = b64d(payload["ciphertext"])
        key = derive_key(password, salt, key_len)
        cipher = factory.new(key, factory.MODE_CBC, iv)
        return unpad(cipher.decrypt(ciphertext), factory.block_size).decode("utf-8")
    except (KeyError, ValueError, UnicodeDecodeError) as exc:
        raise OCryptError("Decryption failed — wrong password or corrupted data.") from exc


def des_encrypt(text, password):
    return _block_encrypt(DES, text, password, 8, 8, 8)


def des_decrypt(blob, password):
    return _block_decrypt(DES, blob, password, 8)


def tdes_encrypt(text, password):
    return _block_encrypt(DES3, text, password, 24, 16, 8)


def tdes_decrypt(blob, password):
    return _block_decrypt(DES3, blob, password, 24)


def chacha_encrypt(text, password):
    _need_crypto()
    need_password(password)
    salt = get_random_bytes(16)
    key = derive_key(password, salt, 32)
    cipher = ChaCha20.new(key=key)
    nonce = cipher.nonce
    ciphertext = cipher.encrypt(text.encode("utf-8"))
    payload = {"salt": b64e(salt), "nonce": b64e(nonce), "ciphertext": b64e(ciphertext)}
    return _payload_blob(payload)


def chacha_decrypt(blob, password):
    _need_crypto()
    need_password(password)
    payload = parse_payload(blob)
    try:
        salt = b64d(payload["salt"])
        nonce = b64d(payload["nonce"])
        ciphertext = b64d(payload["ciphertext"])
        key = derive_key(password, salt, 32)
        cipher = ChaCha20.new(key=key, nonce=nonce)
        return cipher.decrypt(ciphertext).decode("utf-8")
    except (KeyError, UnicodeDecodeError, ValueError) as exc:
        raise OCryptError("Decryption failed — wrong password or corrupted data.") from exc


def _fernet_key(password, salt):
    if not CRYPTOGRAPHY:
        raise OCryptError("cryptography is not installed.")
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=KDF_ITERATIONS)
    return base64.urlsafe_b64encode(kdf.derive(password.encode("utf-8")))


def fernet_encrypt(text, password):
    need_password(password)
    salt = os.urandom(16)
    token = Fernet(_fernet_key(password, salt)).encrypt(text.encode("utf-8")).decode("ascii")
    return b64e(salt) + ":" + token


def fernet_decrypt(blob, password):
    need_password(password)
    packed = normalize_blob(blob)
    if ":" not in packed:
        raise OCryptError("Invalid format — expected salt:token.")
    salt_b64, token = packed.split(":", 1)
    try:
        salt = b64d(salt_b64)
        return Fernet(_fernet_key(password, salt)).decrypt(token.encode("ascii")).decode("utf-8")
    except InvalidToken as exc:
        raise OCryptError("Authentication FAILED — wrong password or tampered token.") from exc
    except (ValueError, UnicodeDecodeError) as exc:
        raise OCryptError("Decryption failed — wrong password or corrupted data.") from exc


def rsa_keypair(bits, prefix="ocrypt_rsa"):
    _need_crypto()
    if bits not in (2048, 3072, 4096):
        bits = 2048
    key = RSA.generate(bits)
    public_pem = key.publickey().export_key().decode("ascii")
    private_pem = key.export_key().decode("ascii")
    folder = _secret_dir("keys")
    stamp = get_stamp() + "_" + secrets.token_hex(2)
    public_path = folder / f"{prefix}_public_{stamp}.pem"
    private_path = folder / f"{prefix}_private_{stamp}.pem"
    public_path.write_text(public_pem, encoding="ascii")
    private_path.write_text(private_pem, encoding="ascii")
    _chmod(public_path, 0o644)
    _chmod(private_path, 0o600)
    return {
        "bits": bits,
        "public_pem": public_pem,
        "private_pem": private_pem,
        "public_path": str(public_path),
        "private_path": str(private_path),
    }


def rsa_encrypt(text, public_pem):
    _need_crypto()
    try:
        key = RSA.import_key(public_pem)
        cipher = PKCS1_OAEP.new(key)
        return b64e(cipher.encrypt(text.encode("utf-8")))
    except ValueError as exc:
        raise OCryptError("Invalid key, or the text is too long for RSA.") from exc


def rsa_decrypt(blob, private_pem):
    _need_crypto()
    try:
        key = RSA.import_key(private_pem)
        cipher = PKCS1_OAEP.new(key)
        return cipher.decrypt(b64d(normalize_blob(blob))).decode("utf-8")
    except (ValueError, UnicodeDecodeError, KeyError) as exc:
        raise OCryptError("Decryption failed — wrong key or corrupted data.") from exc


def file_encrypt(filepath, password):
    _need_crypto()
    need_password(password)
    if not os.path.isfile(filepath):
        raise OCryptError(f"File not found: {filepath}")
    data = Path(filepath).read_bytes()
    salt = get_random_bytes(16)
    nonce = get_random_bytes(16)
    key = derive_key(password, salt, 32)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    ciphertext, tag = cipher.encrypt_and_digest(data)
    out_path = filepath + ".ocrypt"
    Path(out_path).write_bytes(salt + nonce + tag + ciphertext)
    return out_path


def file_decrypt(filepath, password):
    _need_crypto()
    need_password(password)
    if not os.path.isfile(filepath):
        raise OCryptError(f"File not found: {filepath}")
    raw = Path(filepath).read_bytes()
    if len(raw) < 48:
        raise OCryptError("File too small — not a valid .ocrypt file.")
    salt, nonce, tag, ciphertext = raw[:16], raw[16:32], raw[32:48], raw[48:]
    key = derive_key(password, salt, 32)
    try:
        plain = AES.new(key, AES.MODE_GCM, nonce=nonce).decrypt_and_verify(ciphertext, tag)
    except ValueError as exc:
        raise OCryptError("Authentication FAILED — wrong password or file corrupted.") from exc
    if filepath.endswith(".ocrypt"):
        out_path = filepath[:-len(".ocrypt")]
    else:
        out_path = filepath + ".decrypted"
    Path(out_path).write_bytes(plain)
    return out_path


def seal_bytes(data, public_pem):
    """RSA-OAEP-SHA256 wraps a random AES-256-GCM key."""
    _need_crypto()
    if not isinstance(data, bytes):
        raise OCryptError("Seal data must be bytes.")
    try:
        key = RSA.import_key(public_pem)
        aes_key = get_random_bytes(32)
        nonce = get_random_bytes(16)
        cipher = AES.new(aes_key, AES.MODE_GCM, nonce=nonce)
        ciphertext, tag = cipher.encrypt_and_digest(data)
        wrapped = PKCS1_OAEP.new(key, hashAlgo=SHA256).encrypt(aes_key)
    except ValueError as exc:
        raise OCryptError("Invalid public key.") from exc
    payload = {
        "v": 1,
        "alg": "RSA-OAEP-SHA256+AES-256-GCM",
        "ek": b64e(wrapped),
        "nonce": b64e(nonce),
        "tag": b64e(tag),
        "ciphertext": b64e(ciphertext),
    }
    return _payload_blob(payload).encode("ascii")


def open_seal_bytes(blob, private_pem):
    _need_crypto()
    payload = parse_payload(blob.decode("ascii") if isinstance(blob, bytes) else blob)
    if payload.get("v") != 1:
        raise OCryptError("Unsupported seal version.")
    try:
        key = RSA.import_key(private_pem)
        aes_key = PKCS1_OAEP.new(key, hashAlgo=SHA256).decrypt(b64d(payload["ek"]))
        nonce = b64d(payload["nonce"])
        tag = b64d(payload["tag"])
        ciphertext = b64d(payload["ciphertext"])
    except (KeyError, ValueError, TypeError) as exc:
        raise OCryptError("Could not open the seal — wrong private key or corrupted data.") from exc
    try:
        return AES.new(aes_key, AES.MODE_GCM, nonce=nonce).decrypt_and_verify(ciphertext, tag)
    except ValueError as exc:
        raise OCryptError("Authentication FAILED — the seal was modified.") from exc


def seal_text(text, public_pem):
    return seal_bytes(text.encode("utf-8"), public_pem).decode("ascii")


def open_seal_text(blob, private_pem):
    try:
        return open_seal_bytes(blob.encode("ascii"), private_pem).decode("utf-8")
    except UnicodeDecodeError as exc:
        raise OCryptError("The seal did not contain text.") from exc


def seal_file(filepath, public_pem, out_path=None):
    if not os.path.isfile(filepath):
        raise OCryptError(f"File not found: {filepath}")
    blob = seal_bytes(Path(filepath).read_bytes(), public_pem)
    if not out_path:
        out_path = filepath + ".ocrypt-seal"
    Path(out_path).write_bytes(blob + b"\n")
    return out_path


def open_seal_file(filepath, private_pem, out_path=None):
    if not os.path.isfile(filepath):
        raise OCryptError(f"File not found: {filepath}")
    plain = open_seal_bytes(Path(filepath).read_text(encoding="utf-8").encode("ascii"), private_pem)
    if not out_path:
        if filepath.endswith(".ocrypt-seal"):
            out_path = filepath[:-len(".ocrypt-seal")]
        else:
            out_path = filepath + ".opened"
        if os.path.exists(out_path):
            out_path = out_path + ".opened"
    Path(out_path).write_bytes(plain)
    return out_path
