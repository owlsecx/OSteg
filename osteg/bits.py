

from .deps import List, Optional
from .ui import C, color

# ═══════════════════════════════════════════════════════════════
#   BIT HELPERS
# ═══════════════════════════════════════════════════════════════

DELIMITER     = "<<OSTEG_END>>"
DELIMITER_BITS = "".join(format(b, '08b') for b in DELIMITER.encode("utf-8"))

def text_to_bits(text: str) -> str:
    data = (text + DELIMITER).encode("utf-8")
    return "".join(format(byte, '08b') for byte in data)

def bits_to_text(bits: str) -> Optional[str]:
    """Extract text from a bit string, stopping at DELIMITER."""
    chars: List[str] = []
    delim_len = len(DELIMITER)
    for i in range(0, len(bits) - 7, 8):
        byte_bits = bits[i:i+8]
        if len(byte_bits) < 8:
            break
        try:
            chars.append(chr(int(byte_bits, 2)))
        except ValueError:
            break
        # Check delimiter at end of accumulated chars
        if len(chars) >= delim_len:
            if "".join(chars[-delim_len:]) == DELIMITER:
                return "".join(chars[:-delim_len])
    # No delimiter found — return whatever we have (might be partial)
    result = "".join(chars).strip("\x00")
    return result if result else None

def capacity_check(bits_needed: int, capacity_bits: int, label: str) -> bool:
    """Warn if message exceeds carrier capacity."""
    if bits_needed > capacity_bits:
        max_bytes = capacity_bits // 8
        print(color(
            f"  [✘] Message too large! "
            f"Need {bits_needed} bits, {label} holds {capacity_bits} bits (~{max_bytes} bytes).",
            C.RED
        ))
        return False
    used_pct = (bits_needed / capacity_bits) * 100
    print(color(f"  [*] Capacity: {bits_needed}/{capacity_bits} bits used ({used_pct:.1f}%)", C.DIM))
    return True
