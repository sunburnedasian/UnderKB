#!/usr/bin/env python3
"""Generate a sitemap for every published, indexable ClickCabinet page."""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

BASE_URL = "https://sunburnedasian.github.io/UnderKB/"
SITEMAP_URL = BASE_URL + "sitemap.xml"
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
ET.register_namespace("", NS)


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: generate_sitemap.py SITE_DIRECTORY", file=sys.stderr)
        return 2

    root = Path(sys.argv[1])
    if not (root / "index.html").is_file():
        raise RuntimeError("Published site root does not contain index.html.")

    urls: set[str] = set()
    for page in sorted(root.rglob("*.html")):
        if page.name.lower() != "index.html":
            # Error pages and standalone verification files are not landing pages.
            continue

        html = page.read_text(encoding="utf-8")
        head = re.search(r"<head\\b[^>]*>(.*?)</head\\s*>", html, flags=re.I | re.S)
        if head and re.search(
            r'<meta\\b[^>]*name=["\\']robots["\\'][^>]*content=["\\'][^"\\']*noindex',
            head.group(1),
            flags=re.I,
        ):
            continue

        relative = page.parent.relative_to(root).as_posix()
        url = BASE_URL if relative == "." else BASE_URL + relative.rstrip("/") + "/"
        urls.add(url)

    if BASE_URL not in urls:
        raise RuntimeError("Homepage is missing from the generated sitemap.")
    if len(urls) < 20:
        raise RuntimeError(f"Expected at least 20 indexable pages, found {len(urls)}.")

    urlset = ET.Element(f"{{{NS}}}urlset")
    for url in sorted(urls):
        entry = ET.SubElement(urlset, f"{{{NS}}}url")
        ET.SubElement(entry, f"{{{NS}}}loc").text = url

    ET.indent(urlset, space="  ")
    ET.ElementTree(urlset).write(
        root / "sitemap.xml",
        encoding="utf-8",
        xml_declaration=True,
    )

    robots = root / "robots.txt"
    if not robots.is_file():
        raise RuntimeError("robots.txt is missing from the published site.")
    lines = robots.read_text(encoding="utf-8").splitlines()
    sitemap_lines = [line for line in lines if not line.strip().lower().startswith("sitemap:")]
    sitemap_lines.append("Sitemap: " + SITEMAP_URL)
    robots.write_text("\\n".join(sitemap_lines).rstrip() + "\\n", encoding="utf-8")

    # Re-read the XML to catch malformed output before deploying.
    parsed = ET.parse(root / "sitemap.xml")
    locs = [
        node.text
        for node in parsed.findall(f".//{{{NS}}}loc")
        if node.text
    ]
    if len(locs) != len(urls) or len(set(locs)) != len(urls):
        raise RuntimeError("Generated sitemap failed URL count/uniqueness validation.")

    print(f"Generated sitemap.xml with {len(urls)} indexable pages.")
    print("Added the sitemap URL to robots.txt.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
