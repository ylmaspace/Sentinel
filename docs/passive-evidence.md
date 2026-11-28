# Passive evidence module

This feature adds bounded, read-only file metadata collection (SHA-256, byte count, a small header sample, simple header identification, text-like-prefix heuristic and sample entropy). It is deliberately **not** a malware verdict or execution sandbox.

- Never executes, alters, deletes, uploads, or quarantines files.
- Header identification is coarse and may be spoofed.
- High entropy is not proof of maliciousness.
- Unknown/incomplete remains unknown.

Run the suite with `python -m pytest -v`.
