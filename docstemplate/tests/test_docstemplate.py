"""Tests for the docstemplate tool.

Each test builds its own world: a template repo with a bare origin, and target
repos with bare origins. Nothing touches the network or the real registry."""

import hashlib
import importlib.machinery
import importlib.util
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
    "shared/\tsync\n"
    ".rules.md\tsync\n"
    "choices.md\tcopy\n"
    "product/\tdir\n"
)
A = "one\ntwo\nthree\nfour\nfive\nsix\nseven\n"
B = "beta\n"


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def blob(text):
    data = text.encode()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = os.path.realpath(self.tmp.name)
        config = os.path.join(self.base, "gitconfig")
        write(config, "[user]\n\tname = Test\n\temail = test@example.invalid\n")
        self.env = dict(os.environ, GIT_CONFIG_GLOBAL=config, GIT_CONFIG_NOSYSTEM="1")
        self.home = os.path.join(self.base, "home")
        self.hub = self.make_repo("hub")
        self.template = os.path.join(self.hub, "docstemplate")
        write(os.path.join(self.template, "manifest.tsv"), MANIFEST)
        self.master("shared/a.md", A)
        self.master("shared/sub/b.md", B)
        self.master(".rules.md", "rules\n")
        self.master("choices.md", "starter\n")
        self.push(self.hub, "template")

    def tearDown(self):
        self.tmp.cleanup()

    # git plumbing

    def git(self, cwd, *args):
        done = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True,
                              env=self.env, check=False)
        self.assertEqual(done.returncode, 0, f"git {args}: {done.stderr}")
        return done.stdout.strip()

    def make_repo(self, name):
        bare = os.path.join(self.base, name + ".git")
        path = os.path.join(self.base, name)
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", bare], check=True, env=self.env)
        subprocess.run(["git", "clone", "-q", bare, path], check=True, env=self.env,
                       capture_output=True)
        write(os.path.join(path, "README.md"), name + "\n")
        self.push(path, "start")
        self.git(path, "remote", "set-head", "origin", "main")
        return path

    def push(self, repo, message):
        self.git(repo, "add", "-A")
        self.git(repo, "commit", "-q", "-m", message)
        self.git(repo, "push", "-q", "origin", "HEAD:main")

    def master(self, rel, text):
        write(os.path.join(self.template, "docs", rel), text)

    def land_master(self, rel, text):
        self.master(rel, text)
        self.push(self.hub, "master change")

    def remote(self, repo, rel):
        """A file as committed on the repo's origin main, or None."""
        done = subprocess.run(["git", "-C", repo + ".git", "show", f"main:{rel}"],
                              capture_output=True, text=True, env=self.env, check=False)
        return done.stdout if done.returncode == 0 else None

    def remote_head(self, repo):
        return self.git(repo + ".git", "rev-parse", "main")

    # the tool

    def run_tool(self, *args):
        done = subprocess.run(
            [sys.executable, TOOL, "--template", self.template, "--home", self.home, *args],
            capture_output=True, text=True, env=self.env, check=False)
        return done.returncode, done.stdout, done.stderr

    def lines(self, out):
        return sorted(line for line in out.splitlines() if line)


class WorkingTree(Case):
    def setUp(self):
        super().setUp()
        self.repo = self.make_repo("repo")

    def docs(self, *parts):
        return os.path.join(self.repo, "docs", *parts)

    def pull(self, *flags):
        return self.run_tool("repo", "pull", self.repo, *flags)

    def status(self, *flags):
        return self.run_tool("repo", "status", self.repo, *flags)

    def stamp(self):
        rows = [line.split("\t") for line in read(self.docs(".docstemplate.tsv")).splitlines()
                if not line.startswith("#")]
        return dict(rows)


class ManifestCheck(Case):
    def test_valid_manifest_is_silent(self):
        self.assertEqual(self.run_tool("manifest", "check"), (0, "", ""))

    def test_check_reads_the_working_tree(self):
        self.master("stray.md", "x\n")
        self.assertEqual(self.run_tool("manifest", "check")[:2], (1, "unlisted\tstray.md\n"))

    def test_row_without_source_fails(self):
        os.unlink(os.path.join(self.template, "docs", ".rules.md"))
        code, out, _ = self.run_tool("manifest", "check")
        self.assertEqual(code, 1)
        self.assertIn("no-source\tline 4\t.rules.md", out)

    def test_dir_row_needs_no_template_content(self):
        self.assertFalse(os.path.exists(os.path.join(self.template, "docs", "product")))
        self.assertEqual(self.run_tool("manifest", "check")[0], 0)

    def test_row_nested_under_a_sync_directory_fails(self):
        write(os.path.join(self.template, "manifest.tsv"), MANIFEST + "shared/a.md\tcopy\n")
        code, out, _ = self.run_tool("manifest", "check")
        self.assertEqual(code, 1)
        self.assertIn("nested\tline 7\tshared/a.md\tinside shared/", out)

    def test_bad_mode_duplicate_and_escaping_path_fail(self):
        write(os.path.join(self.template, "manifest.tsv"),
              MANIFEST + "x.md\tlink\n.rules.md\tcopy\n../up.md\tcopy\nplain\tdir\n")
        code, out, _ = self.run_tool("manifest", "check")
        self.assertEqual(code, 1)
        for want in ("bad-mode\tline 7", "duplicate\tline 8", "bad-path\tline 9", "bad-path\tline 10"):
            self.assertIn(want, out)


