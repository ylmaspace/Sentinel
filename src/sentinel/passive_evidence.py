"""Passive file evidence collection. Never executes or modifies inspected files."""
from __future__ import annotations

import hashlib
import math
from pathlib import Path
from collections import Counter

KNOWN_HEADERS = {
    "PE/Windows executable": (b"MZ",),
    "ELF executable": (b"\x7fELF",),
    "ZIP container": (b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08"),
    "PDF document": (b"%PDF-",),
    "PNG image": (b"\x89PNG\r\n\x1a\n",),
    "JPEG image": (b"\xff\xd8\xff",),
}

def _entropy(data: bytes) -> float | None:
    if not data:
        return None
    counts = Counter(data)
    n = len(data)
    return round(-sum((c/n) * math.log2(c/n) for c in counts.values()), 3)

def inspect_file(path: str | Path, chunk_size: int = 1024 * 1024) -> dict:
    """Return identity and bounded metadata; do not infer safety from absence of evidence."""
    p = Path(path)
    digest = hashlib.sha256()
    size = 0
    sample = bytearray()
    entropy_sample = bytearray()
    with p.open("rb") as stream:
        while chunk := stream.read(chunk_size):
            digest.update(chunk)
            size += len(chunk)
            if len(sample) < 4096:
                sample.extend(chunk[:4096-len(sample)])
            if len(entropy_sample) < 65536:
                entropy_sample.extend(chunk[:65536-len(entropy_sample)])
    data = bytes(sample)
    detected = "Unknown binary/text data"
    for label, signatures in KNOWN_HEADERS.items():
        if any(data.startswith(sig) for sig in signatures):
            detected = label
            break
    text_like = False
    if data:
        text_like = b"\x00" not in data and sum(byte >= 32 or byte in (9,10,13) for byte in data)/len(data) >= 0.85
    return {
        "name": p.name,
        "size_bytes": size,
        "sha256": digest.hexdigest(),
        "extension": p.suffix.lower(),
        "header_identification": detected,
        "text_like_prefix": text_like,
        "sample_entropy_bits_per_byte": _entropy(bytes(entropy_sample)),
        "assessment": "INFORMATION ONLY — no safety verdict",
        "limitations": "Passive metadata only; no execution, behavioral observation, or guarantee of safety.",
    }
