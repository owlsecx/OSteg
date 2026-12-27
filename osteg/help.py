

from .deps import NUMPY_AVAILABLE, PIL_AVAILABLE, PYCRYPTO, PYPDF_AVAILABLE
from .ui import C, color

# ═══════════════════════════════════════════════════════════════
#   BANNER & HELP
# ═══════════════════════════════════════════════════════════════

VERSION = "2.0.0"

def banner():
    print(color(r"""
   ██████╗ ███████╗████████╗███████╗ ██████╗
  ██╔═══██╗██╔════╝╚══██╔══╝██╔════╝██╔════╝
  ██║   ██║███████╗   ██║   █████╗  ██║  ███╗
  ██║   ██║╚════██║   ██║   ██╔══╝  ██║   ██║
  ╚██████╔╝███████║   ██║   ███████╗╚██████╔╝
   ╚═════╝ ╚══════╝   ╚═╝   ╚══════╝ ╚═════╝
""", C.CYAN))
    print(color(f"            Steganography Suite  v{VERSION}", C.MAGENTA))
    print(color("  LSB Image | WAV Audio | PDF | EXIF | Zero-Width", C.WHITE))
    print(color("    Whitespace | PNG-Alpha | Hide + AES-256-GCM", C.WHITE))
    print()
    print(color("  Author  : ", C.DIM + C.WHITE) + color("khaled.s.haddad", C.CYAN) +
          color("   |   Website : ", C.DIM + C.WHITE) + color("owlsec.org", C.CYAN))
    print()

    def dep(flag: bool, name: str) -> str:
        return color(f"[✔] {name}", C.GREEN) if flag else color(f"[✘] {name}", C.RED + C.DIM)

    print(f"  {dep(PIL_AVAILABLE,'Pillow+piexif')}  "
          f"{dep(PYPDF_AVAILABLE,'pypdf')}  "
          f"{dep(PYCRYPTO,'pycryptodome')}  "
          f"{dep(NUMPY_AVAILABLE,'numpy')}")
    missing = []
    if not PIL_AVAILABLE:    missing.append("Pillow piexif")
    if not PYPDF_AVAILABLE:  missing.append("pypdf")
    if not PYCRYPTO:         missing.append("pycryptodome")
    if not NUMPY_AVAILABLE:  missing.append("numpy")
    if missing:
        print(color(f"  → pip install {' '.join(missing)}", C.YELLOW + C.DIM))
    print(color("─" * 62, C.CYAN))
    print()


def show_help():
    print()
    print(color("╔" + "═" * 60 + "╗", C.CYAN))
    print(color("║", C.CYAN) +
          color("              OSteg — Help & Usage                    ", C.BOLD + C.WHITE) +
          color("║", C.CYAN))
    print(color("╠" + "═" * 60 + "╣", C.CYAN))
    sections = [
        ("DESCRIPTION", [
            "OSteg hides secret messages inside media files",
            "and text using various steganography techniques.",
            "Supports optional AES-256-GCM encryption.",
        ]),
        ("MODULES", [
            "[1] LSB Image     — Hide in PNG/BMP pixel LSBs",
            "[2] Audio WAV     — Hide in WAV audio sample LSBs",
            "[3] PDF Metadata  — Hide in PDF document metadata",
            "[4] EXIF Hiding   — Hide in JPEG/PNG EXIF fields",
            "[5] Zero-Width    — Hide in invisible Unicode chars",
            "[6] Whitespace    — Hide in trailing spaces/tabs",
            "[7] PNG Alpha     — Hide in alpha channel of PNG",
        ]),
        ("ENCRYPTION", [
            "All modules support Hide+Encrypt mode.",
            "Uses AES-256-GCM with PBKDF2-SHA256 (200k rounds).",
            "GCM provides authenticated encryption (tamper-proof).",
            "Wrong password = decryption fails safely.",
        ]),
        ("CAPACITY GUIDE", [
            "LSB Image:  ~1 bit/channel, ~3 bits/pixel",
            "WAV Audio:  ~1 bit/sample",
            "PDF/EXIF:   Limited by field length",
            "Zero-Width: Unlimited (invisible in most apps)",
            "Whitespace: ~8 bits per text line",
            "PNG Alpha:  1 bit per pixel (alpha channel)",
        ]),
        ("REQUIREMENTS", [
            "pip install Pillow piexif pypdf pycryptodome numpy",
        ]),
        ("SECURITY NOTES", [
            "LSB steg is detectable by steganalysis tools.",
            "Always encrypt before hiding for real security.",
            "PDF/EXIF metadata is easily readable — encrypt!",
            "Zero-Width is invisible but detectable by tools.",
            "GCM mode: provides integrity + confidentiality.",
        ]),
        ("COMPANION TOOLS", [
            "OCrypt   — Modern encryption (owlsec.org)",
            "OClassic — Classical ciphers (owlsec.org)",
            "OSQL     — SQL injection scanner (owlsec.org)",
        ]),
        ("DISCLAIMER", [
            "OSteg is for educational and authorized use only.",
            "Do not use to hide illegal or unauthorized data.",
        ]),
    ]
    for title, lines in sections:
        header_line = f"  ┌─ {title}"
        padding = 60 - len(header_line)
        print(color("║", C.CYAN) +
              color(header_line, C.YELLOW) +
              " " * max(padding, 0) +
              color("║", C.CYAN))
        for line in lines:
            padded = f"  │  {line}"
            pad_w  = 60 - len(padded)
            print(color("║", C.CYAN) +
                  color(padded, C.WHITE) +
                  " " * max(pad_w, 0) +
                  color("║", C.CYAN))
        print(color("║", C.CYAN) + " " * 60 + color("║", C.CYAN))
    print(color("╚" + "═" * 60 + "╝", C.CYAN))
    print()
