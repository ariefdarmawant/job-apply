#!/usr/bin/env python3
"""Sweep public job feeds for roles that match your profile, and check postings are still open.

  sweep.py [--since YYYY-MM-DD] [--workspace DIR] [--json]   # list new matching roles
  sweep.py --check URL [URL ...]                              # is each posting still open?

Sources: Ashby / Greenhouse / Lever boards in ats_companies.txt, plus Himalayas, Remotive, Remote OK,
Working Nomads and the RSS feeds in config "rss_feeds" (We Work Remotely and Real Work From Anywhere by
default; cryptocurrencyjobs.co/index.xml and golangprojects.com/rss.xml also parse). Filters come from <workspace>/profile/config.json
(see references/config.template.json); anything missing falls back to DEFAULTS below.
Stdlib only. Read-only: it fetches public feeds and never submits anything.
"""
import argparse, csv, datetime as dt, email.utils, json, os, re, sys, time
import urllib.error, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
BUNDLED_COMPANIES = os.path.join(HERE, "..", "references", "ats_companies.txt")
WORKSPACE = os.path.expanduser(os.environ.get("JOB_APPLY_HOME", "~/Documents/job-applications"))
UA = {"User-Agent": "Mozilla/5.0 (personal job search script)"}
TRACKER_COLUMNS = ["date", "company", "role", "link", "channel", "track", "fit", "cv_file", "status", "next_step", "notes"]
ACTIVE = ("prepared", "filled", "submitted", "interviewing", "rejected", "offer")

# ---------- filters (all regex strings, case-insensitive; override in config.json) ----------
DEFAULTS = {
    "title_include": r"engineer|developer",
    "title_exclude": r"\bintern\b|\bvp\b|ios|android|mobile|designer|sales|recruit|data scien|research|hardware|"
                     r"firmware|embedded|fpga|silicon|devrel|support engineer|solutions engineer|structural|"
                     r"mechanical|electrical|civil|\bqa\b|test|salesforce|sap\b",
    "seniority_exclude": "",  # e.g. "senior|staff|principal|\\blead\\b|head|director|manager"
    "tech_keywords": r"backend|back-end|back end|full.?stack|software|platform|frontend|front-end|web|cloud|"
                     r"infrastructure|devops|\bsre\b|data|machine learning|\bml\b|\bai\b|llm|api|product engineer|"
                     r"python|golang|\bgo\b|typescript|node|java|rust|blockchain|smart contract|protocol",
    # Location text that means "I can take this from where I am". Add your country, region and time zone.
    "ok_regions": r"anywhere|worldwide|global",
    "eligible_countries": [],  # Himalayas lists allowed countries per job; name yours here
    "gig_blocklist": r"mercor|alignerr|outlier|crossing hurdles|sme careers|dataannotation|gridnaut|task based|/task",
    "himalayas_queries": ["backend", "full stack", "software engineer", "frontend", "platform engineer", "ai engineer"],
    "remotive_category": "software-dev",
    "rss_feeds": {
        "wwr": ["https://weworkremotely.com/categories/remote-back-end-programming-jobs.rss",
                "https://weworkremotely.com/categories/remote-full-stack-programming-jobs.rss"],
        "realworkfromanywhere": ["https://www.realworkfromanywhere.com/rss.xml"],
    },
    "max_roles_per_company": 2,
    "cooldown_days": 90,
}
REGEX_KEYS = ("title_include", "title_exclude", "seniority_exclude", "tech_keywords", "ok_regions", "gig_blocklist")


def compile_cfg(overrides):
    cfg = {**DEFAULTS, **(overrides or {})}
    for k in REGEX_KEYS:
        cfg[k] = re.compile(cfg[k], re.I) if cfg[k] else None
    return cfg


def load_config(path):
    """config.json from the workspace; a missing file means the defaults."""
    if not os.path.exists(path):
        return compile_cfg({})
    with open(path) as f:
        return compile_cfg({k: v for k, v in json.load(f).items() if not k.startswith("_")})


def norm_url(u):
    """Compare postings by scheme+host+path: boards append tracking params (utm_source, lever-source)."""
    p = urllib.parse.urlsplit((u or "").strip())
    return f"{p.scheme}://{p.netloc.lower()}{p.path.rstrip('/')}"


