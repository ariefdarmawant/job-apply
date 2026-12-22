# Job boards

`scripts/sweep.py` reads these automatically:

- Ashby, Greenhouse and Lever boards listed in `<ws>/profile/ats_companies.txt` (about 370 tech companies to start)
- Himalayas (filtered to `eligible_countries` or worldwide), Remotive, Remote OK, Working Nomads
- RSS feeds in `config.json` → `rss_feeds` (We Work Remotely and Real Work From Anywhere by default)

The boards below have no free feed. Check them by hand in the browser when a sweep comes back thin. Most come from the community lists [awesome-remote-job](https://github.com/lukasz-madon/awesome-remote-job) and [remoteintech/remote-jobs](https://github.com/remoteintech/remote-jobs).

## Remote, most locations
- Real Jobs From Anywhere: https://realjobsfromanywhere.com/
- Jobspresso: https://jobspresso.co/
- NoDesk: https://nodesk.co/remote-jobs/
- JustRemote: https://justremote.co
- Remote Backend Jobs (aggregates many boards): https://www.remotebackendjobs.com/
- Wellfound, Job Type "Remote OK": https://wellfound.com/jobs
- HN Who is Hiring, filter REMOTE: https://www.hnhiring.me/

## Web3
- web3.career: https://web3.career/remote-jobs
- CryptoJobsList: https://cryptojobslist.com/remote
- cryptocurrencyjobs.co (also has an RSS feed you can add to config)

## AI
- Remote AI Jobs: https://www.moaijobs.com/remote-ai-jobs
- AI Dev Jobs: https://aidevboard.com

## Adding companies to the sweep
Find the company's board URL (`jobs.ashbyhq.com/<slug>`, `job-boards.greenhouse.io/<slug>`, `jobs.lever.co/<slug>`) and append `<ats> <slug>` to `ats_companies.txt`.

## Usually not worth it
- Paywalled boards that resell public listings.
- AI-training gig marketplaces that post "engineer" titles for task work (the sweep's `gig_blocklist` drops the common ones).
- Boards limited to regions where the user cannot work; check `eligible_countries`.