class Pull(WorkingTree):
    def test_fresh_repo_gets_every_row_and_a_stamp(self):
        code, out, _ = self.pull()
        self.assertEqual(code, 0)
        self.assertEqual(self.lines(out), sorted([
            "added\tshared/a.md", "added\tshared/sub/b.md", "added\t.rules.md",
            "copied\tchoices.md", "created\tproduct/"]))
        self.assertFalse(os.path.islink(self.docs("shared")))
        self.assertEqual(read(self.docs("shared", "a.md")), A)
        self.assertEqual(read(self.docs("choices.md")), "starter\n")
        self.assertEqual(os.listdir(self.docs("product")), [".gitkeep"])
        self.assertEqual(self.stamp(), {
            "shared/a.md": blob(A), "shared/sub/b.md": blob(B), ".rules.md": blob("rules\n")})

    def test_second_pull_and_status_are_silent(self):
        self.pull()
        self.assertEqual(self.pull(), (0, "", ""))
        self.assertEqual(self.status(), (0, "", ""))

    def test_master_is_the_committed_template_not_its_working_tree(self):
        self.pull()
        self.master("shared/a.md", "uncommitted\n")
        self.assertEqual(self.pull(), (0, "", ""))
        self.assertEqual(read(self.docs("shared", "a.md")), A)

    def test_master_change_updates_the_copy(self):
        self.pull()
        self.land_master("shared/a.md", A.replace("two", "TWO"))
        self.assertEqual(self.status()[:2], (1, "stale\tsync\tshared/a.md\n"))
        self.assertEqual(self.pull()[:2], (0, "updated\tshared/a.md\n"))
        self.assertEqual(read(self.docs("shared", "a.md")), A.replace("two", "TWO"))
        self.assertEqual(self.stamp()["shared/a.md"], blob(A.replace("two", "TWO")))

    def test_local_edit_is_kept_for_the_hub_to_collect(self):
        self.pull()
        write(self.docs("shared", "a.md"), A.replace("six", "SIX"))
        self.assertEqual(self.pull(), (0, "", ""))
        self.assertEqual(self.pull("-v")[1], "edited\tshared/a.md\n")
        self.assertEqual(self.status()[:2], (1, "edited\tsync\tshared/a.md\n"))
        self.assertEqual(read(self.docs("shared", "a.md")), A.replace("six", "SIX"))
        self.assertEqual(self.stamp()["shared/a.md"], blob(A))

    def test_edits_on_both_sides_in_different_places_merge(self):
        self.pull()
        write(self.docs("shared", "a.md"), A.replace("six", "SIX"))
        changed = A.replace("two", "TWO")
        self.land_master("shared/a.md", changed)
        self.assertEqual(self.status()[:2], (1, "diverged\tsync\tshared/a.md\n"))
        self.assertEqual(self.pull()[:2], (0, "merged\tshared/a.md\n"))
        self.assertEqual(read(self.docs("shared", "a.md")), changed.replace("six", "SIX"))
        self.assertEqual(self.stamp()["shared/a.md"], blob(changed))
        self.assertEqual(self.status()[:2], (1, "edited\tsync\tshared/a.md\n"))

    def test_edits_on_both_sides_to_one_line_conflict_and_nothing_is_written(self):
        self.pull()
        mine = A.replace("two", "mine")
        write(self.docs("shared", "a.md"), mine)
        self.land_master("shared/a.md", A.replace("two", "theirs"))
        code, out, _ = self.pull()
        self.assertEqual(code, 1)
        self.assertEqual(out, "conflict\tsync\tshared/a.md\tboth sides changed the same lines\n")
        self.assertEqual(read(self.docs("shared", "a.md")), mine)
        self.assertEqual(self.stamp()["shared/a.md"], blob(A))

    def test_file_deleted_in_the_master_leaves_the_repo(self):
        self.pull()
        os.unlink(os.path.join(self.template, "docs", "shared", "sub", "b.md"))
        self.push(self.hub, "drop b")
        self.assertEqual(self.pull()[:2], (0, "deleted\tshared/sub/b.md\n"))
        self.assertFalse(os.path.exists(self.docs("shared", "sub")))
        self.assertNotIn("shared/sub/b.md", self.stamp())

    def test_edited_copy_of_a_file_the_master_deleted_is_a_conflict(self):
        self.pull()
        write(self.docs("shared", "sub", "b.md"), "edited\n")
        os.unlink(os.path.join(self.template, "docs", "shared", "sub", "b.md"))
        self.push(self.hub, "drop b")
        code, out, _ = self.pull()
        self.assertEqual(code, 1)
        self.assertIn("conflict\tsync\tshared/sub/b.md\tedited here, deleted in the master", out)
        self.assertEqual(read(self.docs("shared", "sub", "b.md")), "edited\n")

    def test_file_removed_in_the_repo_is_reported_and_not_restored(self):
        self.pull()
        os.unlink(self.docs("shared", "sub", "b.md"))
        self.assertEqual(self.pull()[:2], (1, "removed\tsync\tshared/sub/b.md\n"))
        self.assertFalse(os.path.exists(self.docs("shared", "sub", "b.md")))

    def test_new_file_in_a_shared_directory_is_kept(self):
        self.pull()
        write(self.docs("shared", "new.md"), "fresh\n")
        self.assertEqual(self.pull(), (0, "", ""))
        self.assertEqual(self.pull("-v")[1], "new\tshared/new.md\n")
        self.assertEqual(read(self.docs("shared", "new.md")), "fresh\n")
        self.assertNotIn("shared/new.md", self.stamp())

    def test_differing_copy_with_no_stamp_is_a_conflict(self):
        write(self.docs("shared", "a.md"), "older, hand-made\n")
        code, out, _ = self.pull()
        self.assertEqual(code, 1)
        self.assertIn("conflict\tsync\tshared/a.md\tno base version", out)
        self.assertEqual(read(self.docs("shared", "a.md")), "older, hand-made\n")

    def test_matching_copy_with_no_stamp_is_adopted(self):
        write(self.docs("shared", "a.md"), A)
        self.assertEqual(self.pull()[0], 0)
        self.assertEqual(self.stamp()["shared/a.md"], blob(A))

    def test_copy_is_never_overwritten_and_existing_dir_gets_no_marker(self):
        write(self.docs("choices.md"), "mine\n")
        write(self.docs("product", "paths.md"), "p\n")
        self.pull()
        self.assertEqual(read(self.docs("choices.md")), "mine\n")
        self.assertEqual(os.listdir(self.docs("product")), ["paths.md"])

    def test_symlink_into_a_template_becomes_real_files(self):
        os.makedirs(self.docs())
        os.symlink("../../elsewhere/docstemplate/docs/shared", self.docs("shared"))
        os.symlink("../../elsewhere/docstemplate/docs/.rules.md", self.docs(".rules.md"))
        code, out, _ = self.status()
        self.assertIn("is-link\tsync\tshared", out)
        code, out, _ = self.pull()
        self.assertEqual(code, 0)
        self.assertIn("added\tshared/a.md", out)
        self.assertFalse(os.path.islink(self.docs("shared")))
        self.assertFalse(os.path.islink(self.docs(".rules.md")))
        self.assertEqual(read(self.docs("shared", "a.md")), A)
        self.assertEqual(read(self.docs(".rules.md")), "rules\n")

    def test_symlink_to_anywhere_else_is_reported_and_kept(self):
        other = os.path.join(self.repo, "other")
        os.makedirs(other)
        os.makedirs(self.docs())
        os.symlink(other, self.docs("shared"))
        code, out, _ = self.pull()
        self.assertEqual(code, 1)
        self.assertIn("is-link\tsync\tshared/", out)
        self.assertTrue(os.path.islink(self.docs("shared")))

    def test_dry_run_prints_and_changes_nothing(self):
        code, out, _ = self.pull("--dry-run")
        self.assertEqual(code, 0)
        self.assertEqual(len(self.lines(out)), 5)
        self.assertFalse(os.path.exists(self.docs()))

    def test_invalid_manifest_stops_the_pull(self):
        self.land_master("stray.md", "x\n")
        self.assertEqual(self.pull()[:2], (1, "unlisted\tstray.md\n"))
        self.assertFalse(os.path.exists(self.docs()))

    def test_docs_flag_names_another_directory(self):
        self.pull("--docs=doc")
        self.assertEqual(read(os.path.join(self.repo, "doc", "shared", "a.md")), A)

    def test_ref_flag_reads_the_working_tree(self):
        self.master("shared/a.md", "uncommitted\n")
        self.pull("--ref", "worktree")
        self.assertEqual(read(self.docs("shared", "a.md")), "uncommitted\n")

    def test_status_verbose_lists_conforming_paths(self):
        self.pull()
        code, out, _ = self.status("-v")
        self.assertEqual(code, 0)
        self.assertEqual(len(self.lines(out)), 5)
        self.assertTrue(all(line.startswith("ok\t") for line in self.lines(out)))


