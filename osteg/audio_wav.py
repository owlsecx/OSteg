

from .deps import wave
from .bits import bits_to_text, capacity_check, text_to_bits
from .crypto import OSTEG_MAGIC, ask_decrypt, ask_encrypt
from .helpers import export_result, get_file, get_mode, get_stamp, get_text, print_header, print_success
from .logger import _log
from .ui import C, color

# ═══════════════════════════════════════════════════════════════
#   MODULE 2 — AUDIO WAV
# ═══════════════════════════════════════════════════════════════

def module_audio_wav():
    print_header("Audio WAV Steganography")
    print(color("  [*] Hides message in least-significant bits of audio samples", C.DIM))
    print(color("  [*] Supports 8-bit and 16-bit PCM WAV files\n", C.DIM))

    mode = get_mode()
    if not mode:
        return

    if mode == "H":
        wav_path = get_file("Cover WAV file path")
        if not wav_path:
            return
        message = get_text()
        if not message:
            return
        message = ask_encrypt(message)

        try:
            with wave.open(wav_path, 'rb') as wav:
                params     = wav.getparams()
                n_frames   = wav.getnframes()
                sampwidth  = wav.getsampwidth()
                frames     = wav.readframes(n_frames)

            # Work on raw bytes (each byte = 1 sample for 8-bit, or 2 for 16-bit)
            samples  = list(frames)
            bits     = text_to_bits(message)
            cap      = len(samples)

            if not capacity_check(len(bits), cap, "WAV"):
                return

            new_samples = list(samples)
            for i, bit in enumerate(bits):
                new_samples[i] = (new_samples[i] & ~1) | int(bit)

            out_path = f"osteg_wav_{get_stamp()}.wav"
            with wave.open(out_path, 'wb') as out_wav:
                out_wav.setparams(params)
                out_wav.writeframes(bytes(new_samples))

            details = {
                "Cover":      wav_path,
                "Samples":    len(samples),
                "Sample width": f"{sampwidth * 8}-bit",
                "Channels":   params.nchannels,
                "Bits used":  f"{len(bits)} / {cap}",
                "Encrypted":  "Yes (AES-256-GCM)" if message.startswith(OSTEG_MAGIC) else "No",
                "Output":     out_path,
            }
            print_success("Audio WAV", "Hide", details)
            export_result({"module": "WAV-Steg", "action": "hide",
                           "cover": wav_path, "output": out_path}, "osteg_wav")
            _log.steg(f"WAV hide: {wav_path} → {out_path}")

        except Exception as e:
            print(color(f"\n  [✘] Failed: {e}", C.RED))
            _log.err(f"WAV hide failed: {e}")

    else:
        wav_path = get_file("Steg WAV file path")
        if not wav_path:
            return
        try:
            with wave.open(wav_path, 'rb') as wav:
                frames = wav.readframes(wav.getnframes())

            samples = list(frames)
            bits    = "".join(str(s & 1) for s in samples)
            message = bits_to_text(bits)

            if not message:
                print(color("\n  [✘] No hidden message found.", C.RED))
                return

            message = ask_decrypt(message)
            print_success("Audio WAV", "Extract",
                          {"Source": wav_path, "Samples": len(samples)},
                          message)
            export_result({"module": "WAV-Steg", "action": "extract",
                           "source": wav_path, "message": message}, "osteg_wav")
            _log.steg(f"WAV extract: {wav_path}")

        except Exception as e:
            print(color(f"\n  [✘] Failed: {e}", C.RED))
            _log.err(f"WAV extract failed: {e}")
