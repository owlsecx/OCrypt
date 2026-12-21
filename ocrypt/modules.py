from .deps import Fernet, base64, math, os, secrets, string, uuid
from .banner import export_result, get_mode, get_password, get_text, print_header, print_result
from .ciphers import aes_cbc_decrypt, aes_cbc_encrypt, aes_gcm_decrypt, aes_gcm_encrypt, chacha_decrypt, chacha_encrypt, des_decrypt, des_encrypt, fernet_decrypt, fernet_encrypt, file_decrypt, file_encrypt, open_seal_file, open_seal_text, rsa_decrypt, rsa_encrypt, rsa_keypair, seal_file, seal_text, tdes_decrypt, tdes_encrypt
from .constants import C, OCryptError
from .ui import color, fail, note_ok, pem_fingerprint, read_pem, require_lib

def run_symmetric(title, blurb, label, encrypt_fn, decrypt_fn, prefix, extra=None, backend="pycrypto", authenticated=False, legacy=False):
    if not require_lib(backend):
        return
    print_header(title)
    if blurb:
        print(color(f"  {blurb}\n", C.ORANGE if legacy else C.DIM))
    mode = get_mode()
    if not mode:
        return
    if mode == "E":
        text = get_text()
        if not text:
            return
        password = get_password(confirm=True)
        if not password:
            return
        try:
            result = encrypt_fn(text, password)
        except OCryptError as exc:
            fail(str(exc))
            return
        print_result(label, mode, text, result, extra)
        export_result({"algo": label, "mode": "encrypt", "input": text, "output": result}, prefix)
        return
    blob = input(color("[»] Paste encrypted text: ", C.CYAN)).strip()
    if not blob:
        return
    password = get_password()
    if not password:
        return
    try:
        plain = decrypt_fn(blob, password)
    except OCryptError as exc:
        tone = C.RED + C.BOLD if "FAILED" in str(exc) else C.RED
        print(color(f"\n[✘] {exc}", tone))
        return
    if authenticated:
        note_ok("Authentication verified — data is intact.")
    print_result(label, mode, blob[:40] + "...", plain)
    export_result({"algo": label, "mode": "decrypt", "output": plain}, prefix)


def module_aes_cbc():
    run_symmetric(
        "AES-256-CBC Encryption",
        "[*] Key derived via PBKDF2-SHA256 (200k iterations)",
        "AES-256-CBC", aes_cbc_encrypt, aes_cbc_decrypt, "ocrypt_aes_cbc",
        {"Padding": "PKCS7", "Key Size": "256-bit"},
    )


def module_aes_gcm():
    run_symmetric(
        "AES-256-GCM Encryption",
        "[*] Authenticated encryption — detects tampering",
        "AES-256-GCM", aes_gcm_encrypt, aes_gcm_decrypt, "ocrypt_aes_gcm",
        {"Auth Tag": "Included", "Key Size": "256-bit"},
        authenticated=True,
    )


def module_des():
    run_symmetric(
        "DES Encryption",
        "[!] DES is LEGACY — 56-bit key, not for new data.",
        "DES-CBC", des_encrypt, des_decrypt, "ocrypt_des",
        {"Warning": "Legacy cipher"}, legacy=True,
    )


def module_3des():
    run_symmetric(
        "Triple DES (3DES) Encryption",
        "[!] 3DES is LEGACY — use AES-256 for new data.",
        "3DES-CBC", tdes_encrypt, tdes_decrypt, "ocrypt_3des",
        {"Key Size": "168-bit"}, legacy=True,
    )


def module_chacha20():
    run_symmetric(
        "ChaCha20 Stream Cipher",
        "[*] Stream cipher. This mode does not detect tampering.",
        "ChaCha20", chacha_encrypt, chacha_decrypt, "ocrypt_chacha20",
        {"Key Size": "256-bit"},
    )


def module_fernet():
    run_symmetric(
        "Fernet Symmetric Encryption",
        "[*] AES-128-CBC + HMAC-SHA256 authentication",
        "Fernet", fernet_encrypt, fernet_decrypt, "ocrypt_fernet",
        {"Auth": "HMAC-SHA256", "Key": "128-bit AES"},
        backend="cryptography", authenticated=True,
    )


def _print_new_keypair(pair):
    print(color(f"\n  [✔] Public key  → {pair['public_path']}", C.GREEN))
    print(color(f"  [✔] Private key → {pair['private_path']}", C.GREEN))
    print(color(f"  Fingerprint     {pem_fingerprint(pair['public_pem'])}", C.DIM))
    print(color("  [!] Keep the private key safe.", C.YELLOW + C.BOLD))


def _ask_bits():
    try:
        bits = int(input(color("[»] Key size (2048/3072/4096): ", C.YELLOW)).strip() or "2048")
    except ValueError:
        bits = 2048
    return bits if bits in (2048, 3072, 4096) else 2048