class HubCase(Case):
    def setUp(self):
        super().setUp()
        self.r1, self.r2, self.r3 = (self.make_repo(name) for name in ("r1", "r2", "r3"))
        for repo in (self.r1, self.r2, self.r3):
            self.assertEqual(self.run_tool("repo", "register", repo)[0], 0)

    def sync(self, *flags):
        return self.run_tool("hub", "sync", "--land", "push", *flags)

    def adopt(self):
        code, out, err = self.sync("--all")
        self.assertEqual(code, 0, out + err)
        for repo in (self.r1, self.r2, self.r3):
            self.git(repo, "pull", "-q", "origin", "main")

    def edit(self, repo, rel, text):
        write(os.path.join(repo, "docs", rel), text)
        self.push(repo, "edit " + rel)


class Hub(HubCase):
    def test_register_and_list(self):
        self.run_tool("repo", "register", self.r1)
        code, out, _ = self.run_tool("repo", "list")
        self.assertEqual(out.splitlines(), [self.r1, self.r2, self.r3])
        self.assertEqual(self.run_tool("repo", "register", self.base)[0], 2)

    def test_idle_repos_are_reported_stale_and_left_alone(self):
        heads = [self.remote_head(r) for r in (self.r1, self.r2, self.r3)]
        code, out, _ = self.sync()
        self.assertEqual(code, 0)
        self.assertEqual(self.lines(out), sorted(f"stale\t{r}\t3" for r in (self.r1, self.r2, self.r3)))
        self.assertEqual(heads, [self.remote_head(r) for r in (self.r1, self.r2, self.r3)])

    def test_all_brings_every_repo_up_to_the_master(self):
        self.adopt()
        for repo in (self.r1, self.r2, self.r3):
            self.assertEqual(self.remote(repo, "docs/shared/a.md"), A)
            self.assertEqual(self.remote(repo, "docs/choices.md"), "starter\n")
            self.assertIn("shared/a.md\t" + blob(A), self.remote(repo, "docs/.docstemplate.tsv"))
        self.assertEqual(self.sync("--all"), (0, "", ""))

    def test_edits_in_two_repos_reach_the_master_and_each_other(self):
        self.adopt()
        a1 = A.replace("two", "TWO")
        self.edit(self.r1, "shared/a.md", a1)
        self.edit(self.r2, "shared/sub/b.md", "BETA\n")
        idle = self.remote_head(self.r3)
        code, out, err = self.sync()
        self.assertEqual(code, 0, out + err)
        got = self.lines(out)
        for want in (f"collected\t{self.r1}\tshared/a.md", f"collected\t{self.r2}\tshared/sub/b.md",
                     f"updated\t{self.r1}\tshared/sub/b.md", f"updated\t{self.r2}\tshared/a.md",
                     f"stale\t{self.r3}\t2"):
            self.assertIn(want, got)
        self.assertEqual(sum(line.startswith("landed\t") for line in got), 3)
        self.assertEqual(self.remote(self.hub, "docstemplate/docs/shared/a.md"), a1)
        self.assertEqual(self.remote(self.hub, "docstemplate/docs/shared/sub/b.md"), "BETA\n")
        for repo in (self.r1, self.r2):
            self.assertEqual(self.remote(repo, "docs/shared/a.md"), a1)
            self.assertEqual(self.remote(repo, "docs/shared/sub/b.md"), "BETA\n")
            stamp = self.remote(repo, "docs/.docstemplate.tsv")
            self.assertIn("shared/a.md\t" + blob(a1), stamp)
            self.assertIn("shared/sub/b.md\t" + blob("BETA\n"), stamp)
        self.assertEqual(self.remote_head(self.r3), idle)
        self.assertEqual(self.sync()[:2], (0, f"stale\t{self.r3}\t2\n"))

    def test_edits_to_one_file_in_different_places_merge(self):
        self.adopt()
        self.edit(self.r1, "shared/a.md", A.replace("two", "TWO"))
        self.edit(self.r2, "shared/a.md", A.replace("six", "SIX"))
        code, out, err = self.sync()
        self.assertEqual(code, 0, out + err)
        self.assertIn(f"collected\t{self.r1}\tshared/a.md", out)
        self.assertIn(f"merged\t{self.r2}\tshared/a.md", out)
        both = A.replace("two", "TWO").replace("six", "SIX")
        self.assertEqual(self.remote(self.hub, "docstemplate/docs/shared/a.md"), both)
        self.assertEqual(self.remote(self.r1, "docs/shared/a.md"), both)
        self.assertEqual(self.remote(self.r2, "docs/shared/a.md"), both)
        self.assertEqual(self.sync()[:2], (0, f"stale\t{self.r3}\t1\n"))

    def test_conflict_is_queued_then_resolved_at_the_hub(self):
        self.adopt()
        first, second = A.replace("two", "first"), A.replace("two", "second")
        self.edit(self.r1, "shared/a.md", first)
        self.edit(self.r2, "shared/a.md", second)
        code, out, _ = self.sync()
        self.assertEqual(code, 1)
        self.assertIn(f"collected\t{self.r1}\tshared/a.md", out)
        self.assertIn(f"conflict\t{self.r2}\tshared/a.md\tboth sides changed the same lines", out)
        self.assertEqual(self.remote(self.hub, "docstemplate/docs/shared/a.md"), first)
        self.assertEqual(self.remote(self.r2, "docs/shared/a.md"), second)
        code, out, _ = self.run_tool("hub", "conflicts")
        self.assertEqual(out, f"conflict\t{self.r2}\tshared/a.md\tboth sides changed the same lines\n")

        # Still open on the next run, and still untouched.
        self.assertEqual(self.sync()[0], 1)
        self.assertEqual(self.remote(self.r2, "docs/shared/a.md"), second)

        self.assertEqual(self.run_tool("hub", "resolve", self.r2, "shared/a.md")[0], 0)
        code, out, err = self.sync()
        self.assertEqual(code, 0, out + err)
        self.assertIn(f"updated\t{self.r2}\tshared/a.md", out)
        self.assertEqual(self.remote(self.r2, "docs/shared/a.md"), first)
        self.assertEqual(self.run_tool("hub", "conflicts")[1], "")
        self.assertEqual(read(os.path.join(self.home, "resolved.tsv")), "")

    def test_resolve_needs_an_open_conflict(self):
        self.assertEqual(self.run_tool("hub", "resolve", self.r1, "shared/a.md")[0], 2)

    def test_resolution_does_not_overwrite_a_later_edit(self):
        self.adopt()
        self.edit(self.r1, "shared/a.md", A.replace("two", "first"))
        self.edit(self.r2, "shared/a.md", A.replace("two", "second"))
        self.sync()
        self.run_tool("hub", "resolve", self.r2, "shared/a.md")
        self.git(self.r2, "pull", "-q", "origin", "main")
        later = A.replace("two", "third")
        self.edit(self.r2, "shared/a.md", later)
        code, out, _ = self.sync()
        self.assertEqual(code, 1)
        self.assertIn(f"conflict\t{self.r2}\tshared/a.md", out)
        self.assertEqual(self.remote(self.r2, "docs/shared/a.md"), later)

    def test_new_file_in_a_repo_reaches_the_master_and_the_others(self):
        self.adopt()
        self.edit(self.r1, "shared/new.md", "fresh\n")
        code, out, err = self.sync("--all")
        self.assertEqual(code, 0, out + err)
        self.assertIn(f"collected\t{self.r1}\tshared/new.md", out)
        self.assertEqual(self.remote(self.hub, "docstemplate/docs/shared/new.md"), "fresh\n")
        for repo in (self.r2, self.r3):
            self.assertEqual(self.remote(repo, "docs/shared/new.md"), "fresh\n")
        self.assertIn("shared/new.md\t" + blob("fresh\n"), self.remote(self.r1, "docs/.docstemplate.tsv"))

    def test_master_deletion_spreads_and_repo_deletion_does_not(self):
        self.adopt()
        os.unlink(os.path.join(self.r1, "docs", "shared", "sub", "b.md"))
        self.push(self.r1, "remove b")
        code, out, _ = self.sync()
        self.assertEqual(code, 1)
        self.assertIn(f"conflict\t{self.r1}\tshared/sub/b.md\tremoved in the repo", out)
        self.assertEqual(self.remote(self.hub, "docstemplate/docs/shared/sub/b.md"), B)

        self.git(self.hub, "pull", "-q", "origin", "main")
        os.unlink(os.path.join(self.template, "docs", "shared", "sub", "b.md"))
        self.push(self.hub, "drop b")
        code, out, err = self.sync("--all")
        self.assertEqual(code, 0, out + err)
        for repo in (self.r1, self.r2, self.r3):
            self.assertIsNone(self.remote(repo, "docs/shared/sub/b.md"))

    def test_only_what_is_on_origin_is_collected(self):
        self.adopt()
        write(os.path.join(self.r1, "docs", "shared", "a.md"), "uncommitted\n")
        self.assertEqual(self.sync(), (0, "", ""))
        self.assertEqual(self.remote(self.hub, "docstemplate/docs/shared/a.md"), A)
        self.assertEqual(read(os.path.join(self.r1, "docs", "shared", "a.md")), "uncommitted\n")

    def test_dry_run_prints_the_plan_and_pushes_nothing(self):
        self.adopt()
        self.edit(self.r1, "shared/a.md", A.replace("two", "TWO"))
        heads = [self.remote_head(r) for r in (self.hub, self.r1, self.r2, self.r3)]
        code, out, _ = self.sync("--dry-run", "--all")
        self.assertEqual(code, 0)
        self.assertIn(f"collected\t{self.r1}\tshared/a.md", out)
        self.assertIn(f"updated\t{self.r2}\tshared/a.md", out)
        self.assertNotIn("landed", out)
        self.assertEqual(heads, [self.remote_head(r) for r in (self.hub, self.r1, self.r2, self.r3)])

    def test_only_limits_the_run_and_brings_that_repo_up(self):
        code, out, err = self.sync("--only", self.r2)
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.remote(self.r2, "docs/shared/a.md"), A)
        self.assertIsNone(self.remote(self.r1, "docs/shared/a.md"))
        self.assertEqual(self.sync("--only", self.base)[0], 2)

    def test_branch_landing_leaves_the_sync_pending(self):
        code, out, _ = self.run_tool("hub", "sync", "--land", "branch", "--only", self.r1)
        self.assertEqual(code, 1)
        self.assertIn(f"pr-open\t{self.r1}\tdocstemplate/sync", out)
        self.assertIsNone(self.remote(self.r1, "docs/shared/a.md"))
        code, out, _ = self.sync("--all")
        self.assertEqual(code, 1)
        self.assertIn(f"pending\t{self.r1}\tdocstemplate/sync", out)
        self.assertEqual(self.remote(self.r2, "docs/shared/a.md"), A)

    def test_no_temporary_worktree_outlives_the_run(self):
        self.adopt()
        self.edit(self.r1, "shared/a.md", A.replace("two", "TWO"))
        self.sync()
        for repo in (self.hub, self.r1, self.r2, self.r3):
            self.assertEqual(len(self.git(repo, "worktree", "list").splitlines()), 1)

    def test_symlinks_committed_in_a_repo_become_real_files(self):
        os.makedirs(os.path.join(self.r1, "docs"))
        os.symlink("../../x/docstemplate/docs/shared", os.path.join(self.r1, "docs", "shared"))
        os.symlink("../../x/docstemplate/docs/.rules.md", os.path.join(self.r1, "docs", ".rules.md"))
        self.push(self.r1, "links")
        code, out, err = self.sync("--only", self.r1)
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.remote(self.r1, "docs/shared/a.md"), A)
        self.assertEqual(self.remote(self.r1, "docs/.rules.md"), "rules\n")
        mode = self.git(self.r1 + ".git", "ls-tree", "main", "docs/.rules.md").split()[0]
        self.assertEqual(mode, "100644")

    def test_sync_commit_starts_no_pipeline_and_runs_no_hook(self):
        hook = os.path.join(self.r1, ".git", "hooks", "pre-commit")
        write(hook, "#!/bin/sh\nexit 1\n")
        os.chmod(hook, 0o755)
        code, out, err = self.sync("--only", self.r1)
        self.assertEqual(code, 0, out + err)
        self.assertIn("[skip ci]", self.git(self.r1 + ".git", "log", "-1", "--format=%B", "main"))

    def test_clone_on_the_default_branch_follows_the_landed_commit(self):
        code, out, err = self.sync("--only", self.r1)
        self.assertEqual(code, 0, out + err)
        self.assertEqual(read(os.path.join(self.r1, "docs", "shared", "a.md")), A)
        self.assertEqual(self.git(self.r1, "rev-parse", "HEAD"), self.remote_head(self.r1))

    def test_clone_on_another_branch_keeps_its_tree_and_gains_the_default_branch(self):
        self.git(self.r1, "checkout", "-q", "-b", "feature/x")
        code, out, err = self.sync("--only", self.r1)
        self.assertEqual(code, 0, out + err)
        self.assertFalse(os.path.exists(os.path.join(self.r1, "docs")))
        self.assertEqual(self.git(self.r1, "rev-parse", "main"), self.remote_head(self.r1))

    def test_clone_with_unpushed_commits_is_left_alone(self):
        write(os.path.join(self.r1, "local.txt"), "mine\n")
        self.git(self.r1, "add", "-A")
        self.git(self.r1, "commit", "-q", "-m", "local")
        mine = self.git(self.r1, "rev-parse", "HEAD")
        code, out, err = self.sync("--only", self.r1)
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.git(self.r1, "rev-parse", "HEAD"), mine)

    def test_default_branch_is_read_from_origin(self):
        self.git(self.r1, "push", "-q", "origin", "HEAD:trunk")
        self.git(self.r1 + ".git", "symbolic-ref", "HEAD", "refs/heads/trunk")
        code, out, err = self.sync("--only", self.r1)
        self.assertEqual(code, 0, out + err)
        done = subprocess.run(["git", "-C", self.r1 + ".git", "show", "trunk:docs/shared/a.md"],
                              capture_output=True, text=True, env=self.env, check=False)
        self.assertEqual(done.stdout, A)
        self.assertIsNone(self.remote(self.r1, "docs/shared/a.md"))

    def test_unreachable_repo_is_skipped_and_the_rest_land(self):
        self.git(self.r2, "remote", "set-url", "origin", os.path.join(self.base, "gone.git"))
        code, out, _ = self.sync("--all")
        self.assertEqual(code, 1)
        self.assertIn(f"skipped\t{self.r2}\torigin does not answer", out)
        self.assertEqual(self.remote(self.r1, "docs/shared/a.md"), A)
        self.assertEqual(self.remote(self.r3, "docs/shared/a.md"), A)

    def test_pull_request_landing_needs_a_github_origin(self):
        code, out, _ = self.run_tool("hub", "sync", "--only", self.r1)
        self.assertEqual(code, 1)
        self.assertIn(f"skipped\t{self.r1}\tpr landing needs a GitHub origin", out)
        self.assertEqual(self.git(self.r1 + ".git", "branch", "--list", "docstemplate/*"), "")

    def test_ignored_shared_path_stays_out_of_the_commit(self):
        write(os.path.join(self.r1, ".gitignore"), "docs/product/\n")
        self.push(self.r1, "ignore")
        code, out, err = self.sync("--only", self.r1)
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.remote(self.r1, "docs/shared/a.md"), A)
        self.assertIsNone(self.remote(self.r1, "docs/product/.gitkeep"))

    def test_symlink_into_another_repo_becomes_real_files(self):
        os.makedirs(os.path.join(self.r1, "docs"))
        os.symlink(os.path.join(self.r2, "docs", "shared"), os.path.join(self.r1, "docs", "shared"))
        self.push(self.r1, "link")
        code, out, err = self.sync("--only", self.r1)
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.remote(self.r1, "docs/shared/a.md"), A)


