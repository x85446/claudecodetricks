"""Tests for the docstemplate tool. Each one builds its own template and repo."""

import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.realpath(__file__))
TOOL = os.path.join(os.path.dirname(HERE), "docstemplate")

MANIFEST = (
    "# comment\n"
    "path\tmode\n"
    "shared/\tlink\n"
    "about.md\tlink\n"
    "choices.md\tcopy\n"
    "product/\tdir\n"
)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = os.path.realpath(self.tmp.name)
        self.template = os.path.join(base, "master", "docstemplate")
        self.repo = os.path.join(base, "work", "repo")
        os.makedirs(self.repo)
        write(os.path.join(self.template, "manifest.tsv"), MANIFEST)
        write(os.path.join(self.template, "docs", "shared", "a.md"), "alpha\n")
        write(os.path.join(self.template, "docs", "shared", "sub", "b.md"), "beta\n")
        write(os.path.join(self.template, "docs", "about.md"), "about\n")
        write(os.path.join(self.template, "docs", "choices.md"), "starter\n")

    def tearDown(self):
        self.tmp.cleanup()

    def run_tool(self, *args):
        done = subprocess.run(
            [sys.executable, TOOL, "--template", self.template, *args],
            capture_output=True, text=True, check=False)
        return done.returncode, done.stdout, done.stderr

    def docs(self, *parts):
        return os.path.join(self.repo, "docs", *parts)

    def lines(self, out):
        return sorted(line for line in out.splitlines() if line)


class ManifestCheck(Case):
    def test_valid_manifest_is_silent(self):
        self.assertEqual(self.run_tool("manifest", "check"), (0, "", ""))

    def test_unlisted_template_file_fails(self):
        write(os.path.join(self.template, "docs", "stray.md"), "x\n")
        code, out, _ = self.run_tool("manifest", "check")
        self.assertEqual((code, out), (1, "unlisted\tstray.md\n"))

    def test_row_without_source_fails(self):
        os.unlink(os.path.join(self.template, "docs", "about.md"))
        code, out, _ = self.run_tool("manifest", "check")
        self.assertEqual(code, 1)
        self.assertIn("no-source\tline 4\tabout.md", out)

    def test_dir_row_needs_no_template_content(self):
        self.assertFalse(os.path.exists(os.path.join(self.template, "docs", "product")))
        self.assertEqual(self.run_tool("manifest", "check")[0], 0)

    def test_row_nested_under_a_link_directory_fails(self):
        write(os.path.join(self.template, "manifest.tsv"), MANIFEST + "shared/a.md\tcopy\n")
        code, out, _ = self.run_tool("manifest", "check")
        self.assertEqual(code, 1)
        self.assertIn("nested\tline 7\tshared/a.md\tinside shared/", out)

    def test_bad_mode_duplicate_and_escaping_path_fail(self):
        write(os.path.join(self.template, "manifest.tsv"),
              MANIFEST + "x.md\tsymlink\nabout.md\tcopy\n../up.md\tcopy\nplain\tdir\n")
        code, out, _ = self.run_tool("manifest", "check")
        self.assertEqual(code, 1)
        for want in ("bad-mode\tline 7", "duplicate\tline 8", "bad-path\tline 9", "bad-path\tline 10"):
            self.assertIn(want, out)

    def test_directory_row_pointing_at_a_file_fails(self):
        write(os.path.join(self.template, "manifest.tsv"), MANIFEST.replace("about.md\t", "about.md/\t"))
        code, out, _ = self.run_tool("manifest", "check")
        self.assertEqual(code, 1)
        self.assertIn("wrong-type", out)


