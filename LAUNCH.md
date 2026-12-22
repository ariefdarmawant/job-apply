# Launch checklist (maintainer notes)

Search visibility for a GitHub project comes from four places: the repo itself (name, description, topics, README), a GitHub Pages site Google can index as a normal web page, links from lists people already read, and a few launch posts. Nothing below is done automatically; each public step needs the maintainer's go.

## 1. Before going public

- [x] Links and manifests point at github.com/ariefdarmawant (done 2026-12-22).
- [x] LICENSE copyright line: ariefdarmawant (done 2026-12-22).
- [x] README screenshot made from the made-up eval persona (`docs/img/screenshot-cv.png`), never a real CV.
- [ ] Run the personal-data grep one last time (see the release notes in the PR).
- [ ] `cd skills/job-apply && python3 -m pytest scripts -q` passes.

## 2. Repo settings (GitHub → Settings and the About box)

- **Name:** `job-apply` (short, matches the skill and plugin name; the search keywords live in the description, topics, README heading and the Pages title, which Google weighs more than the repo slug).
- **Description** (shown in Google results, keep under 160 characters):
  `AI job application assistant for Claude Code: tailors your resume to each job description for ATS, fills Greenhouse, Lever, Ashby, Workday and LinkedIn forms, tracks applications.`
- **Website:** `https://ariefdarmawant.github.io/job-apply/`
- **Topics** (GitHub allows 20): `claude`, `claude-code`, `claude-skills`, `claude-code-plugin`, `agent-skills`, `anthropic`, `ai-agent`, `job-search`, `job-application`, `job-hunting`, `resume`, `cv`, `resume-tailoring`, `ats`, `ats-resume`, `cover-letter`, `career`, `interview-preparation`, `linkedin`, `automation`
- **Social preview:** upload `docs/og.png` (1280×640) under Settings → General → Social preview.
- **Pages:** Settings → Pages → Deploy from branch → `main` / `/docs`.
- Create a release `v1.0.0` from the CHANGELOG entry. Releases are indexed and show up in GitHub's "Releases" sidebar.

## 3. Get indexed

- [ ] Google Search Console: add the Pages URL as a property, verify (HTML tag or file in `docs/`), submit `sitemap.xml`.
- [ ] Bing Webmaster Tools: import from Search Console (one click).
- [ ] Check the structured data with Google's Rich Results Test on the Pages URL (SoftwareApplication and FAQPage are in `docs/index.html`).

## 4. Backlinks from lists people already read

Open a pull request (one per list, following each list's contributing rules):

- Community lists of Claude Code skills and plugins (search GitHub for "awesome claude code" and "awesome claude skills"; pick the most-starred, recently updated ones).
- Claude Code plugin marketplaces and directories that accept third-party submissions.
- `awesome-remote-job` and similar job-search lists, under tools.

## 5. Launch posts (draft, maintainer posts them)

One clear angle across all of them: *an AI job tool that refuses to lie on your CV and never presses Submit for you.*

- Show HN: "Show HN: An open-source Claude Code skill that tailors your CV without inventing experience"
- r/ClaudeAI (show-and-tell flair), and career subreddits only where self-promotion rules allow.
- A dev.to or personal blog write-up: how the git authorship check caught a real overclaim, the batch approval model, what the fit report looks like. Long-form posts rank for "how to tailor resume with AI" type searches far better than a README does.
- LinkedIn post with the social preview image.

## 6. Keywords this project should rank for

Use them naturally in the README, the Pages site and posts; never stuff them.

Primary: AI job application assistant, Claude Code skill, tailor resume to job description, ATS resume checker, AI resume tailoring.
Secondary: auto apply jobs AI (it fills forms but you submit), cover letter generator, job application tracker, Greenhouse / Lever / Ashby application, LinkedIn Easy Apply, recruiter call prep, interview prep sheet.
