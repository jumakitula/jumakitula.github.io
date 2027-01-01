# Juma Bakari Kitula — Academic Research Website

Personal academic research portfolio built with semantic HTML5, modern CSS3, progressive-enhancement vanilla JavaScript, and a zero-dependency Python static generator for publications, citations, `sitemap.xml`, and `robots.txt`.

All publication titles, abstracts, author metadata, references, and PDF links live directly in the initial static HTML source—JavaScript is never required to read or crawl any content.

## Repository Structure

```text
jumakitula.github.io/
├── index.html                           # Homepage (Person, ProfilePage, WebSite JSON-LD)
├── 404.html                             # Custom 404 page
├── about/index.html                     # Academic profile and background
├── research/index.html                  # Research agenda and themes
├── publications/
│   ├── index.html                       # Generated publications listing
│   └── multilingual-agent-consent/
│       └── index.html                   # Generated standalone publication page + Highwire Press meta tags
├── projects/index.html                  # Engineering and research projects
├── experience/index.html                # Experience, community roles, and achievements
├── cv/index.html                        # Print-to-PDF HTML Curriculum Vitae
├── contact/index.html                   # Direct contact and verified profiles
├── papers/
│   └── multilingual-agent-consent.pdf   # Authentic CC BY 4.0 PDF from Zenodo record 25863949 (v1.0.1)
├── citations/
│   ├── consent.bib                      # Generated BibTeX citation
│   └── consent.ris                      # Generated RIS citation
├── assets/
│   ├── css/styles.css                   # Light/dark theme + print stylesheet
│   ├── js/main.js                       # Theme toggle, mobile menu, copy/share/print helpers
│   ├── images/                          # SVG/PNG favicons and 1200x630 Open Graph card
│   └── cv/                              # Place an optional downloadable PDF CV here
├── data/
│   ├── site.json                        # Site owner and base URL config
│   └── publications.json                # Single source of truth for all publications
├── scripts/
│   ├── build_publications.py            # Generates publication pages, citations, sitemap, robots.txt
│   ├── generate_images.py               # Regenerates favicons and og-preview.png
│   └── validate_site.py                 # Automated link, metadata, JSON-LD, HTML, and sitemap checks
├── .github/workflows/
│   └── build-and-deploy.yml             # CI validation and GitHub Pages deployment
├── robots.txt                           # Crawl rules pointing to sitemap.xml
├── sitemap.xml                          # Generated XML sitemap
├── .nojekyll                            # Disable Jekyll processing on GitHub Pages
└── README.md
```

---

## 1. How to Deploy to GitHub Pages

1. Create a public GitHub repository named **`jumakitula.github.io`** under your `jumakitula` account.
2. Initialize Git inside this folder and push to `main`:
   ```bash
   git init -b main
   git add .
   git commit -m "Initial academic research website"
   git remote add origin https://github.com/jumakitula/jumakitula.github.io.git
   git push -u origin main
   ```
3. On GitHub, open **Settings → Pages**:
   - Under **Build and deployment**, select **GitHub Actions** (recommended, uses `.github/workflows/build-and-deploy.yml`) **or** **Deploy from a branch** → `main` / `(root)` (also works because generated HTML and `.nojekyll` are committed).
4. Once deployed, verify these live URLs return HTTP 200:
   - `https://jumakitula.github.io/`
   - `https://jumakitula.github.io/publications/multilingual-agent-consent/`
   - `https://jumakitula.github.io/papers/multilingual-agent-consent.pdf` (check `Content-Type: application/pdf`)
   - `https://jumakitula.github.io/sitemap.xml`
   - `https://jumakitula.github.io/robots.txt`

> **Note:** If you deploy as a *project* Pages site (`https://jumakitula.github.io/<repo-name>/`) instead of a *user* Pages site, update `base_url` in `data/site.json` and update root-relative links accordingly. A user Pages repository (`jumakitula.github.io`) is strongly recommended for permanent academic URLs.

---

## 2. How to Update Personal Information

- Edit `data/site.json` for your name, affiliation, email, verified profile URLs, and `base_url`.
- Update the prose on `index.html`, `about/index.html`, `research/index.html`, `projects/index.html`, `experience/index.html`, `cv/index.html`, and `contact/index.html`.
- Run `python3 scripts/build_publications.py && python3 scripts/validate_site.py`.
- If you export a custom PDF CV, save it to `assets/cv/juma-bakari-kitula-cv.pdf` and add a direct download button on `index.html` and `cv/index.html`.

