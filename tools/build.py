"""Build the single-page academic site. Run with Python 3 from any directory."""

import json
import re
from calendar import month_abbr, month_name
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import urljoin, urlsplit


ROOT = Path(__file__).resolve().parent.parent
NAVIGATION = [
    ("about", "About"), ("news", "News"), ("research", "Research"),
    ("honors", "Honors"), ("contact", "Contact"),
]
ICONS = {
    "moon": '<path d="M20.8 13.5a8.9 8.9 0 0 1-10.3-10.3A9 9 0 1 0 20.8 13.5Z"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.4 1.4m11.2 11.2L19 19M5 19l1.4-1.4M17.6 6.4 19 5"/>',
    "expand": '<path d="M14 4h6v6m0-6-7 7m-3 9H4v-6m0 6 7-7"/>',
    "close": '<path d="m6 6 12 12M18 6 6 18"/>',
    "mail": '<rect x="2.5" y="4.5" width="19" height="15" rx="2"/><path d="m3 6 9 7 9-7"/>',
    "github": '<path d="M9 20.8c-4.2 1.2-4.2-2.2-5.9-2.6M15.1 22v-3.5c0-1-.3-1.7-.9-2.2 3.1-.3 6.3-1.5 6.3-7a5.6 5.6 0 0 0-1.5-3.9c.2-.5.7-2-.2-4-1.6-.1-3.7 1.4-4 1.6a13.7 13.7 0 0 0-6.5 0c-.4-.2-2.4-1.7-4-1.6-.9 2-.4 3.5-.2 4a5.6 5.6 0 0 0-1.5 3.9c0 5.5 3.2 6.7 6.3 7-.6.5-.9 1.2-.9 2.2V22"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4m10-4v4M3 10h18"/>',
    "external": '<path d="M14 4h6v6m0-6L10 14m0-9H6a2 2 0 0 0-2 2v11a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2v-4"/>',
    "file": '<path d="M14 2.5H6A1.5 1.5 0 0 0 4.5 4v16A1.5 1.5 0 0 0 6 21.5h12a1.5 1.5 0 0 0 1.5-1.5V8L14 2.5Z"/><path d="M13.5 3v5.5H19m-11 5h8m-8 4h6"/>',
    "music": '<path d="M8 17.8V6l12-2.5v12.3M8 10l12-2.5"/><ellipse cx="5" cy="18.5" rx="3" ry="2.5"/><ellipse cx="17" cy="16.5" rx="3" ry="2.5"/>',
    "basketball": '<circle cx="12" cy="12" r="9.5"/><path d="m5.3 5.3 13.4 13.4M5.3 18.7 18.7 5.3M2.6 10.7c4.7.9 8.4 4.7 9.2 10.7m.4-18.8c.8 5.4 4.4 9.4 9.2 10.7"/>',
    "globe": '<circle cx="12" cy="12" r="9.5"/><ellipse cx="12" cy="12" rx="4.1" ry="9.5"/><path d="M3 9h18M3 15h18"/>',
}


def html(value):
    return escape(str(value), quote=True)


def icon(name):
    return (
        f'<svg class="icon icon-{name}" aria-hidden="true" focusable="false" '
        'xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="20" height="20" '
        'fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" '
        f'stroke-linejoin="round">{ICONS[name]}</svg>'
    )


def link(label, url):
    return f'<a href="{html(url)}">{html(label)}</a>'


def rich_text(text, profile):
    """Escape ordinary text, then expand **emphasis**, [links](URL), and {profile_fields}."""
    pattern = r"\*\*(.+?)\*\*|\[([^\]]+)\]\((https?://[^)\s]+)\)|\{([a-z_]+)\}"
    parts = []
    start = 0
    for match in re.finditer(pattern, text):
        parts.append(html(text[start:match.start()]))
        emphasis, label, url, field = match.groups()
        if field:
            value = profile[field]
            target = profile.get(field + "_url")
            parts.append(link(value, target) if target else html(value))
        elif emphasis:
            parts.append(f"<strong>{html(emphasis)}</strong>")
        else:
            parts.append(link(label, url))
        start = match.end()
    parts.append(html(text[start:]))
    return "".join(parts)


def month_label(iso_date, abbreviated=False):
    parsed = date.fromisoformat(iso_date + ("-01" if len(iso_date) == 7 else ""))
    month = month_name[parsed.month]
    if abbreviated and len(month) > 3:
        month = month_abbr[parsed.month] + "."
    return f"{month} {parsed.year}"


