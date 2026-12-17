#!/usr/bin/env python3
"""Publish the documentation of a release and export the site of every release.

Usage:
  docs-versions.py version publish <release>   build this checkout in strict mode and
                                               publish it as the version of <release>
  docs-versions.py version list                every published version, newest first
  docs-versions.py site export <dir>           write the whole site into <dir>

Flags, in any position:
  --config <file>   MkDocs config (default: mkdocs.yml)
  --branch <name>   git branch that holds the published site (default: docs-versions)
  --remote <name>   git remote of that branch (default: origin)
  --mike <path>     the mike executable (default: $MIKE, else mike on PATH)
  --push            publish: push the branch to the remote when done
  -h, --help        this text

The published site lives on one git branch: a directory per release, `latest/`
as a copy of the newest release, `versions.json`, which lists them, and a root
`index.html` that opens `latest/`. `publish` adds or replaces one release there
and moves `latest` only when that release is the newest. `list` and `export`
read the branch, or the remote's copy when the clone has no local one.

Output is one tab-separated fact per line.
  publish: published <release> | latest <release>
  list:    <release> <title> <aliases, or ->
  export:  exported <dir> <n> versions
Exit 0: done. Exit 1: the build failed, or nothing is published. Exit 2: usage error.
"""
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

VALUE_FLAGS = ("--config", "--branch", "--remote", "--mike")
RELEASE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
ALIAS = "latest"


def usage(message):
    print(f"docs-versions: {message}", file=sys.stderr)
    sys.exit(2)


def stop(message):
    print(f"docs-versions: {message}", file=sys.stderr)
    sys.exit(1)


def git(*args, binary=False):
    proc = subprocess.run(["git", *args], capture_output=True, text=not binary)
    return proc.returncode, proc.stdout


def published_ref(opts):
    """The ref that holds the site: the local branch, else the remote's."""
    for ref in (f"refs/heads/{opts['branch']}", f"refs/remotes/{opts['remote']}/{opts['branch']}"):
        if git("rev-parse", "--verify", "--quiet", ref)[0] == 0:
            return ref
    return None


def versions(ref):
    rc, text = git("show", f"{ref}:versions.json")
    if rc != 0:
        return []
    try:
        data = json.loads(text)
    except ValueError:
        return []
    return data if isinstance(data, list) else []


def tool_env(opts):
    """mike runs `mkdocs` from PATH: put the one beside mike first."""
    env = dict(os.environ)
    found = shutil.which(opts["mike"])
    if not found:
        stop(f"cannot run {opts['mike']}. Install the docs requirements, or pass --mike <path>.")
    beside = os.path.dirname(os.path.abspath(found))
    env["PATH"] = beside + os.pathsep + env.get("PATH", "")
    mkdocs = os.path.join(beside, "mkdocs")
    return found, mkdocs if os.path.isfile(mkdocs) else "mkdocs", env


def run(command, env, failure):
    proc = subprocess.run(command, env=env, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stdout + proc.stderr)
        stop(failure)
    return proc.stdout


def publish(opts, release):
    if not RELEASE.match(release) or release == ALIAS:
        usage(f"{release!r} is not a release name. Use letters, digits, dots, dashes and "
              f"underscores, such as 1.2; {ALIAS} is reserved.")
    if not os.path.isfile(opts["config"]):
        stop(f"{opts['config']} does not exist. Pass --config <file>.")
    mike, mkdocs, env = tool_env(opts)
    scratch = tempfile.mkdtemp()
    try:
        # mike builds without strict mode, so the strict build runs first.
        run([mkdocs, "build", "--strict", "--config-file", opts["config"], "--site-dir", scratch],
            env, "the strict build failed; nothing is published")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    common = ["--config-file", opts["config"], "--branch", opts["branch"], "--remote", opts["remote"]]
    run([mike, "deploy", "--alias-type", "copy", *common, release], env, "mike deploy failed; nothing is published")
    out = [("published", release)]
    listed = json.loads(run([mike, "list", "--json", *common], env, "mike list failed"))
    if listed and listed[0].get("version") == release:
        run([mike, "alias", "--alias-type", "copy", "--update-aliases", *common, release, ALIAS], env,
            f"mike alias failed; {release} is published and {ALIAS} did not move")
        out.append((ALIAS, release))
    run([mike, "set-default", *common, ALIAS], env, "mike set-default failed; the site root does not open the latest version")
    if opts["push"]:
        rc, _ = git("push", opts["remote"], opts["branch"])
        if rc != 0:
            stop(f"git push {opts['remote']} {opts['branch']} failed; the release is published in this clone only")
    return out


