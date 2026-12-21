

from .deps import Dict, Image, PIL_AVAILABLE, piexif
from .crypto import OSTEG_MAGIC, ask_decrypt, ask_encrypt
from .helpers import export_result, get_file, get_mode, get_stamp, get_text, print_header, print_success
from .logger import _log
from .ui import C, color

# ═══════════════════════════════════════════════════════════════
#   MODULE 4 — EXIF HIDING
# ═══════════════════════════════════════════════════════════════

def module_exif():
    print_header("EXIF Image Steganography")
    print(color("  [*] Hides message in JPEG/PNG EXIF metadata fields", C.DIM))
    print(color("  [*] UserComment + ImageDescription fields\n", C.DIM))

    if not PIL_AVAILABLE:
        print(color("\n  [✘] Pillow + piexif not installed.", C.RED))
        print(color("      Run: pip install Pillow piexif", C.YELLOW))
        return

    mode = get_mode()
    if not mode:
        return

    if mode == "H":
        img_path = get_file("Cover image path (JPEG/PNG)")
        if not img_path:
            return
        message = get_text()
        if not message:
            return
        message = ask_encrypt(message)

        try:
            img      = Image.open(img_path)
            exif_dict: Dict = {"0th": {}, "Exif": {}, "GPS": {}, "1st": {}}

            # Preserve existing EXIF
            try:
                raw_exif = img.info.get("exif", b"")
                if raw_exif:
                    exif_dict = piexif.load(raw_exif)
            except Exception:
                pass

            msg_bytes = message.encode("utf-8")
            # UserComment: prefixed with ASCII\x00\x00\x00
            exif_dict["Exif"][piexif.ExifIFD.UserComment]      = b"ASCII\x00\x00\x00" + msg_bytes
            # ImageDescription (first 500 chars)
            exif_dict["0th"][piexif.ImageIFD.ImageDescription] = msg_bytes[:500]

            exif_bytes = piexif.dump(exif_dict)
            out_path   = f"osteg_exif_{get_stamp()}.jpg"
            img.save(out_path, exif=exif_bytes)

            details = {
                "Cover":       img_path,
                "Mode":        img.mode,
                "Fields":      "UserComment + ImageDescription",
                "Msg length":  len(message),
                "Encrypted":   "Yes (AES-256-GCM)" if message.startswith(OSTEG_MAGIC) else "No",
                "Output":      out_path,
            }
            print_success("EXIF Steg", "Hide", details)
            export_result({"module": "EXIF-Steg", "action": "hide",
                           "cover": img_path, "output": out_path}, "osteg_exif")
            _log.steg(f"EXIF hide: {img_path} → {out_path}")

        except Exception as e:
            print(color(f"\n  [✘] Failed: {e}", C.RED))
            _log.err(f"EXIF hide failed: {e}")

    else:
        img_path = get_file("Steg image path")
        if not img_path:
            return
        try:
            img      = Image.open(img_path)
            raw_exif = img.info.get("exif", b"")
            if not raw_exif:
                print(color("\n  [✘] No EXIF data found in image.", C.RED))
                return

            exif_dict = piexif.load(raw_exif)
            comment   = exif_dict.get("Exif", {}).get(piexif.ExifIFD.UserComment, b"")
            if isinstance(comment, bytes) and comment.startswith(b"ASCII\x00\x00\x00"):
                comment = comment[8:]
            message = (comment.decode("utf-8", errors="replace") if isinstance(comment, bytes)
                       else str(comment)).strip()

            if not message:
                desc    = exif_dict.get("0th", {}).get(piexif.ImageIFD.ImageDescription, b"")
                message = (desc.decode("utf-8", errors="replace")
                           if isinstance(desc, bytes) else str(desc)).strip()

            if not message:
                print(color("\n  [✘] No hidden message found in EXIF.", C.RED))
                return

            message = ask_decrypt(message)
            print_success("EXIF Steg", "Extract",
                          {"Source": img_path, "Field": "UserComment"},
                          message)
            export_result({"module": "EXIF-Steg", "action": "extract",
                           "source": img_path, "message": message}, "osteg_exif")
            _log.steg(f"EXIF extract: {img_path}")

        except Exception as e:
            print(color(f"\n  [✘] Failed: {e}", C.RED))
            _log.err(f"EXIF extract failed: {e}")
