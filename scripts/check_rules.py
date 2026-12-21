"""Check that availability logs were only ever added to.

Usage: python scripts/check_rules.py [base]     (base defaults to origin/HEAD)

AGENTS.md says old availability rows are never edited or deleted. This compares every
gw/*/availability.csv in the base commit with the working copy and fails if any old row
changed, moved or went missing. Standard library only.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else "origin/HEAD"
    if git("rev-parse", "--verify", "--quiet", base + "^{commit}").returncode:
        sys.exit(f"cannot compare: commit '{base}' not found")
    merge_base = git("merge-base", base, "HEAD").stdout.strip() or base
    files = [f for f in git("ls-tree", "-r", "--name-only", merge_base, "gw/").stdout.splitlines()
             if f.endswith("/availability.csv")]
    problems = []
    for f in files:
        old = git("show", f"{merge_base}:{f}").stdout.splitlines()
        path = ROOT / f
        if not path.exists():
            problems.append(f"{f}: file deleted")
            continue
        new = path.read_text(encoding="utf-8").splitlines()
        for n, line in enumerate(old, start=1):
            if n > len(new) or new[n - 1] != line:
                problems.append(f"{f} line {n}: old row edited or removed: {line[:90]}")
                break
    if problems:
        print("\n".join(problems))
        print("Put the old rows back. A correction is a new row with a later source_date.")
        sys.exit(1)
    print(f"availability logs: {len(files)} checked, append only")


if __name__ == "__main__":
    main()
