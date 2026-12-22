# Changelog

All notable changes to this project are listed here. Versions follow [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-22

First public release.

### Added
- `job-apply` skill: job search, honest fit scoring, ATS-aware CV tailoring, form answers, browser form filling that stops before Submit, batch approval, CSV tracker, recruiter replies and call prep sheets.
- First-run setup interview that imports an existing CV and builds `facts.md`, `answers.md`, `config.json` and a CV base in a private workspace.
- `scripts/sweep.py`: about 370 Ashby / Greenhouse / Lever boards plus Himalayas, Remotive, Remote OK, Working Nomads and RSS boards, filtered by a per-user `config.json`; flags companies in a post-rejection cooldown or at the roles-per-company limit; `--check` reports whether postings are still open.
- Form filling through Claude in Chrome in the user's own signed-in browser (LinkedIn and login-gated sites), with site notes for Greenhouse, Lever, Ashby, Workday, Gem, Comeet and LinkedIn Easy Apply and a general procedure for any other site; LinkedIn Jobs search alongside the feeds.
- `scripts/check_claims.py`: built-in AI-writing checks plus a per-user claims blocklist.
- `scripts/render_pdf.sh`: Chrome / Chromium / Edge PDF rendering that refuses to overwrite and prints the page count, with no PDF library needed.
- `scripts/init_workspace.sh`: creates the workspace from templates without overwriting.
- Claude Code plugin and marketplace manifests, evals with a made-up persona, and 31 script tests.
