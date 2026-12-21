

from .deps import Image, PIL_AVAILABLE
from .bits import bits_to_text, capacity_check, text_to_bits
from .crypto import OSTEG_MAGIC, ask_decrypt, ask_encrypt
from .helpers import export_result, get_file, get_mode, get_stamp, get_text, print_header, print_success
from .logger import _log
from .ui import C, color

# ═══════════════════════════════════════════════════════════════
#   MODULE 7 — PNG ALPHA CHANNEL
# ═══════════════════════════════════════════════════════════════

def module_png_alpha():
    print_header("PNG Alpha Channel Steganography")
    print(color("  [*] Hides message in the LSB of the alpha channel", C.DIM))
    print(color("  [*] Requires PNG with alpha (RGBA). JPEG not supported.\n", C.DIM))

    if not PIL_AVAILABLE:
        print(color("\n  [✘] Pillow not installed. Run: pip install Pillow", C.RED))
        return

    mode = get_mode()
    if not mode:
        return

    if mode == "H":
        img_path = get_file("Cover PNG image path")
        if not img_path:
            return
        message = get_text()
        if not message:
            return
        message = ask_encrypt(message)

        try:
            img = Image.open(img_path).convert("RGBA")
            r_ch, g_ch, b_ch, a_ch = img.split()
            alpha_pixels = list(a_ch.getdata())
            bits = text_to_bits(message)
            cap  = len(alpha_pixels)

            if not capacity_check(len(bits), cap, "alpha channel"):
                return

            new_alpha = list(alpha_pixels)
            for i, bit in enumerate(bits):
                new_alpha[i] = (new_alpha[i] & ~1) | int(bit)

            a_new = Image.new("L", img.size)
            a_new.putdata(new_alpha)
            out_img = Image.merge("RGBA", (r_ch, g_ch, b_ch, a_new))

            out_path = f"osteg_alpha_{get_stamp()}.png"
            out_img.save(out_path, "PNG")

            details = {
                "Cover":      img_path,
                "Size":       f"{img.size[0]}x{img.size[1]}",
                "Bits used":  f"{len(bits)} / {cap}",
                "Encrypted":  "Yes (AES-256-GCM)" if message.startswith(OSTEG_MAGIC) else "No",
                "Output":     out_path,
            }
            print_success("PNG Alpha", "Hide", details)
            export_result({"module": "Alpha-Steg", "action": "hide",
                           "cover": img_path, "output": out_path}, "osteg_alpha")
            _log.steg(f"Alpha hide: {img_path} → {out_path}")

        except Exception as e:
            print(color(f"\n  [✘] Failed: {e}", C.RED))
            _log.err(f"Alpha hide failed: {e}")

    else:
        img_path = get_file("Steg PNG image path")
        if not img_path:
            return
        try:
            img = Image.open(img_path).convert("RGBA")
            _, _, _, a_ch = img.split()
            alpha_pixels  = list(a_ch.getdata())
            bits = "".join(str(px & 1) for px in alpha_pixels)

            message = bits_to_text(bits)
            if not message:
                print(color("\n  [✘] No hidden message found in alpha channel.", C.RED))
                return

            message = ask_decrypt(message)
            print_success("PNG Alpha", "Extract",
                          {"Source": img_path, "Size": f"{img.size[0]}x{img.size[1]}"},
                          message)
            export_result({"module": "Alpha-Steg", "action": "extract",
                           "source": img_path, "message": message}, "osteg_alpha")
            _log.steg(f"Alpha extract: {img_path}")

        except Exception as e:
            print(color(f"\n  [✘] Failed: {e}", C.RED))
            _log.err(f"Alpha extract failed: {e}")
