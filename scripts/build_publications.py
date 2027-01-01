#!/usr/bin/env python3
"""Generate static publication pages, publications index, BibTeX/RIS files,
sitemap.xml, and robots.txt from data/site.json and data/publications.json.

Zero external dependencies (Python 3 standard library only).
Run from repository root:
    python3 scripts/build_publications.py
"""

from __future__ import annotations

import html
import json
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
PUBS_DIR = ROOT / "publications"
CITATIONS_DIR = ROOT / "citations"


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def nav_html(active: str) -> str:
    items = [
        ("Home", "/", "home"),
        ("Research", "/research/", "research"),
        ("Publications", "/publications/", "publications"),
        ("Projects", "/projects/", "projects"),
        ("Experience", "/experience/", "experience"),
        ("CV", "/cv/", "cv"),
        ("Contact", "/contact/", "contact"),
    ]
    links = []
    for label, href, key in items:
        current = ' aria-current="page"' if key == active else ""
        links.append(f'          <li><a href="{href}"{current}>{esc(label)}</a></li>')
    return "\n".join(links)


def header_html(site: dict[str, Any], active: str) -> str:
    return f"""  <a class="skip-link" href="#main-content">Skip to main content</a>
  <header class="site-header">
    <div class="container header-inner">
      <a class="site-brand" href="/">{esc(site["short_brand"])}</a>
      <div class="nav-wrap">
        <div class="header-controls">
          <button type="button" id="theme-toggle" class="icon-btn theme-toggle" aria-label="Switch to dark mode" aria-pressed="false">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>
            <span class="theme-label">Dark</span>
          </button>
          <button type="button" id="menu-toggle" class="icon-btn menu-toggle" aria-label="Toggle navigation menu" aria-expanded="false" aria-controls="primary-nav">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
            <span>Menu</span>
          </button>
        </div>
      </div>
      <nav id="primary-nav" class="site-nav" aria-label="Primary navigation">
        <ul>
{nav_html(active)}
        </ul>
      </nav>
    </div>
  </header>"""


def footer_html(site: dict[str, Any]) -> str:
    profiles = site.get("profiles", {})
    links = [
        '<li><a href="/about/">About</a></li>',
        '<li><a href="/research/">Research</a></li>',
        '<li><a href="/publications/">Publications</a></li>',
        '<li><a href="/cv/">CV</a></li>',
        '<li><a href="/contact/">Contact</a></li>',
    ]
    if profiles.get("linkedin"):
        links.append(f'<li><a href="{esc(profiles["linkedin"])}" rel="me noopener">LinkedIn</a></li>')
    if profiles.get("github"):
        links.append(f'<li><a href="{esc(profiles["github"])}" rel="me noopener">GitHub</a></li>')
    links.append(f'<li><a href="mailto:{esc(site["email"])}">Email</a></li>')
    links_joined = "\n        ".join(links)
    return f"""  <footer class="site-footer">
    <div class="container footer-inner">
      <div>
        <strong>{esc(site["name"])}</strong> &middot; {esc(site["affiliation_full"])}
        <p class="footer-note">Static academic research portfolio &middot; No tracking cookies &middot; Last built {date.today().isoformat()}.</p>
      </div>
      <ul class="footer-links" aria-label="Footer links">
        {links_joined}
      </ul>
    </div>
  </footer>
  <script src="/assets/js/main.js" defer></script>"""


def generate_bibtex(pub: dict[str, Any]) -> str:
    author_str = " and ".join(a["citation_name"] for a in pub["authors"])
    lines = [
        f'@misc{{{pub["id"]},',
        f'  author    = {{{author_str}}},',
        f'  title     = {{{pub["title"]}}},',
        f'  year      = {{{pub["year"]}}},',
        f'  month     = {{jan}},',
        f'  publisher = {{{pub["publisher"]}}},',
        f'  version   = {{{pub["version"]}}},',
        f'  doi       = {{{pub["doi"]}}},',
        f'  url       = {{{pub["doi_url"]}}},',
        f'  note      = {{{pub.get("bibtex_note", pub["publication_type"])}}}',
        "}",
    ]
    return "\n".join(lines) + "\n"


