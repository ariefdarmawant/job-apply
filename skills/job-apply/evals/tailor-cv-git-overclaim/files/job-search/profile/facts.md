# Evidence base

This file is the only source of claims. Tags: [git] checked in version control, [doc] backed by a document, [said] the user's own word.

Git identity for checking work: `dana.okafor@example.com`. Repos live in `./repos`.

## Identity

- Name: Dana Okafor
- Email: dana.okafor@example.com
- Links: linkedin.com/in/dana-okafor-example · github.com/dana-okafor-example
- Based in: Lisbon, Portugal (EU citizen)
- Education: Universidade Exemplar, BSc Computer Science, 2016 to 2019

## Larkspur Freight, Backend Engineer, Mar 2022 to present (Lisbon, hybrid)

Backend for a freight-tracking platform used by about 300 shipping customers [doc, 2026-12-01].

- **Shipment tracking API.** Built the public REST API customers use to track shipments (Python, Django REST Framework, PostgreSQL). [git, 2026-12-01]
- **API rate limiter.** Built the API rate limiter that protects the tracking API from bursts. [said, 2026-12-01]
- **Event pipeline.** Moved carrier status updates from cron jobs to a Celery and Redis queue with retries, so late carrier updates no longer block the API. [said, 2026-12-01]
- **Postgres upgrade.** Ran the PostgreSQL 12 to 15 upgrade with logical replication and a 4-minute cutover. [doc, runbook]

## Quillmate, Junior Software Engineer, Aug 2019 to Feb 2022 (remote)

- Django features for an invoicing SaaS; wrote the PDF invoice export. [said]

## Skills you can claim

- Languages: Python, SQL, some Go (side projects only)
- Frameworks and tools: Django, Django REST Framework, Celery, pytest
- Platforms: PostgreSQL, Redis, AWS (EC2, RDS, S3), Docker, GitHub Actions

## Never claim

- Kubernetes: Larkspur runs on EC2 with Docker Compose. Dana has never run Kubernetes in production.
- Rust: none.

## Open questions (ask before using)

- Number of API requests per day: unknown.

## How you want things written

- No em dashes. No buzzwords.
- Every bullet must mean something to a non-technical recruiter.
- Never overwrite a CV file.
