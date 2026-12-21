from .deps import CRYPTOGRAPHY, PYCRYPTO, datetime, getpass, json, secrets
from .constants import C, DEVELOPER, VERSION, WEBSITE
from .ui import _chmod, _secret_dir, color, data_root, fail, note_ok

def banner():
    print(color(r"""
   ██████╗  ██████╗██████╗ ██╗   ██╗██████╗ ████████╗
  ██╔═══██╗██╔════╝██╔══██╗╚██╗ ██╔╝██╔══██╗╚══██╔══╝
  ██║   ██║██║     ██████╔╝ ╚████╔╝ ██████╔╝   ██║
  ██║   ██║██║     ██╔══██╗  ╚██╔╝  ██╔═══╝    ██║
  ╚██████╔╝╚██████╗██║  ██║   ██║   ██║        ██║
   ╚═════╝  ╚═════╝╚═╝  ╚═╝   ╚═╝   ╚═╝        ╚═╝
""", C.CYAN))
    print(color(f"         Modern Encryption Tool  {VERSION}", C.MAGENTA))
    print(color("   AES | DES | 3DES | RSA | ChaCha20 | Fernet | Seal", C.WHITE))
    print()
    print(color("  Author  : ", C.DIM + C.WHITE) + color(DEVELOPER, C.CYAN) +
          color("   |   Website : ", C.DIM + C.WHITE) + color(WEBSITE, C.CYAN))
    print()
    pycrypto_str = color("[✔] pycryptodome", C.GREEN) if PYCRYPTO else color("[✘] pycryptodome", C.RED)
    crypto_str = color("[✔] cryptography", C.GREEN) if CRYPTOGRAPHY else color("[✘] cryptography", C.RED)
    print(f"  {pycrypto_str}   {crypto_str}")
    if not PYCRYPTO or not CRYPTOGRAPHY:
        print(color("  → python3-pycryptodome and python3-cryptography", C.YELLOW))
    print(color("─" * 60, C.CYAN))
    print()


def show_help():
    print()
    print(color("╔" + "═" * 58 + "╗", C.CYAN))
    title = "             OCrypt — Help & Usage"
    print(color("║", C.CYAN) + color(title.ljust(58), C.BOLD + C.WHITE) + color("║", C.CYAN))
    print(color("╠" + "═" * 58 + "╣", C.CYAN))
    sections = [
        ("DESCRIPTION", [
            "Modern symmetric and asymmetric encryption.",
            "AES-256-GCM is the recommended password mode.",
        ]),
        ("ALGORITHMS", [
            "[1] AES-256-CBC   password, PKCS7",
            "[2] AES-256-GCM   password, detects tampering",
            "[3] DES           legacy, 56-bit, avoid",
            "[4] 3DES          legacy, avoid for new data",
            "[5] RSA           key pair, short messages",
            "[6] ChaCha20      stream cipher, no auth tag",
            "[7] Fernet        AES-128-CBC plus HMAC",
            "[8] Key Generator keys and passwords",
            "[9] File Encrypt  AES-256-GCM, any file",
            "[10] Seal         RSA public key + AES-GCM",
        ]),
        ("SEAL", [
            "A random AES-256 key encrypts the data.",
            "RSA-OAEP-SHA256 wraps that key.",
            "Use this when the message is too long for RSA.",
            "The private key opens it. No shared password.",
        ]),
        ("KEY DERIVATION", [
            "Password modes use PBKDF2-SHA256,",
            "200,000 iterations, and a random salt.",
        ]),
        ("FILES", [
            "Keys and exports: ~/.local/share/ocrypt/",
            "Override the folder with OCRYPT_HOME.",
            "Private keys are saved mode 0600.",
            "Ciphertext files stay next to the original.",
        ]),
        ("SECURITY NOTES", [
            "Prefer AES-256-GCM, Fernet, or Seal.",
            "DES and 3DES are legacy.",
            "RSA keys should be 2048 bits or more.",
            "ChaCha20 here does not detect tampering.",
            "Passwords are hidden while you type.",
        ]),
        ("DISCLAIMER", [
            "For educational and authorized use only.",
        ]),
    ]
    for title, lines in sections:
        header_line = f"  ┌─ {title}"
        padding = 58 - len(header_line)
        print(color("║", C.CYAN) + color(header_line, C.YELLOW) + " " * max(padding, 0) + color("║", C.CYAN))
        for line in lines:
            padded = f"  │  {line}"
            pad_sp = 58 - len(padded)
            print(color("║", C.CYAN) + color(padded, C.WHITE) + " " * max(pad_sp, 0) + color("║", C.CYAN))
        print(color("║", C.CYAN) + " " * 58 + color("║", C.CYAN))
    print(color("╚" + "═" * 58 + "╝", C.CYAN))
    print()


