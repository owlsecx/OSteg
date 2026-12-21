

from .deps import Image, PIL_AVAILABLE
from .bits import bits_to_text, capacity_check, text_to_bits
from .crypto import OSTEG_MAGIC, ask_decrypt, ask_encrypt
from .helpers import export_result, file_size_str, get_file, get_mode, get_stamp, get_text, print_header, print_success
from .logger import _log
from .ui import C, color

# ═══════════════════════════════════════════════════════════════
#   MODULE 1 — LSB IMAGE
# ═══════════════════════════════════════════════════════════════

def module_lsb_image():
    if not PIL_AVAILABLE:
        print(color("\n  [✘] Pillow not installed. Run: pip install Pillow", C.RED))
        return

    print_header("LSB Image Steganography")
    print(color("  [*] Hides message in least-significant bits of RGB pixels", C.DIM))
    print(color("  [*] Supports PNG and BMP (lossless formats only)\n", C.DIM))

    mode = get_mode()
    if not mode:
        return

    if mode == "H":
        img_path = get_file("Cover image path (PNG/BMP)")
        if not img_path:
            return
        message = get_text()
        if not message:
            return
        message = ask_encrypt(message)

        try:
            img    = Image.open(img_path).convert("RGB")
            pixels = list(img.getdata())
            bits   = text_to_bits(message)
            cap    = len(pixels) * 3

            if not capacity_check(len(bits), cap, "image"):
                return

            new_pixels = []
            bit_idx = 0
            for r, g, b in pixels:
                if bit_idx < len(bits): r = (r & ~1) | int(bits[bit_idx]); bit_idx += 1
                if bit_idx < len(bits): g = (g & ~1) | int(bits[bit_idx]); bit_idx += 1
                if bit_idx < len(bits): b = (b & ~1) | int(bits[bit_idx]); bit_idx += 1
                new_pixels.append((r, g, b))

            out_img = Image.new("RGB", img.size)
            out_img.putdata(new_pixels)
            out_path = f"osteg_lsb_{get_stamp()}.png"
            out_img.save(out_path, "PNG")

            details = {
                "Cover":     img_path,
                "Size":      f"{img.size[0]}x{img.size[1]}",
                "File size": file_size_str(out_path),
                "Bits used": f"{len(bits)} / {cap}",
                "Encrypted": "Yes (AES-256-GCM)" if message.startswith(OSTEG_MAGIC) else "No",
                "Output":    out_path,
            }
            print_success("LSB Image", "Hide", details)
            export_result({"module": "LSB-Image", "action": "hide",
                           "cover": img_path, "output": out_path,
                           "msg_len": len(message)}, "osteg_lsb")
            _log.steg(f"LSB hide: {img_path} → {out_path}")

        except Exception as e:
            print(color(f"\n  [✘] Failed: {e}", C.RED))
            _log.err(f"LSB hide failed: {e}")

    else:
        img_path = get_file("Steg image path (PNG/BMP)")
        if not img_path:
            return
        try:
            img    = Image.open(img_path).convert("RGB")
            pixels = list(img.getdata())
            bits   = "".join(str(ch & 1) for pixel in pixels for ch in pixel)

            message = bits_to_text(bits)
            if not message:
                print(color("\n  [✘] No hidden message found.", C.RED))
                return

            message = ask_decrypt(message)
            print_success("LSB Image", "Extract",
                          {"Source": img_path, "Size": f"{img.size[0]}x{img.size[1]}"},
                          message)
            export_result({"module": "LSB-Image", "action": "extract",
                           "source": img_path, "message": message}, "osteg_lsb")
            _log.steg(f"LSB extract: {img_path}")

        except Exception as e:
            print(color(f"\n  [✘] Failed: {e}", C.RED))
            _log.err(f"LSB extract failed: {e}")