def contacts(profile, compact):
    address = profile["email"]
    github = profile["github"]
    username = urlsplit(github).path.strip("/")
    items = [
        ("mail", "mailto:" + address, "Email" if compact else address),
        ("github", github, "GitHub" if compact else username),
    ]
    return "".join(
        f'<li><a href="{html(url)}">{icon(mark)}<span>{html(label)}</span></a></li>'
        for mark, url, label in items
    )


def sidebar(p):
    return f'''<aside class="profile" aria-labelledby="profile-name">
      <a class="portrait-link" id="portrait-link" href="{html(p["original_photo"])}" aria-label="View full performance photograph">
        <img class="portrait" src="{html(p["portrait"])}" alt="{html(p["photo_alt"])}" width="480" height="600" fetchpriority="high">
        <span class="photo-expand" aria-hidden="true">{icon("expand")}</span>
      </a>
      <div class="profile-info">
        <h1 class="profile-name" id="profile-name">{html(p["name"])}</h1>
        <p class="name-zh" lang="zh-Hans">{html(p["chinese_name"])}</p>
        <p class="profile-degree">{html(p["degree"])}</p>
        <p class="profile-major">{html(p["major"])}</p>
        <p class="profile-affiliation">{link(p["college"], p["college_url"])}, {link(p["university"], p["university_url"])}</p>
        <p class="profile-period">{html(p["start_year"])}–{html(p["graduation_year"])} (Expected)</p>
        <ul class="profile-links" aria-label="Profile links">{contacts(p, True)}</ul>
      </div>
    </aside>'''


def section(anchor, title, contents):
    return f'''<section class="section" id="{anchor}" aria-labelledby="{anchor}-heading">
        <h2 class="section-title" id="{anchor}-heading">{title}</h2>
        {contents}
      </section>'''


def paper(item, owner):
    formatted_authors = ", ".join(
        f"<strong>{html(a)}</strong>" if a == owner else html(a)
        for a in item["authors"]
    )
    resources = " ".join(
        f'<a class="resource-link" href="{html(resource["url"])}">'
        f'{icon(resource.get("icon", "external"))}<span>{html(resource["label"])}</span></a>'
        for resource in item["links"]
    )
    preview = ""
    if item.get("thumbnail"):
        url = next((r["url"] for r in item["links"] if r["label"] == "PDF"), None)
        img = f'<img src="{html(item["thumbnail"])}" alt="" width="170" height="220" loading="lazy">'
        if url:
            preview = f'<a class="paper-preview" href="{html(url)}" aria-label="Open PDF of {html(item["title"])}">{img}</a>'
        else:
            preview = f'<div class="paper-preview">{img}</div>'
    identifier = html(item.get("identifier", "Preprint"))
    return f'''<article class="preprint">
          {preview}
          <div class="paper-body">
            <div class="paper-meta"><span class="paper-type">{identifier}</span><time class="paper-date" datetime="{html(item["date"])}">{month_label(item["date"])}</time></div>
            <h4 class="paper-title">{html(item["title"])}</h4>
            <p class="authors">{formatted_authors}</p>
            <p class="submission">{html(item["status"])}</p>
            <p class="paper-description">{html(item["description"])}</p>
            <div class="paper-links">{resources}</div>
          </div>
        </article>'''


def project(item):
    name = item.get("name", "")
    areas = [html(a) for a in item["areas"]]
    if name and not item["title"].startswith(name + ":"):
        areas.insert(0, f'<span class="project-name">{html(name)}</span>')
    detail = ' <span class="area-separator" aria-hidden="true">·</span> '.join(areas)
    return f'''<li class="project">
            <h4 class="project-title">{html(item["title"])}</h4>
            <p class="project-description">{html(item["description"])}</p>
            <p class="project-areas">{detail}</p>
          </li>'''


