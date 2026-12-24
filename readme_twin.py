"""Check for shell examples left behind in translated Markdown files."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
SHELL = {"sh", "bash", "shell", "zsh"}
VERSION = "0.1.0"


def commands(text):
    """Return unique shell example lines mapped to their first line number."""
    result = {}
    closing = None
    for number, raw in enumerate(text.splitlines(), 1):
        if closing is None:
            match = OPEN.match(raw)
            if not match:
                continue
            fence, info = match.groups()
            if fence[0] == "`" and "`" in info:
                continue
            closing = re.compile(r"^ {0,3}" + fence[0] + "{%d,}" % len(fence) + r"[ \t]*$")
            lang = (info.split() or [""])[0].lower()
            continue
        if closing.fullmatch(raw):
            closing = None
            continue
        if lang in SHELL:
            line = raw.strip().removeprefix("$ ").strip()
            if line and not line.startswith("#"):
                result.setdefault(line, number)
    return result


def differences(source, target, old_source=None, old_target=None):
    """Only report previously shared lines in history mode."""
    candidates = target.keys() - source.keys()
    if old_source is not None:
        candidates &= old_source.keys() & old_target.keys()
    return sorted((target[line], line) for line in candidates)


def git(path, *args):
    process = subprocess.run(
        ["git", "-C", str(path), *args], stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, check=False, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    )
    if process.returncode:
        raise ValueError(process.stderr.decode("utf-8", "replace").strip() or "Git failed")
    return process.stdout.decode("utf-8-sig")


def baseline(paths, revision):
    root = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").rstrip("\r\n")).resolve()
    commit = git(root, "rev-parse", "--verify", "--end-of-options",
                 revision + "^{commit}").strip()
    return [commands(git(root, "cat-file", "blob",
                         commit + ":" + p.resolve().relative_to(root).as_posix()))
            for p in paths]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="current reference Markdown")
    parser.add_argument("translations", type=Path, nargs="+")
    parser.add_argument("--base", metavar="REV", help="compare against a local Git revision")
    parser.add_argument("--json", action="store_true", help="print machine-readable results")
    parser.add_argument("--version", action="version", version=VERSION)
    args = parser.parse_args(argv)
    paths = [args.source, *args.translations]
    try:
        current = [commands(p.read_text(encoding="utf-8-sig")) for p in paths]
        if not current[0]:
            raise ValueError(f"{args.source} has no supported shell examples")
        old = baseline(paths, args.base) if args.base else [None] * len(paths)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    issues = []
    for i, path in enumerate(paths[1:], 1):
        for number, line in differences(current[0], current[i], old[0], old[i]):
            issues.append(dict(file=str(path), line=number, command=line,
                               reason="possibly-stale" if args.base else "translation-only"))
    if args.json:
        print(json.dumps(issues, ensure_ascii=False, indent=2))
    else:
        for issue in issues:
            print("{file}:{line} [{reason}] {command}".format(**issue))
        print(f"{len(issues)} line(s) to review in {len(paths)-1} translation(s).")
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main())
