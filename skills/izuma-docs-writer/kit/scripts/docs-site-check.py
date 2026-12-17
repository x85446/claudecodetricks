#!/usr/bin/env python3
"""Check a built documentation site against the Izuma documentation standard.

Usage: docs-site-check.py <site-dir> [--prefix <path>]... [--skip <check>]...

Checks, each named for the requirement it verifies:

  links      Every internal link and asset reference resolves to a built file,
             and none is root-absolute.          documentation-rendering-html-001
  assets     No page or stylesheet loads a file from another host.
                                                 documentation-rendering-assets-001
  brand      Every page loads stylesheets/izuma.css, shows the Izuma logo in the
             header and uses the Izuma favicon. The stylesheet defines every
             brand token for both color schemes, takes its fonts from
             assets/brand/fonts, and body, link and header text reach 4.5:1
             contrast.                           documentation-rendering-brand-001
  theme      Every page is rendered by Material for MkDocs with both color
             schemes, the site navigation and the six theme features, and the
             search index is built.              documentation-rendering-theme-001
  published  No page comes from an internal tree of the docs layout
             (engineering/, pm/, ops/, tests/, tutorials/).
                                                 documentation-structure-published-001
  prefix     The site serves under each --prefix (default /docs/): every page
             and every file it references returns 200 and stays under the
             prefix.                             documentation-rendering-location-001
  versions   Every page carries the version selector and loads
             javascripts/izuma-versions.js. In a site of every release,
             versions.json lists a directory per release, the newest is the one
             marked latest, latest/ holds a copy of it, and the root page opens
             latest/.                            documentation-versions-addresses-001
                                                 documentation-versions-selector-001

<site-dir> is one build, or the site of every release, which holds
versions.json at its root. In the site of every release the page checks read
latest/, the newest release: an older release passed them when it was
published and stays as it was. The versions check reads the whole site, and
the prefix check serves it whole.

Output is one line per problem, `<check><TAB><where><TAB><what>`, then one
summary line. Exit 0 when the site passes, 1 on any problem, 2 on a usage error.
"""
import filecmp
import functools
import http.server
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import urllib.request
from html.parser import HTMLParser
from urllib.parse import unquote, urldefrag, urljoin, urlparse

CHECKS = ("links", "assets", "brand", "theme", "published", "prefix", "versions")
VERSIONS_JS = "javascripts/izuma-versions.js"
VERSIONS_FILE = "versions.json"
LATEST = "latest"
LOGO = "assets/brand/izuma-logo-mono-white.svg"
FAVICON = "assets/brand/favicon-32.png"
CSS = "stylesheets/izuma.css"
BASE_TOKENS = ("--izuma-cobalt", "--izuma-blue", "--izuma-link", "--izuma-orange",
               "--izuma-cobalt-deep", "--izuma-link-dark", "--md-text-font")
FEATURES = ("navigation.sections", "navigation.top", "navigation.footer",
            "search.highlight", "search.suggest", "content.code.copy")
SCHEME_TOKENS = ("--izuma-header-bg", "--izuma-header-fg", "--izuma-link-fg", "--izuma-link-hover-fg",
                 "--md-primary-fg-color", "--md-accent-fg-color", "--md-typeset-a-color")
# The page background and body text of each Material scheme.
SCHEME_BG = {"default": "#ffffff", "slate": "#1e2129"}
SCHEME_TEXT = {"default": "#1f2129", "slate": "#e2e4e9"}
# Trees of the docs layout that hold internal documents, never reader pages.
INTERNAL = ("engineering", "pm", "ops", "tests", "tutorials")
EXTERNAL = re.compile(r"^(https?:)?//", re.I)
SKIP_SCHEMES = ("mailto:", "data:", "javascript:", "#", "tel:")
CSS_URL = re.compile(r"url\(\s*['\"]?([^'\")]+)['\"]?\s*\)|@import\s+['\"]([^'\"]+)['\"]")