class Watch(HubCase):
    def tick(self, *flags):
        return self.run_tool("watch", "run", "--land", "push", *flags)

    def state(self):
        return dict(line.split("\t") for line in read(os.path.join(self.home, "watch.tsv")).splitlines())

    def rewind(self, seconds):
        state = self.state()
        state["ran"] = str(int(state["ran"]) - seconds)
        write(os.path.join(self.home, "watch.tsv"),
              "".join(f"{key}\t{value}\n" for key, value in state.items()))

    def test_first_tick_brings_every_repo_up_and_the_next_is_silent(self):
        code, out, err = self.tick()
        self.assertEqual(code, 0, out + err)
        self.assertIn("\tthe template changed\n", out)
        for repo in (self.r1, self.r2, self.r3):
            self.assertEqual(self.remote(repo, "docs/shared/a.md"), A)
        self.assertEqual(self.tick(), (0, "", ""))

    def test_template_change_reaches_every_repo_on_the_next_tick(self):
        self.tick()
        changed = A.replace("two", "TWO")
        self.git(self.hub, "pull", "-q", "origin", "main")
        self.land_master("shared/a.md", changed)
        code, out, err = self.tick()
        self.assertEqual(code, 0, out + err)
        for repo in (self.r1, self.r2, self.r3):
            self.assertEqual(self.remote(repo, "docs/shared/a.md"), changed)
        self.assertEqual(self.tick(), (0, "", ""))

    def test_commit_outside_the_template_starts_no_run(self):
        self.tick()
        heads = [self.remote_head(r) for r in (self.r1, self.r2, self.r3)]
        self.git(self.hub, "pull", "-q", "origin", "main")
        write(os.path.join(self.hub, "other.txt"), "x\n")
        self.push(self.hub, "unrelated")
        self.assertEqual(self.tick(), (0, "", ""))
        self.assertEqual(heads, [self.remote_head(r) for r in (self.r1, self.r2, self.r3)])

    def test_repo_edit_is_collected_once_the_collect_interval_passes(self):
        self.tick()
        edited = A.replace("two", "TWO")
        self.git(self.r1, "pull", "-q", "origin", "main")
        self.edit(self.r1, "shared/a.md", edited)
        self.assertEqual(self.tick(), (0, "", ""))
        self.rewind(3600)
        code, out, err = self.tick()
        self.assertEqual(code, 0, out + err)
        self.assertIn("\tcollecting edits from the repos\n", out)
        self.assertEqual(self.remote(self.hub, "docstemplate/docs/shared/a.md"), edited)
        self.assertEqual(self.remote(self.r2, "docs/shared/a.md"), edited)
        self.assertEqual(self.tick(), (0, "", ""))

    def test_run_that_left_something_open_is_retried_after_the_retry_interval(self):
        there = self.git(self.r2, "remote", "get-url", "origin")
        self.git(self.r2, "remote", "set-url", "origin", os.path.join(self.base, "gone.git"))
        self.assertEqual(self.tick()[0], 1)
        self.assertEqual(self.state()["open"], "1")
        self.git(self.r2, "remote", "set-url", "origin", there)
        self.assertEqual(self.tick(), (0, "", ""))
        self.rewind(3600)
        code, out, err = self.tick()
        self.assertEqual(code, 0, out + err)
        self.assertIn("\tthe last run left something open\n", out)
        self.assertEqual(self.remote(self.r2, "docs/shared/a.md"), A)
        self.assertEqual(self.state()["open"], "0")

    def test_tick_and_hub_sync_stand_aside_while_a_run_holds_the_lock(self):
        import fcntl
        os.makedirs(self.home, exist_ok=True)
        with open(os.path.join(self.home, "hub.lock"), "w", encoding="utf-8") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assertEqual(self.tick(), (0, "", ""))
            code, out, _ = self.sync("--all")
            self.assertEqual((code, out), (1, "busy\tmaster\tanother hub run holds the lock\n"))
        self.assertIsNone(self.remote(self.r1, "docs/shared/a.md"))

    def test_install_refuses_an_interval_under_a_minute(self):
        self.assertEqual(self.run_tool("watch", "install", "--every", "30")[0],
                         2 if sys.platform == "darwin" else 1)
        self.assertEqual(self.run_tool("watch", "install", "--every", "soon")[0],
                         2 if sys.platform == "darwin" else 1)


