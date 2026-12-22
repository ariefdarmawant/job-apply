"""Tests for check_claims.py. Run: python3 -m pytest scripts -q (from the skill folder)."""
import subprocess, sys, os
import check_claims as cc

HERE = os.path.dirname(os.path.abspath(__file__))


def reasons(tmp_path, text, name="cv.html", blocklist=None):
    f = tmp_path / name
    f.write_text(text)
    bl = None
    if blocklist is not None:
        bl = tmp_path / "claims_blocklist.txt"
        bl.write_text(blocklist)
    return [r for _, r, _ in cc.check([str(f)], cc.load_blocklist(str(bl) if bl else None))]


def test_slop_and_em_dash(tmp_path):
    rs = reasons(tmp_path, "<p>Leveraged Go \u2014 to ship a seamless API.</p>")
    assert "em dash" in rs and "buzzword" in rs


def test_unfilled_template_placeholder(tmp_path):
    assert "unfilled template placeholder" in reasons(tmp_path, "<h1>{{FULL_NAME}}</h1>")


def test_user_blocklist_matches_text_not_markup(tmp_path):
    bl = "# my overclaims\n\nwrote the (payments|billing) engine :: a teammate wrote it; say 'extended'\n"
    rs = reasons(tmp_path, "<li>Wrote the <b>billing</b> engine</li>".replace("<b>", "").replace("</b>", ""), blocklist=bl)
    assert rs == ["a teammate wrote it; say 'extended'"]
    assert reasons(tmp_path, '<li class="wrote the billing engine">Extended it</li>', blocklist=bl) == []


def test_missing_blocklist_is_fine_and_clean_file_passes(tmp_path):
    assert cc.load_blocklist(str(tmp_path / "nope.txt")) == []
    f = tmp_path / "answers.md"
    f.write_text("Built the order API in Go and moved it to Postgres.\n")
    r = subprocess.run([sys.executable, os.path.join(HERE, "check_claims.py"), "--blocklist", str(tmp_path / "nope.txt"), str(f)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_bad_blocklist_line_is_reported_not_crash(tmp_path):
    rules = cc.load_blocklist_text("([unclosed :: broken\nok rule :: fine\n")
    assert [r for _, r in rules] == ["fine"]


def test_html_comments_are_not_checked(tmp_path):
    # the CV template's header comment mentions {{...}}; it never reaches a recruiter
    assert reasons(tmp_path, "<!-- saved as cv-bases/<track>.html.\n Replace every {{...}} -->\n<h1>Dana Okafor</h1>") == []


def test_blocklist_found_from_the_checked_files_workspace(tmp_path, monkeypatch):
    monkeypatch.delenv("JOB_APPLY_HOME", raising=False)
    ws = tmp_path / "my-search"
    (ws / "profile").mkdir(parents=True)
    (ws / "profile" / "claims_blocklist.txt").write_text("built the rate limiter :: a teammate wrote it\n")
    app = ws / "2026-12-22_Acme_Backend"
    app.mkdir()
    (app / "cv.html").write_text("<li>Built the rate limiter</li>")
    r = subprocess.run([sys.executable, os.path.join(HERE, "check_claims.py"), str(app / "cv.html")], capture_output=True, text=True)
    assert r.returncode == 1 and "a teammate wrote it" in r.stdout
