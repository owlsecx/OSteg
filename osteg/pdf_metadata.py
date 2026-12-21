

from .deps import PYPDF_AVAILABLE
from .crypto import OSTEG_MAGIC, ask_decrypt, ask_encrypt
from .help import VERSION
from .helpers import export_result, get_file, get_mode, get_stamp, get_text, print_header, print_success
from .logger import _log
from .ui import C, color

# ═══════════════════════════════════════════════════════════════
#   MODULE 3 — PDF METADATA
# ═══════════════════════════════════════════════════════════════

def module_pdf_metadata():
    print_header("PDF Metadata Steganography")
    print(color("  [*] Hides message in PDF document metadata fields", C.DIM))
    print(color("  [*] Subject + Keywords fields (up to ~2 KB)\n", C.DIM))

    if not PYPDF_AVAILABLE:
        print(color("\n  [✘] pypdf not installed. Run: pip install pypdf", C.RED))
        return

    mode = get_mode()
    if not mode:
        return

    if mode == "H":
        pdf_path = get_file("Cover PDF file path")
        if not pdf_path:
            return
        message = get_text()
        if not message:
            return
        message = ask_encrypt(message)

        try:
            from pypdf import PdfReader, PdfWriter

            reader = PdfReader(pdf_path)
            writer = PdfWriter()
            for page in reader.pages:
                writer.add_page(page)

            # Split long messages across Subject + Keywords
            part1 = message[:1000]
            part2 = message[1000:] if len(message) > 1000 else ""

            writer.add_metadata({
                "/Author":   "khaled.s.haddad",
                "/Subject":  part1,
                "/Keywords": part2,
                "/Creator":  f"OSteg v{VERSION} — owlsec.org",
                "/Producer": f"OSteg v{VERSION}",
            })

            out_path = f"osteg_pdf_{get_stamp()}.pdf"
            with open(out_path, "wb") as f:
                writer.write(f)

            details = {
                "Cover":       pdf_path,
                "Pages":       len(reader.pages),
                "Field":       "Subject + Keywords",
                "Msg length":  len(message),
                "Encrypted":   "Yes (AES-256-GCM)" if message.startswith(OSTEG_MAGIC) else "No",
                "Output":      out_path,
            }
            print_success("PDF Metadata", "Hide", details)
            export_result({"module": "PDF-Meta", "action": "hide",
                           "cover": pdf_path, "output": out_path}, "osteg_pdf")
            _log.steg(f"PDF hide: {pdf_path} → {out_path}")

        except Exception as e:
            print(color(f"\n  [✘] Failed: {e}", C.RED))
            _log.err(f"PDF hide failed: {e}")

    else:
        pdf_path = get_file("Steg PDF file path")
        if not pdf_path:
            return
        try:
            from pypdf import PdfReader

            reader   = PdfReader(pdf_path)
            meta     = reader.metadata or {}
            subject  = str(meta.get("/Subject", "")  or "").strip()
            keywords = str(meta.get("/Keywords", "") or "").strip()
            message  = subject + keywords

            if not message:
                print(color("\n  [✘] No hidden message found in metadata.", C.RED))
                return

            message = ask_decrypt(message)
            print_success("PDF Metadata", "Extract",
                          {"Source": pdf_path, "Field": "Subject + Keywords"},
                          message)
            export_result({"module": "PDF-Meta", "action": "extract",
                           "source": pdf_path, "message": message}, "osteg_pdf")
            _log.steg(f"PDF extract: {pdf_path}")

        except Exception as e:
            print(color(f"\n  [✘] Failed: {e}", C.RED))
            _log.err(f"PDF extract failed: {e}")
