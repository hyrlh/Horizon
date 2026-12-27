# Daily topic coverage

## Goal

Improve the daily digest coverage for the user's audio-video engineering and technology investment topics.

## Acceptance criteria

- Split the monolithic audio-video Google News search into independent RSS searches.
- Give low-frequency engineering feeds a longer source-level lookback without expanding the finance window.
- Cap split search feeds so analysis volume stays bounded.
- Keep secrets in environment variables and avoid changing unrelated user files.
- Run targeted RSS/config tests and the full test suite.
- Validate the generated configuration and a live read-only collection sample.

## Constraints

- GitHub Actions uses `data/config.github.json` and copies it over `data/config.json` before each run.
- The current workflow uses a 120-hour global window.
- Existing `uv.lock` changes are outside this task and must not be mixed into the commit.

## Plan

1. Add optional source-level `lookback_hours` and `max_items` to RSS sources.
2. Add regression tests for source-level lookback and caps.
3. Configure split Google News RSS feeds for RTC/QoE, codecs, browser/mobile media, real-time AI, and communications/video company finance, plus direct C++ and Rust RSS sources.
4. Extend only the engineering search feeds and low-frequency engineering feeds to a 14-day lookback.
5. Run tests, validate configuration, and inspect a live read-only source sample.

## Progress

- Root cause confirmed from the 2026-12-26 run and local read-only reproduction.
- Added per-RSS `lookback_hours` and `max_items` controls with regression tests.
- Split the audio-video search into bounded Google News RSS feeds and added direct Android, C++, Rust, AI, codec, and WebRTC release feeds.
- Kept the finance window unchanged and bounded the new search feeds to control analysis volume.

## Verification

- Targeted RSS tests passed.
- Full `uv run pytest -q` passed.
- `git diff --check` passed.
- Config validation passed for 39 enabled RSS feeds.
- Live read-only RSS sample returned 130 items with zero source failures.

## Risks

- Google News RSS results can be noisy. Per-feed caps and profile routing limit analysis volume.
- Older engineering entries may increase analysis time for those sources.
- Release feeds can repeat a recent release across days while their source-level lookback is active.