class Refs(HTMLParser):
    """Collects what a page links to and what the browser loads for it."""

    def __init__(self):
        super().__init__()
        self.links = []
        self.assets = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        elif tag == "link" and a.get("href"):
            rel = (a.get("rel") or "").lower()
            (self.links if rel in ("canonical", "alternate") else self.assets).append(a["href"])
        elif tag in ("script", "img", "source", "iframe", "video", "audio") and a.get("src"):
            self.assets.append(a["src"])


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def html_pages(site):
    for root, _, files in os.walk(site):
        for name in sorted(files):
            if name.endswith(".html"):
                path = os.path.join(root, name)
                yield path, os.path.relpath(path, site)


def themed(html):
    """True for a page with theme chrome; redirect stubs and fragments have none."""
    return 'class="md-header' in html


def resolve(site, page, ref):
    ref = urldefrag(ref)[0]
    if not ref:
        return None
    path = unquote(urlparse(ref).path)
    base = site if path.startswith("/") else os.path.dirname(page)
    target = os.path.normpath(os.path.join(base, path.lstrip("/")))
    if os.path.isdir(target):
        target = os.path.join(target, "index.html")
    return target


def check_links_assets(site, want_links, want_assets):
    problems = []
    for root, _, files in os.walk(site):
        for name in files:
            if want_assets and name.endswith(".css"):
                rel = os.path.relpath(os.path.join(root, name), site)
                for m in CSS_URL.finditer(read(os.path.join(root, name))):
                    ref = m.group(1) or m.group(2)
                    if EXTERNAL.match(ref):
                        problems.append(("assets", rel, f"loads {ref}"))
    for path, rel in html_pages(site):
        parser = Refs()
        parser.feed(read(path))
        if want_assets:
            for ref in parser.assets:
                if EXTERNAL.match(ref):
                    problems.append(("assets", rel, f"loads {ref}"))
        # MkDocs writes the error page with root-absolute URLs, because a server
        # returns it for a missing path at any depth. No page links to it.
        if not want_links or rel == "404.html":
            continue
        for ref in parser.links + parser.assets:
            if EXTERNAL.match(ref) or ref.startswith(SKIP_SCHEMES):
                continue
            if ref.startswith("/"):
                problems.append(("links", rel, f"{ref} is root-absolute and breaks under a path prefix"))
                continue
            target = resolve(site, path, ref)
            if target and not os.path.exists(target):
                problems.append(("links", rel, f"{ref} resolves to no file"))
    return problems


def luminance(hexcolor):
    h = hexcolor.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    rgb = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def block(css, selector):
    m = re.search(re.escape(selector) + r"\s*\{(.*?)\}", css, re.S)
    return m.group(1) if m else ""


