"""Check the daily edition, safely synchronize main, or guard the publication route."""
import argparse
from datetime import datetime
import os
from pathlib import Path
import subprocess
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
REMOTE = "git@github.com-personal:TyagiDemon/study-engine.git"
SSH = ("ssh -F /dev/null -o HostName=github.com -o BatchMode=yes -o IdentitiesOnly=yes "
       "-o StrictHostKeyChecking=yes -o ConnectTimeout=12 -i ~/.ssh/personal")


def git(*args):
    return subprocess.check_output([ROOT / "scripts/project-git", *args], text=True, cwd=ROOT).strip()


def guard():
    if Path(git("rev-parse", "--show-toplevel")).resolve() != ROOT:
        raise ValueError("Unexpected workspace")
    if git("branch", "--show-current") != "main":
        raise ValueError("Publication requires main in the dedicated checkout")
    for args in [("--all", "origin"), ("--push", "--all", "origin")]:
        if git("remote", "get-url", *args) != REMOTE:
            raise ValueError("Unexpected origin. Stop and verify with the owner.")
    for setting, expected in [("core.sshCommand", SSH), ("core.hooksPath", ".githooks"),
                              ("user.name", "TyagiDemon"),
                              ("user.email", "58355708+TyagiDemon@users.noreply.github.com")]:
        if git("config", "--local", "--get", setting) != expected:
            raise ValueError(f"Unexpected repository-local {setting}. Stop and verify with the owner.")
    if not os.access(ROOT / ".githooks/pre-push", os.X_OK):
        raise ValueError("Missing executable publication hook")


def edition_id(files, day):
    files = [Path(file) for file in files if Path(file).match(f"{day.isoformat()}-*.md")]
    if len(files) > 1:
        raise ValueError(f"Duplicate edition for {day}")
    return files[0].stem if files else None


def check_date(directory, day):
    return edition_id((directory / f"{day:%Y/%m}").glob("*.md"), day)


def tracked_edition(revision, day):
    folder = f"content/articles/{day:%Y/%m}/"
    paths = git("ls-tree", "-z", "--full-tree", "--name-only", revision, "--", folder)
    return edition_id(paths.split("\0"), day)


def fetch_main():
    git("fetch", "--no-tags", "origin", "refs/heads/main")
    return git("rev-parse", "FETCH_HEAD")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check", "remote-check", "guard", "sync", "push"])
    args = parser.parse_args()
    if args.command != "check":
        guard()
    day = datetime.now(ZoneInfo("Asia/Kolkata")).date()
    if args.command == "remote-check":
        revision = fetch_main()
        existing = tracked_edition(revision, day)
        print(f"GitHub main at {revision}")
    if args.command in {"sync", "push"}:
        if git("status", "--porcelain"):
            raise ValueError("Worktree contains changes. Preserve them and stop.")
        if args.command == "sync":
            revision = fetch_main()
            existing = tracked_edition(revision, day)
            git("merge", "--ff-only", revision)
            if git("rev-parse", "HEAD") != revision:
                raise ValueError("Local main has unpublished commits. Inspect them before resuming.")
        else:
            git("push", "origin", "refs/heads/main:refs/heads/main")
            print("Pushed main to the authorized repository.")
    if args.command == "check":
        existing = check_date(ROOT / "content/articles", day)
    if args.command in {"check", "remote-check", "sync"}:
        source = "Working tree" if args.command == "check" else "GitHub main"
        print(f"{source} | {day} | " + (f"Edition exists: {existing}" if existing else "Edition open"))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error))