def location_ok(loc, remote, cfg):
    loc = loc or ""
    if cfg["ok_regions"] and cfg["ok_regions"].search(loc):
        return True
    words = re.sub(r"[^a-z]+", " ", loc.lower()).split()
    if words and set(words) <= {"remote", "fully", "first", "only", "friendly", "full", "time"}:
        return True  # just "Remote", with no place attached
    return bool(remote) and not words  # an ATS remote flag counts only with no city given


def _hit(rx, text):
    return bool(rx and rx.search(text))


def keep(job, since, seen_urls, cfg=None):
    """True when a job is new, in your tracks, at your level, and open to someone where you are."""
    cfg = cfg or compile_cfg({})
    t = job["title"]
    if job["date"] < since or norm_url(job["url"]) in seen_urls:
        return False
    if not _hit(cfg["title_include"], t) or _hit(cfg["title_exclude"], t) or _hit(cfg["seniority_exclude"], t):
        return False
    if cfg["tech_keywords"] and not cfg["tech_keywords"].search(t):
        return False
    if _hit(cfg["gig_blocklist"], job["company"]) or _hit(cfg["gig_blocklist"], t):
        return False
    if job.get("eligible") is not None:  # the board lists allowed countries; trust it
        return job["eligible"]
    return location_ok(job["location"], job.get("remote"), cfg)


def dedupe(jobs):
    out, urls, keys = [], set(), set()
    for j in jobs:
        key = (j["company"].strip().lower(), j["title"].strip().lower())
        if j["url"] in urls or key in keys:
            continue
        urls.add(j["url"]); keys.add(key); out.append(j)
    return out


# ---------- parsers: raw feed -> job dicts ----------
def _job(source, company, title, location, date, url, remote=None, eligible=None):
    return dict(source=source, company=(company or "").strip(), title=(title or "").strip(),
                location=location or "", remote=remote, date=date or "", url=url or "", eligible=eligible)


def _ts(ms):
    return dt.datetime.fromtimestamp(ms, dt.timezone.utc).strftime("%Y-%m-%d")


def parse_ashby(slug, d):
    return [_job("ashby", slug, j["title"],
                 " ; ".join([j.get("location") or ""] + [x.get("location", "") for x in j.get("secondaryLocations", [])]),
                 (j.get("publishedAt") or "")[:10], j.get("jobUrl"), remote=bool(j.get("isRemote")))
            for j in (d or {}).get("jobs", [])]


def parse_greenhouse(slug, d):
    return [_job("greenhouse", slug, j["title"], (j.get("location") or {}).get("name", ""),
                 (j.get("first_published") or j.get("updated_at") or "")[:10], j.get("absolute_url"))
            for j in (d or {}).get("jobs", [])]


def parse_lever(slug, d):
    if not isinstance(d, list):
        return []
    out = []
    for j in d:
        c = j.get("categories") or {}
        loc = " ; ".join([c.get("location") or ""] + (c.get("allLocations") or []))
        out.append(_job("lever", slug, j.get("text"), loc, _ts(j.get("createdAt", 0) / 1000), j.get("hostedUrl"),
                        remote=j.get("workplaceType") == "remote"))
    return out


def parse_remotive(d):
    return [_job("remotive", j.get("company_name"), j.get("title"), j.get("candidate_required_location"),
                 (j.get("publication_date") or "")[:10], j.get("url"), remote=True)
            for j in (d or {}).get("jobs", [])]


def parse_remoteok(d):  # first element is the API's legal notice
    return [_job("remoteok", j.get("company"), j.get("position"), j.get("location"), (j.get("date") or "")[:10],
                 j.get("url"), remote=True)
            for j in (d or []) if isinstance(j, dict) and j.get("position")]


def parse_workingnomads(d):
    return [_job("workingnomads", j.get("company_name"), j.get("title"), j.get("location"),
                 (j.get("pub_date") or "")[:10], j.get("url"), remote=True) for j in (d or [])]


def parse_himalayas(d, cfg):
    countries = cfg["eligible_countries"]
    out = []
    for j in (d or {}).get("jobs", []):
        allowed = j.get("locationRestrictions") or []
        out.append(_job("himalayas", j.get("companyName"), j.get("title"), ", ".join(allowed) or "Worldwide",
                        _ts(int(j.get("pubDate") or 0)), j.get("applicationLink") or j.get("guid"), remote=True,
                        eligible=(not allowed) or any(c in allowed for c in countries)))
    return out