def tokens(body):
    return dict(re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", body))


def resolve_var(value, *scopes):
    for _ in range(5):
        m = re.fullmatch(r"var\((--[\w-]+)\)", value.strip())
        if not m:
            return value.strip()
        for scope in scopes:
            if m.group(1) in scope:
                value = scope[m.group(1)]
                break
        else:
            return None
    return None


def check_brand(site):
    problems = []
    css_path = os.path.join(site, CSS)
    css = read(css_path) if os.path.isfile(css_path) else ""
    if not css:
        problems.append(("brand", CSS, "missing from the build"))
    for rel in (LOGO, FAVICON):
        if not os.path.isfile(os.path.join(site, rel)):
            problems.append(("brand", rel, "missing from the build"))
    for url in re.findall(r"url\(\s*['\"]?([^'\")]+)", css):
        if EXTERNAL.match(url):
            continue  # the assets check reports it
        target = os.path.normpath(os.path.join(site, os.path.dirname(CSS), url))
        if not os.path.isfile(target):
            problems.append(("brand", CSS, f"references {url}, missing from the build"))
    if css and not re.search(r"url\([^)]*assets/brand/fonts/poppins-[^)]*\.woff2", css):
        problems.append(("brand", CSS, "no local Poppins font"))
    if css:
        root = tokens(block(css, ":root"))
        for t in BASE_TOKENS:
            if t not in root:
                problems.append(("brand", CSS, f":root lacks {t}"))
        for scheme in ("default", "slate"):
            scope = tokens(block(css, f'[data-md-color-scheme="{scheme}"]'))
            for t in SCHEME_TOKENS:
                if t not in scope:
                    problems.append(("brand", CSS, f"scheme {scheme} lacks {t}"))
            bg = resolve_var(scope.get("--md-default-bg-color", SCHEME_BG[scheme]), scope, root) or SCHEME_BG[scheme]
            pairs = (
                ("body text", SCHEME_TEXT[scheme], bg),
                ("link text", resolve_var(scope.get("--izuma-link-fg", ""), scope, root), bg),
                ("header text", resolve_var(scope.get("--izuma-header-fg", ""), scope, root),
                 resolve_var(scope.get("--izuma-header-bg", ""), scope, root)),
            )
            for name, fg, back in pairs:
                if not fg or not back or not fg.startswith("#") or not back.startswith("#"):
                    problems.append(("brand", CSS, f"scheme {scheme}: cannot resolve the {name} colors"))
                    continue
                ratio = contrast(fg, back)
                if ratio < 4.5:
                    problems.append(("brand", CSS, f"scheme {scheme}: {name} {fg} on {back} is {ratio:.2f}:1, below 4.5:1"))
    for path, rel in html_pages(site):
        html = read(path)
        if not themed(html):
            continue
        if not re.search(r'<link[^>]+href="[^"]*' + re.escape(CSS) + '"', html):
            problems.append(("brand", rel, f"does not load {CSS}"))
        header = re.search(r'<header class="md-header.*?</header>', html, re.S)
        if not header or not re.search(r'<img[^>]+src="[^"]*' + re.escape(LOGO) + '"', header.group(0)):
            problems.append(("brand", rel, "header lacks the Izuma logo"))
        if not re.search(r'<link rel="icon" href="[^"]*' + re.escape(FAVICON) + '"', html):
            problems.append(("brand", rel, "no Izuma favicon"))
    return problems


def check_theme(site):
    problems = []
    if not os.path.isfile(os.path.join(site, "search", "search_index.json")):
        problems.append(("theme", "search/search_index.json", "missing: the site has no search"))
    for path, rel in html_pages(site):
        html = read(path)
        if re.search(r"<meta\s+http-equiv=[\"']refresh", html, re.I):
            continue  # a redirect stub
        if not themed(html):
            problems.append(("theme", rel, "not rendered by Material for MkDocs"))
            continue
        if 'data-md-color-scheme="slate"' not in html or 'data-md-color-scheme="default"' not in html:
            problems.append(("theme", rel, "lacks the light and dark color schemes"))
        if rel != "404.html" and "md-nav--primary" not in html:
            problems.append(("theme", rel, "lacks the site navigation"))
        # Material writes the enabled features into each page's configuration.
        enabled = page_config(html).get("features", [])
        for feature in FEATURES:
            if feature not in enabled:
                problems.append(("theme", rel, f"theme feature {feature} is off"))
    return problems


def check_published(site):
    problems = []
    for name in INTERNAL:
        top = os.path.join(site, name)
        if not os.path.isdir(top):
            continue
        for path, rel in html_pages(top):
            problems.append(("published", os.path.join(name, rel),
                             f"built from docs/{name}/, an internal tree: add /{name}/ to exclude_docs"))
    return problems


def page_config(html):
    """The configuration Material writes into each page."""
    config = re.search(r'<script id="__config" type="application/json">(.*?)</script>', html, re.S)
    try:
        return json.loads(config.group(1)) if config else {}
    except ValueError:
        return {}


def check_version_pages(site):
    """Every page of one build shows the version selector and runs the kit's script."""
    problems = []
    if not os.path.isfile(os.path.join(site, VERSIONS_JS)):
        problems.append(("versions", VERSIONS_JS, "missing from the build"))
    for path, rel in html_pages(site):
        html = read(path)
        if not themed(html):
            continue
        if (page_config(html).get("version") or {}).get("provider") != "mike":
            problems.append(("versions", rel, "no version selector: extra.version.provider is not mike"))
        if not re.search(r'<script[^>]+src="[^"]*' + re.escape(VERSIONS_JS) + '"', html):
            problems.append(("versions", rel, f"does not load {VERSIONS_JS}"))
    return problems


def same_tree(a, b):
    def files(top):
        return {os.path.relpath(os.path.join(root, name), top)
                for root, _, names in os.walk(top) for name in names}
    listed = files(a)
    return listed == files(b) and all(
        filecmp.cmp(os.path.join(a, rel), os.path.join(b, rel), shallow=False) for rel in listed)


def check_version_site(root):
    """The site of every release: its list, a directory per release, latest, the root page."""
    problems = []

    def problem(where, what):
        problems.append(("versions", where, what))

    try:
        listed = json.loads(read(os.path.join(root, VERSIONS_FILE)))
    except ValueError:
        listed = None
    if not isinstance(listed, list) or not all(isinstance(v, dict) and v.get("version") for v in listed or [None]):
        problem(VERSIONS_FILE, "is not a list of versions")
        return problems
    names, latest = set(), []
    for entry in listed:
        version, aliases = str(entry["version"]), [str(a) for a in entry.get("aliases") or []]
        for name in [version] + aliases:
            names.add(name)
            if not os.path.isfile(os.path.join(root, name, "index.html")):
                problem(VERSIONS_FILE, f"lists {name}, which has no home page in the site")
        if LATEST in aliases:
            latest.append(version)
    newest = str(listed[0]["version"])
    if len(latest) != 1:
        problem(VERSIONS_FILE, f"marks {len(latest)} versions as {LATEST}, want one")
    elif latest[0] != newest:
        problem(VERSIONS_FILE, f"marks {latest[0]} as {LATEST}; the newest release is {newest}")
    elif all(os.path.isdir(os.path.join(root, name)) for name in (newest, LATEST)) \
            and not same_tree(os.path.join(root, newest), os.path.join(root, LATEST)):
        problem(LATEST, f"differs from {newest}, the newest release")
    for name in sorted(os.listdir(root)):
        if os.path.isdir(os.path.join(root, name)) and not name.startswith(".") and name not in names:
            problem(name, f"a directory that {VERSIONS_FILE} does not list")
    home = os.path.join(root, "index.html")
    if not os.path.isfile(home):
        problem("index.html", f"missing: the site root does not open {LATEST}/")
        return problems
    html = read(home)
    parser = AllRefs()
    parser.feed(html)
    targets = parser.refs + re.findall(r"url=([^\"'>\s]+)", html) + re.findall(r'replace\(\s*"([^"]*)"', html)
    if not targets:
        problem("index.html", f"does not open {LATEST}/")
    for target in sorted(set(targets)):
        if target != LATEST + "/":
            problem("index.html", f"opens {target}, want {LATEST}/")
    return problems


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class AllRefs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for key in ("href", "src"):
            if a.get(key):
                self.refs.append(a[key])


def check_prefix(site, prefix):
    prefix = "/" + prefix.strip("/") + "/"
    problems = []
    root = tempfile.mkdtemp()
    try:
        target = os.path.join(root, prefix.strip("/"))
        shutil.copytree(site, target)
        # A server returns the error page for a missing path at any depth, so
        # MkDocs writes it with root-absolute URLs. It is not part of the walk.
        error_page = os.path.join(target, "404.html")
        if os.path.exists(error_page):
            os.remove(error_page)
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=root))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_address[1]}"
        seen, queue, pages = set(), [base + prefix], 0
        if os.path.isfile(os.path.join(target, VERSIONS_FILE)):
            queue.append(base + prefix + VERSIONS_FILE)
        while queue:
            url = queue.pop()
            if url in seen:
                continue
            seen.add(url)
            path = urlparse(url).path
            if not path.startswith(prefix):
                problems.append(("prefix", prefix, f"{path} is requested outside the prefix"))
                continue
            try:
                with urllib.request.urlopen(url, timeout=10) as resp:
                    ctype, body = resp.headers.get("Content-Type", ""), resp.read()
            except Exception as exc:  # noqa: BLE001
                problems.append(("prefix", prefix, f"{path}: {exc}"))
                continue
            text = body.decode("utf-8", errors="replace")
            if "text/css" in ctype:
                for ref in re.findall(r"url\(\s*['\"]?([^'\")]+)", text):
                    if not EXTERNAL.match(ref) and not ref.startswith(("data:", "#")):
                        queue.append(urldefrag(urljoin(url, ref))[0])
                continue
            if "text/html" not in ctype:
                continue
            pages += 1
            parser = AllRefs()
            parser.feed(text)
            for ref in parser.refs:
                if EXTERNAL.match(ref) or ref.startswith(SKIP_SCHEMES):
                    continue
                queue.append(urldefrag(urljoin(url, ref))[0])
        server.shutdown()
        server.server_close()
        if not pages:
            problems.append(("prefix", prefix, "served no page"))
    finally:
        shutil.rmtree(root, ignore_errors=True)
    return problems


