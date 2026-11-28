# Sentinel analysis suite (experimental)

## Added
- Coverage and confidence labels that are explicitly not malware probabilities.
- Conservative recommendation text; unknown/incomplete results stay uncertain.
- Passive file inspection: SHA-256, bounded header sample, sample entropy and basic format signatures.
- ZIP-compatible container metadata summary (bounded manifest count, aggregate declared size, names not returned); no extraction.
- Windows system snapshot through a fixed, read-only PowerShell script: CPU, memory, OS, disk summary and a capped process inventory.

## Safety and limitations
The inspector does not execute, extract, modify, delete, quarantine, upload, or reconstruct files. It does not recursively unpack embedded payloads, decompile executables, or observe live malware behavior. Entropy, file format, and metadata are not malware verdicts. The system adapter accepts no user-supplied command text and does not request elevation. Results are experimental and should be reviewed; Windows security products remain enabled.

## Local validation
Run `python -m pytest -v`. The PowerShell snapshot is Windows-only and is not exercised by portable unit tests.