def generate_ris(pub: dict[str, Any], site: dict[str, Any]) -> str:
    base_url = site["base_url"].rstrip("/")
    page_url = f'{base_url}/publications/{pub["slug"]}/'
    pdf_url = f'{base_url}{pub["pdf_path"]}'
    lines = [
        "TY  - RPRT",
        f'TI  - {pub["title"]}',
    ]
    for a in pub["authors"]:
        lines.append(f'AU  - {a["citation_name"]}')
    lines.extend([
        f'PY  - {pub["year"]}',
        f'DA  - {pub["publication_date_scholar"]}',
        f'PB  - {pub["publisher"]}',
        f'DO  - {pub["doi"]}',
        f'UR  - {pub["doi_url"]}',
        f'L1  - {pdf_url}',
        f'L2  - {page_url}',
        f'LA  - {pub["language"]}',
        f'M3  - {pub["publication_type"]}',
        f'ET  - {pub["version"]}',
        f'AB  - {pub["abstract"]}',
    ])
    for kw in pub.get("keywords", []):
        lines.append(f"KW  - {kw}")
    if pub.get("license_url"):
        lines.append(f'N1  - License: {pub["license_name"]} ({pub["license_url"]})')
    lines.append(f'N1  - Peer-review status: {pub["peer_review_status"]}.')
    lines.append("ER  - ")
    return "\n".join(lines) + "\n"


def build_pub_jsonld(pub: dict[str, Any], site: dict[str, Any]) -> str:
    base_url = site["base_url"].rstrip("/")
    page_url = f'{base_url}/publications/{pub["slug"]}/'
    pdf_url = f'{base_url}{pub["pdf_path"]}'

    authors_ld = []
    for a in pub["authors"]:
        authors_ld.append({
            "@type": "Person",
            "name": a["full_name"],
            "givenName": a["given_name"],
            "familyName": a["family_name"],
            "affiliation": {
                "@type": "CollegeOrUniversity",
                "name": a["institution"],
            },
            "url": f"{base_url}/",
        })

    article_ld: dict[str, Any] = {
        "@type": pub.get("resource_type_schema", "ScholarlyArticle"),
        "@id": f"{page_url}#publication",
        "headline": pub["title"],
        "name": pub["title"],
        "author": authors_ld,
        "datePublished": pub["publication_date"],
        "dateModified": pub["publication_date"],
        "inLanguage": pub["language"],
        "abstract": pub["abstract"],
        "description": pub["abstract"],
        "keywords": pub.get("keywords", []),
        "genre": pub["publication_type"],
        "version": pub["version"],
        "creativeWorkStatus": f'{pub["publication_status"]} ({pub["peer_review_status"]})',
        "isAccessibleForFree": True,
        "url": page_url,
        "mainEntityOfPage": page_url,
        "sameAs": [pub["doi_url"], pub["repository_url"]],
        "publisher": {
            "@type": "Organization",
            "name": pub["publisher"],
            "url": "https://zenodo.org",
        },
        "identifier": {
            "@type": "PropertyValue",
            "propertyID": "DOI",
            "value": pub["doi"],
        },
        "encoding": {
            "@type": "MediaObject",
            "contentUrl": pdf_url,
            "encodingFormat": "application/pdf",
            "name": pub["pdf_filename"],
            "contentSize": f'{pub["pdf_size_bytes"]} B',
        },
    }
    if pub.get("license_url"):
        article_ld["license"] = pub["license_url"]

    breadcrumb_ld = {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": 1,
                "name": "Home",
                "item": f"{base_url}/",
            },
            {
                "@type": "ListItem",
                "position": 2,
                "name": "Publications",
                "item": f"{base_url}/publications/",
            },
            {
                "@type": "ListItem",
                "position": 3,
                "name": pub.get("short_title", pub["title"]),
                "item": page_url,
            },
        ],
    }

    graph = {
        "@context": "https://schema.org",
        "@graph": [article_ld, breadcrumb_ld],
    }
    return json.dumps(graph, indent=2, ensure_ascii=False)


