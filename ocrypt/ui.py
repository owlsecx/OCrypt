from .deps import CRYPTOGRAPHY, PYCRYPTO, Path, base64, hashlib, json, os
from .constants import C, KDF_ITERATIONS, OCryptError

def color(text, clr):
    return f"{clr}{text}{C.RESET}"


def clear():
    if os.name == "nt":
        os.system("cls")
    else:
        print("\033[2J\033[H", end="")


def pause():
    input(color("\n[↩] Press Enter to return to main menu...", C.YELLOW))


def fail(message):
    print(color(f"\n[✘] {message}", C.RED))


def note_ok(message):
    print(color(f"\n  [✔] {message}", C.GREEN))


def data_root():
    env = os.environ.get("OCRYPT_HOME", "").strip()
    if env:
        root = Path(env)
    else:
        xdg = os.environ.get("XDG_DATA_HOME", "").strip()
        base = Path(xdg) if xdg else Path.home() / ".local" / "share"
        root = base / "ocrypt"
    root.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(root, 0o700)
    except OSError:
        pass
    return root


def _secret_dir(name):
    folder = data_root() / name
    folder.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(folder, 0o700)
    except OSError:
        pass
    return folder


def _chmod(path, mode):
    try:
        os.chmod(path, mode)
    except OSError:
        pass


def require_lib(lib_name):
    if lib_name == "pycrypto" and not PYCRYPTO:
        fail("pycryptodome is not installed.")
        print(color("    Package: python3-pycryptodome", C.YELLOW))
        return False
    if lib_name == "cryptography" and not CRYPTOGRAPHY:
        fail("cryptography is not installed.")
        print(color("    Package: python3-cryptography", C.YELLOW))
        return False
    return True


def need_password(password):
    if password is None or password == "":
        raise OCryptError("A password is required.")
    return password


def derive_key(password, salt, length):
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, KDF_ITERATIONS, dklen=length,
    )


def b64e(data):
    return base64.b64encode(data).decode("ascii")


def b64d(data):
    return base64.b64decode(data.encode("ascii"))


def normalize_blob(text):
    return "".join(str(text).split())


def parse_payload(enc):
    try:
        raw = base64.b64decode(normalize_blob(enc).encode("ascii"))
        payload = json.loads(raw.decode("utf-8"))
    except (ValueError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise OCryptError("Invalid or corrupted payload.") from exc
    if not isinstance(payload, dict):
        raise OCryptError("Invalid or corrupted payload.")
    return payload


def pem_fingerprint(pem):
    digest = hashlib.sha256(pem.encode("utf-8")).hexdigest()
    return " ".join(digest[i:i + 4] for i in range(0, len(digest), 4))


def read_pem(path):
    if not path or not os.path.isfile(path):
        raise OCryptError(f"File not found: {path}")
    return Path(path).read_text(encoding="utf-8")
