"""Render the magazine into _site. Python 3.11+."""
import json
import math
import re
import shutil
import tomllib
from dataclasses import dataclass
from datetime import date
from html import escape, unescape
from itertools import groupby
from pathlib import Path
from string import Template

import markdown

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "_site"
ARTICLE_DIR = ROOT / "content/articles"
LEVELS = ("Beginner", "Intermediate", "Advanced", "Expert", "Research-level")
PAGE = Template((ROOT / "templates/page.html").read_text())
ICONS = {
    "theme": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>',
    "bookmark": '<path d="M6 3h12v18l-6-4-6 4z"/>',
    "read": '<path d="m4 12 5 5L20 6"/>',
    "link": '<path d="m9 15 6-6m-5 0 2-2a4 4 0 0 1 6 6l-2 2m-2 0-2 2a4 4 0 0 1-6-6l2-2"/>',
}


def icon(name):
    return f'<svg aria-hidden="true" class="icon" viewBox="0 0 24 24">{ICONS[name]}</svg>'


@dataclass
class Article:
    id: str
    title: str
    date: date
    category: str
    difficulty: str
    summary: str
    tags: list[str]
    body: str
    headings: list[dict]
    minutes: int
    cover: str = ""
    cover_alt: str = ""
    cover_caption: str = ""

    @property
    def url(self):
        return f"articles/{self.id}/"

    def record(self):
        return dict(id=self.id, title=self.title, date=self.date.isoformat(), url=self.url,
                    category=self.category, difficulty=self.difficulty, minutes=self.minutes,
                    tags=self.tags, summary=self.summary)


def load_articles(directory=ARTICLE_DIR):
    articles = []
    dates = set()
    for path in sorted(directory.rglob("*.md")):
        opening, header, source = path.read_text().split("+++", 2)
        if opening.strip():
            raise ValueError(f"Front matter must start the file: {path.name}")
        data = tomllib.loads(header)
        day = data["date"]
        identifier = data["id"]
        if (type(day) is not date or not re.fullmatch(r"\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*", identifier)
                or not identifier.startswith(f"{day}-")
                or path.relative_to(directory).as_posix() != f"{day:%Y/%m}/{identifier}.md"):
            raise ValueError(f"Invalid date, article ID or path: {path}")
        if day in dates:
            raise ValueError(f"Duplicate edition for {day}")
        dates.add(day)
        if data["difficulty"] not in LEVELS or not all(isinstance(data[k], str) and data[k].strip()
                                                      for k in ("title", "category", "summary")):
            raise ValueError(f"Invalid metadata: {path}")
        if not isinstance(data["tags"], list) or not all(isinstance(t, str) and t.strip() for t in data["tags"]):
            raise ValueError(f"Invalid tags: {path}")
        if data.get("cover") and (Path(data["cover"]).name != data["cover"] or not data.get("cover_alt")):
            raise ValueError(f"Supply a local cover filename and alt text: {path}")
        md = markdown.Markdown(extensions=["tables", "fenced_code", "codehilite", "toc", "md_in_html"],
                               extension_configs={"codehilite": {"guess_lang": False}})
        body = md.convert(source)
        words = re.findall(r"\b[\w’-]+\b", unescape(re.sub(r"<[^>]+>", " ", body)))
        minutes = max(1, math.ceil(len(words) / 200))
        body = body.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
        if "<!-- parity-lab -->" in body:
            body = body.replace("<!-- parity-lab -->", parity_lab())
        articles.append(Article(**data, body=body, minutes=minutes, headings=md.toc_tokens))
    return sorted(articles, key=lambda item: item.date, reverse=True)


def parity_lab():
    buttons = []
    for pos, bit in enumerate("0110011", 1):
        noisy = pos == 6
        value = int(bit) ^ noisy
        buttons.append(f'<button type="button" disabled data-sent="{bit}" aria-label="Flip position {pos}" '
                       f'aria-pressed="{str(noisy).lower()}"><small>{pos}</small><b>{value}</b></button>')
    return ('<figure class="lab" id="parity-lab"><span class="label category">Interactive figure</span>'
            '<h3>Flip a bit on the wire</h3><p>Select a position to move the single error. Select it again '
            'to restore the original word.</p><div class="bits">' + "".join(buttons) +
            '</div><output aria-live="polite">Checks 2 + 4 fail → position 6</output>'
            '<figcaption>Upper numbers are positions. Lower numbers are received values.</figcaption></figure>')


