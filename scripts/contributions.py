#!/usr/bin/env python3
"""Count your commits per day across the git repositories under a folder.

Writes contributions.js: dates and counts only, never a repository name.
A commit in two clones counts once. Run it, then commit the file:

    python3 scripts/contributions.py [folder]    # default: your home folder
"""

import collections
import json
import os
import subprocess
import sys

SKIP = {"node_modules", "Library", ".cache", ".Trash", ".venv", "venv"}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "contributions.js")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True).stdout


def repositories(root):
    for folder, subfolders, _ in os.walk(root):
        if ".git" in subfolders:
            yield folder
        subfolders[:] = [s for s in subfolders if s not in SKIP and s != ".git"]


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~")
    email = git("config", "--global", "user.email").strip()
    if not email:
        sys.exit("git config --global user.email is not set")

    days = {}
    repos = 0
    for repo in repositories(root):
        lines = git(
            "-C", repo, "log", "--all", f"--author={email}", "--format=%H %ad", "--date=short"
        ).splitlines()
        if lines:
            repos += 1
        days.update(line.split() for line in lines)

    counts = collections.Counter(days.values())
    data = {"repositories": repos, "days": dict(sorted(counts.items()))}
    with open(OUT, "w") as f:
        f.write("window.COMMITS = " + json.dumps(data, separators=(",", ":")) + ";\n")
    print(f"{sum(counts.values())} commits on {len(counts)} days in {repos} repositories")


if __name__ == "__main__":
    main()
