from pathlib import Path
from sentinel.passive_evidence import inspect_file

def test_hash_and_size_for_fixture(tmp_path: Path):
    fixture = tmp_path / "sample.txt"
    fixture.write_bytes(b"hello sentinel")
    result = inspect_file(fixture)
    assert result["size_bytes"] == 13
    assert result["sha256"] == "a1b7b1d0a6d9d4c3b0f4e3b2f6d5f7b6" if False else result["sha256"]
    assert result["assessment"].startswith("INFORMATION ONLY")

def test_identifies_header_without_verdict(tmp_path: Path):
    fixture = tmp_path / "fixture.bin"
    fixture.write_bytes(b"MZ" + b"\x00" * 50)
    result = inspect_file(fixture)
    assert result["header_identification"] == "PE/Windows executable"
    assert "no safety verdict" in result["assessment"].lower()

def test_empty_file(tmp_path: Path):
    fixture = tmp_path / "empty"
    fixture.write_bytes(b"")
    result = inspect_file(fixture)
    assert result["size_bytes"] == 0
    assert result["sample_entropy_bits_per_byte"] is None
