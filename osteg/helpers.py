

from .deps import Dict, Optional, base64, datetime, getpass, json, os, textwrap
from .logger import _log
from .ui import C, color

# ═══════════════════════════════════════════════════════════════
#   HELPERS
# ═══════════════════════════════════════════════════════════════

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def pause():
    try:
        input(color("\n  [↩] Press Enter to return to main menu...", C.YELLOW))
    except (KeyboardInterrupt, EOFError):
        pass

def print_header(title: str):
    print()
    print(color("─" * 62, C.CYAN))
    print(color(f"  {title}", C.BOLD + C.CYAN))
    print(color("─" * 62, C.CYAN))

def get_stamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def safe_input(prompt: str, default: str = "") -> str:
    try:
        val = input(prompt).strip()
        return val if val else default
    except (EOFError, KeyboardInterrupt):
        print()
        return default

def safe_pass(prompt: str) -> str:
    """Secure password input (hidden)."""
    try:
        return getpass.getpass(prompt)
    except (EOFError, KeyboardInterrupt):
        print()
        return ""

def get_mode() -> Optional[str]:
    print(color("\n  [H] Hide message   [E] Extract message", C.WHITE))
    m = safe_input(color("  [»] Mode: ", C.YELLOW)).upper()
    if m in ("H", "E"):
        return m
    print(color("  [✘] Invalid mode. Choose H or E.", C.RED))
    return None

def get_text(prompt: str = "Secret message") -> Optional[str]:
    t = safe_input(color(f"  [»] {prompt}: ", C.CYAN))
    return t if t else None

def get_file(prompt: str, must_exist: bool = True) -> Optional[str]:
    path = safe_input(color(f"  [»] {prompt}: ", C.CYAN)).strip('"').strip("'")
    if must_exist and not os.path.isfile(path):
        print(color(f"  [✘] File not found: {path}", C.RED))
        return None
    return path if path else None

def b64e(data: bytes) -> str:
    return base64.b64encode(data).decode()

def b64d(s: str) -> bytes:
    return base64.b64decode(s.encode())

def file_size_str(path: str) -> str:
    try:
        sz = os.path.getsize(path)
        if sz < 1024:       return f"{sz} B"
        if sz < 1024**2:    return f"{sz/1024:.1f} KB"
        return f"{sz/1024**2:.2f} MB"
    except OSError:
        return "?"

def print_success(module: str, action: str, details: Dict, output: Optional[str] = None):
    print()
    print(color("─" * 62, C.CYAN))
    print(f"  {color('Module :', C.CYAN)} {color(module, C.WHITE)}")
    print(f"  {color('Action :', C.CYAN)} {color(action, C.WHITE)}")
    for k, v in details.items():
        print(f"  {color(str(k)+' :', C.CYAN)} {color(str(v), C.DIM)}")
    if output:
        print(f"  {color('Result :', C.CYAN)}")
        # Wrap long messages
        for line in textwrap.wrap(str(output), width=58):
            print(color(f"    {line}", C.GREEN + C.BOLD))
    print(color("─" * 62, C.CYAN))

def export_result(data: Dict, prefix: str = "osteg"):
    print()
    choice = safe_input(
        color("  [?] Export? [J]SON / [T]XT / [L]og / [N]o: ", C.YELLOW), "N"
    ).upper()
    stamp = get_stamp()
    try:
        if choice == "J":
            fname = f"{prefix}_{stamp}.json"
            with open(fname, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(color(f"  [✔] JSON saved: {fname}", C.GREEN))
            _log.info(f"JSON export: {fname}")
        elif choice == "T":
            fname = f"{prefix}_{stamp}.txt"
            with open(fname, "w", encoding="utf-8") as f:
                for k, v in data.items():
                    f.write(f"{k}: {v}\n")
            print(color(f"  [✔] TXT saved: {fname}", C.GREEN))
            _log.info(f"TXT export: {fname}")
        elif choice == "L":
            _log.steg(json.dumps(data, ensure_ascii=False))
            print(color("  [✔] Logged to osteg_log.txt", C.GREEN))
    except OSError as e:
        print(color(f"  [✘] Export failed: {e}", C.RED))
