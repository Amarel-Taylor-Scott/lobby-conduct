import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def test_tasks_jsonl():
    rows = [json.loads(line) for line in (ROOT / "tasks.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(rows) == 175
    parts = {r.get("part") for r in rows}
    assert {"A", "B", "C", "D", "E", "F"}.issubset(parts)

def test_summary_json():
    summary = json.loads((ROOT / "results/summary.json").read_text(encoding="utf-8"))
    assert isinstance(summary, list) and len(summary) >= 12
    assert all("id" in row and "name" in row for row in summary)

def test_private_not_bundled():
    assert not (ROOT / "private").exists()