def parse_rss(source, xml_text):
    """WWR titles are 'Company: Role'; most others are 'Role at Company' or 'Role @ Company'."""
    out = []
    try:
        # some feeds leave raw & in URLs, which strict XML rejects
        root = ET.fromstring(re.sub(r"&(?!#?\w+;)", "&amp;", xml_text))
    except ET.ParseError:
        return out
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        company = ""
        if ": " in title and source == "wwr":
            company, title = title.split(": ", 1)
        else:
            m = re.match(r"(.+?)\s+(?:at|@)\s+(.+)$", title)
            if m:
                title, company = m.group(1), m.group(2)
        title = re.sub(r"\s*\(remote\)\s*", " ", title, flags=re.I).strip()
        desc = re.sub(r"<[^>]+>", " ", it.findtext("description") or "")
        # WWR's <region> says "Anywhere" even for geolocked jobs; <country> holds the real lock
        region = (it.findtext("region") or "").strip()
        if source == "wwr" and "anywhere" in region.lower():
            # checked 2026-12-15: WWR "Anywhere" jobs were US/Canada/UK-only on the employers' own boards
            region = "unverified WWR region"
        loc = (it.findtext("country") or "").strip() or region or ("Anywhere" if source == "realworkfromanywhere" else desc[:300])
        try:
            date = email.utils.parsedate_to_datetime(it.findtext("pubDate") or "").strftime("%Y-%m-%d")
        except (TypeError, ValueError):
            date = ""
        out.append(_job(source, company, title, loc, date, (it.findtext("link") or it.findtext("guid") or "").strip(),
                        remote=True))
    return out


# ---------- network ----------
def fetch(url, as_json=True, tries=2):
    """GET with timeout and one retry. Returns None on failure so one dead feed never stops the sweep."""
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
                body = r.read().decode("utf-8", "replace")
                return json.loads(body) if as_json else body
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                return None
        except Exception:
            pass
        time.sleep(1.5 * (i + 1))
    return None


def remote_board_tasks(cfg):
    tasks = [("remotive", lambda: parse_remotive(fetch(
                 f"https://remotive.com/api/remote-jobs?category={cfg['remotive_category']}"))),
             ("remoteok", lambda: parse_remoteok(fetch("https://remoteok.com/api"))),
             ("workingnomads", lambda: parse_workingnomads(fetch("https://www.workingnomads.com/api/exposed_jobs/")))]
    for src, urls in cfg["rss_feeds"].items():
        for u in urls:
            tasks.append((src, lambda s=src, u=u: parse_rss(s, fetch(u, as_json=False) or "")))
    scopes = [f"country={urllib.parse.quote(c)}" for c in cfg["eligible_countries"]] + ["worldwide=true"]
    for q in cfg["himalayas_queries"]:
        for scope in scopes:
            url = f"https://himalayas.app/jobs/api/search?q={urllib.parse.quote(q)}&{scope}&sort=recent&page=1"
            tasks.append(("himalayas", lambda u=url: parse_himalayas(fetch(u), cfg)))
    return tasks


def ats_tasks(path):
    api = {"ashby": ("https://api.ashbyhq.com/posting-api/job-board/{}", parse_ashby),
           "greenhouse": ("https://boards-api.greenhouse.io/v1/boards/{}/jobs", parse_greenhouse),
           "lever": ("https://api.lever.co/v0/postings/{}?mode=json", parse_lever)}
    tasks = []
    for line in open(path):
        parts = line.split()
        if len(parts) == 2 and parts[0] in api:
            url, parse = api[parts[0]]
            tasks.append((parts[0], lambda s=parts[1], u=url, p=parse: p(s, fetch(u.format(s)))))
    return tasks


def run_all(tasks):
    jobs, stats = [], {}
    def go(t):
        try:
            return t[0], t[1]()
        except Exception:  # a malformed feed is logged as 0 rows, not fatal
            return t[0], []
    with ThreadPoolExecutor(24) as ex:
        for src, rows in ex.map(go, tasks):
            stats.setdefault(src, [0, 0])
            stats[src][0] += 1
            stats[src][1] += len(rows)
            jobs.extend(rows)
    return jobs, stats


# ---------- liveness ----------
CLOSED = re.compile(r"no longer (accepting|available|open)|position has been filled|job (is )?(not found|closed|"
                    r"expired)|this (job|posting|position) (has )?(been )?(closed|removed|expired)|"
                    r"page you('re| are) looking for", re.I)


def looks_closed(text):
    return bool(CLOSED.search(text or ""))


