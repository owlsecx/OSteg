

#!/usr/bin/env python3
# ================================================================
#   ██████╗ ███████╗████████╗███████╗ ██████╗
#  ██╔═══██╗██╔════╝╚══██╔══╝██╔════╝██╔════╝
#  ██║   ██║███████╗   ██║   █████╗  ██║  ███╗
#  ██║   ██║╚════██║   ██║   ██╔══╝  ██║   ██║
#  ╚██████╔╝███████║   ██║   ███████╗╚██████╔╝
#   ╚═════╝ ╚══════╝   ╚═╝   ╚══════╝ ╚═════╝
#
#   OSteg — Professional Steganography Suite
#   LSB Image | WAV Audio | PDF Metadata | EXIF
#   Zero-Width | Whitespace | DCT-JPEG | Hide+Encrypt
#
#   Author  : khaled.s.haddad
#   Website : owlsec.org
#   Version : 2.0.0
#
#   For educational and authorized use only.
#   Part of the OwlSec OS security suite.
# ================================================================

import os
import sys
import re
import json
import base64
import hashlib
import struct
import signal
import wave
import getpass
import textwrap
from io import BytesIO
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Tuple, Any, List

# ── Optional readline ────────────────────────────────────────
try:
    import readline
    readline.parse_and_bind("tab: complete")
except ImportError:
    pass


# ═══════════════════════════════════════════════════════════════
#   DEPENDENCY DETECTION
# ═══════════════════════════════════════════════════════════════

try:
    from PIL import Image
    import piexif
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    Image = None
    piexif = None

try:
    import pypdf
    PYPDF_AVAILABLE = True
except ImportError:
    PYPDF_AVAILABLE = False
    pypdf = None

try:
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import pad, unpad
    from Crypto.Random import get_random_bytes
    PYCRYPTO = True
except ImportError:
    PYCRYPTO = False
    AES = None
    pad = unpad = None
    get_random_bytes = None

# Optional: scipy for DCT-based steg
try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False
    np = None


# ── Python version guard ─────────────────────────────────────
if sys.version_info < (3, 7):
    sys.exit("[!] OSteg requires Python 3.7 or higher.")