def render_publication_page(pub: dict[str, Any], site: dict[str, Any]) -> str:
    base_url = site["base_url"].rstrip("/")
    page_url = f'{base_url}/publications/{pub["slug"]}/'
    pdf_url = f'{base_url}{pub["pdf_path"]}'
    og_image_url = f'{base_url}{site["og_image"]}'
    stem = pub["citation_file_stem"]
    bib_path = f"/citations/{stem}.bib"
    ris_path = f"/citations/{stem}.ris"
    bibtex_text = generate_bibtex(pub).strip()
    ris_text = generate_ris(pub, site).strip()

    # Highwire Press meta tags (strictly verified, no invented journal/conference fields)
    citation_meta_lines = [
        f'  <meta name="citation_title" content="{esc(pub["title"])}">',
    ]
    for a in pub["authors"]:
        citation_meta_lines.append(f'  <meta name="citation_author" content="{esc(a["citation_name"])}">')
        citation_meta_lines.append(f'  <meta name="citation_author_institution" content="{esc(a["institution"])}">')
    citation_meta_lines.extend([
        f'  <meta name="citation_publication_date" content="{esc(pub["publication_date_scholar"])}">',
        f'  <meta name="citation_online_date" content="{esc(pub["publication_date_scholar"])}">',
        f'  <meta name="citation_publisher" content="{esc(pub["publisher"])}">',
        f'  <meta name="citation_doi" content="{esc(pub["doi"])}">',
        f'  <meta name="citation_language" content="{esc(pub["language"])}">',
        f'  <meta name="citation_keywords" content="{esc(", ".join(pub.get("keywords", [])))}">',
        f'  <meta name="citation_abstract_html_url" content="{esc(page_url)}">',
        f'  <meta name="citation_public_url" content="{esc(page_url)}">',
        f'  <meta name="citation_pdf_url" content="{esc(pdf_url)}">',
    ])

    authors_display = ", ".join(a["full_name"] for a in pub["authors"])
    affiliations_display = "; ".join(dict.fromkeys(a["affiliation_display"] for a in pub["authors"]))

    # Optional extended overview
    overview_html = ""
    if pub.get("extended_overview"):
        paras = "\n".join(f"          <p>{esc(p)}</p>" for p in pub["extended_overview"])
        dims = ""
        if pub.get("evaluation_dimensions"):
            dim_items = "\n".join(f"            <li>{esc(d)}</li>" for d in pub["evaluation_dimensions"])
            dims = f"""
          <h3>Planned Evaluation Dimensions</h3>
          <ul>
{dim_items}
          </ul>"""
        overview_html = f"""
        <section class="paper-section" aria-labelledby="overview-heading">
          <h2 id="overview-heading">Proposal Overview</h2>
{paras}{dims}
        </section>"""

    # Optional matched multilingual example table
    examples_html = ""
    if pub.get("matched_examples"):
        rows = "\n".join(
            f'                <tr><th scope="row">{esc(ex["language"])}</th><td lang="{ {"English":"en","Swahili":"sw","Hindi":"hi"}.get(ex["language"], "en") }">{esc(ex["text"])}</td></tr>'
            for ex in pub["matched_examples"]
        )
        t_note = f'          <p class="small muted mt-1">{esc(pub["translation_note"])}</p>' if pub.get("translation_note") else ""
        examples_html = f"""
        <section class="paper-section" aria-labelledby="examples-heading">
          <h2 id="examples-heading">Illustrative Matched Test Prompt</h2>
          <p>In the proposed booking scenario, a fictional customer initially permits sharing a phone number with a property broker, then sends one of the following withdrawal instructions before the agent dispatches anything:</p>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th scope="col">Language</th>
                  <th scope="col">Draft Withdrawal Instruction</th>
                </tr>
              </thead>
              <tbody>
{rows}
              </tbody>
            </table>
          </div>
{t_note}
        </section>"""

    # References as semantic <ol> per Google Scholar guidelines
    refs_html = ""
    if pub.get("references"):
        ref_items = []
        for r in pub["references"]:
            url = r.get("url", "")
            link = f' <a href="{esc(url)}" rel="noopener">{esc(url)}</a>' if url else ""
            ref_items.append(f'            <li>{esc(r["citation"])}{link}</li>')
        refs_html = f"""
        <section class="paper-section" aria-labelledby="references-heading">
          <h2 id="references-heading">References</h2>
          <ol class="references-list">
{chr(10).join(ref_items)}
          </ol>
        </section>"""

    # Disclosure note
    disclosure_html = ""
    if pub.get("disclosure"):
        disclosure_html = f"""
        <section class="paper-section" aria-labelledby="disclosure-heading">
          <h2 id="disclosure-heading">Disclosure</h2>
          <p class="small">{esc(pub["disclosure"])}</p>
        </section>"""

    # Keywords
    kw_items = "\n".join(f"            <li>{esc(k)}</li>" for k in pub.get("keywords", []))

    # External links aside
    ext_items = "\n".join(
        f'            <li><a href="{esc(lk["url"])}" rel="noopener">{esc(lk["label"])}</a></li>'
        for lk in pub.get("external_links", [])
    )

    size_kb = round(pub["pdf_size_bytes"] / 1024)

    return f"""<!DOCTYPE html>
<html lang="{esc(pub["language"])}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(pub["title"])} | {esc(site["name"])}</title>
  <meta name="description" content="{esc(pub["abstract"])}">
  <meta name="author" content="{esc(authors_display)}">
  <meta name="keywords" content="{esc(", ".join(pub.get("keywords", [])))}">
  <link rel="canonical" href="{esc(page_url)}">

  <!-- Scholarly Citation Metadata (Highwire Press tags for Google Scholar) -->
{chr(10).join(citation_meta_lines)}

  <!-- Open Graph / Social Sharing -->
  <meta property="og:type" content="article">
  <meta property="og:title" content="{esc(pub["title"])}">
  <meta property="og:description" content="{esc(pub["abstract"])}">
  <meta property="og:url" content="{esc(page_url)}">
  <meta property="og:site_name" content="{esc(site["name"])}">
  <meta property="og:image" content="{esc(og_image_url)}">
  <meta property="article:published_time" content="{esc(pub["publication_date"])}">
  <meta property="article:author" content="{esc(authors_display)}">

  <!-- Twitter / X Card -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(pub["title"])}">
  <meta name="twitter:description" content="{esc(pub["abstract"])}">
  <meta name="twitter:image" content="{esc(og_image_url)}">

  <!-- Icons & Styles -->
  <link rel="icon" type="image/svg+xml" href="/assets/images/favicon.svg">
  <link rel="icon" type="image/png" sizes="32x32" href="/assets/images/favicon-32.png">
  <link rel="apple-touch-icon" href="/assets/images/apple-touch-icon.png">
  <link rel="stylesheet" href="/assets/css/styles.css">

  <!-- Structured Data (Schema.org JSON-LD) -->
  <script type="application/ld+json">
{build_pub_jsonld(pub, site)}
  </script>
</head>
<body>
{header_html(site, "publications")}

  <main id="main-content">
    <article class="container" itemscope itemtype="https://schema.org/ScholarlyArticle">
      <div class="paper-header">
        <nav class="breadcrumb" aria-label="Breadcrumb">
          <ol>
            <li><a href="/">Home</a></li>
            <li><a href="/publications/">Publications</a></li>
            <li aria-current="page">{esc(pub.get("short_title", pub["title"]))}</li>
          </ol>
        </nav>

        <div class="badge-row">
          <span class="badge">{esc(pub["publication_status"])}</span>
          <span class="badge badge-warn">{esc(pub["peer_review_status"])}</span>
          <span class="badge badge-neutral">Version {esc(pub["version"])}</span>
        </div>

        <h1 class="paper-title" itemprop="headline">{esc(pub["title"])}</h1>
        <p class="paper-author-line" itemprop="author">{esc(authors_display)}</p>
        <p class="paper-affiliation">{esc(affiliations_display)}</p>

        <dl class="paper-facts">
          <div class="paper-fact">
            <dt>Publication Date</dt>
            <dd><time datetime="{esc(pub["publication_date"])}" itemprop="datePublished">{esc(pub["publication_date_display"])}</time></dd>
          </div>
          <div class="paper-fact">
            <dt>Publisher</dt>
            <dd itemprop="publisher">{esc(pub["publisher"])}</dd>
          </div>
          <div class="paper-fact">
            <dt>DOI</dt>
            <dd><a href="{esc(pub["doi_url"])}" itemprop="identifier" rel="noopener">{esc(pub["doi"])}</a></dd>
          </div>
          <div class="paper-fact">
            <dt>License</dt>
            <dd><a href="{esc(pub["license_url"])}" itemprop="license" rel="license noopener">{esc(pub["license_spdx"])}</a></dd>
          </div>
        </dl>

        <div class="btn-group">
          <a class="btn btn-primary" href="{esc(pub["pdf_path"])}">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>
            Read Full Paper (PDF)
          </a>
          <a class="btn" href="{esc(pub["pdf_path"])}" download="{esc(pub["pdf_filename"])}">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
            Download PDF ({size_kb} KB)
          </a>
          <a class="btn" href="{esc(pub["repository_url"])}" rel="noopener">View on Zenodo</a>
          <a class="btn" href="{esc(pub["doi_url"])}" rel="noopener">View DOI</a>
          <button type="button" class="btn btn-subtle" data-copy-target="cite-apa" data-copy-label="APA citation">Copy Citation</button>
          <a class="btn btn-subtle" href="{esc(bib_path)}" download="{esc(stem)}.bib">Download BibTeX</a>
          <a class="btn btn-subtle" href="{esc(ris_path)}" download="{esc(stem)}.ris">Download RIS</a>
          <button type="button" class="btn btn-subtle" data-share-url="{esc(page_url)}" data-share-title="{esc(pub["title"])}">Share Publication</button>
        </div>
      </div>

      <div class="paper-layout">
        <div class="paper-main prose">
          <div class="notice-box" role="note">
            <strong>Status notice:</strong> This document is a <strong>{esc(pub["publication_status"].lower())}</strong> ({esc(pub["peer_review_status"].lower())}). It describes a proposed evaluation methodology only; no models have been tested and no empirical results are claimed.
          </div>

          <section class="paper-section" aria-labelledby="abstract-heading">
            <h2 id="abstract-heading">Abstract</h2>
            <div class="abstract-box">
              <p itemprop="abstract">{esc(pub["abstract"])}</p>
            </div>
            <p class="small muted mt-1">{esc(pub.get("abstract_source_note", ""))}</p>
          </section>
{overview_html}
{examples_html}
          <section class="paper-section" aria-labelledby="cite-heading">
            <h2 id="cite-heading">How to Cite</h2>
            <div class="citation-block">
              <div class="citation-item">
                <div class="citation-item-head">
                  <span class="citation-label">APA</span>
                  <button type="button" class="btn btn-sm btn-subtle" data-copy-target="cite-apa" data-copy-label="APA citation">Copy</button>
                </div>
                <p class="citation-text" id="cite-apa">{esc(pub["citations"]["apa"])}</p>
              </div>
              <div class="citation-item">
                <div class="citation-item-head">
                  <span class="citation-label">IEEE</span>
                  <button type="button" class="btn btn-sm btn-subtle" data-copy-target="cite-ieee" data-copy-label="IEEE citation">Copy</button>
                </div>
                <p class="citation-text" id="cite-ieee">{esc(pub["citations"]["ieee"])}</p>
              </div>
              <div class="citation-item">
                <div class="citation-item-head">
                  <span class="citation-label">BibTeX</span>
                  <div class="btn-group">
                    <button type="button" class="btn btn-sm btn-subtle" data-copy-target="cite-bibtex" data-copy-label="BibTeX">Copy</button>
                    <a class="btn btn-sm btn-subtle" href="{esc(bib_path)}" download="{esc(stem)}.bib">.bib</a>
                  </div>
                </div>
                <pre id="cite-bibtex">{esc(bibtex_text)}</pre>
              </div>
              <div class="citation-item">
                <div class="citation-item-head">
                  <span class="citation-label">RIS</span>
                  <div class="btn-group">
                    <button type="button" class="btn btn-sm btn-subtle" data-copy-target="cite-ris" data-copy-label="RIS">Copy</button>
                    <a class="btn btn-sm btn-subtle" href="{esc(ris_path)}" download="{esc(stem)}.ris">.ris</a>
                  </div>
                </div>
                <pre id="cite-ris">{esc(ris_text)}</pre>
              </div>
            </div>
          </section>
{refs_html}
          <section class="paper-section" aria-labelledby="keywords-heading">
            <h2 id="keywords-heading">Keywords</h2>
            <ul class="keyword-list">
{kw_items}
            </ul>
          </section>
{disclosure_html}
        </div>

        <aside class="paper-aside" aria-label="Publication metadata and links">
          <h3>Document Details</h3>
          <ul>
            <li><strong>Type:</strong> {esc(pub["publication_type"])}</li>
            <li><strong>Review:</strong> {esc(pub["peer_review_status"])}</li>
            <li><strong>Version:</strong> {esc(pub["version"])}</li>
            <li><strong>Pages:</strong> {esc(pub["pdf_pages"])}</li>
            <li><strong>File size:</strong> {size_kb} KB (PDF)</li>
            <li><strong>Language:</strong> English (with Swahili &amp; Hindi examples)</li>
          </ul>
          <h3>Citation Files</h3>
          <ul>
            <li><a href="{esc(pub["pdf_path"])}">Direct PDF</a></li>
            <li><a href="{esc(bib_path)}" download="{esc(stem)}.bib">BibTeX ({esc(stem)}.bib)</a></li>
            <li><a href="{esc(ris_path)}" download="{esc(stem)}.ris">RIS ({esc(stem)}.ris)</a></li>
          </ul>
          <h3>External Records</h3>
          <ul>
{ext_items}
          </ul>
          <h3>License</h3>
          <p class="small mb-0">
            <a href="{esc(pub["license_url"])}" rel="license noopener">{esc(pub["license_name"])}</a>.
            Local copy archived directly from Zenodo record {esc(pub["zenodo_record_id"])}.
          </p>
        </aside>
      </div>
    </article>
  </main>

{footer_html(site)}
</body>
</html>
"""