def liveness_api(url):
    for pat, ats in [(r"jobs\.ashbyhq\.com/([^/?#]+)/([0-9a-f-]+)", "ashby"),
                     (r"greenhouse\.io/([^/?#]+)/jobs/(\d+)", "gh"),
                     (r"jobs\.(?:eu\.)?lever\.co/([^/?#]+)/([0-9a-f-]+)", "lever")]:
        m = re.search(pat, url)
        if m:
            return ats, m.group(1), m.group(2)
    return None


def check(url):
    """'open', 'closed' or 'unknown'. ATS links use the board API; others fall back to page text."""
    t = liveness_api(url)
    if t:
        ats, slug, jid = t
        if ats == "ashby":
            d = fetch(f"https://api.ashbyhq.com/posting-api/job-board/{slug}")
            if d is None:
                return "unknown"
            return "open" if any(jid in (j.get("jobUrl") or "") or j.get("id") == jid for j in d.get("jobs", [])) else "closed"
        api = (f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs/{jid}" if ats == "gh"
               else f"https://api.lever.co/v0/postings/{slug}/{jid}")
        return "open" if fetch(api) else "closed"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
            return "closed" if looks_closed(r.read().decode("utf-8", "replace")[:200000]) else "open"
    except urllib.error.HTTPError as e:
        return "closed" if e.code in (404, 410) else "unknown"
    except Exception:
        return "unknown"


# ---------- CLI ----------
def tracker_state(path, cooldown_days=90, today=None):
    """seen: posting URLs already handled; roles: active applications per company;
    cooldown: company -> date it opens again after a rejection."""
    st = {"seen": set(), "roles": {}, "cooldown": {}}
    if not os.path.exists(path):
        return st
    today = today or dt.date.today()
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            st["seen"].add(norm_url(r["link"]))
            co = r["company"].strip().lower()
            if r["status"] in ACTIVE:
                st["roles"][co] = st["roles"].get(co, 0) + 1
            if r["status"] == "rejected":
                # ponytail: the row date is the application date, so the cooldown is a lower bound;
                # record the rejection date in notes if a company's lockout matters
                try:
                    until = dt.date.fromisoformat(r["date"]) + dt.timedelta(days=cooldown_days)
                except ValueError:
                    continue
                if until > today:
                    st["cooldown"][co] = max(until, st["cooldown"].get(co, until))
    return st


def company_flags(company, st, max_roles):
    co = company.strip().lower()
    flags = []
    if co in st["cooldown"]:
        flags.append(f"COOLDOWN until {st['cooldown'][co].isoformat()}")
    n = st["roles"].get(co, 0)
    if n >= max_roles:
        flags.append(f"MAX-ROLES {n}/{max_roles}")
    elif n:
        flags.append(f"APPLIED-CO {n}")
    return flags


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default=(dt.date.today() - dt.timedelta(days=7)).isoformat())
    ap.add_argument("--workspace", default=WORKSPACE)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--check", nargs="+", metavar="URL")
    a = ap.parse_args(argv)

    if a.check:
        with ThreadPoolExecutor(8) as ex:
            for u, s in zip(a.check, ex.map(check, a.check)):
                print(f"{s:8} {u}")
        return

    ws = os.path.expanduser(a.workspace)
    cfg = load_config(os.path.join(ws, "profile", "config.json"))
    companies = os.path.join(ws, "profile", "ats_companies.txt")
    companies = companies if os.path.exists(companies) else BUNDLED_COMPANIES
    jobs, stats = run_all(ats_tasks(companies) + remote_board_tasks(cfg))
    st = tracker_state(os.path.join(ws, "tracker.csv"), cfg["cooldown_days"])
    hits = sorted(dedupe([j for j in jobs if keep(j, a.since, st["seen"], cfg)]), key=lambda j: j["date"], reverse=True)
    for j in hits:
        j["flags"] = company_flags(j["company"], st, cfg["max_roles_per_company"])

    print("# per source: requests, rows  " + "  ".join(f"{k}={v[0]}/{v[1]}" for k, v in sorted(stats.items())),
          file=sys.stderr)
    print(f"# {len(jobs)} postings, {len(hits)} match since {a.since}", file=sys.stderr)
    if a.json:
        json.dump(hits, sys.stdout, indent=1)
        return
    for j in hits:
        flag = (" | " + ", ".join(j["flags"])) if j["flags"] else ""
        print(f"{j['date']} | {j['source']} | {j['company']} | {j['title']} | {j['location'][:70]} | {j['url']}{flag}")


if __name__ == "__main__":
    main()
