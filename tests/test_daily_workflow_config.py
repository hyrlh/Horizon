import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from src.models import Config


ROOT = Path(__file__).resolve().parents[1]


def test_daily_workflow_runs_at_0830_china_time_and_uses_24_hours():
    workflow_dir = ROOT / ".github/workflows"
    workflow = (workflow_dir / "daily-summary.yml").read_text(encoding="utf-8")
    template = (workflow_dir / "daily-summary.yml.disabled").read_text(encoding="utf-8")
    config = json.loads((ROOT / "data/config.github.json").read_text(encoding="utf-8"))

    for content in (workflow, template):
        schedules = [line.strip() for line in content.splitlines() if line.lstrip().startswith("- cron:")]
        assert schedules == ["- cron: '30 0 * * *'"]

    assert "uv run horizon --hours 24 --log-level INFO" in workflow
    assert config["collection"]["time_window_hours"] == 24


def test_enabled_daily_feeds_do_not_extend_the_collection_window():
    config = Config.model_validate_json((ROOT / "data/config.github.json").read_bytes())
    feeds = [source for source in config.sources.rss if source.enabled]

    assert feeds
    assert not [
        source.name for source in feeds
        if (source.lookback_hours or 0) > config.collection.time_window_hours
    ]


def test_daily_google_news_searches_request_exactly_one_day():
    config = Config.model_validate_json((ROOT / "data/config.github.json").read_bytes())
    searches = [
        source for source in config.sources.rss
        if source.enabled and source.url.host == "news.google.com" and source.url.path == "/rss/search"
    ]
    assert searches
    for source in searches:
        query, = parse_qs(urlsplit(str(source.url)).query)["q"]
        windows = [term for term in query.split() if term.startswith("when:")]
        assert windows == ["when:1d"], source.name
