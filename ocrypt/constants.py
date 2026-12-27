PROJECT_NAME = "OCrypt"
VERSION = "2.0.0"
DEVELOPER = "khaled.s.haddad"
WEBSITE = "owlsec.org"
YEAR = "2026"
KDF_ITERATIONS = 200_000


class C:
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    BOLD = "\033[1m"
    RESET = "\033[0m"
    MAGENTA = "\033[95m"
    DIM = "\033[2m"
    ORANGE = "\033[38;5;214m"


class OCryptError(Exception):
    pass
