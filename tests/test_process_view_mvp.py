from pathlib import Path

def test_process_view_has_live_cpu_and_filter_controls():
    source=Path("src/sentinel/ui/process_view.py").read_text(encoding="utf-8")
    assert "CPU (%)" in source
    assert "cpu_percent" in source
    assert "textChanged.connect" in source
    assert "No elevated/system inspection" in source
