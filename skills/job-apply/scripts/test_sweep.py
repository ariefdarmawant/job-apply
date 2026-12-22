"""Tests for sweep.py. Run: python3 -m pytest scripts -q (from the skill folder)."""
import csv, datetime as dt
import sweep

# A user based in Kenya who also accepts onsite in Germany, not senior yet.
CFG = sweep.compile_cfg({
    "ok_regions": r"anywhere|worldwide|global|emea|africa|kenya|nairobi|germany|berlin|munich|(gmt|utc) ?\+ ?[1-4]",
    "eligible_countries": ["Kenya"],
    "seniority_exclude": r"senior|\bsr\.?\b|staff|principal|\blead\b|head|director|manager|architect",
})

RSS = """<?xml version="1.0"?><rss><channel>
<item><title>Acme: Backend Engineer</title><region>Anywhere in the World</region>
<link>https://weworkremotely.com/x/1</link><pubDate>Mon, 14 Dec 2026 10:00:00 +0000</pubDate>
<description>Go and Postgres</description></item>
</channel></rss>"""


def test_ashby_parses_remote_and_secondary_locations():
    d = {"jobs": [{"title": "Backend Engineer", "location": "Berlin", "isRemote": True,
                   "secondaryLocations": [{"location": "Tokyo"}],
                   "publishedAt": "2026-12-12T00:00:00Z", "jobUrl": "https://jobs.ashbyhq.com/a/1"}]}
    [j] = sweep.parse_ashby("acme", d)
    assert j["company"] == "acme" and j["remote"] is True
    assert "Tokyo" in j["location"] and j["date"] == "2026-12-12"


def test_greenhouse_and_lever():
    gh = {"jobs": [{"title": "Software Engineer", "location": {"name": "Remote - APAC"},
                    "first_published": "2026-12-11T00:00:00Z", "absolute_url": "https://g/1"}]}
    assert sweep.parse_greenhouse("acme", gh)[0]["location"] == "Remote - APAC"
    lv = [{"text": "Platform Engineer", "createdAt": 1797200000000, "workplaceType": "remote",
           "categories": {"location": "Remote", "allLocations": ["Remote"]}, "hostedUrl": "https://l/1"}]
    j = sweep.parse_lever("acme", lv)[0]
    assert j["remote"] is True and j["date"].startswith("2026-12")


def test_remote_boards():
    rt = {"jobs": [{"title": "Go Developer", "company_name": "X ", "candidate_required_location": "Worldwide",
                    "publication_date": "2026-12-11T20:18:13", "url": "https://remotive.com/1"}]}
    assert sweep.parse_remotive(rt)[0]["company"] == "X"
    ro = [{"legal": "terms"}, {"position": "Backend Engineer", "company": "Y", "location": "Worldwide",
                               "date": "2026-12-14T11:20:21+00:00", "url": "https://remoteok.com/1"}]
    assert len(sweep.parse_remoteok(ro)) == 1
    wn = [{"title": "Full-stack Developer", "company_name": "Z", "location": "Asia-Pacific",
           "pub_date": "2026-12-15T04:40:35-05:00", "url": "https://wn/1"}]
    assert sweep.parse_workingnomads(wn)[0]["date"] == "2026-12-15"


def test_himalayas_home_country_in_restrictions_is_eligible():
    d = {"jobs": [
        {"title": "Backend Engineer", "companyName": "A", "locationRestrictions": ["Kenya", "Nigeria"],
         "pubDate": 1797339821, "applicationLink": "https://h/1"},
        {"title": "Backend Engineer", "companyName": "B", "locationRestrictions": ["Poland"],
         "pubDate": 1797339821, "applicationLink": "https://h/2"},
        {"title": "Backend Engineer", "companyName": "C", "locationRestrictions": [],
         "pubDate": 1797339821, "applicationLink": "https://h/3"}]}
    a, b, c = sweep.parse_himalayas(d, CFG)
    assert a["eligible"] is True and b["eligible"] is False and c["eligible"] is True


