"""Check generated internal links, anchors, resources and publishable project files."""
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit
import re
import subprocess
from xml.etree import ElementTree

from build import OUT, ROOT


class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            if attrs["id"] in self.ids:
                raise ValueError(f"Duplicate HTML id: {attrs['id']}")
            self.ids.add(attrs["id"])
        if tag == "img" and "alt" not in attrs:
            raise ValueError("Image has no alternative text")
        for attr in ("href", "src", "poster"):
            if attr in attrs:
                self.urls.append(attrs[attr])


def validate_links():
    pages = {}
    for path in OUT.rglob("*.html"):
        parsed = Links()
        parsed.feed(path.read_text())
        pages[path] = parsed
    for path, page in pages.items():
        for href in page.urls:
            link = urlsplit(href)
            if link.scheme == "https" and link.hostname and not link.username and not link.password:
                continue
            if link.scheme or link.netloc or link.path.startswith("/"):
                raise ValueError(f"Unexpected URL in {path.name}: {href}")
            target = (path.parent / unquote(link.path)).resolve() if link.path else path
            if not target.is_relative_to(OUT):
                raise ValueError(f"URL escapes the project Pages path: {href}")
            if target.is_dir():
                target /= "index.html"
            if not target.is_file() or (link.fragment and target in pages and unquote(link.fragment) not in pages[target].ids):
                raise ValueError(f"Broken link in {path.relative_to(OUT)}: {href}")
    for svg in OUT.rglob("*.svg"):
        ElementTree.parse(svg)
    return len(pages)


def safety():
    names = subprocess.check_output([ROOT / "scripts/project-git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                                    cwd=ROOT).decode().split("\0")
    forbidden = re.compile(r"(^|/)(\.ssh|\.aws|\.env(?:\..*)?|id_rsa|id_ed25519|\.npmrc|credentials|"
                           r"study-engine-reading(?:\s*\(\d+\))?\.json)(/|$)|\.(pem|p12|key|kubeconfig)$", re.I)
    patterns = [
        rb"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----", rb"github_pat_[a-zA-Z0-9_]{40,}",
        rb"gh[pousr]_[a-zA-Z0-9]{30,}", rb"AKIA[0-9A-Z]{16}", rb"https?://[^\s/@]+:[^\s/@]+@",
        rb"(?i)[\w.+-]+@oracle\.com\b", rb"(?i)https?://[^/\s]*(?:oraclecorp\.com|oracleincloud\.com)\b"
    ]
    for name in filter(None, names):
        path = ROOT / name
        if forbidden.search(name) or path.is_symlink():
            raise ValueError(f"Sensitive filename or symlink in publication: {name}")
        if not path.is_file():
            continue
        data = path.read_bytes()
        if any(re.search(pattern, data) for pattern in patterns):
            raise ValueError(f"Potential sensitive material in {name}. Inspect privately.")
        if PurePosixPath(name).parts[0] in {"assets", "experiments"} and any(p.startswith(".") for p in path.relative_to(ROOT).parts):
            raise ValueError(f"Hidden file in public content: {name}")
    # copytree also sees ignored files; verify that every copied asset was reviewed above.
    reviewed = set(names)
    for top in ("assets", "experiments"):
        for path in (OUT / top).rglob("*"):
            if path.is_file() and path.relative_to(OUT).as_posix() not in reviewed:
                raise ValueError("Unreviewed asset in build output")


if __name__ == "__main__":
    count = validate_links()
    safety()
    print(f"Verified {count} HTML pages, local links, fragment targets, SVGs and publication scan.")
