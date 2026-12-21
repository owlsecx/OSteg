

from .deps import PIL_AVAILABLE, PYCRYPTO, PYPDF_AVAILABLE, sys
from .audio_wav import module_audio_wav
from .exif import module_exif
from .help import banner, show_help
from .helpers import clear, pause, safe_input
from .lsb_image import module_lsb_image
from .pdf_metadata import module_pdf_metadata
from .png_alpha import module_png_alpha
from .ui import C, color
from .whitespace import module_whitespace
from .zero_width import module_zero_width

# ═══════════════════════════════════════════════════════════════
#   MAIN MENU
# ═══════════════════════════════════════════════════════════════

MODULES = [
    ("LSB Image Steg",    "Image    — Hide in PNG/BMP pixel LSBs",         module_lsb_image,  PIL_AVAILABLE),
    ("Audio WAV Steg",    "Audio    — Hide in WAV sample LSBs",             module_audio_wav,  True),
    ("PDF Metadata",      "Document — Hide in PDF metadata fields",         module_pdf_metadata, PYPDF_AVAILABLE),
    ("EXIF Image Hiding", "Image    — Hide in JPEG/PNG EXIF fields",        module_exif,       PIL_AVAILABLE),
    ("Zero-Width Text",   "Text     — Hide in invisible Unicode chars",     module_zero_width, True),
    ("Whitespace Steg",   "Text     — Hide in trailing spaces/tabs",        module_whitespace, True),
    ("PNG Alpha Channel", "Image    — Hide in PNG alpha channel LSBs",      module_png_alpha,  PIL_AVAILABLE),
]

def main_menu():
    while True:
        clear()
        banner()

        print(color("  ── Image & Media ─────────────────────────────────────", C.DIM))
        for i, (name, desc, _, avail) in enumerate(MODULES[:4], 1):
            # Show orange if dep missing, green if available
            avail_clr = C.GREEN if avail else C.ORANGE
            dep_note  = "" if avail else color(" [dep missing]", C.ORANGE + C.DIM)
            print(f"  {color(f'[{i}]', avail_clr)}  "
                  f"{color(name, C.WHITE):<24}"
                  f"{color('─ ' + desc, C.DIM)}"
                  f"{dep_note}")

        print()
        print(color("  ── Text Steganography ────────────────────────────────", C.DIM))
        for i, (name, desc, _, avail) in enumerate(MODULES[4:6], 5):
            print(f"  {color(f'[{i}]', C.GREEN)}  "
                  f"{color(name, C.WHITE):<24}"
                  f"{color('─ ' + desc, C.DIM)}")

        print()
        print(color("  ── Advanced ──────────────────────────────────────────", C.DIM))
        for i, (name, desc, _, avail) in enumerate(MODULES[6:], 7):
            avail_clr = C.GREEN if avail else C.ORANGE
            dep_note  = "" if avail else color(" [dep missing]", C.ORANGE + C.DIM)
            print(f"  {color(f'[{i}]', avail_clr)}  "
                  f"{color(name, C.WHITE):<24}"
                  f"{color('─ ' + desc, C.DIM)}"
                  f"{dep_note}")

        print()
        print(color("  [H]", C.YELLOW) + color("  Help", C.WHITE) +
              color("      ─ Usage & security notes", C.DIM))
        print(color("  [0]", C.RED)    + color("  Exit", C.WHITE))
        print()
        print(color("─" * 62, C.CYAN))
        enc_status = (color("[✔] AES-256-GCM Ready", C.GREEN) if PYCRYPTO
                      else color("[✘] Encryption N/A", C.RED + C.DIM))
        print(color("  ⚑ OwlSec OS Suite — owlsec.org  ", C.DIM + C.CYAN) + enc_status)
        print()

        try:
            choice = input(color("  [»] Select module: ", C.YELLOW)).strip().upper()
        except EOFError:
            print(color("\n\n  [✔] Goodbye! — owlsec.org\n", C.GREEN))
            sys.exit(0)

        if choice == "0":
            print(color("\n  [✔] Goodbye! — owlsec.org\n", C.GREEN))
            sys.exit(0)
        elif choice == "H":
            clear()
            banner()
            show_help()
            pause()
        else:
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(MODULES):
                    clear()
                    MODULES[idx][2]()   # call module function
                    pause()
                else:
                    print(color("  [✘] Invalid option.", C.RED))
                    pause()
            except ValueError:
                print(color("  [✘] Invalid option. Type H for help.", C.RED))
                pause()