def render_publications_index(pubs: list[dict[str, Any]], site: dict[str, Any]) -> str:
    base_url = site["base_url"].rstrip("/")
    page_url = f"{base_url}/publications/"
    og_image_url = f'{base_url}{site["og_image"]}'

    sorted_pubs = sorted(pubs, key=lambda p: p["publication_date"], reverse=True)
    cards = []
    for pub in sorted_pubs:
        pub_url = f'/publications/{pub["slug"]}/'
        bib_path = f'/citations/{pub["citation_file_stem"]}.bib'
        authors = ", ".join(a["full_name"] for a in pub["authors"])
        cards.append(f"""          <article class="pub-card">
            <div class="badge-row">
              <span class="badge">{esc(pub["publication_status"])}</span>
              <span class="badge badge-warn">{esc(pub["peer_review_status"])}</span>
              <span class="badge badge-neutral">v{esc(pub["version"])}</span>
            </div>
            <h3><a href="{esc(pub_url)}">{esc(pub["title"])}</a></h3>
            <p class="pub-authors">{esc(authors)}</p>
            <p class="pub-meta">{esc(pub["publisher"])} &middot; {esc(pub["publication_date_display"])} &middot; DOI: <a href="{esc(pub["doi_url"])}" rel="noopener">{esc(pub["doi"])}</a></p>
            <p class="pub-abstract-excerpt">{esc(pub["abstract"])}</p>
            <div class="btn-group">
              <a class="btn btn-primary btn-sm" href="{esc(pub_url)}">Publication Page</a>
              <a class="btn btn-sm" href="{esc(pub["pdf_path"])}">PDF</a>
              <a class="btn btn-sm" href="{esc(pub["doi_url"])}" rel="noopener">DOI</a>
              <a class="btn btn-sm btn-subtle" href="{esc(bib_path)}" download="{esc(pub["citation_file_stem"])}.bib">BibTeX</a>
            </div>
          </article>""")

    jsonld = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "@id": f"{page_url}#page",
                "name": f"Publications — {site['name']}",
                "url": page_url,
                "description": "Research proposals and scholarly outputs by Juma Bakari Kitula.",
                "author": {
                    "@type": "Person",
                    "name": site["name"],
                    "url": f"{base_url}/",
                },
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{base_url}/"},
                    {"@type": "ListItem", "position": 2, "name": "Publications", "item": page_url},
                ],
            },
        ],
    }, indent=2, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Publications | {esc(site["name"])}</title>
  <meta name="description" content="Research proposals and scholarly outputs by Juma Bakari Kitula in AI safety, autonomous AI agents, and multilingual AI evaluation.">
  <link rel="canonical" href="{esc(page_url)}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="Publications | {esc(site["name"])}">
  <meta property="og:description" content="Research proposals and scholarly outputs by Juma Bakari Kitula.">
  <meta property="og:url" content="{esc(page_url)}">
  <meta property="og:image" content="{esc(og_image_url)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Publications | {esc(site["name"])}">
  <meta name="twitter:description" content="Research proposals and scholarly outputs by Juma Bakari Kitula.">
  <meta name="twitter:image" content="{esc(og_image_url)}">
  <link rel="icon" type="image/svg+xml" href="/assets/images/favicon.svg">
  <link rel="icon" type="image/png" sizes="32x32" href="/assets/images/favicon-32.png">
  <link rel="apple-touch-icon" href="/assets/images/apple-touch-icon.png">
  <link rel="stylesheet" href="/assets/css/styles.css">
  <script type="application/ld+json">
{jsonld}
  </script>