def test_rss_parses_region_and_company_from_title():
    [j] = sweep.parse_rss("wwr", RSS)
    assert j["company"] == "Acme" and j["title"] == "Backend Engineer"
    assert j["location"] == "unverified WWR region" and j["date"] == "2026-12-14"


def _job(**kw):
    base = dict(source="x", company="c", title="Backend Engineer", location="Remote", remote=None,
                date="2026-12-14", url="https://u/1", eligible=None)
    base.update(kw)
    return base


def test_keep_filters():
    keep = lambda **kw: sweep.keep(_job(**kw), since="2026-12-10", seen_urls=set(), cfg=CFG)
    assert keep() is True
    assert keep(title="Senior Backend Engineer") is False
    assert keep(title="Account Manager") is False
    assert keep(date="2026-12-01") is False
    assert keep(location="Remote - US only") is False
    assert keep(location="London") is False
    assert keep(location="London", remote=True) is False  # remote within the UK
    assert keep(location="Poland", eligible=False) is False
    assert keep(location="Poland, Kenya", eligible=True) is True
    assert sweep.keep(_job(), since="2026-12-10", seen_urls={"https://u/1"}, cfg=CFG) is False


def test_dedupe_by_url_and_company_title():
    jobs = [_job(), _job(source="y"), _job(url="https://u/2", company="C ", title="backend engineer")]
    assert len(sweep.dedupe(jobs)) == 1


def test_liveness_api_targets():
    assert sweep.liveness_api("https://jobs.ashbyhq.com/acme/1234-ab") == ("ashby", "acme", "1234-ab")
    assert sweep.liveness_api("https://job-boards.greenhouse.io/acme/jobs/987") == ("gh", "acme", "987")
    assert sweep.liveness_api("https://boards.greenhouse.io/acme/jobs/987?x=1") == ("gh", "acme", "987")
    assert sweep.liveness_api("https://jobs.lever.co/acme/5f3a-11") == ("lever", "acme", "5f3a-11")
    assert sweep.liveness_api("https://example.com/careers/1") is None


def test_closed_page_text():
    assert sweep.looks_closed("Sorry, this job is no longer accepting applications")
    assert sweep.looks_closed("The position has been filled.")
    assert not sweep.looks_closed("Apply for this job. We are hiring a Backend Engineer")


def test_rss_tolerates_bare_ampersand():
    bad = RSS.replace("<description>", '<enclosure url="https://a/b?s=200&v=4"/><description>')
    assert len(sweep.parse_rss("rwfa", bad)) == 1


def test_keep_rejects_country_locked_remote():
    keep = lambda **kw: sweep.keep(_job(**kw), since="2026-12-10", seen_urls=set(), cfg=CFG)
    for loc in ["Remote - US", "Remote, AMER", "Remote, APAC", "Remote - United States", "Remote - USA",
                "Remote, United Kingdom", "Europe", "United Kingdom ; Dublin ; Spain"]:
        assert keep(location=loc) is False, loc
    assert keep(location="San Francisco", remote=True) is False  # Ashby isRemote within one country
    for loc in ["Remote, EMEA", "Anywhere in the World", "Berlin; Munich",
                "Nairobi, Kenya", "Remote", "Worldwide", "Remote (UTC+3)"]:
        assert keep(location=loc) is True, loc
    assert keep(location="", remote=True) is True


def test_keep_skips_gig_platforms_and_non_software_engineering():
    keep = lambda **kw: sweep.keep(_job(**kw), since="2026-12-10", seen_urls=set(), cfg=CFG)
    assert keep(company="Mercor", title="Go Engineer - Codebase Expert") is False
    assert keep(title="Structural Engineer, Data Center Infrastructure") is False


def test_rwfa_items_are_anywhere():
    [j] = sweep.parse_rss("realworkfromanywhere", RSS.replace("<region>Anywhere in the World</region>", ""))
    assert j["location"] == "Anywhere"


