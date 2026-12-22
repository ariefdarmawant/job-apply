# Evidence base

This file is the only source of claims for any CV, cover note, form answer or interview prep. If a job asks for something that is not here, it does not go in. Ask, and once the claim is confirmed, add it here with the date so the next run has it.

Each claim carries where it came from, so a later run knows how much weight it can take:

- `[git]`: checked against version control. Authorship means who first wrote a file (`git log --all --follow`), not who last committed it. A port, rename or migration commit puts your name on files someone else designed.
- `[doc]`: backed by something you can show (offer letter, certificate, published page, performance review).
- `[said]`: your own word, given in chat on the date shown. Fine to use, but spot-check before it becomes a lead bullet.

Replace every `{{...}}` below. Delete sections that do not apply to you.

Git identity for checking your work (optional): `{{GIT_EMAIL}}`. Repos live in `{{REPOS_DIR}}`.

## Identity

- Name: {{FULL_NAME}}
- Email: {{EMAIL}}
- Links: {{LINKEDIN_URL}} · {{GITHUB_OR_PORTFOLIO_URL}}
- Based in: {{CITY_COUNTRY}}
- Education: {{SCHOOL}}, {{DEGREE}}, {{START}} to {{END}}

## {{EMPLOYER}}, {{TITLE}}, {{START}} to {{END_OR_PRESENT}} ({{LOCATION_OR_REMOTE}})

One or two lines on what you own in this role.

- **{{PROJECT_OR_AREA}}.** What you did, in plain words, and the result. Name what is yours and what is a teammate's. [said, {{DATE}}]
- **{{PROJECT_OR_AREA}}.** ... Safe wording: "migrated", "extended". Never: "built", "sole engineer". [git, {{DATE}}]

## Earlier roles

- {{EMPLOYER}}, {{TITLE}}, {{START}} to {{END}}: one line of real work. If the details are lost, say so here so nobody invents them.

## Skills you can claim

Group them the way your CVs list them. A skill goes here only if you could answer two follow-up questions about it in an interview.

- Languages: {{...}}
- Frameworks and tools: {{...}}
- Platforms: {{...}}

## Never claim

Things that look true but are not, and the safe wording instead. Mirror each one as a rule in `claims_blocklist.txt` so the checker catches it.

- {{e.g. "Wrote the billing engine": a teammate did; say "extended the billing engine"}}

## Open questions (ask before using)

- {{e.g. A skill listed on an old CV with thin evidence}}
- Numbers not yet known: {{users, revenue, latency, team size}}. Never estimate one into a CV.

## How you want things written

- No em dashes. No buzzwords ("leveraged", "seamless", "robust", "passionate").
- Every bullet must mean something to a non-technical recruiter: what changed for the business or the user. Tool names belong in the skills section.
- No bullets that read like tickets ("fixed bug X", "added pagination").
- No number or claim you could not defend in an interview.
- Never overwrite a CV file. Every version is a new file.
- {{your own rules}}
