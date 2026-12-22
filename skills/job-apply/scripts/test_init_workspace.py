"""Tests for init_workspace.sh: creates the private workspace from templates, never overwrites."""
import os, subprocess

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "init_workspace.sh")
FILES = ["tracker.csv", "profile/facts.md", "profile/answers.md", "profile/config.json",
         "profile/claims_blocklist.txt", "profile/ats_companies.txt"]


def run(ws):
    return subprocess.run(["sh", SCRIPT, str(ws)], capture_output=True, text=True)


def test_creates_every_file(tmp_path):
    ws = tmp_path / "jobs"
    r = run(ws)
    assert r.returncode == 0, r.stderr
    for f in FILES:
        assert (ws / f).is_file(), f
    # bases are built from facts during setup; a raw template copy would ship placeholders
    assert (ws / "profile/cv-bases").is_dir() and not any((ws / "profile/cv-bases").iterdir())
    assert (ws / "tracker.csv").read_text().strip() == \
        "date,company,role,link,channel,track,fit,cv_file,status,next_step,notes"


def test_second_run_keeps_user_edits(tmp_path):
    ws = tmp_path / "jobs"
    run(ws)
    (ws / "profile/facts.md").write_text("my real facts")
    r = run(ws)
    assert r.returncode == 0
    assert (ws / "profile/facts.md").read_text() == "my real facts"
    assert "kept" in r.stdout
