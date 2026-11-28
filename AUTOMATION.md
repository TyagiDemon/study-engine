# Operating the daily edition

Study Engine — Daily Edition is the single local Codex schedule for this project. It targets 07:00 every day, including weekends, in Asia/Kolkata. Keep the Mac awake, the Codex app running, the project available, and the personal key usable noninteractively. The local schedule follows the scheduler's timezone. If the Mac changes timezone, check that the next occurrence is still 07:00 India time. When a run is missed, publish only the current Kolkata edition. GitHub Actions builds and deploys pushed content.

## One edition, manual or scheduled

1. Read AGENTS.md and EDITORIAL.md. Run `python3 scripts/edition.py remote-check` from the dedicated checkout. It validates the configured destination, fetches the authorized GitHub main, and checks today's Kolkata date in the fetched commit tree. GitHub main is the source of truth for publication eligibility and editorial history. A fetch failure leaves the date unverified.
2. If the fetched commit contains today's edition, verify the live URL and stop. If it exists in GitHub but Pages has failed, report the deployment status and preserve the existing edition.
3. For simultaneous runs use `mkdir .study-engine-run.lock` before editing. If it exists, leave it alone. After acquiring it, run `python3 scripts/edition.py sync` to fetch again, inspect the new remote tree and fast-forward a clean worktree. A changed remote, unexpected local commit, authentication failure, divergence or uncommitted edit requires inspection. If the second GitHub check finds today's edition, exit without writing. Release the lock with `rmdir .study-engine-run.lock` on exit. After a crash, verify the original run ended and inspect its files before removing a stale lock.
4. Run `.venv/bin/python scripts/editorial_report.py` on the synchronized tree and review the history. Complete the research, writing, technical review and editorial review passes in EDITORIAL.md. Use independent reviewers when supported and useful. Record remaining limitations in the run summary. Hold or replace weak work. Add the edition's style, format and follow-up notes to the history. Confirm the Kolkata date before publishing, especially around midnight.
5. Run the commands under **Validation**. Review `scripts/project-git status --short` and the complete patch. Stage only named files from this edition, then inspect `scripts/project-git diff --cached`, including new files. Check cited URLs against the original material. Review files for privacy, copyright, unrelated changes and credentials. The scanner checks known signatures. Human/editorial review covers content the scanner cannot classify.
6. Repeat `python3 scripts/edition.py remote-check` immediately before committing. If GitHub main changed since sync, preserve the draft and inspect the remote advance before proceeding. Commit with `scripts/project-git commit -m "Publish <article title>"`. Push with `python3 scripts/edition.py push`. The repository-specific hook checks the effective push destination, branch and ancestry. Never force, reset or silently switch identities. A competing push should fail normally. Fetch and inspect both sides. If today's edition is already on the remote, preserve local work and stop. Do not automatically merge two editions for one date.
7. Check the Publish Study Engine workflow for the exact commit and open the public article. Confirm its title and the diagram or key asset. Report the date, title, level, reading time, URL, commit and actual delivery status. The run's Codex output is its summary. Avoid storing credentials or private reading data in run logs.

## Validation

Run these from the project root with the virtual environment prepared as in README.md.

```sh
.venv/bin/python -m unittest discover -s tests
.venv/bin/python scripts/build.py
.venv/bin/python scripts/verify.py
python3 scripts/edition.py check
.venv/bin/python scripts/editorial_report.py
```

Run the new article's experiment separately. Inspect a preview under the project base path, including keyboard and narrow-screen behavior for new diagrams or interactive elements. The build rejects duplicate dates and checks editorial coverage. The verification script checks internal URLs, fragments, SVG structure and known secret signatures. Review lab calculations and external sources independently.

## Recovery and scheduling

For a transient network failure, retry up to twice. On an authentication failure, stop and report the failing step, omitting credentials. Preserve user edits, pending commits and valid articles. If a push was interrupted, fetch the authorized main and compare its SHA before retrying. A local commit ahead of main triggers a stop in sync. Inspect that commit and its files, rerun validation, and push it only when it is the intended edition. If deployment fails, fix the build or re-run the failed Actions job against the existing commit. Never generate another article in response to a Pages failure.

Use the Codex Automations panel to pause or resume **Study Engine — Daily Edition**. Use **Run now** for a manual run, or ask a Codex session in this checkout to execute the daily workflow. Running twice for one date is safe. Keep only one generation schedule. GitHub Actions also supports a manual deployment of already-committed articles. It performs no editorial generation.


## Cloud publishing and cloud reminders

Use the personal ChatGPT workspace for Study Engine. In Codex, open **Work in → Cloud → Create environment** and select only the personal TyagiDemon/study-engine GitHub repository. Install Python 3.11+ and the pinned requirements. In a read-only trial, fetch main from the authorized repository, check the Kolkata date in the fetched commit, and run the editorial report, tests, build and verification. The current SSH publisher is tied to the Mac. For a future cloud publisher, arrange and verify a repository-scoped write identity, equivalent destination and date checks, and a supported recurring trigger. Keep one active generation schedule. Pause the local schedule for the cutover before enabling the cloud publisher, and verify the first cloud run against GitHub and Pages.

Personal web Scheduled tasks can send reading reminders and ask for feedback without a local checkout when available on the account. Use one recurring task for both, with the public Pages index as its source. Keep the conversation private and bring approved editorial guidance to the publisher. Browser bookmarks and history are local and can be transferred through a JSON export in the site.

The existing GitHub Actions workflow builds and deploys on main pushes. The documented Codex GitHub Action for generation uses a separate OpenAI API key. Any API charges or paid service require explicit approval.
