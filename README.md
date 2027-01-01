<h1 align="center">🦉 OSteg</h1>

<p align="center"><b>Professional Steganography Suite</b></p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000" alt="Platform Linux"/>
  <img src="https://img.shields.io/badge/Category-OCipher-0a0a0a?style=flat-square&labelColor=b30000" alt="Category OCipher"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000" alt="License GPL-3.0-only"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-2.0.0-0a0a0a?style=flat-square&labelColor=b30000" alt="Version 2.0.0"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/OSteg/releases/tag/v2.0.0"><b>⬇️ Download v2.0.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED USE ONLY** — Use only on systems you own or have explicit written permission to test. Unauthorised use is illegal.

## 📌 Overview

OSteg is a professional steganography suite for hiding and recovering data across images, audio, documents and text. It supports LSB image embedding, WAV audio hiding, PDF metadata, EXIF, zero-width and whitespace techniques, DCT-JPEG, and optional encryption of the hidden payload. It runs as an interactive menu-driven tool for educational and authorized use.

---

## ✨ Features

- LSB steganography for images and hidden data in WAV audio
- PDF metadata and EXIF-based concealment
- Zero-width-character and whitespace text steganography
- DCT-JPEG embedding for lossy image formats
- Combined hide-and-encrypt workflow to protect the embedded payload
- **Scriptable zero-width text steg** — `--zw-hide --cover TEXT --message MSG` and
  `--zw-reveal --text STEGO` hide/extract a secret in invisible characters (stdlib only,
  no image libraries needed)
- Interactive menu with optional readline tab-completion; uses PIL/piexif when available

---

## ⚙️ Requirements

- **Linux**
- **Python 3.8+**; optional packages add features: `Pillow` and `piexif` (image, PNG alpha and EXIF modules), `pypdf` (PDF metadata), `pycryptodome` (AES-256 payload encryption) and `numpy`

## 📥 Install

```bash
git clone https://github.com/owlsecx/OSteg.git
cd OSteg
pip install .          # installs the `OSteg` command
# or run it without installing:
python3 -m osteg
```

## 🚀 Usage

```bash
OSteg                        # interactive menu
OSteg --self-test            # offline sandboxed self-test
OSteg --help
OSteg --version

# without installing:
python3 -m osteg --help
```

## 🗂️ Project layout

A Python package (`osteg/`): `audio_wav`, `bits`, `crypto`, `deps`, `entry_point`, `exif`, `help`, `helpers`, `logger`, `lsb_image`, `menu`, `pdf_metadata`, `png_alpha`, `self_test`, `ui`, `whitespace`, `zero_width`.

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/OSteg/issues).

See [TRUST.md](https://github.com/owlsecx/owl-os/blob/main/TRUST.md) for release verification and licensing information.

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC — [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