def listing(opts):
    ref = published_ref(opts)
    return [(v.get("version", ""), v.get("title", ""), ",".join(v.get("aliases") or []) or "-")
            for v in versions(ref)] if ref else []


def export(opts, dest):
    ref = published_ref(opts)
    found = versions(ref) if ref else []
    if not found:
        stop(f"no version is published on {opts['branch']}. Run: docs-versions.py version publish <release>")
    if os.path.exists(dest) and not os.path.isdir(dest):
        stop(f"{dest} is not a directory")
    if os.path.isdir(dest) and os.listdir(dest) and not os.path.isfile(os.path.join(dest, "versions.json")):
        stop(f"{dest} holds files that are not an exported site; pass an empty directory")
    rc, data = git("archive", "--format=tar", ref, binary=True)
    if rc != 0:
        stop(f"git archive {ref} failed")
    shutil.rmtree(dest, ignore_errors=True)
    os.makedirs(dest)
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        try:
            archive.extractall(dest, filter="data")
        except TypeError:  # a Python that predates extraction filters
            archive.extractall(dest)
    return [("exported", dest, f"{len(found)} versions")]


def parse(argv):
    opts = {"config": "mkdocs.yml", "branch": "docs-versions", "remote": "origin",
            "mike": os.environ.get("MIKE") or "mike", "push": False}
    words, args = [], list(argv)
    while args:
        arg = args.pop(0)
        if arg in ("-h", "--help"):
            print(__doc__.strip())
            sys.exit(0)
        if arg == "--push":
            opts["push"] = True
        elif arg in VALUE_FLAGS:
            if not args:
                usage(f"{arg} needs a value. Example: docs-versions.py version list {arg} <value>")
            opts[arg[2:]] = args.pop(0)
        elif arg.startswith("--") and "=" in arg and arg.split("=", 1)[0] in VALUE_FLAGS:
            key, value = arg.split("=", 1)
            opts[key[2:]] = value
        elif arg.startswith("-"):
            usage(f"unknown flag {arg}. Run: docs-versions.py --help")
        else:
            words.append(arg)
    return words, opts


def main(argv):
    words, opts = parse(argv)
    if not words:
        print(__doc__.strip())
        return 2
    verbs = {"version": ("publish", "list"), "site": ("export",)}
    if words[0] not in verbs:
        usage(f"unknown noun {words[0]}; the nouns are version and site. Run: docs-versions.py --help")
    if len(words) < 2 or words[1] not in verbs[words[0]]:
        usage(f"{words[0]} needs a verb: {' or '.join(verbs[words[0]])}. Run: docs-versions.py --help")
    verb, operands = words[1], words[2:]
    if git("rev-parse", "--git-dir")[0] != 0:
        stop("not in a git repository: the published site lives on a git branch")
    if verb == "list":
        if operands:
            usage("version list takes no operand")
        lines = listing(opts)
    elif verb == "publish":
        if len(operands) != 1:
            usage("version publish takes one release. Example: docs-versions.py version publish 1.2")
        lines = publish(opts, operands[0])
    else:
        if len(operands) != 1:
            usage("site export takes one directory. Example: docs-versions.py site export build/docs-versions")
        lines = export(opts, operands[0])
    for line in lines:
        print("\t".join(line))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
