"""The site's About page: a text and links, from `about:` in vault.yaml.

    about:
      text: The games we have at home.
      links:                                  # label: address
        My other sites: https://example.org

`tabula site` writes it as about.html and links it from the index.
"""
from __future__ import annotations

import html
from urllib.parse import urlsplit

ABOUT_KEYS = ("text", "links")


def web_address(url) -> bool:
    try:
        parts = urlsplit(url) if isinstance(url, str) else None
        return parts is not None and parts.scheme in ("https", "http") and bool(parts.hostname)
    except ValueError:
        return False


def about_problems(about) -> list[str]:
    """What is wrong in an `about:` mapping (as messages)."""
    if about is None:
        return []
    if not isinstance(about, dict):
        return ["'about' must be a mapping, e.g. about: {text: Our games, links: {My site: https://example.org}}"]
    out = [f"about: unknown '{k}' (use {', '.join(ABOUT_KEYS)})" for k in about if k not in ABOUT_KEYS]
    if about.get("text") is not None and not isinstance(about["text"], str):
        out.append("about: text should be a text")
    links = about.get("links")
    if links is not None and not isinstance(links, dict):
        out.append("about: links should be written as 'label: address'")
    elif links:
        out += [f"about: '{label}' should be a web address, e.g. https://example.org (got '{url}')"
                for label, url in links.items() if not web_address(url)]
    return out


def about_page(about, name: str, lang: str, ui: dict, css: str) -> str:
    """The page, or '' when `about:` is missing or has nothing that can be shown."""
    if not isinstance(about, dict):
        return ""
    esc = html.escape
    text = about.get("text") if isinstance(about.get("text"), str) else ""
    links = about.get("links") if isinstance(about.get("links"), dict) else {}
    paragraphs = "".join(f"<p>{esc(' '.join(p.split()))}</p>" for p in text.split("\n\n") if p.strip())
    items = "".join(f'<li><a href="{esc(url)}">{esc(str(label))}</a></li>' for label, url in links.items() if web_address(url))
    if not paragraphs and not items:
        return ""
    return f"""<!doctype html>
<html lang="{esc(lang)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(ui["about"])} — {esc(name)}</title>
<style>{css}{ABOUT_CSS}</style>
</head>
<body>
<div class="vault">
<nav class="site"><a href="index.html">← {esc(ui["all_games"])}</a></nav>
<header class="vault-head"><h1>{esc(ui["about"])}</h1></header>
<div class="about">{paragraphs}{f"<ul>{items}</ul>" if items else ""}</div>
</div>
</body>
</html>
"""


ABOUT_CSS = """
nav.site{font:.92rem var(--sans);margin-bottom:1.2rem}
nav.site a,.about a{color:var(--term)}
.about{max-width:40rem;margin-top:1.4rem;font:1rem/1.6 var(--sans)}
.about ul{padding-left:1.2rem}
"""
