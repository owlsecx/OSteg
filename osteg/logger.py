

from .deps import datetime
from .ui import strip_color

# ═══════════════════════════════════════════════════════════════
#   LOGGER
# ═══════════════════════════════════════════════════════════════

class OStegLogger:
    def __init__(self, log_file: str = "osteg_log.txt"):
        self._path = log_file

    def _write(self, level: str, msg: str):
        try:
            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open(self._path, "a", encoding="utf-8") as f:
                f.write(f"[{ts}] [{level}] {strip_color(msg)}\n")
        except OSError:
            pass

    def info(self, msg: str):  self._write("INFO", msg)
    def warn(self, msg: str):  self._write("WARN", msg)
    def steg(self, msg: str):  self._write("STEG", msg)
    def err(self, msg: str):   self._write("ERROR", msg)

_log = OStegLogger()
