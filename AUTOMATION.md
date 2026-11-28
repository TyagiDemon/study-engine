# Operating the daily edition

Study Engine — Daily Edition is the single local Codex schedule for this project. It targets 07:00 every day, including weekends, in Asia/Kolkata. Keep the Mac awake, the Codex app running, the project available, and the personal key usable noninteractively. The local schedule follows the scheduler's timezone. If the Mac changes timezone, check that the next occurrence is still 07:00 India time. When a run is missed, publish only the current Kolkata edition. GitHub Actions builds and deploys pushed content.

## One edition, manual or scheduled

1. Read AGENTS.md and EDITORIAL.md. Work in the dedicated main checkout. Run `python3 scripts/edition.py guard`, then `python3 scripts/edition.py sync`. Sync checks a clean worktree, fetches only the authorized main ref and fast-forwards. A changed remote, unexpected local commit, authentication failure, divergence or uncommitted edit requires inspection.
2. The sync output includes today's date and edition status. If today's tracked edition already exists on the synchronized main, verify its public URL and stop. An existing local file or a failed deployment requires an accurate status report. Never create a replacement edition for that date.
3. For simultaneous runs use `mkdir .study-engine-run.lock` before editing. If it already exists, leave it alone. After acquiring it, run sync again to close the race, and release it with `rmdir .study-engine-run.lock` on exit. After a crashed run inspect the working tree and verify the original run has ended before removing a stale lock. An interrupted draft belongs to the original run until reviewed.
4. Review the index, article files and editorial notes. Select and research a topic using public primary sources. Write one original article and update the editorial notes. Check sources, example calculations, illustration accessibility, metadata and dates. Keep the date in Asia/Kolkata, including a final date check if the run crosses midnight. Hold stale work for review.
5. Run the commands under **Validation**. Review `scripts/project-git status --short` and the complete patch. Stage only named files from this edition, then inspect `scripts/project-git diff --cached`, including new files. Check cited URLs against the original material. Review files for privacy, copyright, unrelated changes and credentials. The scanner checks known signatures. Human/editorial review covers content the scanner cannot classify.
6. Commit with `scripts/project-git commit -m "Publish <article title>"`. Push with `python3 scripts/edition.py push`. The repository-specific hook checks the effective push destination, branch and ancestry. Never force, reset or silently switch identities. A competing push should fail normally. Fetch and inspect both sides. If today's edition is already on the remote, preserve local work and stop. Do not automatically merge two editions for one date.
7. Check the Publish Study Engine workflow for the exact commit and open the public article. Confirm its title and the diagram or key asset. Report the date, title, level, reading time, URL, commit and actual delivery status. The run's Codex output is its summary. Avoid storing credentials or private reading data in run logs.

## Validation

Run these from the project root with the virtual environment prepared as in README.md.

```sh
.venv/bin/python -m unittest discover -s tests
.venv/bin/python scripts/build.py
.venv/bin/python scripts/verify.py
python3 scripts/edition.py check
```

Run the new article's experiment separately. Inspect a preview under the project base path, including keyboard and narrow-screen behavior for new diagrams or interactive elements. The build rejects duplicate dates and checks editorial coverage. The verification script checks internal URLs, fragments, SVG structure and known secret signatures. Review lab calculations and external sources independently.

## Recovery and scheduling

For a transient network failure, retry up to twice. On an authentication failure, stop and report the failing step, omitting credentials. Preserve user edits, pending commits and valid articles. If a push was interrupted, fetch the authorized main and compare its SHA before retrying. A local commit ahead of main triggers a stop in sync. Inspect that commit and its files, rerun validation, and push it only when it is the intended edition. If deployment fails, fix the build or re-run the failed Actions job against the existing commit. Never generate another article in response to a Pages failure.

Use the Codex Automations panel to pause or resume **Study Engine — Daily Edition**. Use **Run now** for a manual run, or ask a Codex session in this checkout to execute the daily workflow. Running twice for one date is safe. Keep only one generation schedule. GitHub Actions also supports a manual deployment of already-committed articles. It performs no editorial generation.
