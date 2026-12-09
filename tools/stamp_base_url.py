#!/usr/bin/env python3
"""Stamp the site's base URL into the spots that genuinely require an absolute URL,
and its published contact email from the one contact constant.

The base URL lives in exactly one place: ``base_url`` in ``site.config.json``.
Every internal link in the pages is relative, so pages carry no host at all.
Only the files in STAMPED_FILES may contain the base, because their consumers
require absolute URLs: index.html (canonical link, og:url / og:image,
JSON-LD ``url``, and the copy-paste invite texts, which must carry a complete
URL when pasted elsewhere) and publish.json (the external showcase manifest).

Usage: edit ``base_url`` in site.config.json, run this script, commit the
result. The script finds the base currently stamped in index.html's canonical
tag and rewrites that exact string to the configured base in every stamped
file, so it is idempotent and safe to re-run. Cross-site URLs in the same
files (e.g. the author's andrewdhorowitz.com URL in the JSON-LD) use a
different string and are never touched.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAMPED_FILES = [
    "index.html",
    "publish.json",
]


def main() -> int:
    config = json.loads((ROOT / "site.config.json").read_text())
    base = config["base_url"].rstrip("/")
    contact = config["contact_email"]
    index = (ROOT / "index.html").read_text()
    m = re.search(r'rel="canonical" href="(https?://[^/"]+)', index)
    if not m:
        print("FAIL: no absolute canonical href found in index.html", file=sys.stderr)
        return 1
    current = m.group(1)
    total = 0
    for rel in STAMPED_FILES:
        p = ROOT / rel
        text = p.read_text()
        n = text.count(current)
        if current != base:
            text = text.replace(current, base)
            p.write_text(text)
        total += n
        print(f"{rel}: {n} absolute reference(s) governed by base_url")
    print(f"base_url = {base} (was {current}); {total} stamped reference(s)")
    # Published contact email: the footer mailboxes on the legacy
    # personal host derive from contact_email (the personal-class
    # default declared in fleet-kit's fleet-identity.json).
    for rel in ("index.html", "404.html"):
        p = ROOT / rel
        text = p.read_text()
        stamped = re.sub(r"\b(?:hello|andrew)@andrewdhorowitz\.com\b", contact, text)
        if stamped != text:
            p.write_text(stamped)
    print(f"contact email governed by contact_email = {contact}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