class Arguments(Case):
    def test_flags_parse_in_every_position(self):
        repo = self.make_repo("repo")
        first = self.run_tool("--dry-run", "repo", "pull", repo)
        second = self.run_tool("repo", "--dry-run", "pull", repo)
        third = self.run_tool("repo", "pull", repo, "--dry-run")
        self.assertEqual(first, second)
        self.assertEqual(second, third)
        self.assertEqual(first[0], 0)

    def test_usage_errors_exit_2(self):
        for args in (["repo", "pull"], ["repo", "bogus", self.base], ["--nope"], [],
                     ["repo", "status", os.path.join(self.base, "absent")],
                     ["hub", "sync", "--land", "ftp"], ["hub", "sync", "extra"],
                     ["watch", "bogus"], ["watch", "run", "extra"]):
            code, _, _ = self.run_tool(*args)
            self.assertEqual(code, 2, args)

    def test_help_exits_0(self):
        code, out, _ = self.run_tool("--help")
        self.assertEqual(code, 0)
        self.assertIn("hub sync", out)


class RealTemplate(unittest.TestCase):
    """The checked-in manifest and template tree agree."""

    def test_real_manifest_is_valid(self):
        done = subprocess.run([sys.executable, TOOL, "manifest", "check"],
                              capture_output=True, text=True, check=False)
        self.assertEqual((done.returncode, done.stdout), (0, ""))