def page(path, title, description, section, body, article_id="", extra_head=""):
    root = "../" * len(Path(path).parts) if path else "./"
    navigation = []
    for name, target in [("Latest", "index.html"), ("Archive", "archive/"),
                         ("Bookmarks", "bookmarks/"), ("History", "history/")]:
        current = ' aria-current="page"' if section == name.lower() else ""
        navigation.append(f'<a href="{root}{target}"{current}>{name}</a>')
    html = PAGE.substitute(title=escape(title), description=escape(description), root=root, page=section,
                           body=body, article_id=article_id, extra_head=extra_head, nav="".join(navigation),
                           theme_icon=icon("theme"))
    folder = OUT / path
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_text(html)


def metadata(a):
    return (f'<div class="meta"><span>{a.date:%d %b %Y}</span><span>{a.difficulty}</span>'
            f'<span>{a.minutes} min read</span></div>')


def entry(a, root):
    return (f'<div class="entry" data-id="{a.id}" data-search="{escape(" ".join([a.title, a.category, *a.tags]))}" '
            f'data-category="{escape(a.category)}" data-level="{a.difficulty}"><div>'
            f'<span class="label category">{escape(a.category)}</span><br><a class="entry-title" '
            f'href="{root}{a.url}">{escape(a.title)}</a>{metadata(a)}</div><span class="state"></span></div>')


def section_head(title, link=""):
    return f'<div class="section-head"><h2>{title}</h2>{link}</div>'


def headline_links(a):
    return "".join(f'<a href="{a.url}#{escape(h["id"])}"><span class="n">{i:02}</span>'
                   f'{escape(unescape(re.sub("<[^>]+>", "", h["name"])))}</a>' for i, h in enumerate(a.headings[:3], 1))


def home(articles):
    a = articles[0]
    cover = ""
    if a.cover:
        cover = (f'<figure class="cover"><img src="assets/diagrams/{escape(a.cover)}" alt="{escape(a.cover_alt)}">'
                 f'<figcaption><span class="capnum">FIG. 01</span>{escape(a.cover_caption)}</figcaption></figure>')
    body = (f'<div class="ruler"><span class="label"><i class="dot"></i>Daily edition</span>'
            f'<span class="right">{a.date:%A, %d %b %Y}</span></div>'
            f'<section class="feature"><div><span class="label category">{escape(a.category)}</span>'
            f'<h1><a href="{a.url}">{escape(a.title)}</a></h1><p class="deck">{escape(a.summary)}</p>'
            f'{metadata(a)}<a class="action" href="{a.url}">Read the edition <span aria-hidden="true">→</span></a>'
            f'</div>{cover}</section>')
    if a.headings:
        body += section_head("Inside this edition") + f'<div class="inside">{headline_links(a)}</div>'
    if len(articles) > 1:
        body += section_head("Recent editions", '<a href="archive/">All editions →</a>')
        body += "".join(entry(older, "./") for older in articles[1:6])
    page("", "Study Engine — Daily edition", a.summary, "latest", body)


def article_page(a, older, newer, related):
    controls = "".join(f'<button hidden class="button" id="{key}">{icon(key)}<span>{label}</span></button>'
                       for key, label in [("bookmark", "Bookmark"), ("read", "Mark as read"), ("link", "Copy link")])
    toc = ""
    if a.minutes >= 8 and a.headings:
        links = "".join(f'<li><a href="#{escape(h["id"])}">{h["name"]}</a></li>' for h in a.headings)
        toc = f'<details class="toc"><summary>Contents</summary><ol>{links}</ol></details>'
    nav = '<nav class="story-nav" aria-label="Adjacent editions">'
    for other, label in [(older, "Previous"), (newer, "Next")]:
        if other:
            nav += f'<a href="../../{other.url}">{label} · {escape(other.title)}</a>'
    nav += '</nav>'
    extras = section_head("Read next") + "".join(entry(item, "../../") for item in related) if related else ""
    body = (f'<article class="story"><header class="story-head"><span class="label category">{escape(a.category)}</span>'
            f'<h1>{escape(a.title)}</h1><p class="deck">{escape(a.summary)}</p>{metadata(a)}</header>'
            f'<div class="tools">{controls}<span id="article-status" role="status"></span></div>{toc}'
            f'<div class="prose">{a.body}</div>{nav}{extras}</article>')
    page(a.url, f"{a.title} — Study Engine", a.summary, "article", body, a.id)