def print_header(title):
    print()
    print(color("─" * 60, C.CYAN))
    print(color(f"  {title}", C.BOLD + C.CYAN))
    print(color("─" * 60, C.CYAN))


def get_stamp():
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def get_mode():
    print(color("\n  [E] Encrypt   [D] Decrypt", C.WHITE))
    mode = input(color("[»] Mode: ", C.YELLOW)).strip().upper()
    return mode if mode in ("E", "D") else None


def get_text():
    text = input(color("[»] Enter text: ", C.CYAN)).strip()
    return text if text else None


def get_password(confirm=False):
    try:
        password = getpass(color("[»] Password: ", C.YELLOW))
    except Exception:
        password = input(color("[»] Password: ", C.YELLOW))
    if password == "":
        return None
    if confirm:
        try:
            again = getpass(color("[»] Confirm password: ", C.YELLOW))
        except Exception:
            again = input(color("[»] Confirm password: ", C.YELLOW))
        if password != again:
            fail("Passwords do not match.")
            return None
    return password


def print_result(algo, mode, original, result, extra_fields=None):
    print()
    print(color("─" * 60, C.CYAN))
    print(f"  {color('Algorithm :', C.CYAN)} {color(algo, C.WHITE)}")
    print(f"  {color('Mode      :', C.CYAN)} {color('Encrypt' if mode == 'E' else 'Decrypt', C.WHITE)}")
    if extra_fields:
        for key, value in extra_fields.items():
            print(f"  {color(key + ' :', C.CYAN)} {color(str(value), C.DIM)}")
    shown = original[:80] + ("..." if len(original) > 80 else "")
    print(f"  {color('Input     :', C.CYAN)} {color(shown, C.YELLOW)}")
    print(f"  {color('Output    :', C.CYAN)}")
    print(color(f"\n  {result}\n", C.GREEN + C.BOLD))
    print(color("─" * 60, C.CYAN))


def write_export(data, kind, prefix):
    stamp = get_stamp() + "_" + secrets.token_hex(2)
    if kind == "log":
        path = data_root() / "ocrypt_log.txt"
        with path.open("a", encoding="utf-8") as handle:
            handle.write(datetime.now().strftime("[%Y-%m-%d %H:%M:%S]") + "\n")
            for key, value in data.items():
                handle.write(f"{key}: {value}\n")
            handle.write("─" * 60 + "\n\n")
    else:
        folder = _secret_dir("exports")
        suffix = "json" if kind == "json" else "txt"
        path = folder / f"{prefix}_{stamp}.{suffix}"
        if kind == "json":
            path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        else:
            lines = [f"{key}: {value}" for key, value in data.items()]
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    _chmod(path, 0o600)
    return str(path)


def export_result(data, prefix):
    print()
    choice = input(color("[?] Export? [J]SON / [T]XT / [L]og / [N]o: ", C.YELLOW)).strip().upper()
    kind = {"J": "json", "T": "txt", "L": "log"}.get(choice)
    if not kind:
        return None
    try:
        path = write_export(data, kind, prefix)
    except OSError as exc:
        fail(f"Could not save file: {exc}")
        return None
    note_ok(f"Saved: {path}")
    return path