def test_rss_country_geolock_beats_region():
    geo = RSS.replace("</region>", "</region><country>🇵🇱 Poland</country>")
    [j] = sweep.parse_rss("wwr", geo)
    assert "Poland" in j["location"]
    assert sweep.keep(j, since="2026-12-10", seen_urls=set(), cfg=CFG) is False


def test_seen_urls_ignore_query_and_trailing_slash():
    j = _job(url="https://himalayas.app/companies/x/jobs/y?utm_source=api")
    assert sweep.keep(j, since="2026-12-10", seen_urls={sweep.norm_url("https://himalayas.app/companies/x/jobs/y/")}, cfg=CFG) is False
    assert sweep.norm_url("https://Jobs.Lever.co/a/1?lever-source=x#top") == "https://jobs.lever.co/a/1"


def test_wwr_anywhere_without_country_is_unverified():
    [j] = sweep.parse_rss("wwr", RSS)  # region "Anywhere in the World", no <country>
    assert sweep.keep(j, since="2026-12-10", seen_urls=set(), cfg=CFG) is False
    asia = RSS.replace("Anywhere in the World", "Africa Only")
    [k] = sweep.parse_rss("wwr", asia)
    assert sweep.keep(k, since="2026-12-10", seen_urls=set(), cfg=CFG) is True


def test_defaults_are_worldwide_remote_and_keep_seniority():
    keep = lambda **kw: sweep.keep(_job(**kw), since="2026-12-10", seen_urls=set())  # built-in defaults
    assert keep() is True                                   # plain "Remote"
    assert keep(location="Worldwide") is True
    assert keep(location="Tokyo") is False              # no home region configured
    assert keep(title="Senior Backend Engineer") is True    # seniority filter is opt-in
    assert keep(title="Account Executive") is False


def test_config_file_overrides_defaults(tmp_path):
    p = tmp_path / "config.json"
    p.write_text('{"ok_regions": "portugal|lisbon|europe", "title_include": "engineer|analyst"}')
    cfg = sweep.load_config(str(p))
    keep = lambda **kw: sweep.keep(_job(**kw), since="2026-12-10", seen_urls=set(), cfg=cfg)
    assert keep(location="Lisbon, Portugal") is True
    assert keep(title="Data Analyst", location="Remote") is True
    assert sweep.load_config(str(tmp_path / "missing.json"))["title_include"].pattern == sweep.DEFAULTS["title_include"]


def test_himalayas_without_countries_only_takes_unrestricted():
    d = {"jobs": [{"title": "Backend Engineer", "companyName": "A", "locationRestrictions": ["Kenya"],
                   "pubDate": 1797339821, "applicationLink": "https://h/1"}]}
    [j] = sweep.parse_himalayas(d, sweep.compile_cfg({}))
    assert j["eligible"] is False


def test_tracker_state_flags_cooldown_and_role_count(tmp_path):
    p = tmp_path / "tracker.csv"
    today = dt.date(2026, 12, 20)
    rows = [("2026-11-01", "Acme", "rejected", "https://a/1"), ("2026-06-01", "Old Co", "rejected", "https://o/1"),
            ("2026-12-01", "Beta", "submitted", "https://b/1"), ("2026-12-02", "Beta", "submitted", "https://b/2"),
            ("2026-12-03", "Gamma", "skipped", "https://g/1")]
    with open(p, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(sweep.TRACKER_COLUMNS)
        for d, c, st, u in rows:
            w.writerow([d, c, "Engineer", u, "", "", "", "", st, "", ""])
    st = sweep.tracker_state(str(p), cooldown_days=90, today=today)
    assert sweep.norm_url("https://g/1") in st["seen"]
    assert st["roles"] == {"acme": 1, "old co": 1, "beta": 2}         # skipped rows do not count
    assert set(st["cooldown"]) == {"acme"}                              # Old Co is past 90 days
    assert sweep.company_flags("Beta", st, max_roles=2) == ["MAX-ROLES 2/2"]
    assert sweep.company_flags("ACME ", st, max_roles=2)[0].startswith("COOLDOWN until 2027-01-30")
    assert sweep.company_flags("New", st, max_roles=2) == []