def archive(articles):
    def select(key, label, values):
        options = "".join(f'<option>{escape(value)}</option>' for value in values)
        return f'<label><span>{label}</span><select id="{key}"><option value="">All</option>{options}</select></label>'
    filters = ('<form class="filters" hidden><label><span>Search editions</span>'
               '<input type="search" id="query" placeholder="Title, topic or tag"></label>'
               + select("category", "Topic", sorted({a.category for a in articles}))
               + select("level", "Difficulty", LEVELS) + '</form>')
    body = '<header class="pagehead"><h1>Edition archive</h1></header>' + filters
    for month, group in groupby(articles, key=lambda a: a.date.strftime("%B %Y")):
        body += f'<section class="month"><h2 class="month-title">{month}</h2>'
        body += "".join(entry(a, "../") for a in group) + "</section>"
    body += '<p id="no-results" class="empty" role="status" hidden>No editions match these filters.</p>'
    page("archive", "Archive — Study Engine", "Browse and filter every published edition.", "archive", body)


def library(section):
    title = "Bookmarks" if section == "bookmarks" else "Reading history"
    intro = "Editions you saved on this browser." if section == "bookmarks" else "Editions you opened, most recent first."
    body = (f'<header class="pagehead"><h1>{title}</h1><p>{intro}</p></header>'
            '<noscript>Enable JavaScript to use your personal reading library.</noscript>'
            '<div id="library"></div><details class="backup" hidden><summary>Back up or transfer reading data</summary>'
            '<p>Export bookmarks, history, reading position and theme as a JSON file. Importing merges entries with this browser.</p>'
            '<button class="button" id="export">Export JSON</button> <label class="button">Import JSON '
            '<input type="file" id="import" accept="application/json,.json"></label>'
            '<output id="backup-status" role="status"></output></details>')
    page(section, f"{title} — Study Engine", intro, section, body)


def load_history(articles):
    history = json.loads((ROOT / "editorial/history.json").read_text())
    if set(history["editions"]) != {article.id for article in articles}:
        raise ValueError("Add editorial history for each article ID")
    for key in ("underrepresented", "feedback"):
        if not isinstance(history[key], list) or not all(isinstance(item, str) and item.strip() for item in history[key]):
            raise ValueError(f"Invalid editorial history field: {key}")
    for article_id, notes in history["editions"].items():
        for key in ("format", "style"):
            if not isinstance(notes.get(key), str) or not notes[key].strip():
                raise ValueError(f"Add editorial {key} for {article_id}")
        for key in ("open_questions", "future_explorations"):
            values = notes.get(key)
            if (not isinstance(values, list) or not all(isinstance(item, str) and item.strip() for item in values)):
                raise ValueError(f"Invalid editorial {key} for {article_id}")
        if not notes["open_questions"] and not notes["future_explorations"]:
            raise ValueError(f"Add an editorial follow-up for {article_id}")
    return history


def build():
    articles = load_articles()
    if not articles:
        raise ValueError("Add at least one edition")
    load_history(articles)
    if OUT.exists():
        if OUT.is_symlink():
            raise ValueError("Refusing symlink output directory")
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "assets", OUT / "assets")
    if (ROOT / "experiments").exists():
        shutil.copytree(ROOT / "experiments", OUT / "experiments", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    (OUT / "index.json").write_text(json.dumps([a.record() for a in articles], ensure_ascii=False))
    home(articles)
    archive(articles)
    library("bookmarks")
    library("history")
    by_topic = {}
    for a in articles:
        for tag in a.tags:
            by_topic.setdefault(tag.casefold(), []).append(a)
    for i, a in enumerate(articles):
        candidates = {}
        for tag in a.tags:
            for other in by_topic[tag.casefold()]:
                if other.id != a.id:
                    candidates[other.id] = other
                if len(candidates) >= 3:
                    break
            if len(candidates) >= 3:
                break
        article_page(a, articles[i + 1] if i + 1 < len(articles) else None,
                     articles[i - 1] if i else None, list(candidates.values())[:3])
    print(f"Built {len(articles)} edition(s) in _site.")


if __name__ == "__main__":
    build()