def main(argv):
    site, prefixes, skip = None, [], set()
    args = list(argv)
    while args:
        arg = args.pop(0)
        if arg in ("-h", "--help"):
            print(__doc__.strip())
            return 0
        if arg in ("--prefix", "--skip"):
            if not args:
                print(f"docs-site-check: {arg} needs a value", file=sys.stderr)
                return 2
            value = args.pop(0)
            if arg == "--prefix":
                prefixes.append(value)
            elif value in CHECKS:
                skip.add(value)
            else:
                print(f"docs-site-check: unknown check {value}; checks are {', '.join(CHECKS)}", file=sys.stderr)
                return 2
        elif arg.startswith("-"):
            print(f"docs-site-check: unknown flag {arg}", file=sys.stderr)
            return 2
        elif site is None:
            site = arg
        else:
            print(f"docs-site-check: unexpected argument {arg}", file=sys.stderr)
            return 2
    if site is None or not os.path.isdir(site):
        print("docs-site-check: usage: docs-site-check.py <site-dir> [--prefix <path>]... [--skip <check>]...",
              file=sys.stderr)
        return 2
    whole = os.path.abspath(site)
    # The site of every release holds its list at the root; the page checks
    # then read the newest release.
    versioned = os.path.isfile(os.path.join(whole, VERSIONS_FILE))
    site = os.path.join(whole, LATEST) if versioned and os.path.isdir(os.path.join(whole, LATEST)) else whole
    pages = sum(1 for _ in html_pages(site))
    problems = []
    if pages == 0:
        problems.append(("links", ".", "the site holds no page"))
    problems += check_links_assets(site, "links" not in skip, "assets" not in skip)
    if "brand" not in skip:
        problems += check_brand(site)
    if "theme" not in skip:
        problems += check_theme(site)
    if "published" not in skip:
        problems += check_published(site)
    if "versions" not in skip:
        problems += check_version_pages(site)
        if versioned:
            problems += check_version_site(whole)
    if "prefix" not in skip:
        for prefix in prefixes or ["/docs/"]:
            problems += check_prefix(whole, prefix)
    seen = set()
    for item in problems:
        if item not in seen:
            seen.add(item)
            print("\t".join(item))
    print(f"docs-site-check\tpages {pages}\tproblems {len(seen)}")
    return 1 if seen else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