def module_rsa():
    if not require_lib("pycrypto"):
        return
    print_header("RSA Asymmetric Encryption")
    print(color("  [1] Generate Key Pair", C.WHITE))
    print(color("  [2] Encrypt with Public Key", C.WHITE))
    print(color("  [3] Decrypt with Private Key", C.WHITE))
    print(color("  [0] Back", C.RED))
    print()
    choice = input(color("[»] Select: ", C.YELLOW)).strip()
    if choice == "1":
        bits = _ask_bits()
        print(color(f"\n  [*] Generating {bits}-bit RSA key pair...", C.YELLOW))
        try:
            _print_new_keypair(rsa_keypair(bits))
        except (OCryptError, OSError) as exc:
            fail(str(exc))
    elif choice == "2":
        text = get_text()
        if not text:
            return
        path = input(color("[»] Public key file (.pem): ", C.CYAN)).strip()
        try:
            pem = read_pem(path)
            result = rsa_encrypt(text, pem)
        except OCryptError as exc:
            fail(str(exc))
            return
        print_result("RSA-OAEP", "E", text, result)
        export_result({"algo": "RSA", "mode": "encrypt", "input": text, "output": result}, "ocrypt_rsa")
    elif choice == "3":
        blob = input(color("[»] Paste encrypted text (base64): ", C.CYAN)).strip()
        if not blob:
            return
        path = input(color("[»] Private key file (.pem): ", C.CYAN)).strip()
        try:
            plain = rsa_decrypt(blob, read_pem(path))
        except OCryptError as exc:
            fail(str(exc))
            return
        print_result("RSA-OAEP", "D", blob[:40] + "...", plain)
        export_result({"algo": "RSA", "mode": "decrypt", "output": plain}, "ocrypt_rsa")


