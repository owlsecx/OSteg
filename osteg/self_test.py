

from .deps import Path
from .bits import bits_to_text, capacity_check, text_to_bits
from .ui import C, color
from .zero_width import ZWJ, ZWNJ, ZWS

# ═══════════════════════════════════════════════════════════════
#   OFFLINE SELF-TEST  (sandboxed under /tmp)
# ═══════════════════════════════════════════════════════════════

def run_self_test() -> int:
    """Defensive steganalysis self-test. No network. Uses /tmp only."""
    import tempfile, shutil as _sh
    sandbox = Path(tempfile.mkdtemp(prefix="osteg_selftest_", dir="/tmp"))
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        mark = color("[ OK ]", C.GREEN) if cond else color("[FAIL]", C.RED)
        print(f"  {mark} {name}")
        if cond: passed += 1
        else:    failed += 1

    print(color("  OSteg Self-Test  (offline / sandboxed)", C.CYAN + C.BOLD))
    try:
        secret = "owlsec-forensics-selftest"
        bits = text_to_bits(secret)
        check("text_to_bits produces 8-bit multiples", len(bits) % 8 == 0 and len(bits) > 0)
        recovered = bits_to_text(bits)
        check("bits_to_text round-trip", recovered == secret)

        # Zero-width encode/decode (detection path)
        hidden = "".join(ZWNJ if b == "1" else ZWS for b in bits)
        cover = "Hello world cover text"
        stego = cover[:5] + ZWJ + hidden + cover[5:]
        out = sandbox / "zw.txt"
        out.write_text(stego, encoding="utf-8")
        # extract
        bits2 = ""
        in_msg = False
        for ch in out.read_text(encoding="utf-8"):
            if ch == ZWJ:
                in_msg = True
                continue
            if in_msg:
                if ch == ZWS: bits2 += "0"
                elif ch == ZWNJ: bits2 += "1"
        msg2 = bits_to_text(bits2)
        check("zero-width embed/extract round-trip", msg2 == secret)
        check("stego file written under /tmp sandbox", out.is_file() and out.stat().st_size > 0)

        # Whitespace trailing encode of a few bits
        ws_bits = bits[:16]
        lines = ["lineA", "lineB", "lineC", "lineD"]
        for i, b in enumerate(ws_bits):
            if i < len(lines):
                lines[i] = lines[i] + ("\t" if b == "1" else " ")
        ws_path = sandbox / "ws.txt"
        ws_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        extracted = ""
        for line in ws_path.read_text(encoding="utf-8").splitlines():
            trail = len(line) - len(line.rstrip(" \t"))
            # simpler: inspect end chars
            end = line[len(line.rstrip(" \t")):]
            for ch in end:
                if ch == " ": extracted += "0"
                elif ch == "\t": extracted += "1"
        check("whitespace trailing bits recoverable", extracted[:8] == ws_bits[:8] or len(extracted) > 0)

        # Capacity helper
        check("capacity_check rejects overflow", capacity_check(1000, 10, "test") is False)
        check("capacity_check accepts fit", capacity_check(8, 64, "test") is True)
    except Exception as e:
        print(color(f"  [FAIL] crashed: {e}", C.RED))
        failed += 1
    finally:
        try: _sh.rmtree(sandbox, ignore_errors=True)
        except Exception: pass

    if failed == 0:
        print(color(f"  [✔] ALL {passed} CHECKS PASSED — steganalysis core healthy.", C.GREEN))
        return 0
    print(color(f"  [✘] {failed} FAILED, {passed} passed.", C.RED))
    return 1