---

## 3. How to Add New Research Publications

1. Upload the searchable, text-based PDF to `papers/<slug>.pdf` (keep files under 5 MB; use embedded TrueType or Type 1 fonts—never Type 3).
2. Add a new JSON object to `data/publications.json` following the schema of the existing entry (`id`, `slug`, `citation_file_stem`, `title`, `authors`, `publication_date`, `publication_date_scholar`, `publisher`, `publication_type`, `publication_status`, `peer_review_status`, `version`, `doi`, `doi_url`, `repository_url`, `license_name`, `license_url`, `abstract`, `keywords`, `pdf_path`, `references`, `citations`).
3. Run:
   ```bash
   python3 scripts/build_publications.py
   python3 scripts/validate_site.py
   ```
   This automatically creates `publications/<slug>/index.html`, `citations/<stem>.bib`, `citations/<stem>.ris`, updates `publications/index.html`, and refreshes `sitemap.xml`.
4. Commit and push to `main`.

> Only include `citation_journal_title`, `citation_conference_title`, volume, issue, or page tags for works genuinely published in those venues.

---

## 4. How to Upload New PDFs

- Ensure every PDF has **selectable, searchable text** (test with `pdftotext file.pdf -`).
- Avoid Type 3 fonts (`pdffonts file.pdf`).
- Put the title prominently at the top of page 1, full author names matching DOI metadata directly below (without mixing degree titles/affiliations on the same line), and a clear `References` section with numbered entries (`[1]`, `[2]`, ...).
- Keep filenames descriptive, lowercase, and hyphenated (e.g., `papers/multilingual-agent-consent.pdf`).
- For strictest alignment with Google Scholar's *"same subdirectory"* guidance for `citation_pdf_url`, consider storing future PDFs alongside their HTML abstract pages (e.g., `/publications/<slug>/<slug>.pdf`).

---

## 5. How to Connect ORCID and Google Scholar

- **ORCID:** Register at [orcid.org](https://orcid.org/), verify your email, connect your Zenodo account so records sync automatically, and add your `https://orcid.org/0000-...` URL to `data/site.json`, the homepage buttons, `sameAs` JSON-LD, and `contact/index.html`.
- **Google Scholar Profile:** Create a profile at [scholar.google.com/citations](https://scholar.google.com/citations) using your institutional email (`@marwadiuniversity.ac.in` if available) for verification, add your homepage URL `https://jumakitula.github.io/`, and link your profile URL once created. Do not add placeholder links before your profile is live.

---

## 6. How to Submit the Sitemap to Google Search Console

1. Open [Google Search Console](https://search.google.com/search-console) and add property `https://jumakitula.github.io/`.
2. Verify ownership using the HTML file upload method or HTML `<meta name="google-site-verification" ...>` tag on `index.html`.
3. Under **Indexing → Sitemaps**, submit: `sitemap.xml`.
4. Use **URL Inspection** to confirm `https://jumakitula.github.io/publications/multilingual-agent-consent/` is crawlable.

> **Important:** Google Search Console helps regular **Google Search** discover and monitor pages. It does **not** submit papers to or guarantee inclusion in **Google Scholar**, which operates its own automated academic crawler.

---

## 7. How to Check Whether Google Scholar Has Indexed a Paper

- Google Scholar has **no manual submission form** and typically takes **several weeks** (and updates may take longer) to discover new papers automatically.
- To check indexing, search Google Scholar for the exact paper title in quotes:
  `"Do AI Agents Respect Changes in Consent Across Languages"`
- Note that the `site:` operator on Google Scholar is not a reliable indicator of complete coverage; always search by exact title and author name.
- Check that your PDF URL is reachable without redirects, login walls, or `noindex` headers.

---

## 8. How to Connect a Custom Domain in the Future

1. Purchase a domain (e.g., `jumakitula.com`) and configure DNS:
   - `A` records pointing to GitHub Pages IP addresses (check GitHub Docs for current IPs), or
   - A `CNAME` record for `www` pointing to `jumakitula.github.io`.
2. In **Settings → Pages → Custom domain**, enter your domain and enable **Enforce HTTPS**.
3. GitHub commits a `CNAME` file to the repo root (or add it manually).
4. Update `base_url` in `data/site.json`, regenerate with `python3 scripts/build_publications.py`, and update canonical URLs / `og:url` / `sameAs` across static pages so all metadata points to the permanent domain.
