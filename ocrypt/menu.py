from .banner import banner, show_help
from .constants import C
from .modules import MODULES
from .ui import clear, color, fail, pause

def main_menu():
    while True:
        clear()
        banner()
        for index, (name, desc, _) in enumerate(MODULES, 1):
            tone = C.ORANGE if "Legacy" in desc else C.GREEN
            print(f"  {color(f'[{index}]', tone)} {color(name.ljust(16), C.WHITE)} {color('─ ' + desc, C.DIM)}")
        print()
        print(color("  [H]", C.YELLOW) + color("  Help".ljust(16), C.WHITE) + color("─ Usage and security notes", C.DIM))
        print(color("  [0]", C.RED) + color("  Exit", C.WHITE))
        print()
        print(color("─" * 60, C.CYAN))
        try:
            choice = input(color("[»] Select algorithm: ", C.YELLOW)).strip().upper()
        except EOFError:
            print(color("\n[✔] Goodbye. — owlsec.org\n", C.GREEN))
            return
        if choice == "0":
            print(color("\n[✔] Goodbye. — owlsec.org\n", C.GREEN))
            return
        if choice == "H":
            clear()
            banner()
            show_help()
            pause()
            continue
        try:
            index = int(choice) - 1
        except ValueError:
            fail("Invalid option. Type H for help.")
            pause()
            continue
        if not 0 <= index < len(MODULES):
            fail("Invalid option.")
            pause()
            continue
        clear()
        MODULES[index][2]()
        pause()
