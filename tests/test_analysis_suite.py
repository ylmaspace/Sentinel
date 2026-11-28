from sentinel.core.analysis_metrics import build_metrics
from sentinel.core.composite_inspector import inspect_file

def test_metrics_coverage_and_unknown_recommendation():
    m = build_metrics(10, 4)
    assert m.coverage_percent == 40
    assert m.confidence == "MODERATE"
    assert "insufficient" in m.recommendation.lower()

def test_metrics_bound_and_recommendation():
    m = build_metrics(5, 9, 75)
    assert m.completed_checks == 5
    assert m.coverage_percent == 100
    assert "Avoid" in m.recommendation

def test_passive_inspector(tmp_path):
    p = tmp_path / "sample.png"
    p.write_bytes(b"\x89PNG\r\n\x1a\n" + b"x" * 100)
    result = inspect_file(p)
    assert "PNG" in result["header_types"]
    assert result["execution_performed"] is False
    assert result["extraction_performed"] is False
    assert len(result["sha256"]) == 64
