"""Bounded, passive inspection of file metadata and container manifests.

This module never executes, extracts, deletes, or modifies a selected file.
"""
from __future__ import annotations
import hashlib, math
from pathlib import Path
from collections import Counter

MAX_SAMPLE = 1024 * 1024

def inspect_file(path: str | Path) -> dict:
    p = Path(path)
    if not p.is_file():
        raise ValueError("Select a regular file.")
    size = p.stat().st_size
    with p.open("rb") as f:
        sample = f.read(MAX_SAMPLE)
    counts = Counter(sample)
    entropy = 0.0
    if sample:
        entropy = round(-sum((n/len(sample))*math.log2(n/len(sample)) for n in counts.values()), 3)
    signatures = {
        "PE/MZ": b"MZ", "ZIP container": b"PK\x03\x04", "PDF": b"%PDF-",
        "PNG": b"\x89PNG\r\n\x1a\n", "JPEG": b"\xff\xd8\xff",
        "GIF": b"GIF8", "ELF": b"\x7fELF",
    }
    observed = [name for name, sig in signatures.items() if sample.startswith(sig)]
    # Only list archive manifest metadata; never extract archive contents.
    archive_summary = None
    if observed and "ZIP container" in observed:
        try:
            import zipfile
            with zipfile.ZipFile(p) as zf:
                entries = zf.infolist()[:200]
                archive_summary = {"entries_seen": len(entries), "manifest_truncated": len(zf.infolist()) > 200,
                    "total_declared_uncompressed_bytes": sum(e.file_size for e in entries),
                    "names_redacted": True}
        except (OSError, zipfile.BadZipFile, RuntimeError):
            archive_summary = {"manifest": "unavailable"}
    return {"name": p.name, "size_bytes": size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
            "header_types": observed or ["unclassified"], "sample_bytes": len(sample),
            "sample_entropy_bits_per_byte": entropy, "archive_manifest_summary": archive_summary,
            "execution_performed": False, "extraction_performed": False,
            "limitations": ["Bounded sample only", "No behavior observed", "No safety verdict inferred from entropy or format"]}
