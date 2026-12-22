# First-run setup

Goal: a workspace with a filled `facts.md`, `answers.md`, `config.json` and one CV base, in about 10 minutes of the user's time. Ask in small groups, not a 30-question form. Accept "skip" for anything; skipped fields stay `ASK` and get asked the first time a form needs them.

## 1. Create the workspace

Ask where to keep job-search files (default `~/Documents/job-applications/`). Then run:

```
sh scripts/init_workspace.sh <ws>
```

If they chose a non-default folder, tell them to set `JOB_APPLY_HOME=<ws>` in their shell profile so the scripts find it, or pass `--workspace` each time.

## 2. Import what already exists

Ask for their current CV (a PDF or DOCX path, pasted text, or a LinkedIn "Save to PDF" export). Read it and draft `facts.md` from it:

- One section per role, one bullet per project or achievement, tagged `[said, <today>]`: a CV is the user's own claim, not proof.
- Copy numbers exactly as written, then list each one under "Open questions" with "source?". Old CVs are where inflated numbers live, and the user should decide which ones they can defend.
- Put anything vague ("worked on various projects") under "Open questions" rather than inventing detail.

Show the draft and ask them to correct it. This review is the most valuable ten minutes of the setup, so ask pointed questions: "Who else worked on X?", "Did you build Y or extend it?", "Is the 40% measured or an estimate?"

## 3. Evidence they can check (optional, strongly recommended for engineers)

Ask whether their work is in git repos on this machine. If yes, record the folder and their git email(s) in facts.md. Offer one spot-check now on the claim they are proudest of: `git log --all --follow --format='%ad %an %s' -- <file> | tail -3`. Explain why: a migration or rename commit can put their name on files a teammate wrote, and an interviewer who knows the codebase will notice.

## 4. Form answers

Fill `answers.md` in three short rounds:

1. Contact: name as it should appear, email, phone, city and country, LinkedIn, portfolio.
2. Logistics: work authorization and visas, remote / hybrid / onsite and which cities, notice period, willingness to relocate.
3. Money: expected salary per market they would apply in (one band per currency, plus the single number to use when a form forces one), and whether they will disclose current salary (default: no).

Salary is personal; if they would rather not set it now, leave `ASK` and it will be asked per form.

## 5. Search filters

From the answers above, write `config.json`:

- `ok_regions`: their country, region names job boards use for it ("EMEA", "APAC", "LATAM"), cities they would move to, and their time zone as `(gmt|utc) ?\+ ?<n>` if they want time-zone-matched remote roles. Always keep `anywhere|worldwide|global`.
- `eligible_countries`: countries they can legally work from.
- `seniority_exclude`: titles above their level. Roughly: under 3 years, exclude `senior|staff|principal|lead|head|director|manager`; 3 to 7 years, exclude `staff|principal|head|director`; leave empty for senior people.
- `title_include` / `tech_keywords`: their tracks. For non-software roles, set `title_include` to their job titles and `tech_keywords` to `""`.
- `himalayas_queries`: 4 to 8 search phrases for their tracks.

Ask which 1 to 3 tracks they apply for (for example "backend", "data engineering", "product design"). Each track gets its own CV base later.

## 6. First CV base

Build `profile/cv-bases/<track>.html` from `assets/cv-base.template.html` and facts.md, following the writing rules in facts.md. Render it with `scripts/render_pdf.sh` into the scratch folder, run `scripts/check_claims.py` on it, and show it. Iterate until the user is happy; this base is what every tailored CV starts from.

## 7. Writing rules and blocklist

Ask two questions and save the answers in facts.md under "How you want things written":

- Anything they never want said about them (a team change, a product that failed, an employer name under NDA)?
- Any claim from an old CV they now know is wrong? Each one becomes a `claims_blocklist.txt` rule.

Then confirm the files written and go back to what the user came for.