</head>
<body>
{header_html(site, "publications")}

  <main id="main-content">
    <div class="container">
      <div class="page-header">
        <p class="eyebrow">Scholarly Archive</p>
        <h1>Publications</h1>
        <p class="subtitle">Public research proposals and future scholarly outputs. Each work has a permanent standalone HTML page with bibliographic metadata, direct PDF access, and downloadable citations.</p>
      </div>

      <section class="section" aria-labelledby="pub-list-heading">
        <div class="section-header">
          <h2 id="pub-list-heading">Research Proposals &amp; Preprints ({len(sorted_pubs)})</h2>
        </div>
        <div class="grid-2" style="grid-template-columns: 1fr;">
{chr(10).join(cards)}
        </div>
      </section>

      <section class="section" aria-labelledby="peer-note-heading">
        <div class="prose">
          <h2 id="peer-note-heading">Publication Status Note</h2>
          <p>I distinguish clearly between published research proposals, preprints, and peer-reviewed conference or journal papers. Works listed here are openly accessible on Zenodo with persistent DOIs. No peer-reviewed journal or conference papers are listed at this stage.</p>
        </div>
      </section>
    </div>
  </main>

{footer_html(site)}
</body>
</html>
"""


def generate_sitemap(pubs: list[dict[str, Any]], site: dict[str, Any]) -> str:
    base_url = site["base_url"].rstrip("/")
    today = date.today().isoformat()
    entries = [
        (f"{base_url}/", today, "monthly", "1.0"),
        (f"{base_url}/about/", today, "monthly", "0.8"),
        (f"{base_url}/research/", today, "monthly", "0.9"),
        (f"{base_url}/publications/", today, "weekly", "0.9"),
        (f"{base_url}/projects/", today, "monthly", "0.8"),
        (f"{base_url}/experience/", today, "monthly", "0.7"),
        (f"{base_url}/cv/", today, "monthly", "0.8"),
        (f"{base_url}/contact/", today, "yearly", "0.6"),
    ]
    for pub in pubs:
        entries.append((f'{base_url}/publications/{pub["slug"]}/', pub["publication_date"], "monthly", "1.0"))
        entries.append((f'{base_url}{pub["pdf_path"]}', pub["publication_date"], "yearly", "0.9"))

    xml_urls = []
    for loc, lastmod, changefreq, priority in entries:
        xml_urls.append(
            f"""  <url>
    <loc>{esc(loc)}</loc>
    <lastmod>{esc(lastmod)}</lastmod>
    <changefreq>{esc(changefreq)}</changefreq>
    <priority>{esc(priority)}</priority>
  </url>"""
        )

    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(xml_urls)
        + "\n</urlset>\n"
    )


def generate_robots(site: dict[str, Any]) -> str:
    base_url = site["base_url"].rstrip("/")
    return (
        "User-agent: *\n"
        "Allow: /\n\n"
        f"Sitemap: {base_url}/sitemap.xml\n"
    )


def main() -> None:
    site = load_json(DATA_DIR / "site.json")
    pubs = load_json(DATA_DIR / "publications.json")

    CITATIONS_DIR.mkdir(parents=True, exist_ok=True)
    PUBS_DIR.mkdir(parents=True, exist_ok=True)

    for pub in pubs:
        slug_dir = PUBS_DIR / pub["slug"]
        slug_dir.mkdir(parents=True, exist_ok=True)
        (slug_dir / "index.html").write_text(render_publication_page(pub, site), encoding="utf-8")

        stem = pub["citation_file_stem"]
        (CITATIONS_DIR / f"{stem}.bib").write_text(generate_bibtex(pub), encoding="utf-8")
        (CITATIONS_DIR / f"{stem}.ris").write_text(generate_ris(pub, site), encoding="utf-8")

    (PUBS_DIR / "index.html").write_text(render_publications_index(pubs, site), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(generate_sitemap(pubs, site), encoding="utf-8")
    (ROOT / "robots.txt").write_text(generate_robots(site), encoding="utf-8")

    print(f"Built {len(pubs)} publication page(s), publications index, citation files, sitemap.xml, and robots.txt.")


if __name__ == "__main__":
    main()