class Gate(unittest.TestCase):
    """A default branch that requires status checks gets a sync commit that runs them."""

    def setUp(self):
        loader = importlib.machinery.SourceFileLoader("docstemplate_tool", TOOL)
        spec = importlib.util.spec_from_loader("docstemplate_tool", loader)
        self.tool = importlib.util.module_from_spec(spec)
        loader.exec_module(self.tool)
        self.calls = []

    def tree(self, url, code=0, out=b""):
        def fake_run(cmd, cwd=None, check=True):
            self.calls.append(cmd)
            return subprocess.CompletedProcess(cmd, code, out, b"")
        self.tool.git_out = lambda top, *args: url
        self.tool.run = fake_run
        tree = self.tool.Tree("/nowhere")
        tree.branch = "main"
        return tree

    def test_message_skips_ci_on_an_open_branch(self):
        self.assertIn("[skip ci]", self.tool.sync_message(False))

    def test_message_runs_ci_on_a_gated_branch(self):
        message = self.tool.sync_message(True)
        self.assertNotIn("[skip ci]", message)
        self.assertTrue(message.startswith(self.tool.SYNC_TITLE))

    def test_required_checks_gate_the_branch(self):
        self.assertTrue(self.tree("git@github.com:acme/r1.git", out=b"1\n").gated())
        self.assertIn("repos/acme/r1/branches/main/protection/required_status_checks",
                      self.calls[0])

    def test_no_required_checks_leave_the_branch_open(self):
        self.assertFalse(self.tree("git@github.com:acme/r1.git", out=b"0\n").gated())

    def test_an_unprotected_branch_is_open(self):
        self.assertFalse(self.tree("git@github.com:acme/r1.git", code=1,
                                   out=b'{"message":"Branch not protected"}').gated())

    def test_an_origin_off_github_is_never_asked(self):
        self.assertFalse(self.tree("/srv/git/r1.git", out=b"1\n").gated())
        self.assertEqual(self.calls, [])


if __name__ == "__main__":
    unittest.main()
