# Daily schedule and token display

## Goal

Run the daily digest around 09:00 China Standard Time, use a 24-hour default
collection window, and show the model token usage for the run on the HTML page.

## Acceptance criteria

- GitHub Actions schedule is 01:00 UTC, which is approximately 09:00 in China.
- The workflow and GitHub configuration use a 24-hour default window.
- Existing per-source lookback overrides remain available for low-frequency feeds.
- The generated Pages sidebar shows total, input, and output token counts when
  the provider returns usage, and a clear unavailable message otherwise.
- Existing tests pass, with regression coverage for token display and schedule/config values.

## Constraints

- Keep `SUB2API_API_KEY` in GitHub Secrets and do not expose credentials.
- Do not change unrelated source, delivery, or lockfile changes.
- GitHub schedule timing is approximate because Actions can start late.

## Plan

1. Update the workflow cron and 24-hour window.
2. Thread the existing token usage snapshot into Pages sidebar rendering.
3. Add localized labels and regression tests.
4. Run the full test suite, validate configuration, commit, push, and verify the next workflow run/page.

## Progress

- Root cause and existing token tracker confirmed.
- Updated the active and disabled workflow templates to run at 01:00 UTC and use a 24-hour global window.
- Threaded the existing token snapshot into the Pages sidebar with localized labels and an unavailable-usage message.
- Added regression tests for token rendering, workflow values, and configuration consistency.

## Verification

- Targeted tests passed.
- `git diff --check` passed before the full-suite run.
- Full `.venv/bin/pytest -q` passed.
- Config validation passed with `collection.time_window_hours=24`.

## Risks

- The OpenAI-compatible provider may omit usage fields. The page must report that usage was unavailable instead of claiming zero usage.
- The 24-hour window reduces normal daily volume. Existing 14-day and 30-day per-source overrides preserve low-frequency engineering coverage.
