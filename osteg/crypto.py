

from .deps import AES, PYCRYPTO, base64, get_random_bytes, hashlib, json
from .helpers import b64d, b64e, safe_input, safe_pass
from .logger import _log
from .ui import C, color

# ═══════════════════════════════════════════════════════════════
#   ENCRYPTION — AES-256-GCM
# ═══════════════════════════════════════════════════════════════

OSTEG_MAGIC = "OSTEG2:"   # v2 prefix to distinguish from v1

def derive_key(password: str, salt: bytes, length: int = 32) -> bytes:
    """PBKDF2-HMAC-SHA256 with 200k rounds."""
    return hashlib.pbkdf2_hmac(
        'sha256', password.encode('utf-8'), salt, 200_000, dklen=length
    )

def encrypt_message(message: str, password: str) -> str:
    """
    AES-256-GCM authenticated encryption.
    Returns OSTEG2:<base64(json)>
    """
    if not PYCRYPTO:
        raise RuntimeError("pycryptodome not installed")
    salt    = get_random_bytes(16)
    nonce   = get_random_bytes(16)
    key     = derive_key(password, salt)
    cipher  = AES.new(key, AES.MODE_GCM, nonce=nonce)
    ct, tag = cipher.encrypt_and_digest(message.encode("utf-8"))
    payload = json.dumps({
        "s": b64e(salt),
        "n": b64e(nonce),
        "t": b64e(tag),
        "c": b64e(ct),
    })
    return OSTEG_MAGIC + base64.b64encode(payload.encode()).decode()

def decrypt_message(data: str, password: str) -> str:
    """Decrypt AES-256-GCM payload. Raises ValueError on bad password/tamper."""
    if not data.startswith(OSTEG_MAGIC):
        # Legacy v1 CBC fallback
        if data.startswith("OSTEG:") and PYCRYPTO:
            return _decrypt_v1(data, password)
        return data  # not encrypted
    raw = base64.b64decode(data[len(OSTEG_MAGIC):].encode()).decode()
    payload = json.loads(raw)
    salt  = b64d(payload["s"])
    nonce = b64d(payload["n"])
    tag   = b64d(payload["t"])
    ct    = b64d(payload["c"])
    key   = derive_key(password, salt)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    try:
        plaintext = cipher.decrypt_and_verify(ct, tag)
        return plaintext.decode("utf-8")
    except (ValueError, KeyError):
        raise ValueError("Decryption failed: wrong password or corrupted data")

def _decrypt_v1(data: str, password: str) -> str:
    """Backward-compatible AES-256-CBC decryption (v1 format)."""
    from Crypto.Cipher import AES as _AES
    from Crypto.Util.Padding import unpad as _unpad
    payload = json.loads(base64.b64decode(data[6:].encode()).decode())
    salt   = b64d(payload["s"])
    iv     = b64d(payload["i"])
    ct     = b64d(payload["c"])
    key    = derive_key(password, salt)
    cipher = _AES.new(key, _AES.MODE_CBC, iv)
    return _unpad(cipher.decrypt(ct), _AES.block_size).decode()

def ask_encrypt(message: str) -> str:
    """Prompt to optionally encrypt before hiding."""
    if not PYCRYPTO:
        print(color("  [!] pycryptodome not installed — skipping encryption.", C.YELLOW))
        return message
    print(color("\n  [*] Hide+Encrypt (AES-256-GCM) available", C.DIM))
    choice = safe_input(color("  [?] Encrypt before hiding? [Y/N]: ", C.YELLOW), "N").upper()
    if choice == "Y":
        password = safe_pass("  [»] Encryption password: ")
        if password:
            confirm = safe_pass("  [»] Confirm password: ")
            if password != confirm:
                print(color("  [✘] Passwords do not match. Proceeding without encryption.", C.RED))
                return message
            encrypted = encrypt_message(message, password)
            print(color("  [✔] Message encrypted with AES-256-GCM", C.GREEN))
            _log.steg("Message encrypted with AES-256-GCM before hiding")
            return encrypted
    return message

def ask_decrypt(message: str) -> str:
    """Prompt to optionally decrypt an extracted message."""
    if not (message.startswith(OSTEG_MAGIC) or message.startswith("OSTEG:")):
        return message
    print(color("\n  [🔒] Encrypted message detected!", C.YELLOW))
    if not PYCRYPTO:
        print(color("  [✘] pycryptodome required to decrypt.", C.RED))
        return message
    password = safe_pass("  [»] Decryption password: ")
    if not password:
        return message
    try:
        decrypted = decrypt_message(message, password)
        print(color("  [✔] Decrypted successfully!", C.GREEN))
        _log.steg("Message decrypted successfully")
        return decrypted
    except Exception as exc:
        print(color(f"  [✘] {exc}", C.RED))
        _log.err(f"Decryption failed: {exc}")
        return message