class Apply(Case):
    def test_fresh_repo_gets_every_row(self):
        code, out, _ = self.run_tool("repo", "apply", self.repo)
        self.assertEqual(code, 0)
        self.assertEqual(self.lines(out), sorted([
            "linked\tlink\tshared/", "linked\tlink\tabout.md",
            "copied\tcopy\tchoices.md", "created\tdir\tproduct/"]))
        self.assertTrue(os.path.islink(self.docs("shared")))
        self.assertTrue(os.path.islink(self.docs("about.md")))
        self.assertEqual(read(self.docs("shared", "sub", "b.md")), "beta\n")
        self.assertFalse(os.path.islink(self.docs("choices.md")))
        self.assertEqual(read(self.docs("choices.md")), "starter\n")
        self.assertEqual(os.listdir(self.docs("product")), [".gitkeep"])

    def test_links_are_relative(self):
        self.run_tool("repo", "apply", self.repo)
        value = os.readlink(self.docs("shared"))
        self.assertFalse(os.path.isabs(value))
        self.assertEqual(value, "../../../master/docstemplate/docs/shared")

    def test_second_apply_changes_nothing(self):
        self.run_tool("repo", "apply", self.repo)
        self.assertEqual(self.run_tool("repo", "apply", self.repo), (0, "", ""))
        self.assertEqual(self.run_tool("repo", "status", self.repo), (0, "", ""))

    def test_copy_is_never_overwritten(self):
        write(self.docs("choices.md"), "mine\n")
        self.run_tool("repo", "apply", self.repo)
        self.assertEqual(read(self.docs("choices.md")), "mine\n")

    def test_existing_dir_keeps_its_files_and_gets_no_marker(self):
        write(self.docs("product", "paths.md"), "p\n")
        self.run_tool("repo", "apply", self.repo)
        self.assertEqual(os.listdir(self.docs("product")), ["paths.md"])

    def test_identical_real_directory_is_adopted_as_a_link(self):
        write(self.docs("shared", "a.md"), "alpha\n")
        write(self.docs("shared", "sub", "b.md"), "beta\n")
        code, out, _ = self.run_tool("repo", "apply", self.repo)
        self.assertEqual(code, 0)
        self.assertIn("adopted\tlink\tshared/", out)
        self.assertTrue(os.path.islink(self.docs("shared")))

    def test_differing_real_content_is_reported_and_kept(self):
        write(self.docs("shared", "a.md"), "local edit\n")
        write(self.docs("about.md"), "local about\n")
        code, out, _ = self.run_tool("repo", "apply", self.repo, "--force")
        self.assertEqual(code, 1)
        self.assertIn("differs\tlink\tshared/", out)
        self.assertIn("differs\tlink\tabout.md", out)
        self.assertFalse(os.path.islink(self.docs("shared")))
        self.assertEqual(read(self.docs("shared", "a.md")), "local edit\n")
        self.assertEqual(read(self.docs("about.md")), "local about\n")

    def test_extra_file_in_repo_directory_counts_as_differing(self):
        write(self.docs("shared", "a.md"), "alpha\n")
        write(self.docs("shared", "sub", "b.md"), "beta\n")
        write(self.docs("shared", "extra.md"), "only here\n")
        code, out, _ = self.run_tool("repo", "apply", self.repo)
        self.assertEqual(code, 1)
        self.assertIn("differs\tlink\tshared/", out)
        self.assertTrue(os.path.exists(self.docs("shared", "extra.md")))

    def test_link_pointing_elsewhere_needs_force(self):
        other = os.path.join(self.repo, "elsewhere.md")
        write(other, "x\n")
        os.makedirs(self.docs())
        os.symlink(other, self.docs("about.md"))
        code, out, _ = self.run_tool("repo", "apply", self.repo)
        self.assertEqual(code, 1)
        self.assertIn("wrong-target\tlink\tabout.md", out)
        self.assertEqual(os.readlink(self.docs("about.md")), other)
        code, out, _ = self.run_tool("repo", "apply", "--force", self.repo)
        self.assertEqual(code, 0)
        self.assertIn("relinked\tlink\tabout.md", out)
        self.assertEqual(read(self.docs("about.md")), "about\n")
        self.assertEqual(read(other), "x\n")

    def test_dry_run_prints_and_changes_nothing(self):
        code, out, _ = self.run_tool("repo", "--dry-run", "apply", self.repo)
        self.assertEqual(code, 0)
        self.assertEqual(len(self.lines(out)), 4)
        self.assertFalse(os.path.exists(self.docs()))

    def test_invalid_manifest_stops_apply(self):
        write(os.path.join(self.template, "docs", "stray.md"), "x\n")
        code, out, _ = self.run_tool("repo", "apply", self.repo)
        self.assertEqual((code, out), (1, "unlisted\tstray.md\n"))
        self.assertFalse(os.path.exists(self.docs()))

    def test_docs_flag_names_another_directory(self):
        self.run_tool("repo", "apply", self.repo, "--docs=doc")
        self.assertTrue(os.path.islink(os.path.join(self.repo, "doc", "shared")))


class Status(Case):
    def test_fresh_repo_reports_every_row_missing(self):
        code, out, _ = self.run_tool("repo", "status", self.repo)
        self.assertEqual(code, 1)
        self.assertEqual(self.lines(out), sorted([
            "missing\tlink\tshared/", "missing\tlink\tabout.md",
            "missing\tcopy\tchoices.md", "missing\tdir\tproduct/"]))

    def test_status_changes_nothing(self):
        self.run_tool("repo", "status", self.repo)
        self.assertFalse(os.path.exists(self.docs()))

    def test_copy_that_is_a_link_and_dir_that_is_a_file(self):
        self.run_tool("repo", "apply", self.repo)
        os.unlink(self.docs("choices.md"))
        os.symlink(os.path.join(self.template, "docs", "choices.md"), self.docs("choices.md"))
        os.unlink(self.docs("product", ".gitkeep"))
        os.rmdir(self.docs("product"))
        write(self.docs("product"), "a file\n")
        code, out, _ = self.run_tool("repo", "status", self.repo)
        self.assertEqual(code, 1)
        self.assertEqual(self.lines(out), ["is-link\tcopy\tchoices.md", "not-dir\tdir\tproduct/"])

    def test_dangling_link_is_reported(self):
        self.run_tool("repo", "apply", self.repo)
        os.unlink(self.docs("about.md"))
        os.symlink("nowhere.md", self.docs("about.md"))
        code, out, _ = self.run_tool("repo", "status", self.repo)
        self.assertEqual((code, out), (1, "dangling\tlink\tabout.md\n"))

    def test_verbose_lists_conforming_rows(self):
        self.run_tool("repo", "apply", self.repo)
        code, out, _ = self.run_tool("-v", "repo", "status", self.repo)
        self.assertEqual(code, 0)
        self.assertEqual(len(self.lines(out)), 4)
        self.assertTrue(all(line.startswith("ok\t") for line in self.lines(out)))


