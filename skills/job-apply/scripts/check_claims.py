#!/usr/bin/env python3
"""Flag overclaims and AI-writing tells in CV / answer files before they go out.

Usage: check_claims.py [--blocklist FILE] <file> [<file> ...]   exit 1 if anything is flagged.

Two kinds of pattern:
  - built in: em dashes, buzzwords, chatbot phrasing, unfilled {{PLACEHOLDERS}} from the CV template.
  - yours: <workspace>/profile/claims_blocklist.txt (found by walking up from the checked file),
    one rule per line as  `regex :: reason`.
    Add a rule every time a check (git history, a reference, your own memory) disproves a claim,
    so the same overclaim can never slip back into a later CV.
"""
import argparse, html, os, re, sys

WORKSPACE = os.path.expanduser(os.environ.get("JOB_APPLY_HOME", "~/Documents/job-applications"))
DEFAULT_BLOCKLIST = os.path.join(WORKSPACE, "profile", "claims_blocklist.txt")

BUILT_IN = [
    (r"\u2014", "em dash"),
    (r"\b(leverag(e|ed|es|ing)|seamless(ly)?|robust|cutting-edge|game-?changer|delve|unlock|elevate|empower|"
     r"passionate|synerg|spearhead(ed)?|world-class|best-in-class|dynamic team)", "buzzword"),
    (r"\b(i hope this|let me know|feel free|as an ai)\b", "chatbot phrasing"),
    (r"it'?s not just|not only .{0,40} but also", "negative parallelism"),
    (r"\{\{[^}]*\}\}", "unfilled template placeholder"),
]


def load_blocklist_text(text):
    rules = []
    for n, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        rx, _, why = line.partition(" :: ")
        try:
            rules.append((re.compile(rx.strip(), re.I), why.strip() or rx.strip()))
        except re.error as e:
            print(f"claims_blocklist line {n} skipped, bad regex: {e}", file=sys.stderr)
    return rules


def load_blocklist(path):
    if not path or not os.path.exists(path):
        return []
    with open(path) as f:
        return load_blocklist_text(f.read())


def find_blocklist(path):
    """Walk up from a checked file to the workspace that holds profile/claims_blocklist.txt."""
    d = os.path.dirname(os.path.abspath(path))
    while True:
        cand = os.path.join(d, "profile", "claims_blocklist.txt")
        if os.path.exists(cand):
            return cand
        parent = os.path.dirname(d)
        if parent == d:
            return DEFAULT_BLOCKLIST
        d = parent


def text_of(path):
    with open(path, errors="ignore") as f:
        s = f.read()
    if path.endswith((".html", ".htm")):
        s = re.sub(r"<!--.*?-->", " ", s, flags=re.S)  # comments never reach a recruiter
        s = re.sub(r"<(style|script).*?</\1>", " ", s, flags=re.S | re.I)
        s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return s


def check(paths, user_rules):
    rules = [(re.compile(rx, re.I), why) for rx, why in BUILT_IN] + user_rules
    hits = []
    for p in paths:
        t = text_of(p)
        for rx, why in rules:
            for m in rx.finditer(t):
                hits.append((p, why, t[max(0, m.start() - 60): m.end() + 60].replace("\n", " ")))
    return hits


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--blocklist", help="default: profile/claims_blocklist.txt of the workspace the files sit in")
    ap.add_argument("files", nargs="+")
    a = ap.parse_args(argv)
    hits = check(a.files, load_blocklist(a.blocklist or find_blocklist(a.files[0])))
    for p, why, snip in hits:
        print(f"{p}: [{why}] ...{snip}...")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())

# ponytail: regex list, not a parser. Precision comes from the user's own blocklist growing over time.
