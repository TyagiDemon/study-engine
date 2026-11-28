# Study Engine

A personal daily magazine about how things work, from computer architecture to the mathematics behind everyday devices. Editions include original explanations, primary sources, and diagrams or small experiments when the mechanism benefits from them.

[Read Study Engine](https://tyagidemon.github.io/study-engine/) · [Browse the archive](https://tyagidemon.github.io/study-engine/archive/)

## Read and keep your place

Use **Latest** for the newest edition and **Archive** to filter by title, topic, tag or difficulty. On an article, **Bookmark** saves it and **Mark as read** updates its status. **History** lists opened articles even if you left one unfinished. Reopen a partially read article and select **Resume reading**. The theme control switches between light and dark.

Reading data stays in this browser. On **Bookmarks** or **History**, expand **Back up or transfer reading data** and export the JSON file. Import it on another browser to merge records by stable article ID. On overlapping records, the most recently updated copy wins, and the latest opened time is kept. Keep the backup in personal storage.

## Local preview and validation

Use Python 3.11 or later. The build uses Python-Markdown for markup and Pygments for syntax highlighting. Browsers load static HTML, CSS, locally hosted diagrams and a small JavaScript reading library. The public site has no backend or account requirement.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/build.py
.venv/bin/python scripts/verify.py
.venv/bin/python -m unittest discover -s tests
.venv/bin/python -m http.server 8000 --bind 127.0.0.1 --directory _site
```

Open http://127.0.0.1:8000/ . Rebuild after editing a source file. Generated output lives in _site/ and is ignored by Git.

## Write an edition

Each edition is a Markdown file at content/articles/YYYY/MM/YYYY-MM-DD-slug.md. The opening TOML block is delimited by three plus signs. Copy an existing edition's metadata and set its ID, title, date, category, difficulty, tags and summary. The ID matches the filename without the extension and becomes its permanent URL. Keep IDs stable when editing titles. Optional cover, cover_alt and cover_caption fields describe an illustration in assets/diagrams/. Reading time is estimated from the rendered article at 200 words per minute.

Use standard Markdown headings, tables, fenced code with a language name, HTML details for spoilers and native MathML for equations. Article asset links are relative to the published article directory at articles/ID/. Put media in assets/ and runnable examples in experiments/YYYY/MM/. The build creates the home page, archive, searchable metadata index, article navigation and related links. EDITORIAL.md explains how to select and research a subject. Editorial notes live in editorial/history.json. After synchronizing with GitHub, run `.venv/bin/python scripts/editorial_report.py` for the coverage, difficulty, length, styles and formats of previous editions, with open questions and reader feedback.

## Publish and operate

The approved public repository is [TyagiDemon/study-engine](https://github.com/TyagiDemon/study-engine). Use its personal SSH alias, the repository-local author and hooks, and scripts/project-git for all Git commands. A fresh clone needs the SSH alias and personal key configured privately outside the repository. Use the canonical values in scripts/edition.py for the project's local origin, core.sshCommand, author and core.hooksPath. Configure them with git config --local and run python3 scripts/edition.py guard. The SSH command selects only the supplied personal identity, requires a trusted GitHub host key and authenticates as the Git transport user git. The account key has the permissions assigned by GitHub. The local guard restricts this project's publishing route. A repository-scoped deploy key can be arranged separately with explicit approval.

After validation and diff review, commit to main and run `python3 scripts/edition.py push`. GitHub Pages must have **GitHub Actions** selected as its source. The workflow validates and builds the site, then deploys only _site/. All URLs work under /study-engine/. The deployment uses GitHub's scoped workflow permissions.

The single Codex schedule is **Study Engine — Daily Edition**, daily at 07:00 Asia/Kolkata on the local Mac. Keep the Mac awake and Codex running. For a manual edition, open this project in Codex and say “Run today's Study Engine edition using AUTOMATION.md.” Pause or resume the schedule in Codex Automations. For duplicate prevention, deployment checks and recovery from a dirty checkout, interrupted push, failed build, or missed run, follow AUTOMATION.md.

For a read-only publication check against the current GitHub main, run `python3 scripts/edition.py remote-check`. See AUTOMATION.md for cloud setup and reading reminders.