class Orphans(Case):
    """A link into the template that no row names: what a rename leaves behind."""

    def rename_about(self):
        self.run_tool("repo", "apply", self.repo)
        docs = os.path.join(self.template, "docs")
        os.rename(os.path.join(docs, "about.md"), os.path.join(docs, ".rules.md"))
        write(os.path.join(self.template, "manifest.tsv"), MANIFEST.replace("about.md", ".rules.md"))

    def test_status_reports_the_old_link_and_the_missing_new_one(self):
        self.rename_about()
        code, out, _ = self.run_tool("repo", "status", self.repo)
        self.assertEqual(code, 1)
        self.assertEqual(self.lines(out), ["missing\tlink\t.rules.md", "orphan\tlink\tabout.md"])

    def test_apply_removes_the_old_link_and_adds_the_new_one(self):
        self.rename_about()
        code, out, _ = self.run_tool("repo", "apply", self.repo)
        self.assertEqual(code, 0)
        self.assertEqual(self.lines(out), ["linked\tlink\t.rules.md", "removed\tlink\tabout.md"])
        self.assertFalse(os.path.lexists(self.docs("about.md")))
        self.assertEqual(read(self.docs(".rules.md")), "about\n")
        self.assertEqual(self.run_tool("repo", "status", self.repo), (0, "", ""))

    def test_dry_run_keeps_the_old_link(self):
        self.rename_about()
        self.run_tool("repo", "apply", self.repo, "--dry-run")
        self.assertTrue(os.path.islink(self.docs("about.md")))

    def test_orphan_directory_link_is_removed_and_the_template_kept(self):
        self.run_tool("repo", "apply", self.repo)
        docs = os.path.join(self.template, "docs")
        os.rename(os.path.join(docs, "shared"), os.path.join(docs, "common"))
        write(os.path.join(self.template, "manifest.tsv"), MANIFEST.replace("shared/", "common/"))
        code, out, _ = self.run_tool("repo", "status", self.repo)
        self.assertIn("orphan\tlink\tshared", out)
        code, out, _ = self.run_tool("repo", "apply", self.repo)
        self.assertEqual(self.lines(out), ["linked\tlink\tcommon/", "removed\tlink\tshared"])
        self.assertFalse(os.path.lexists(self.docs("shared")))
        self.assertTrue(os.path.isfile(os.path.join(docs, "common", "a.md")))
        self.assertEqual(read(self.docs("common", "a.md")), "alpha\n")

    def test_links_that_leave_the_template_alone_are_not_orphans(self):
        self.run_tool("repo", "apply", self.repo)
        outside = os.path.join(self.repo, "notes.md")
        write(outside, "n\n")
        os.symlink(outside, self.docs("notes.md"))
        os.symlink("nowhere.md", self.docs("broken.md"))
        self.assertEqual(self.run_tool("repo", "status", self.repo), (0, "", ""))
        self.run_tool("repo", "apply", self.repo)
        self.assertTrue(os.path.islink(self.docs("notes.md")))
        self.assertTrue(os.path.islink(self.docs("broken.md")))


class Arguments(Case):
    def test_flags_parse_in_every_position(self):
        first = self.run_tool("--dry-run", "repo", "apply", self.repo)
        second = self.run_tool("repo", "--dry-run", "apply", self.repo)
        third = self.run_tool("repo", "apply", self.repo, "--dry-run")
        self.assertEqual(first, second)
        self.assertEqual(second, third)

    def test_usage_errors_exit_2(self):
        for args in (["repo", "apply"], ["repo", "bogus", self.repo], ["--nope"], [],
                     ["repo", "status", os.path.join(self.repo, "absent")]):
            code, _, _ = self.run_tool(*args)
            self.assertEqual(code, 2, args)

    def test_help_exits_0(self):
        code, out, _ = self.run_tool("--help")
        self.assertEqual(code, 0)
        self.assertIn("repo apply <repo>", out)


class RealTemplate(unittest.TestCase):
    """The checked-in manifest and template tree agree."""

    def test_real_manifest_is_valid(self):
        done = subprocess.run([sys.executable, TOOL, "manifest", "check"],
                              capture_output=True, text=True, check=False)
        self.assertEqual((done.returncode, done.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()
