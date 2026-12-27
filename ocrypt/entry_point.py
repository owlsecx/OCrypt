from .deps import argparse, sys
from .ciphers import open_seal_file, open_seal_text, rsa_keypair, seal_file, seal_text
from .constants import C, OCryptError, PROJECT_NAME, VERSION
from .menu import main_menu
from .ui import color, read_pem

def _read_text_arg(args):
    if args.text is None:
        raise OCryptError("Pass --text.")
    return args.text


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="OCrypt",
        description=f"{PROJECT_NAME} {VERSION} — modern encryption and public-key seal",
    )
    parser.add_argument("--version", action="version", version=f"{PROJECT_NAME} {VERSION}")
    parser.add_argument("--seal-text", action="store_true", help="Seal text to an RSA public key")
    parser.add_argument("--open-text", action="store_true", help="Open sealed text with an RSA private key")
    parser.add_argument("--seal-file", action="store_true", help="Seal a file to an RSA public key")
    parser.add_argument("--open-file", action="store_true", help="Open a sealed file")
    parser.add_argument("--gen-rsa", action="store_true", help="Generate an RSA keypair (writes PEM files)")
    parser.add_argument("--bits", type=int, default=2048, help="RSA key size for --gen-rsa: 2048|3072|4096")
    parser.add_argument("--public", metavar="PEM", help="RSA public key")
    parser.add_argument("--private", metavar="PEM", help="RSA private key")
    parser.add_argument("--text", help="Plain text, or a sealed blob")
    parser.add_argument("--in", dest="src", help="Input file")
    parser.add_argument("--out", dest="dst", help="Output file")
    args = parser.parse_args(argv)
    if args.gen_rsa:
        try:
            info = rsa_keypair(args.bits, args.dst or "ocrypt_rsa")
        except OCryptError as exc:
            print(str(exc), file=sys.stderr)
            return 1
        print(f"RSA-{info['bits']} keypair generated:")
        print(f"  public : {info['public_path']}")
        print(f"  private: {info['private_path']}")
        return 0
    actions = [args.seal_text, args.open_text, args.seal_file, args.open_file]
    if not any(actions):
        main_menu()
        return 0
    if sum(bool(item) for item in actions) != 1:
        print("Choose only one seal action.", file=sys.stderr)
        return 1
    try:
        if args.seal_text:
            if not args.public:
                raise OCryptError("Pass --public.")
            print(seal_text(_read_text_arg(args), read_pem(args.public)))
        elif args.open_text:
            if not args.private:
                raise OCryptError("Pass --private.")
            print(open_seal_text(_read_text_arg(args), read_pem(args.private)))
        elif args.seal_file:
            if not args.public or not args.src:
                raise OCryptError("Pass --public and --in.")
            print(seal_file(args.src, read_pem(args.public), args.dst))
        else:
            if not args.private or not args.src:
                raise OCryptError("Pass --private and --in.")
            print(open_seal_file(args.src, read_pem(args.private), args.dst))
    except OCryptError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except OSError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


def main_guard():
    try:
        sys.exit(main())
    except EOFError:
        print(color("\n\n[✔] Goodbye. — owlsec.org\n", C.GREEN))
        sys.exit(0)
    except KeyboardInterrupt:
        print(color("\n\n[!] Interrupted. Exiting.\n", C.YELLOW))
        sys.exit(0)
