#!/usr/bin/env python3
"""Build-time PostHog injection for ClickCabinet's static GitHub Pages site."""
from __future__ import annotations
import json
import os
import re
import sys
from pathlib import Path

BASE_URL = "https://sunburnedasian.github.io/UnderKB/"
MARKER = "<!-- clickcabinet-posthog -->"
PRIVACY = """
<section id="cc-analytics-privacy" aria-labelledby="cc-analytics-heading" style="max-width:760px;margin:2.5rem auto;padding:1.25rem;border:1px solid #d8d8d8;border-radius:12px;line-height:1.6">
  <h2 id="cc-analytics-heading">Website analytics</h2>
  <p>ClickCabinet uses PostHog for optional site analytics. No analytics events are sent until you choose “Allow analytics”. If accepted, analytics may include page paths, browser and device details, referral and campaign information, approximate location, performance measurements, and which tool actions were used.</p>
  <p>Our custom tool events record file counts, aggregate file sizes and file extensions, but do not send file names, file contents, text typed into tools, or the actual words entered into the tool search. IP addresses are anonymized in the PostHog project. Session recordings and browser console-log capture are disabled.</p>
  <p>After you accept, PostHog may use browser storage to distinguish visits and returning browsers. You can reject or later disable analytics on this browser, or enable it again, using the controls below.</p>
  <div style="display:flex;flex-wrap:wrap;gap:.6rem;margin:.8rem 0">
    <button id="cc-analytics-opt-out" type="button">Disable analytics on this browser</button>
    <button id="cc-analytics-opt-in" type="button">Enable analytics on this browser</button>
  </div>
  <p id="cc-analytics-status" role="status" aria-live="polite"></p>
</section>
"""

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: inject_posthog.py SITE_DIRECTORY", file=sys.stderr)
        return 2
    root = Path(sys.argv[1])
    token = os.getenv("POSTHOG_PROJECT_TOKEN", "").strip()
    api_host = os.getenv("POSTHOG_API_HOST", "").strip().rstrip("/")
    if not token or not api_host:
        print("::error::Missing GitHub Actions variables POSTHOG_PROJECT_TOKEN and/or POSTHOG_API_HOST.")
        return 2
    if not token.startswith("phc_") or any(c in token for c in '"<>'):
        print("Invalid POSTHOG_PROJECT_TOKEN.", file=sys.stderr)
        return 2
    if not api_host.startswith("https://") or any(c in api_host for c in '"<>'):
        print("POSTHOG_API_HOST must be an HTTPS URL.", file=sys.stderr)
        return 2

    template_path = Path(".github/scripts/posthog.template.js")
    template = template_path.read_text(encoding="utf-8")
    client = template.replace("__POSTHOG_PROJECT_TOKEN__", json.dumps(token))
    client = client.replace("__POSTHOG_API_HOST__", json.dumps(api_host))
    asset = root / "assets" / "posthog.js"
    asset.parent.mkdir(parents=True, exist_ok=True)
    asset.write_text(client, encoding="utf-8")

    tag = f'\n{MARKER}\n<script defer src="{BASE_URL}assets/posthog.js"></script>\n'
    injected = 0
    for page in root.rglob("*.html"):
        source = page.read_text(encoding="utf-8")
        if MARKER in source:
            continue
        match = re.search(r"</head\s*>", source, flags=re.IGNORECASE)
        if not match:
            print(f"Skipping HTML without </head>: {page}")
            continue
        source = source[:match.start()] + tag + source[match.start():]
        if page.parent.name == "privacy":
            body = re.search(r"</body\s*>", source, flags=re.IGNORECASE)
            if body:
                source = source[:body.start()] + PRIVACY + source[body.start():]
        page.write_text(source, encoding="utf-8")
        injected += 1

    if injected == 0:
        print("No HTML pages received PostHog injection.", file=sys.stderr)
        return 2
    print(f"Injected PostHog into {injected} HTML pages.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
