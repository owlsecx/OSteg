

from .deps import List
from .bits import bits_to_text, text_to_bits
from .crypto import OSTEG_MAGIC, ask_decrypt, ask_encrypt
from .helpers import export_result, get_file, get_mode, get_stamp, get_text, print_header, print_success
from .logger import _log
from .ui import C, color

# ═══════════════════════════════════════════════════════════════
#   MODULE 6 — WHITESPACE TEXT
# ═══════════════════════════════════════════════════════════════

def module_whitespace():
    print_header("Whitespace Text Steganography")
    print(color("  [*] Hides message in trailing spaces/tabs at line ends", C.DIM))
    print(color("  [*] Space = 0   Tab = 1\n", C.DIM))

    mode = get_mode()
    if not mode:
        return

    if mode == "H":
        print(color("  [»] Enter cover text (empty line to finish):", C.CYAN))
        lines: List[str] = []
        while True:
            try:
                line = input()
            except (EOFError, KeyboardInterrupt):
                break
            if line == "":
                break
            lines.append(line)

        if not lines:
            print(color("  [✘] No cover text entered.", C.RED))
            return

        message = get_text()
        if not message:
            return
        message = ask_encrypt(message)

        bits      = text_to_bits(message)
        bit_idx   = 0
        new_lines: List[str] = []

        for line in lines:
            if bit_idx >= len(bits):
                new_lines.append(line)
                continue
            suffix = ""
            for _ in range(8):
                if bit_idx < len(bits):
                    suffix += "\t" if bits[bit_idx] == "1" else " "
                    bit_idx += 1
            new_lines.append(line + suffix)

        # Add extra lines if bits remain
        while bit_idx < len(bits):
            suffix = ""
            for _ in range(8):
                if bit_idx < len(bits):
                    suffix += "\t" if bits[bit_idx] == "1" else " "
                    bit_idx += 1
            new_lines.append(suffix)

        result = "\n".join(new_lines)
        fname  = f"osteg_ws_{get_stamp()}.txt"
        with open(fname, "w", encoding="utf-8") as f:
            f.write(result)

        details = {
            "Lines used":  len(new_lines),
            "Total bits":  len(bits),
            "Encrypted":   "Yes (AES-256-GCM)" if message.startswith(OSTEG_MAGIC) else "No",
            "Output":      fname,
        }
        print_success("Whitespace Steg", "Hide", details)
        export_result({"module": "WS-Steg", "action": "hide",
                       "output_file": fname, "msg_len": len(message)}, "osteg_ws")
        _log.steg(f"WS hide → {fname}")

    else:
        fname = get_file("Steg text file path")
        if not fname:
            return

        try:
            with open(fname, "r", encoding="utf-8") as f:
                content = f.read()
        except OSError as e:
            print(color(f"  [✘] Cannot read file: {e}", C.RED))
            return

        bits = ""
        for line in content.split("\n"):
            stripped = line.rstrip(" \t")
            trailing = line[len(stripped):]
            for ch in trailing:
                bits += "1" if ch == "\t" else "0"

        if not bits:
            print(color("\n  [✘] No hidden whitespace found.", C.RED))
            return

        message = bits_to_text(bits)
        if not message:
            print(color("\n  [✘] Could not decode message.", C.RED))
            return

        message = ask_decrypt(message)
        print_success("Whitespace Steg", "Extract",
                      {"Source": fname, "Bits found": len(bits)},
                      message)
        export_result({"module": "WS-Steg", "action": "extract",
                       "source": fname, "message": message}, "osteg_ws")
        _log.steg(f"WS extract: {fname}")
