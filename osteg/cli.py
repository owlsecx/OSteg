from __future__ import annotations

# cli.py — scriptable zero-width text steganography (stdlib only, no image/PDF
# dependencies). Hides a UTF-8 message inside innocuous cover text using
# zero-width characters, and extracts it back. A 32-bit length header makes the
# payload self-delimiting. Authorized testing only.

import argparse
import sys

ZW0 = "\u200b"  # zero-width space        → bit 0
ZW1 = "\u200c"  # zero-width non-joiner   → bit 1


def zw_encode(message: bytes) -> str:
    bits = f"{len(message):032b}" + "".join(f"{b:08b}" for b in message)
    return "".join(ZW1 if c == "1" else ZW0 for c in bits)


def zw_decode(stego: str) -> bytes:
    stream = [c for c in stego if c in (ZW0, ZW1)]
    bits = "".join("1" if c == ZW1 else "0" for c in stream)
    if len(bits) < 32:
        return b""
    n = int(bits[:32], 2)
    body = bits[32:32 + n * 8]
    out = bytearray()
    for i in range(0, len(body) - 7, 8):
        out.append(int(body[i:i + 8], 2))
    return bytes(out)


def _read(text, path, binary=False):
    if path:
        with open(path, "rb" if binary else "r", encoding=None if binary else "utf-8") as f:
            return f.read()
    return text


def run_cli(argv) -> int:
    p = argparse.ArgumentParser(
        prog="OSteg",
        description="OSteg — zero-width text steganography (scriptable, stdlib only)")
    p.add_argument("--zw-hide", action="store_true", help="Hide a message in cover text")
    p.add_argument("--zw-reveal", action="store_true", help="Reveal a hidden message")
    p.add_argument("--cover", help="Cover text (visible carrier)")
    p.add_argument("--cover-file", help="Read cover text from a file")
    p.add_argument("--message", help="Secret message to hide")
    p.add_argument("--message-file", help="Read the secret message from a file")
    p.add_argument("--text", help="Stego text to reveal from")
    p.add_argument("--in", dest="src", help="Read stego text from a file")
    p.add_argument("--out", help="Write output to a file instead of stdout")
    args = p.parse_args(argv)

    if args.zw_hide:
        cover = _read(args.cover, args.cover_file)
        msg = _read(args.message, args.message_file)
        if cover is None or msg is None:
            print("[\u2718] --zw-hide needs --cover/--cover-file and --message/--message-file",
                  file=sys.stderr)
            return 2
        payload = zw_encode(msg.encode("utf-8"))
        # tuck the zero-width run just before the final character of the cover
        stego = (cover[:-1] + payload + cover[-1]) if cover else payload
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                f.write(stego)
            print(f"hid {len(msg.encode('utf-8'))} byte(s) \u2192 {args.out}")
        else:
            sys.stdout.write(stego)
            if sys.stdout.isatty():
                sys.stdout.write("\n")
        return 0

    if args.zw_reveal:
        stego = _read(args.text, args.src)
        if stego is None:
            print("[\u2718] --zw-reveal needs --text or --in FILE", file=sys.stderr)
            return 2
        data = zw_decode(stego)
        if not data:
            print("[\u2718] no hidden zero-width message found", file=sys.stderr)
            return 1
        if args.out:
            with open(args.out, "wb") as f:
                f.write(data)
            print(f"recovered {len(data)} byte(s) \u2192 {args.out}")
        else:
            sys.stdout.write(data.decode("utf-8", errors="replace"))
            if sys.stdout.isatty():
                sys.stdout.write("\n")
        return 0

    print("[\u2718] choose --zw-hide or --zw-reveal", file=sys.stderr)
    return 2