def main_sections(data):
    profile = data["profile"]
    bio = "".join(f"<p>{rich_text(p, profile)}</p>" for p in data["about"])
    about = f'<div class="bio">{bio}</div>'
    if data.get("research_keywords"):
        keywords = "".join(f"<li>{html(term)}</li>" for term in data["research_keywords"])
        about += f'<ul class="research-keywords" aria-label="Research interests">{keywords}</ul>'
    news_items = "".join(
        f'<li><time class="news-date" datetime="{html(n["date"])}">{month_label(n["date"], True)}</time>'
        f'<span class="news-text">{rich_text(n["text"], profile)}</span></li>'
        for n in sorted(data["news"], key=lambda n: n["date"], reverse=True)
    )
    papers = "\n".join(paper(p, profile["name"]) for p in sorted(data["preprints"], key=lambda p: p["date"], reverse=True))
    projects = "\n".join(project(p) for p in data["projects"])
    research = f'''<h3 class="subheading preprints-heading">Preprints</h3>
        {papers}
        <h3 class="subheading projects-heading">Ongoing Research</h3>
        <ul class="projects">{projects}</ul>'''
    awards = "".join(
        f'<li><span>{html(a["name"])}</span><time datetime="{html(a["year"])}">{html(a["year"])}</time></li>'
        for a in sorted((a for a in data["awards"] if a.get("visible", True)), key=lambda a: a["year"], reverse=True)
    )
    interests = []
    for item in data["interests"]:
        detail = f'<span class="interest-detail">{html(item["detail"])}</span>' if item.get("detail") else ""
        interests.append(f'<li>{icon(item["icon"])}<span><strong>{html(item["name"])}</strong>{detail}</span></li>')
    return "\n      ".join([
        section("about", "About Me", about),
        section("news", "News", f'<ul class="news-list">{news_items}</ul>'),
        section("research", "Research", research),
        section("honors", "Honors &amp; Awards", f'<ul class="awards">{awards}</ul>'),
        section("beyond", "Beyond Research", f'<ul class="interests">{"".join(interests)}</ul>'),
        section("contact", "Contact", f'<ul class="contact-links">{contacts(profile, False)}</ul>'),
    ])


def render(data):
    p = data["profile"]
    title = html(f'{p["name"]} | {p["university"]}')
    description = html(data["description"])
    full_image = html(urljoin(p["site_url"], p["original_photo"]))
    nav = []
    for anchor, label in NAVIGATION:
        current = ' aria-current="location"' if anchor == "about" else ""
        nav.append(f'<a href="#{anchor}"{current}>{label}</a>')
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <meta name="author" content="{html(p["name"])}">
  <link rel="canonical" href="{html(p["site_url"])}">
  <meta property="og:type" content="profile">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:url" content="{html(p["site_url"])}">
  <meta property="og:image" content="{full_image}">
  <meta property="og:image:alt" content="{html(p["photo_alt"])}">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{description}">
  <meta name="twitter:image" content="{full_image}">
  <meta name="twitter:image:alt" content="{html(p["photo_alt"])}">
  <link rel="icon" type="image/svg+xml" href="assets/favicon.svg">
  <script>try {{ if (localStorage.getItem("theme") === "dark") document.documentElement.dataset.theme = "dark"; }} catch {{}}</script>
  <link rel="stylesheet" href="assets/site.css">
  <noscript><style>.theme-toggle {{ display: none !important; }}</style></noscript>
  <script defer src="assets/site.js"></script>
</head>
<body id="top">
  <a class="skip-link" href="#about">Skip to main content</a>
  <header class="site-header">
    <div class="header-inner">
      <a class="brand" href="#top" aria-label="{html(p["name"])} homepage"><span class="monogram" aria-hidden="true">{html(p["initials"])}</span><span class="brand-name">{html(p["name"])}</span></a>
      <nav class="site-nav" aria-label="Main navigation">{"".join(nav)}</nav>
      <button class="theme-toggle" id="theme-toggle" type="button" aria-label="Switch to dark mode" aria-pressed="false">{icon("moon")}{icon("sun")}</button>
    </div>
  </header>
  <main class="layout">
    {sidebar(p)}
    <div class="content">
      {main_sections(data)}
    </div>
  </main>
  <footer class="site-footer"><div class="footer-inner">© {html(data["copyright_year"])} {html(p["name"])}</div></footer>
  <dialog class="photo-dialog" id="photo-dialog" aria-label="Full performance photograph">
    <div class="photo-viewer">
      <button type="button" aria-label="Close photograph" id="close-photo">{icon("close")}</button>
      <img class="full-photo" data-src="{html(p["original_photo"])}" alt="{html(p["photo_alt"])}">
    </div>
  </dialog>
</body>
</html>
'''


if __name__ == "__main__":
    content = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))
    (ROOT / "index.html").write_bytes(render(content).encode("utf-8"))
    print("Built index.html")
