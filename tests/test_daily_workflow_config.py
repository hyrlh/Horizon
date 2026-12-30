import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_daily_workflow_runs_after_nine_china_time_and_uses_24_hours():
    workflow = (ROOT / ".github/workflows/daily-summary.yml").read_text(encoding="utf-8")
    config = json.loads((ROOT / "data/config.github.json").read_text(encoding="utf-8"))

    assert "- cron: '17 1 * * *'" in workflow
    assert "uv run horizon --hours 24 --log-level INFO" in workflow
    assert config["collection"]["time_window_hours"] == 24
