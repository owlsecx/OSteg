

from .bits import bits_to_text, text_to_bits
from .crypto import OSTEG_MAGIC, ask_decrypt, ask_encrypt
from .helpers import export_result, get_file, get_mode, get_stamp, get_text, print_header, print_success, safe_input
from .logger import _log
from .ui import C, color

# ═══════════════════════════════════════════════════════════════
#   MODULE 5 — ZERO-WIDTH TEXT
# ═══════════════════════════════════════════════════════════════

ZWS  = "\u200B"   # zero-width space      = bit 0
ZWNJ = "\u200C"   # zero-width non-joiner = bit 1
ZWJ  = "\u200D"   # zero-width joiner     = separator marker

def module_zero_width():
    print_header("Zero-Width Character Steganography")
    print(color("  [*] Hides message using invisible Unicode characters", C.DIM))
    print(color("  [*] U+200B = 0   U+200C = 1   U+200D = separator\n", C.DIM))

    mode = get_mode()
    if not mode:
        return

    if mode == "H":
        cover = safe_input(color("  [»] Cover text: ", C.CYAN))
        if not cover:
            print(color("  [✘] Cover text cannot be empty.", C.RED))
            return
        message = get_text()
        if not message:
            return
        message = ask_encrypt(message)

        bits   = text_to_bits(message)
        hidden = "".join(ZWNJ if b == "1" else ZWS for b in bits)

        # Embed after first word space, or append
        space_idx = cover.find(" ")
        if space_idx == -1:
            result = cover + ZWJ + hidden
        else:
            result = cover[:space_idx] + ZWJ + hidden + cover[space_idx:]

        fname = f"osteg_zw_{get_stamp()}.txt"
        with open(fname, "w", encoding="utf-8") as f:
            f.write(result)

        details = {
            "Cover length":  len(cover),
            "Hidden chars":  len(hidden),
            "Encrypted":     "Yes (AES-256-GCM)" if message.startswith(OSTEG_MAGIC) else "No",
            "Output":        fname,
        }
        print_success("Zero-Width Steg", "Hide", details)
        export_result({"module": "ZW-Steg", "action": "hide",
                       "output_file": fname, "msg_len": len(message)}, "osteg_zw")
        _log.steg(f"ZW hide → {fname}")

    else:
        print(color("\n  [F] From file   [P] Paste text", C.WHITE))
        src = safe_input(color("  [»] Source: ", C.YELLOW), "P").upper()
        text = ""
        if src == "F":
            path = get_file("File path")
            if not path:
                return
            try:
                with open(path, "r", encoding="utf-8") as f:
                    text = f.read()
            except OSError as e:
                print(color(f"  [✘] Cannot read file: {e}", C.RED))
                return
        else:
            text = safe_input(color("  [»] Paste text: ", C.CYAN))

        # Try with ZWJ separator first
        bits   = ""
        in_msg = False
        for ch in text:
            if ch == ZWJ:
                in_msg = True
                continue
            if in_msg:
                if ch == ZWS:    bits += "0"
                elif ch == ZWNJ: bits += "1"

        # Fallback: scan entire text for zero-width chars
        if not bits:
            for ch in text:
                if ch == ZWS:    bits += "0"
                elif ch == ZWNJ: bits += "1"

        if not bits:
            print(color("\n  [✘] No hidden zero-width characters found.", C.RED))
            return

        message = bits_to_text(bits)
        if not message:
            print(color("\n  [✘] Could not decode message.", C.RED))
            return

        message = ask_decrypt(message)
        print_success("Zero-Width Steg", "Extract",
                      {"Bits found": len(bits)}, message)
        export_result({"module": "ZW-Steg", "action": "extract",
                       "message": message}, "osteg_zw")
        _log.steg("ZW extract complete")
