#!/usr/bin/env python3
"""Tests for the izuma-docs kit tool and the site check it installs.

Run: python3 -m unittest discover -s skills/izuma-docs-writer/tests

The site check runs against a hand-built site that carries the markers of a
Material for MkDocs build, so the suite needs no MkDocs. RealBuild builds the
kit with MkDocs when the MKDOCS environment variable names a `mkdocs` that has
Material installed, and skips otherwise. It publishes releases too when `mike`
sits beside that `mkdocs`.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(SKILL, "scripts", "izuma-docs")
KIT = os.path.join(SKILL, "kit")
CHECK = os.path.join(KIT, "scripts", "docs-site-check.py")
VERSIONS = os.path.join(KIT, "scripts", "docs-versions.py")

PAGE = """<!doctype html>
<html><head>
<link rel="icon" href="{up}assets/brand/favicon-32.png">
<link rel="stylesheet" href="{up}stylesheets/izuma.css">
<script id="__config" type="application/json">{{"base": ".", "version": {{"provider": "mike", "alias": true}}, "features": ["navigation.sections", "navigation.top", "navigation.footer", "search.highlight", "search.suggest", "content.code.copy"]}}</script>
<script src="{up}javascripts/izuma-versions.js"></script>
{head}
</head>
<body data-md-color-scheme="default">
<input data-md-color-scheme="default"><input data-md-color-scheme="slate">
<header class="md-header"><a class="md-logo"><img src="{up}assets/brand/izuma-logo-mono-white.svg"></a></header>
<nav class="md-nav md-nav--primary"><a href="{up}index.html">Home</a></nav>
{body}
</body></html>
"""


def run(*argv, cwd=None):
    proc = subprocess.run([sys.executable, *argv], capture_output=True, text=True, cwd=cwd)
    return proc.returncode, proc.stdout, proc.stderr


def slurp(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


class Temp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)


MAKEFILE = ("docs:\n\t@true\ndocs-check:\n\t@true\ndocs-serve: docs\n\t@true\n"
            "docs-run: docs-serve\ndocs-site-check: docs\n\t@python3 scripts/docs-site-check.py build/docs\n"
            "docs-release: docs\n\t@python3 scripts/docs-versions.py version publish $(VERSION)\n"
            "docs-versions:\n\t@python3 scripts/docs-versions.py site export build/docs-versions\n")
STANDARD = os.path.join(os.path.dirname(os.path.dirname(SKILL)), "docstemplate", "docs",
                        "engineering", "requirements", "generic", "documentation")


def conform(repo):
    """Install the kit and give the repo its make targets and requirement files."""
    run(TOOL, "kit", "install", repo)
    write(os.path.join(repo, "Makefile"), MAKEFILE)
    shutil.copytree(STANDARD, os.path.join(repo, "docs/engineering/requirements/generic/documentation"))


class Kit(Temp):
    def test_install_copies_the_kit_and_writes_starters(self):
        rc, out, _ = run(TOOL, "kit", "install", self.tmp)
        self.assertEqual(rc, 0)
        verbs = [line.split("\t")[0] for line in out.splitlines()]
        self.assertEqual(verbs.count("wrote"), 2)
        self.assertEqual(verbs.count("copied"), 19)
        for rel in ("docs/stylesheets/izuma.css", "docs/assets/brand/izuma-logo-mono-white.svg",
                    "docs/assets/brand/fonts/OFL.txt", "docs/javascripts/izuma-versions.js",
                    "scripts/docs-site-check.py", "scripts/docs-versions.py",
                    "mkdocs.yml", "docs-requirements.txt"):
            self.assertTrue(os.path.isfile(os.path.join(self.tmp, rel)), rel)
        config = slurp(os.path.join(self.tmp, "mkdocs.yml"))
        self.assertIn(f"site_name: {os.path.basename(self.tmp)}", config)
        self.assertNotIn("__SITE", config)

    def test_second_install_is_silent(self):
        run(TOOL, "kit", "install", self.tmp)
        rc, out, _ = run(TOOL, "kit", "install", self.tmp)
        self.assertEqual((rc, out), (0, ""))

    def test_dry_run_writes_nothing(self):
        rc, out, _ = run(TOOL, "kit", "install", "--dry-run", self.tmp)
        self.assertEqual(rc, 0)
        self.assertIn("copied\tdocs/stylesheets/izuma.css", out)
        self.assertEqual(os.listdir(self.tmp), [])

    def test_install_keeps_a_repo_owned_config(self):
        write(os.path.join(self.tmp, "mkdocs.yml"), "site_name: mine\n")
        run(TOOL, "kit", "install", self.tmp)
        self.assertEqual(slurp(os.path.join(self.tmp, "mkdocs.yml")), "site_name: mine\n")

    def test_install_restores_an_edited_kit_file(self):
        run(TOOL, "kit", "install", self.tmp)
        css = os.path.join(self.tmp, "docs/stylesheets/izuma.css")
        write(css, "body { color: red; }\n")
        rc, out, _ = run(TOOL, "kit", "status", self.tmp)
        self.assertEqual(rc, 1)
        self.assertIn("differs\tdocs/stylesheets/izuma.css", out)
        rc, out, _ = run(TOOL, "kit", "install", self.tmp)
        self.assertEqual(out.strip(), "updated\tdocs/stylesheets/izuma.css")
        self.assertEqual(slurp(css), slurp(os.path.join(KIT, "docs/stylesheets/izuma.css")))

    @unittest.skipUnless(os.path.isdir(STANDARD), "the docs template is not beside the skill")
    def test_status_is_silent_on_a_conforming_repo(self):
        conform(self.tmp)
        rc, out, _ = run(TOOL, "kit", "status", self.tmp)
        self.assertEqual((rc, out), (0, ""))

    @unittest.skipUnless(os.path.isdir(STANDARD), "the docs template is not beside the skill")
    def test_status_reports_a_requirement_file_that_is_absent_or_behind(self):
        conform(self.tmp)
        base = os.path.join(self.tmp, "docs/engineering/requirements/generic/documentation")
        os.remove(os.path.join(base, "structure.md"))
        rendering = os.path.join(base, "rendering.md")
        write(rendering, slurp(rendering).replace("documentation-rendering-brand-001", "documentation-rendering-x-001"))
        rc, out, _ = run(TOOL, "kit", "status", self.tmp)
        self.assertEqual(rc, 1)
        self.assertIn("standard\tdocs/engineering/requirements/generic/documentation/structure.md\tmissing", out)
        self.assertIn("rendering.md\tlacks documentation-rendering-brand-001: the repo's docs template is behind", out)

    def test_status_reports_a_site_check_target_that_does_not_run_the_check(self):
        run(TOOL, "kit", "install", self.tmp)
        write(os.path.join(self.tmp, "Makefile"), MAKEFILE.replace("@python3 scripts/docs-site-check.py build/docs", "@true"))
        _, out, _ = run(TOOL, "kit", "status", self.tmp)
        self.assertIn("make\tdocs-site-check\tdoes not run docs-site-check.py", out)

    def test_status_reports_a_release_target_that_does_not_run_the_publisher(self):
        run(TOOL, "kit", "install", self.tmp)
        write(os.path.join(self.tmp, "Makefile"), MAKEFILE.replace("python3 scripts/docs-versions.py", "mike"))
        _, out, _ = run(TOOL, "kit", "status", self.tmp)
        self.assertIn("make\tdocs-release\tdoes not run docs-versions.py", out)
        self.assertIn("make\tdocs-versions\tdoes not run docs-versions.py", out)
        self.assertNotIn("make\tdocs-site-check\t", out)

    def test_status_wants_the_version_selector(self):
        run(TOOL, "kit", "install", self.tmp)
        config = os.path.join(self.tmp, "mkdocs.yml")
        text = slurp(config).replace("  version:\n    provider: mike\n    alias: true\n", "")
        write(config, text.replace("extra_javascript:\n  - javascripts/izuma-versions.js\n", ""))
        _, out, _ = run(TOOL, "kit", "status", self.tmp)
        self.assertIn("config\tmkdocs.yml\textra.version.provider is unset, want mike", out)
        self.assertIn("config\tmkdocs.yml\textra.version.alias is unset, want true", out)
        self.assertIn("config\tmkdocs.yml\textra_javascript lacks javascripts/izuma-versions.js", out)

    def test_status_wants_the_mike_pin(self):
        run(TOOL, "kit", "install", self.tmp)
        write(os.path.join(self.tmp, "docs-requirements.txt"), "mkdocs==1.6.1\nmkdocs-material==9.6.23\n")
        _, out, _ = run(TOOL, "kit", "status", self.tmp)
        self.assertIn("requirements\tdocs-requirements.txt\tdoes not pin mike", out)

    def test_status_wants_the_izuma_footer(self):
        run(TOOL, "kit", "install", self.tmp)
        config = os.path.join(self.tmp, "mkdocs.yml")
        text = slurp(config).replace("copyright: Copyright &copy; Izuma Networks\n", "").replace("  generator: false\n", "")
        write(config, text)
        _, out, _ = run(TOOL, "kit", "status", self.tmp)
        self.assertIn("config\tmkdocs.yml\textra.generator is unset, want false", out)
        self.assertIn("config\tmkdocs.yml\tcopyright does not name Izuma Networks", out)

    def test_files_names_the_requirements_file_the_repo_uses(self):
        write(os.path.join(self.tmp, "mk/docs-requirements.txt"), "mkdocs==1.6.1\n")
        rc, out, _ = run(TOOL, "kit", "files", self.tmp)
        self.assertEqual(rc, 0)
        self.assertIn("repo\tmk/docs-requirements.txt", out)
        self.assertIn("kit\tscripts/docs-site-check.py", out)

    def test_status_names_missing_make_targets(self):
        run(TOOL, "kit", "install", self.tmp)
        write(os.path.join(self.tmp, "Makefile"), "docs:\n\t@true\n")
        rc, out, _ = run(TOOL, "kit", "status", self.tmp)
        self.assertEqual(rc, 1)
        self.assertNotIn("make\tdocs\t", out)
        self.assertIn("make\tdocs-site-check\tno such target", out)

    def test_status_reports_another_theme(self):
        run(TOOL, "kit", "install", self.tmp)
        write(os.path.join(self.tmp, "mkdocs.yml"),
              "site_name: x\ntheme:\n  name: readthedocs\nmarkdown_extensions:\n  - pymdownx.superfences\n")
        rc, out, _ = run(TOOL, "kit", "status", self.tmp)
        self.assertEqual(rc, 1)
        self.assertIn("config\tmkdocs.yml\ttheme.name is readthedocs, want material", out)
        self.assertIn("config\tmkdocs.yml\textra_css lacks stylesheets/izuma.css", out)
        self.assertIn("config\tmkdocs.yml\tmarkdown_extensions lacks admonition", out)
        self.assertNotIn("lacks pymdownx.superfences", out)
        self.assertNotIn("plugins lacks search", out)

    def test_status_wants_an_exclude_for_an_internal_tree(self):
        run(TOOL, "kit", "install", self.tmp)
        os.makedirs(os.path.join(self.tmp, "docs/engineering"))
        config = os.path.join(self.tmp, "mkdocs.yml")
        write(config, slurp(config).replace("  /engineering/\n", ""))
        _, out, _ = run(TOOL, "kit", "status", self.tmp)
        self.assertIn("config\tmkdocs.yml\texclude_docs lacks /engineering/", out)
        self.assertNotIn("exclude_docs lacks /pm/", out)

    def test_status_wants_an_exclude_for_the_ops_tree(self):
        run(TOOL, "kit", "install", self.tmp)
        os.makedirs(os.path.join(self.tmp, "docs/ops/requirements/generic"))
        config = os.path.join(self.tmp, "mkdocs.yml")
        _, out, _ = run(TOOL, "kit", "status", self.tmp)
        self.assertNotIn("exclude_docs lacks /ops/", out)
        write(config, slurp(config).replace("  /ops/\n", ""))
        _, out, _ = run(TOOL, "kit", "status", self.tmp)
        self.assertIn("config\tmkdocs.yml\texclude_docs lacks /ops/", out)

    def test_status_reports_a_missing_pin(self):
        run(TOOL, "kit", "install", self.tmp)
        os.remove(os.path.join(self.tmp, "docs-requirements.txt"))
        write(os.path.join(self.tmp, "mk/docs-requirements.txt"), "mkdocs==1.6.1\n")
        _, out, _ = run(TOOL, "kit", "status", self.tmp)
        self.assertIn("requirements\tmk/docs-requirements.txt\tdoes not pin mkdocs-material", out)

    def test_flags_parse_in_any_position(self):
        rc, out, _ = run(TOOL, "--docs", "site-src", "kit", "--scripts=tools", "install", self.tmp, "--dry-run")
        self.assertEqual(rc, 0)
        self.assertIn("copied\tsite-src/stylesheets/izuma.css", out)
        self.assertIn("copied\ttools/docs-site-check.py", out)

    def test_usage_errors_exit_two(self):
        for argv in (["site"], ["kit"], ["kit", "burn"], ["kit", "status", "--bogus"],
                     ["kit", "status", os.path.join(self.tmp, "absent")]):
            rc, _, err = run(TOOL, *argv)
            self.assertEqual(rc, 2, argv)
            self.assertTrue(err.startswith("izuma-docs: "), argv)


class SiteCheck(Temp):
    def site(self, head="", body="", nested_body=""):
        site = os.path.join(self.tmp, "site")
        shutil.copytree(os.path.join(KIT, "docs"), site)
        write(os.path.join(site, "search/search_index.json"), "{}")
        write(os.path.join(site, "index.html"),
              PAGE.format(up="", head=head, body='<a href="guide/index.html">Guide</a>' + body))
        write(os.path.join(site, "guide/index.html"),
              PAGE.format(up="../", head="", body='<a href="../index.html">Home</a>' + nested_body))
        return site

    def check(self, site, *flags):
        rc, out, _ = run(CHECK, site, *flags)
        return rc, out

    def test_a_conforming_site_passes(self):
        rc, out = self.check(self.site(), "--prefix", "/docs/", "--prefix", "/a/b/")
        self.assertEqual(out.strip(), "docs-site-check\tpages 2\tproblems 0")
        self.assertEqual(rc, 0)

    def test_a_broken_link_fails(self):
        rc, out = self.check(self.site(body='<a href="absent.html">x</a>'))
        self.assertEqual(rc, 1)
        self.assertIn("links\tindex.html\tabsent.html resolves to no file", out)

    def test_a_root_absolute_link_fails(self):
        rc, out = self.check(self.site(nested_body='<a href="/index.html">x</a>'), "--skip", "prefix")
        self.assertEqual(rc, 1)
        self.assertIn("links\tguide/index.html\t/index.html is root-absolute", out)

    def test_the_prefix_walk_catches_a_request_outside_the_prefix(self):
        rc, out = self.check(self.site(nested_body='<a href="../../index.html">x</a>'), "--skip", "links")
        self.assertEqual(rc, 1)
        self.assertIn("prefix\t/docs/\t/index.html is requested outside the prefix", out)

    def test_an_external_script_fails(self):
        rc, out = self.check(self.site(head='<script src="https://cdn.example.com/x.js"></script>'))
        self.assertEqual(rc, 1)
        self.assertIn("assets\tindex.html\tloads https://cdn.example.com/x.js", out)

    def test_an_external_font_in_a_stylesheet_fails(self):
        site = self.site()
        with open(os.path.join(site, "stylesheets/izuma.css"), "a") as fh:
            fh.write('@font-face { font-family: "P"; src: url("https://fonts.example.com/p.woff2"); }\n')
        rc, out = self.check(site)
        self.assertEqual(rc, 1)
        self.assertIn("assets\tstylesheets/izuma.css\tloads https://fonts.example.com/p.woff2", out)

    def test_an_external_reader_link_is_permitted(self):
        rc, _ = self.check(self.site(body='<a href="https://example.com/">site</a>'))
        self.assertEqual(rc, 0)

    def test_a_page_without_the_logo_fails(self):
        site = self.site()
        page = os.path.join(site, "guide/index.html")
        write(page, slurp(page).replace('<img src="../assets/brand/izuma-logo-mono-white.svg">', ""))
        rc, out = self.check(site)
        self.assertEqual(rc, 1)
        self.assertIn("brand\tguide/index.html\theader lacks the Izuma logo", out)

    def test_a_page_without_the_stylesheet_or_favicon_fails(self):
        site = self.site()
        page = os.path.join(site, "index.html")
        text = slurp(page)
        text = text.replace('<link rel="stylesheet" href="stylesheets/izuma.css">', "")
        text = text.replace('<link rel="icon" href="assets/brand/favicon-32.png">', "")
        write(page, text)
        rc, out = self.check(site)
        self.assertEqual(rc, 1)
        self.assertIn("brand\tindex.html\tdoes not load stylesheets/izuma.css", out)
        self.assertIn("brand\tindex.html\tno Izuma favicon", out)

    def test_a_missing_brand_file_fails(self):
        site = self.site()
        os.remove(os.path.join(site, "assets/brand/fonts/poppins-400-latin.woff2"))
        rc, out = self.check(site)
        self.assertEqual(rc, 1)
        self.assertIn("brand\tstylesheets/izuma.css\treferences ../assets/brand/fonts/poppins-400-latin.woff2", out)

    def test_low_contrast_fails(self):
        site = self.site()
        css = os.path.join(site, "stylesheets/izuma.css")
        write(css, slurp(css).replace("--izuma-link: #245ab1;", "--izuma-link: #3684f5;"))
        rc, out = self.check(site)
        self.assertEqual(rc, 1)
        self.assertRegex(out, r"brand\tstylesheets/izuma.css\tscheme default: link text #3684f5 on #ffffff is 3\.\d\d:1")

    def test_a_missing_scheme_token_fails(self):
        site = self.site()
        css = os.path.join(site, "stylesheets/izuma.css")
        text = slurp(css)
        head, tail = text.split('[data-md-color-scheme="slate"]', 1)
        tail = tail.replace("  --izuma-link-fg: var(--izuma-link-dark);\n", "", 1)
        write(css, head + '[data-md-color-scheme="slate"]' + tail)
        rc, out = self.check(site)
        self.assertEqual(rc, 1)
        self.assertIn("brand\tstylesheets/izuma.css\tscheme slate lacks --izuma-link-fg", out)

    def test_another_theme_fails(self):
        site = self.site()
        write(os.path.join(site, "plain/index.html"), "<html><body><h1>Built with another theme</h1></body></html>")
        rc, out = self.check(site)
        self.assertEqual(rc, 1)
        self.assertIn("theme\tplain/index.html\tnot rendered by Material for MkDocs", out)

    def test_a_page_with_a_theme_feature_off_fails(self):
        site = self.site()
        page = os.path.join(site, "index.html")
        write(page, slurp(page).replace('"content.code.copy"', '"content.tooltips"'))
        rc, out = self.check(site)
        self.assertEqual(rc, 1)
        self.assertIn("theme\tindex.html\ttheme feature content.code.copy is off", out)

    def test_a_site_without_search_fails(self):
        site = self.site()
        shutil.rmtree(os.path.join(site, "search"))
        rc, out = self.check(site)
        self.assertEqual(rc, 1)
        self.assertIn("theme\tsearch/search_index.json\tmissing", out)

    def test_a_page_from_an_internal_tree_fails(self):
        site = self.site()
        write(os.path.join(site, "engineering/requirements/x/index.html"),
              PAGE.format(up="../../../", head="", body=""))
        rc, out = self.check(site)
        self.assertEqual(rc, 1)
        self.assertIn("published\tengineering/requirements/x/index.html\tbuilt from docs/engineering/", out)

    def test_a_page_without_the_version_selector_fails(self):
        site = self.site()
        page = os.path.join(site, "guide/index.html")
        text = slurp(page).replace('"version": {"provider": "mike", "alias": true}, ', "")
        write(page, text.replace('<script src="../javascripts/izuma-versions.js"></script>', ""))
        rc, out = self.check(site)
        self.assertEqual(rc, 1)
        self.assertIn("versions\tguide/index.html\tno version selector", out)
        self.assertIn("versions\tguide/index.html\tdoes not load javascripts/izuma-versions.js", out)
        self.assertNotIn("versions\tindex.html", out)

    def test_a_build_without_the_version_script_fails(self):
        site = self.site()
        os.remove(os.path.join(site, "javascripts/izuma-versions.js"))
        rc, out = self.check(site, "--skip", "links", "--skip", "prefix")
        self.assertEqual(rc, 1)
        self.assertIn("versions\tjavascripts/izuma-versions.js\tmissing from the build", out)

    def releases(self, listed='[{"version": "2.0", "title": "2.0", "aliases": ["latest"]},'
                              ' {"version": "1.0", "title": "1.0", "aliases": []}]'):
        """The site of every release: 2.0 and 1.0, latest as a copy of 2.0."""
        whole = os.path.join(self.tmp, "whole")
        shutil.rmtree(whole, ignore_errors=True)
        shutil.rmtree(os.path.join(self.tmp, "site"), ignore_errors=True)
        build = self.site()
        for name in ("1.0", "2.0", "latest"):
            shutil.copytree(build, os.path.join(whole, name))
        write(os.path.join(whole, "versions.json"), listed)
        write(os.path.join(whole, "index.html"),
              '<html><head><noscript><meta http-equiv="refresh" content="1; url=latest/"></noscript>'
              '<script>window.location.replace("latest/" + window.location.hash);</script></head>'
              '<body><a href="latest/">latest/</a></body></html>')
        return whole

    def test_the_site_of_every_release_passes(self):
        rc, out = self.check(self.releases(), "--prefix", "/docs/", "--prefix", "/a/b/")
        self.assertEqual(out.strip(), "docs-site-check\tpages 2\tproblems 0")
        self.assertEqual(rc, 0)

    def test_the_page_checks_read_the_newest_release(self):
        whole = self.releases()
        write(os.path.join(whole, "1.0/index.html"), "<html><body><h1>Another theme</h1></body></html>")
        self.assertEqual(self.check(whole)[0], 0)
        os.remove(os.path.join(whole, "latest/assets/brand/favicon-32.png"))
        os.remove(os.path.join(whole, "2.0/assets/brand/favicon-32.png"))
        rc, out = self.check(whole)
        self.assertEqual(rc, 1)
        self.assertIn("brand\tassets/brand/favicon-32.png\tmissing from the build", out)

    def test_a_listed_release_without_a_directory_fails(self):
        whole = self.releases()
        shutil.rmtree(os.path.join(whole, "1.0"))
        rc, out = self.check(whole)
        self.assertEqual(rc, 1)
        self.assertIn("versions\tversions.json\tlists 1.0, which has no home page in the site", out)

    def test_an_unlisted_directory_fails(self):
        whole = self.releases()
        shutil.copytree(os.path.join(whole, "1.0"), os.path.join(whole, "0.9"))
        rc, out = self.check(whole)
        self.assertEqual(rc, 1)
        self.assertIn("versions\t0.9\ta directory that versions.json does not list", out)

    def test_latest_must_be_the_newest_release(self):
        whole = self.releases('[{"version": "2.0", "title": "2.0", "aliases": []},'
                              ' {"version": "1.0", "title": "1.0", "aliases": ["latest"]}]')
        rc, out = self.check(whole)
        self.assertEqual(rc, 1)
        self.assertIn("versions\tversions.json\tmarks 1.0 as latest; the newest release is 2.0", out)
        whole = self.releases('[{"version": "2.0", "title": "2.0", "aliases": []},'
                              ' {"version": "1.0", "title": "1.0", "aliases": []}]')
        shutil.rmtree(os.path.join(whole, "latest"))
        rc, out = self.check(whole)
        self.assertIn("versions\tversions.json\tmarks 0 versions as latest, want one", out)

    def test_latest_must_hold_the_newest_release(self):
        whole = self.releases()
        page = os.path.join(whole, "latest/guide/index.html")
        write(page, slurp(page).replace("Home", "Start"))
        rc, out = self.check(whole)
        self.assertEqual(rc, 1)
        self.assertIn("versions\tlatest\tdiffers from 2.0, the newest release", out)

    def test_the_site_root_must_open_latest(self):
        whole = self.releases()
        home = os.path.join(whole, "index.html")
        write(home, slurp(home).replace("latest/", "/docs/latest/"))
        rc, out = self.check(whole, "--skip", "prefix")
        self.assertEqual(rc, 1)
        self.assertIn("versions\tindex.html\topens /docs/latest/, want latest/", out)
        os.remove(home)
        rc, out = self.check(whole, "--skip", "prefix")
        self.assertIn("versions\tindex.html\tmissing: the site root does not open latest/", out)

    def test_a_broken_list_of_versions_fails(self):
        whole = self.releases("{}")
        rc, out = self.check(whole)
        self.assertEqual(rc, 1)
        self.assertIn("versions\tversions.json\tis not a list of versions", out)

    def test_skip_drops_a_check(self):
        site = self.site()
        os.remove(os.path.join(site, "assets/brand/favicon-32.png"))
        self.assertEqual(self.check(site)[0], 1)
        self.assertEqual(self.check(site, "--skip", "brand", "--skip", "links", "--skip", "prefix")[0], 0)

    def test_usage_errors_exit_two(self):
        for argv in ([], [os.path.join(self.tmp, "absent")], [self.tmp, "--skip", "nothing"], [self.tmp, "--bogus"]):
            rc, _, err = run(CHECK, *argv)
            self.assertEqual(rc, 2, argv)
            self.assertTrue(err.startswith("docs-site-check: "), argv)


class Versions(Temp):
    """docs-versions.py, as far as it runs without mike."""

    def setUp(self):
        super().setUp()
        self.git("init", "-q", "-b", "main", ".")

    def git(self, *args):
        proc = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
                              cwd=self.tmp, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return proc.stdout

    def test_list_is_silent_when_nothing_is_published(self):
        self.assertEqual(run(VERSIONS, "version", "list", cwd=self.tmp)[:2], (0, ""))

    def test_export_fails_when_nothing_is_published(self):
        rc, out, err = run(VERSIONS, "site", "export", "out", cwd=self.tmp)
        self.assertEqual((rc, out), (1, ""))
        self.assertIn("no version is published on docs-versions", err)

    def site_branch(self):
        """A branch that holds a published site, as `version publish` leaves it."""
        self.git("checkout", "-q", "--orphan", "docs-versions")
        write(os.path.join(self.tmp, "versions.json"),
              '[{"version": "2.0", "title": "2.0", "aliases": ["latest"]}, {"version": "1.0", "title": "1.0", "aliases": []}]')
        for name in ("1.0", "2.0", "latest"):
            write(os.path.join(self.tmp, name, "index.html"), name)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "site")
        self.git("checkout", "-q", "--orphan", "main")
        self.git("rm", "-rfq", ".")

    def test_list_and_export_read_the_branch(self):
        self.site_branch()
        rc, out, _ = run(VERSIONS, "version", "list", cwd=self.tmp)
        self.assertEqual((rc, out), (0, "2.0\t2.0\tlatest\n1.0\t1.0\t-\n"))
        rc, out, _ = run(VERSIONS, "--branch=docs-versions", "site", "export", "out", cwd=self.tmp)
        self.assertEqual((rc, out), (0, "exported\tout\t2 versions\n"))
        self.assertEqual(slurp(os.path.join(self.tmp, "out/latest/index.html")), "latest")
        # A second export replaces the first; a directory of other files is refused.
        write(os.path.join(self.tmp, "out/stale.html"), "stale")
        self.assertEqual(run(VERSIONS, "site", "export", "out", cwd=self.tmp)[0], 0)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "out/stale.html")))
        write(os.path.join(self.tmp, "other/keep.txt"), "keep")
        rc, _, err = run(VERSIONS, "site", "export", "other", cwd=self.tmp)
        self.assertEqual(rc, 1)
        self.assertIn("other holds files that are not an exported site", err)
        self.assertEqual(slurp(os.path.join(self.tmp, "other/keep.txt")), "keep")

    def test_usage_errors_exit_two(self):
        for argv in (["publish"], ["version"], ["version", "burn"], ["version", "publish"],
                     ["version", "publish", "latest"], ["version", "publish", "a/b"],
                     ["version", "list", "--bogus"], ["site", "export"]):
            rc, _, err = run(VERSIONS, *argv, cwd=self.tmp)
            self.assertEqual(rc, 2, argv)
            self.assertTrue(err.startswith("docs-versions: "), argv)


class RealBuild(Temp):
    def test_releases_publish_and_the_site_passes_its_check(self):
        mkdocs = os.environ.get("MKDOCS")
        mike = os.path.join(os.path.dirname(mkdocs), "mike") if mkdocs else ""
        if not os.path.isfile(mike):
            self.skipTest("set MKDOCS to a mkdocs with Material installed and mike beside it")
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")
        subprocess.run([*git, "init", "-q", "-b", "main", "."], cwd=self.tmp, check=True)
        run(TOOL, "kit", "install", self.tmp)
        page = os.path.join(self.tmp, "docs/index.md")
        tool = os.path.join(self.tmp, "scripts/docs-versions.py")

        write(page, "# Product\n")
        subprocess.run([*git, "add", "-A"], cwd=self.tmp, check=True)
        subprocess.run([*git, "commit", "-q", "-m", "docs"], cwd=self.tmp, check=True)

        def publish(release, text):
            write(page, f"# Product\n\n{text}\n")
            return subprocess.run([sys.executable, tool, "version", "publish", release, "--mike", mike],
                                  cwd=self.tmp, env=env, capture_output=True, text=True)

        def shown(release):
            return subprocess.run([*git, "show", f"docs-versions:{release}/index.html"],
                                  cwd=self.tmp, capture_output=True, text=True).stdout

        proc = publish("1.0", "First text.")
        self.assertEqual((proc.returncode, proc.stdout), (0, "published\t1.0\nlatest\t1.0\n"), proc.stderr)
        proc = publish("2.0", "Second text.")
        self.assertEqual(proc.stdout, "published\t2.0\nlatest\t2.0\n", proc.stderr)
        self.assertIn("First text.", shown("1.0"))
        self.assertIn("Second text.", shown("latest"))
        # A correction to an older release replaces it and leaves latest alone.
        proc = publish("1.0", "First text, corrected.")
        self.assertEqual(proc.stdout, "published\t1.0\n", proc.stderr)
        self.assertIn("corrected", shown("1.0"))
        self.assertIn("Second text.", shown("latest"))
        # A build that fails strict mode publishes nothing.
        proc = publish("3.0", "[broken](absent.md)")
        self.assertEqual((proc.returncode, proc.stdout), (1, ""))
        self.assertIn("the strict build failed; nothing is published", proc.stderr)
        rc, out, _ = run(tool, "version", "list", cwd=self.tmp)
        self.assertEqual(out, "2.0\t2.0\tlatest\n1.0\t1.0\t-\n")
        whole = os.path.join(self.tmp, "build/docs-versions")
        self.assertEqual(run(tool, "site", "export", whole, cwd=self.tmp)[0], 0)
        rc, text, _ = run(os.path.join(self.tmp, "scripts/docs-site-check.py"), whole)
        self.assertEqual(rc, 0, text)


    def test_the_kit_builds_strict_and_passes_its_own_check(self):
        mkdocs = os.environ.get("MKDOCS")
        if not mkdocs or not os.path.isfile(mkdocs):
            self.skipTest("set MKDOCS to a mkdocs with Material installed")
        run(TOOL, "kit", "install", self.tmp)
        write(os.path.join(self.tmp, "docs/index.md"), "# Product\n\nProduct is a fixture.\n")
        write(os.path.join(self.tmp, "docs/engineering/requirements/internal.md"), "# Internal only\n")
        out = os.path.join(self.tmp, "build/docs")
        proc = subprocess.run([mkdocs, "build", "--strict", "--site-dir", out],
                              cwd=self.tmp, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertFalse(os.path.exists(os.path.join(out, "engineering")))
        rc, text, _ = run(os.path.join(self.tmp, "scripts/docs-site-check.py"), out)
        self.assertEqual(rc, 0, text)
        # A page the navigation omits stops a strict build. `--quiet` would hide the
        # warning from strict mode, so the build runs without it.
        write(os.path.join(self.tmp, "docs/orphan.md"), "# Orphan\n")
        proc = subprocess.run([mkdocs, "build", "--strict", "--site-dir", out],
                              cwd=self.tmp, capture_output=True, text=True)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("orphan.md", proc.stderr + proc.stdout)


if __name__ == "__main__":
    unittest.main()
