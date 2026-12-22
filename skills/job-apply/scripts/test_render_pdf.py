"""Tests for render_pdf.sh. Needs Chrome or Chromium; skipped when neither is found."""
import os, shutil, subprocess
import pytest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "render_pdf.sh")
HAS_CHROME = any(os.path.exists(p) for p in ["/Applications/Google Chrome.app", "/Applications/Chromium.app"]) or \
    any(shutil.which(b) for b in ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser"]) or \
    bool(os.environ.get("CHROME"))


@pytest.mark.skipif(not HAS_CHROME, reason="no Chrome/Chromium")
def test_renders_counts_pages_and_refuses_overwrite(tmp_path):
    html = tmp_path / "cv.html"
    html.write_text("<html><body><h1>Test</h1>" + "<p style='page-break-after:always'>a</p><p>b</p></body></html>")
    out = tmp_path / "cv.pdf"
    r = subprocess.run(["sh", SCRIPT, str(html), str(out)], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == "pages: 2"
    again = subprocess.run(["sh", SCRIPT, str(html), str(out)], capture_output=True, text=True)
    assert again.returncode == 1 and "refusing to overwrite" in again.stderr


def test_missing_input_fails_cleanly(tmp_path):
    r = subprocess.run(["sh", SCRIPT, str(tmp_path / "nope.html"), str(tmp_path / "x.pdf")], capture_output=True, text=True)
    assert r.returncode != 0 and "no such file" in r.stderr.lower()
