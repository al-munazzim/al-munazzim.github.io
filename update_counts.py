#!/usr/bin/env python3
"""Refresh the static merged-PR badges from GitHub Search (no JS required)."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

AUTHOR = "al-munazzim"
PAGE = Path(__file__).with_name("index.html")
BADGE = re.compile(r'(<span class="badge" data-count-repo="([\w.-]+/[\w.-]+)">)(\d+ merged PRs?)(</span>)')


def count_merged(repo):
    query = f"repo:{repo} author:{AUTHOR} is:pr is:merged"
    result = subprocess.run(
        ["gh", "api", "-X", "GET", "search/issues", "-f", f"q={query}", "-f", "per_page=1"],
        capture_output=True, text=True, check=True,
    )
    count = json.loads(result.stdout)["total_count"]
    if not isinstance(count, int) or count < 0:
        raise ValueError(f"Invalid count for {repo}: {count!r}")
    return count


def refresh(page, counter):
    repos = [match.group(2) for match in BADGE.finditer(page)]
    if len(repos) != len(set(repos)) or not repos:
        raise ValueError("Missing or duplicate repository badges")
    counts = {repo: counter(repo) for repo in repos}
    updated = BADGE.sub(
        lambda match: f"{match.group(1)}{counts[match.group(2)]} merged PR"
        + ("" if counts[match.group(2)] == 1 else "s") + match.group(4), page,
    )
    return updated, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare without writing")
    args = parser.parse_args()
    original = PAGE.read_text(encoding="utf-8")
    updated, counts = refresh(original, count_merged)
    if updated != original and not args.check:
        PAGE.write_text(updated, encoding="utf-8")
    print(json.dumps({"counts": counts, "changed": updated != original}, sort_keys=True))
    if args.check and updated != original:
        return 1
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (subprocess.CalledProcessError, KeyError, ValueError, json.JSONDecodeError) as exc:
        print(f"Count refresh failed; page left unchanged: {exc}", file=sys.stderr)
        sys.exit(2)
