from .deps import signal, sys
from .help import banner, show_help
from .logger import _log
from .menu import main_menu
from .self_test import run_self_test
from .ui import C, color

# ═══════════════════════════════════════════════════════════════
#   ENTRY POINT
# ═══════════════════════════════════════════════════════════════

def _sigint_handler(sig, frame):
    print(color("\n\n  [✔] OSteg interrupted. — owlsec.org\n", C.YELLOW))
    sys.exit(0)

def main_guard():
    signal.signal(signal.SIGINT, _sigint_handler)
    try:
        if len(sys.argv) > 1 and sys.argv[1] in ("--self-test", "-T"):
            sys.exit(run_self_test())
        if len(sys.argv) > 1 and sys.argv[1] in ("--zw-hide", "--zw-reveal"):
            from .cli import run_cli
            sys.exit(run_cli(sys.argv[1:]))
        if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
            banner(); show_help(); sys.exit(0)
        if len(sys.argv) > 1 and sys.argv[1] in ("-v", "--version"):
            print("OSteg 2.0.0 — owlsec.org"); sys.exit(0)
        main_menu()
    except KeyboardInterrupt:
        print(color("\n\n  [!] Interrupted by user. Exiting...\n", C.YELLOW))
        sys.exit(0)
    except Exception as e:
        print(color(f"\n  [✘] Fatal error: {e}", C.RED))
        _log.err(f"Fatal: {e}")
        sys.exit(1)
