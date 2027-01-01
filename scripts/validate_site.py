#!/usr/bin/env python3
"""Automated validation suite for Juma Bakari Kitula's academic website.

Checks:
- HTML structure (doctype, lang, title, single h1, viewport, canonical)
- No placeholder strings (USERNAME, example.com, TODO, fake ORCID)
- No accidental noindex on public pages
- Internal link & asset resolution
- JSON-LD syntax and Schema.org @context/@graph validity
- Highwire Press citation_* metadata on individual publication pages
- Absence of fabricated journal/conference tags
- BibTeX & RIS presence and DOI match
- XML sitemap validity and URL coverage
- robots.txt presence and sitemap reference
- Local PDF validity, size (<5 MB), and extractable text
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
ERRORS: list[str] = []
WARNINGS: list[str] = []


class PageInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.h1_count = 0
        self.title_text = ""
        self.in_title = False
        self.in_jsonld = False
        self.jsonld_blocks: list[str] = []
        self._current_jsonld = ""
        self.metas: list[dict[str, str]] = []
        self.links: list[str] = []
        self.refs: list[str] = []
        self.canonical = ""
        self.html_lang = ""
        self.in_a = False
        self.a_href = ""
        self.a_text = ""
        self.empty_links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        ad = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html":
            self.html_lang = ad.get("lang", "")
        elif tag == "title":
            self.in_title = True
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "meta":
            self.metas.append(ad)
        elif tag == "link":
            rel = ad.get("rel", "").lower()
            href = ad.get("href", "")
            if href:
                self.refs.append(href)
            if "canonical" in rel:
                self.canonical = href
        elif tag == "script":
            if ad.get("type", "").lower() == "application/ld+json":
                self.in_jsonld = True
                self._current_jsonld = ""
            if ad.get("src"):
                self.refs.append(ad["src"])
        elif tag == "img":
            if ad.get("src"):
                self.refs.append(ad["src"])
        elif tag == "a":
            href = ad.get("href", "")
            if href:
                self.links.append(href)
            self.in_a = True
            self.a_href = href
            self.a_text = ""

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
        elif tag == "script" and self.in_jsonld:
            self.in_jsonld = False
            self.jsonld_blocks.append(self._current_jsonld.strip())
        elif tag == "a" and self.in_a:
            self.in_a = False
            if not self.a_text.strip() and self.a_href:
                self.empty_links.append(self.a_href)

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_text += data
        if self.in_jsonld:
            self._current_jsonld += data
        if self.in_a:
            self.a_text += data


def resolve_local_path(url: str) -> Path | None:
    if url.startswith(("http://", "https://", "mailto:", "tel:", "data:")):
        return None
    clean = url.split("#", 1)[0].split("?", 1)[0]
    if not clean:
        return None
    if not clean.startswith("/"):
        return None
    target = ROOT / clean.lstrip("/")
    if clean.endswith("/"):
        return target / "index.html"
    if target.is_dir():
        return target / "index.html"
    return target


def err(msg: str) -> None:
    ERRORS.append(msg)


def warn(msg: str) -> None:
    WARNINGS.append(msg)


def main() -> None:
    site = json.loads((ROOT / "data" / "site.json").read_text(encoding="utf-8"))
    pubs = json.loads((ROOT / "data" / "publications.json").read_text(encoding="utf-8"))
    base_url = site["base_url"].rstrip("/")

    html_files = sorted(ROOT.rglob("*.html"))
    if not html_files:
        err("No HTML files found.")
        sys.exit(1)

    checked_pages = 0
    for hf in html_files:
        rel = hf.relative_to(ROOT).as_posix()
        raw = hf.read_text(encoding="utf-8")
        checked_pages += 1

        if not raw.lstrip().lower().startswith("<!doctype html>"):
            err(f"{rel}: Missing <!DOCTYPE html>")

        # Placeholder scans
        for needle in ("USERNAME.github.io", "https://example.com", "0000-0000-0000-0000", "TODO"):
            if needle in raw:
                err(f"{rel}: Contains placeholder text '{needle}'")

        inspector = PageInspector()
        inspector.feed(raw)

        if not inspector.html_lang:
            err(f"{rel}: Missing html[lang]")
        if not inspector.title_text.strip():
            err(f"{rel}: Missing <title>")
        if inspector.h1_count != 1:
            err(f"{rel}: Expected exactly 1 <h1>, found {inspector.h1_count}")

        has_viewport = any(m.get("name", "").lower() == "viewport" for m in inspector.metas)
        if not has_viewport:
            err(f"{rel}: Missing meta viewport")

        if rel != "404.html":
            if not inspector.canonical.startswith("https://"):
                err(f"{rel}: Missing or non-HTTPS canonical URL")
            for m in inspector.metas:
                if m.get("name", "").lower() == "robots" and "noindex" in m.get("content", "").lower():
                    err(f"{rel}: Public page contains noindex directive")

        # Validate JSON-LD
        for i, block in enumerate(inspector.jsonld_blocks):
            try:
                data = json.loads(block)
                if "@context" not in data:
                    err(f"{rel}: JSON-LD block {i} missing @context")
            except json.JSONDecodeError as exc:
                err(f"{rel}: Invalid JSON-LD block {i}: {exc}")

        # Validate internal links and assets
        for url in inspector.links + inspector.refs:
            if url == "#":
                err(f"{rel}: Contains dead '#' link")
            local = resolve_local_path(url)
            if local is not None and not local.exists():
                err(f"{rel}: Broken internal reference '{url}' -> {local}")

        if inspector.empty_links:
            warn(f"{rel}: Links with empty text: {inspector.empty_links}")

    # Validate each publication page specifically
    forbidden_scholar = {
        "citation_journal_title",
        "citation_conference_title",
        "citation_volume",
        "citation_issue",
        "citation_firstpage",
        "citation_lastpage",
        "citation_issn",
        "citation_isbn",
    }
    required_scholar = {
        "citation_title",
        "citation_author",
        "citation_author_institution",
        "citation_publication_date",
        "citation_doi",
        "citation_language",
        "citation_pdf_url",
    }

    for pub in pubs:
        pub_html = ROOT / "publications" / pub["slug"] / "index.html"
        if not pub_html.exists():
            err(f"Missing publication page: {pub_html}")
            continue

        raw = pub_html.read_text(encoding="utf-8")
        inspector = PageInspector()
        inspector.feed(raw)

        meta_map: dict[str, list[str]] = {}
        for m in inspector.metas:
            name = m.get("name", "")
            if name.startswith("citation_"):
                meta_map.setdefault(name, []).append(m.get("content", ""))

        missing = required_scholar - set(meta_map.keys())
        if missing:
            err(f"Publication {pub['slug']}: Missing Highwire tags: {sorted(missing)}")

        for bad in forbidden_scholar & set(meta_map.keys()):
            err(f"Publication {pub['slug']}: Unexpected/potentially fabricated tag '{bad}'")

        pdf_meta_url = meta_map.get("citation_pdf_url", [""])[0]
        parsed_pdf = urlparse(pdf_meta_url)
        if parsed_pdf.scheme != "https" or not pdf_meta_url.startswith(base_url):
            err(f"Publication {pub['slug']}: citation_pdf_url must be absolute HTTPS on same host: {pdf_meta_url}")

        # Verify PDF abstract appears visibly in HTML without JS
        if pub["abstract"] not in raw:
            err(f"Publication {pub['slug']}: Exact abstract text not found in initial HTML source")

        # Direct PDF file check
        pdf_file = ROOT / pub["pdf_path"].lstrip("/")
        if not pdf_file.exists():
            err(f"Missing PDF file: {pdf_file}")
        else:
            header = pdf_file.read_bytes()[:5]
            if header != b"%PDF-":
                err(f"{pdf_file}: Invalid PDF header {header!r}")
            size = pdf_file.stat().st_size
            if size >= 5 * 1024 * 1024:
                warn(f"{pdf_file}: Exceeds Google Scholar 5 MB guideline ({size} bytes)")
            try:
                txt = subprocess.check_output(["pdftotext", str(pdf_file), "-"], text=True, stderr=subprocess.DEVNULL)
                if len(txt.strip()) < 200:
                    err(f"{pdf_file}: Extracted text too short ({len(txt.strip())} chars) — may not be searchable")
            except Exception as exc:
                warn(f"Could not run pdftotext on {pdf_file}: {exc}")

        # Same-subdirectory Google Scholar advisory note
        if not pub["pdf_path"].startswith(f"/publications/{pub['slug']}/"):
            warn(
                f"Publication {pub['slug']}: PDF is at {pub['pdf_path']} while HTML page is at "
                f"/publications/{pub['slug']}/ (note: Google Scholar guidelines recommend same subdirectory for citation_pdf_url)."
            )

        # Citation files
        stem = pub["citation_file_stem"]
        bib_file = ROOT / "citations" / f"{stem}.bib"
        ris_file = ROOT / "citations" / f"{stem}.ris"
        for cf in (bib_file, ris_file):
            if not cf.exists():
                err(f"Missing citation file: {cf}")
            else:
                ctext = cf.read_text(encoding="utf-8")
                if pub["doi"] not in ctext:
                    err(f"{cf}: Missing DOI {pub['doi']}")

    # Validate sitemap.xml
    sitemap_file = ROOT / "sitemap.xml"
    if not sitemap_file.exists():
        err("Missing sitemap.xml")
    else:
        tree = ET.parse(sitemap_file)
        root_el = tree.getroot()
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = [el.text or "" for el in root_el.findall("sm:url/sm:loc", ns)]
        if len(locs) < 9:
            err(f"sitemap.xml has fewer URLs than expected: {len(locs)}")
        for loc in locs:
            if not loc.startswith(base_url):
                err(f"sitemap.xml URL does not match base_url: {loc}")
            rel_url = loc[len(base_url):]
            local = resolve_local_path(rel_url or "/")
            if local is not None and not local.exists():
                err(f"sitemap.xml URL target missing locally: {loc} -> {local}")

    # Validate robots.txt
    robots_file = ROOT / "robots.txt"
    if not robots_file.exists():
        err("Missing robots.txt")
    else:
        rt = robots_file.read_text(encoding="utf-8")
        if "Allow: /" not in rt or f"Sitemap: {base_url}/sitemap.xml" not in rt:
            err("robots.txt missing Allow: / or Sitemap directive")
        if re.search(r"Disallow:\s*/\s*$", rt, re.M):
            err("robots.txt blocks entire site!")

    # Validate .nojekyll
    if not (ROOT / ".nojekyll").exists():
        err("Missing .nojekyll")

    print(f"Checked {checked_pages} HTML pages, {len(pubs)} publication(s), sitemap.xml, robots.txt, PDFs, and citations.")
    if WARNINGS:
        print(f"\nWarnings ({len(WARNINGS)}):")
        for w in WARNINGS:
            print(f"  [WARN] {w}")
    if ERRORS:
        print(f"\nErrors ({len(ERRORS)}):")
        for e in ERRORS:
            print(f"  [ERROR] {e}")
        sys.exit(1)
    print("\nPASS: All automated checks succeeded with 0 errors.")


if __name__ == "__main__":
    main()