def module_keygen():
    print_header("Secure Key & Password Generator")
    print(color("  [1] Random hex key (for AES/ChaCha20)", C.WHITE))
    print(color("  [2] Random base64 key", C.WHITE))
    print(color("  [3] Fernet key", C.WHITE))
    print(color("  [4] RSA key pair", C.WHITE))
    print(color("  [5] Secure password", C.WHITE))
    print(color("  [6] UUID v4 token", C.WHITE))
    print(color("  [0] Back", C.RED))
    print()
    choice = input(color("[»] Select: ", C.YELLOW)).strip()
    if choice == "1":
        for bits in (128, 192, 256):
            key = secrets.token_hex(bits // 8)
            print(f"  {color(str(bits) + '-bit:', C.CYAN)} {color(key, C.GREEN)}")
    elif choice == "2":
        for bits in (128, 256):
            key = base64.b64encode(secrets.token_bytes(bits // 8)).decode("ascii")
            print(f"  {color(str(bits) + '-bit:', C.CYAN)} {color(key, C.GREEN)}")
    elif choice == "3":
        if not require_lib("cryptography"):
            return
        print(f"  {color('Fernet Key:', C.CYAN)} {color(Fernet.generate_key().decode('ascii'), C.GREEN)}")
    elif choice == "4":
        if not require_lib("pycrypto"):
            return
        bits = _ask_bits()
        print(color(f"\n  [*] Generating {bits}-bit RSA key pair...", C.YELLOW))
        try:
            _print_new_keypair(rsa_keypair(bits, prefix="keygen_rsa"))
        except (OCryptError, OSError) as exc:
            fail(str(exc))
    elif choice == "5":
        try:
            length = int(input(color("[»] Password length (default 20): ", C.YELLOW)).strip() or "20")
        except ValueError:
            length = 20
        if length < 8:
            print(color("  [!] Minimum length is 8. Using 8.", C.YELLOW))
            length = 8
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*()-_=+"
        password = "".join(secrets.choice(alphabet) for _ in range(length))
        entropy = math.log2(len(alphabet)) * length
        strength = "STRONG" if entropy >= 80 else "MEDIUM" if entropy >= 50 else "WEAK"
        tone = C.GREEN if strength == "STRONG" else C.YELLOW if strength == "MEDIUM" else C.RED
        print(f"\n  {color('Password:', C.CYAN)} {color(password, C.GREEN + C.BOLD)}")
        print(f"  {color('Entropy :', C.CYAN)} {color(f'~{entropy:.0f} bits', C.DIM)}")
        print(f"  {color('Strength:', C.CYAN)} {color(strength, tone)}")
    elif choice == "6":
        print(f"\n  {color('UUID v4:', C.CYAN)} {color(str(uuid.uuid4()), C.GREEN)}")


def module_file_encrypt():
    if not require_lib("pycrypto"):
        return
    print_header("File Encryption (AES-256-GCM)")
    print(color("  [*] Encrypts any file using AES-256-GCM\n", C.DIM))
    mode = get_mode()
    if not mode:
        return
    if mode == "E":
        filepath = input(color("[»] File path to encrypt: ", C.CYAN)).strip()
        if not os.path.isfile(filepath):
            fail(f"File not found: {filepath}")
            return
        password = get_password(confirm=True)
        if not password:
            return
        try:
            out_path = file_encrypt(filepath, password)
        except OCryptError as exc:
            fail(str(exc))
            return
        note_ok(f"Encrypted → {out_path}")
        print(color("  [!] Original file is still there.", C.YELLOW))
        return
    filepath = input(color("[»] File path to decrypt (.ocrypt): ", C.CYAN)).strip()
    if not os.path.isfile(filepath):
        fail(f"File not found: {filepath}")
        return
    password = get_password()
    if not password:
        return
    try:
        out_path = file_decrypt(filepath, password)
    except OCryptError as exc:
        tone = C.RED + C.BOLD if "FAILED" in str(exc) else C.RED
        print(color(f"\n[✘] {exc}", tone))
        return
    note_ok(f"Decrypted → {out_path}")


def module_seal():
    if not require_lib("pycrypto"):
        return
    print_header("Seal — public key, any size")
    print(color("  [*] AES-256-GCM data key, wrapped with RSA-OAEP-SHA256\n", C.DIM))
    print(color("  [1] Seal text", C.WHITE))
    print(color("  [2] Open sealed text", C.WHITE))
    print(color("  [3] Seal a file", C.WHITE))
    print(color("  [4] Open a sealed file", C.WHITE))
    print(color("  [0] Back", C.RED))
    print()
    choice = input(color("[»] Select: ", C.YELLOW)).strip()
    if choice == "1":
        text = get_text()
        if not text:
            return
        path = input(color("[»] Public key file (.pem): ", C.CYAN)).strip()
        try:
            pem = read_pem(path)
            print(color(f"  Fingerprint {pem_fingerprint(pem)}", C.DIM))
            result = seal_text(text, pem)
        except OCryptError as exc:
            fail(str(exc))
            return
        print_result("Seal", "E", text, result, {"Wrap": "RSA-OAEP-SHA256"})
        export_result({"algo": "Seal", "mode": "encrypt", "input": text, "output": result}, "ocrypt_seal")
    elif choice == "2":
        blob = input(color("[»] Paste sealed text: ", C.CYAN)).strip()
        if not blob:
            return
        path = input(color("[»] Private key file (.pem): ", C.CYAN)).strip()
        try:
            plain = open_seal_text(blob, read_pem(path))
        except OCryptError as exc:
            tone = C.RED + C.BOLD if "FAILED" in str(exc) else C.RED
            print(color(f"\n[✘] {exc}", tone))
            return
        note_ok("Authentication verified — data is intact.")
        print_result("Seal", "D", blob[:40] + "...", plain)
        export_result({"algo": "Seal", "mode": "decrypt", "output": plain}, "ocrypt_seal")
    elif choice == "3":
        filepath = input(color("[»] File to seal: ", C.CYAN)).strip()
        if not os.path.isfile(filepath):
            fail(f"File not found: {filepath}")
            return
        path = input(color("[»] Public key file (.pem): ", C.CYAN)).strip()
        try:
            pem = read_pem(path)
            out_path = seal_file(filepath, pem)
        except OCryptError as exc:
            fail(str(exc))
            return
        note_ok(f"Sealed → {out_path}")
        print(color("  [!] Original file is still there.", C.YELLOW))
    elif choice == "4":
        filepath = input(color("[»] Sealed file (.ocrypt-seal): ", C.CYAN)).strip()
        if not os.path.isfile(filepath):
            fail(f"File not found: {filepath}")
            return
        path = input(color("[»] Private key file (.pem): ", C.CYAN)).strip()
        try:
            out_path = open_seal_file(filepath, read_pem(path))
        except OCryptError as exc:
            tone = C.RED + C.BOLD if "FAILED" in str(exc) else C.RED
            print(color(f"\n[✘] {exc}", tone))
            return
        note_ok(f"Opened → {out_path}")


MODULES = [
    ("AES-256-CBC", "Symmetric — Block cipher", module_aes_cbc),
    ("AES-256-GCM", "Symmetric — Authenticated encryption", module_aes_gcm),
    ("DES", "Legacy    — 56-bit (not recommended)", module_des),
    ("3DES", "Legacy    — 168-bit (not recommended)", module_3des),
    ("RSA", "Asymmetric— Short messages only", module_rsa),
    ("ChaCha20", "Symmetric — Stream cipher", module_chacha20),
    ("Fernet", "Symmetric — AES-128 + HMAC-SHA256", module_fernet),
    ("Key Generator", "Generate  — Keys and passwords", module_keygen),
    ("File Encrypt", "Files     — AES-256-GCM", module_file_encrypt),
    ("Seal", "Public key— Any size, no shared password", module_seal),
]
