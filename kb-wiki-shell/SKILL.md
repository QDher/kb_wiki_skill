---
name: kb-wiki-shell
description: Build and maintain the markdown knowledge wiki (kb/) without Python, using bash, standard Unix tools and jq - inventory sources, convert PDFs, images and chat transcripts to markdown, triage duplicate, outdated or failed material, distill pages, update INDEX.md, lint, audit and de-duplicate existing pages (clean), theme sub-wikis (wikis/<name>/) and inbox notes (note, curate). Use when asked to create, ingest into, update, search, check or clean up the wiki or a sub-wiki, to write or curate inbox notes, or at the end of a working session to record results.
---

# kb-wiki-shell

Same wiki and workflow as the Python `kb-wiki` skill (used on Nibi); this version needs no Python.

## Requirements

- bash 3.2+ with standard tools (`find`, `awk`, `sed`, `grep`, `sort`): Linux, macOS, WSL or Git Bash on Windows.
- `jq` 1.6+ for chat digests (`brew install jq`, `apt install jq`, `winget install jqlang.jq`).
- Optional: `pdftotext` (poppler: `brew install poppler`, `apt install poppler-utils`). Without it, PDFs are listed in `pdf_todo.txt` and read by Claude Code directly.
- `git`.

## Paths

- `KB_ROOT` = the wiki this session works in: the main wiki (default `$HOME/kb`) or a sub-wiki `<main>/wikis/<name>`. `raw/` inside it holds originals and is never indexed.
- `REPO` = repository root = main wiki: `git -C $KB_ROOT rev-parse --show-toplevel`. Same folder as `KB_ROOT` unless `KB_ROOT` is a sub-wiki.
- `SKILL_DIR` = folder containing this file (the "Base directory for this skill" shown when the skill loads). Installed as a plugin: `~/.claude/plugins/cache/kb-wiki-skills/kb-wiki-shell/<version>/kb-wiki-shell`.
- Inventory and indexes are TSV files (tab-separated); they open in any spreadsheet app.

## Layout

- Main wiki at the repository root: broadly applicable knowledge. Theme sub-wikis in `wikis/<name>/`, each with the full layout: `CLAUDE.md INDEX.md README.md log.md rules/ workflows/ projects/ knowledge/ reference/ archive/ raw/`.
- The main `INDEX.md` has one line per sub-wiki: `wikis/<name>/INDEX.md | sub-wiki: <theme> | <name> | <date>`. The main `rules/` apply in a sub-wiki unless its own `rules/` say otherwise.
- One writer per folder: a session writes pages only in its own wiki (`KB_ROOT`; the main wiki does not include `wikis/<name>/`). Content for another wiki is one new file `$REPO/inbox/<YYYY-MM-DD>-<theme>-<topic>.md` (mode `note`); mode `curate` moves the notes into their wikis.
- Each mode works on one wiki (`KB_ROOT`). Paths in a sub-wiki's `INDEX.md` are relative to the sub-wiki.

## Modes

Pick the mode from the request. Ask only if the request matches none.

### init (new wiki or sub-wiki)
1. `bash $SKILL_DIR/scripts/init_kb.sh $KB_ROOT`
2. Edit `$KB_ROOT/README.md` variables section for this account.
If the wiki already exists (cloned from git), skip init.

Sub-wiki in an existing wiki: `bash $SKILL_DIR/scripts/init_kb.sh --sub <name> --summary "<theme, one line>" $REPO`
(name: lowercase letters, digits, `-`, `_`). It creates `wikis/<name>/` with the layout, the sub-wiki `CLAUDE.md`, `INDEX.md`, `README.md` and `log.md`, the folder `inbox/`, and one line under `## Sub-wikis` in the main `INDEX.md`. Existing files are kept. Then add one line to the main `log.md` and commit (update, step 4).

### ingest (add sources)
1. Inventory: `bash $SKILL_DIR/scripts/inventory.sh --out $KB_ROOT/raw/inventory.tsv --source laptop <roots...>`
2. Digest chats: `bash $SKILL_DIR/scripts/digest_chats.sh --out $KB_ROOT/raw/converted/chats <files or dirs>`
   Accepts Claude Code transcripts (`~/.claude/projects/*/*.jsonl`) and claude.ai export `conversations.json`.
3. Convert documents: `bash $SKILL_DIR/scripts/convert_docs.sh --inventory $KB_ROOT/raw/inventory.tsv --out $KB_ROOT/raw/converted/docs`
   Images: open each path in `images_todo.txt` with the Read tool and replace the TODO in its `.md` with a transcription of text and a 2-5 line description.
   PDFs in `pdf_todo.txt` (no pdftotext): read each with the Read tool and write its content as markdown to the listed output path.
4. Triage: fill the `decision` (`keep|merge|archive|drop`) and `reason` columns of `inventory.tsv` and `chats_index.tsv`. Rules:
   - exact duplicate (same sha256, shown in `duplicate_of`): keep newest, drop others
   - near duplicate / same topic: merge into one page, newest tested facts win
   - outdated (superseded, retired clusters, old module versions, ended projects): archive, note replacement
   - irrelevant (small talk, one-off questions, tests): drop
   - failed workflow (error-retry loops, abandoned approach): keep only the final working version; one line per failure cause under "Known pitfalls"; archive the rest
   - secrets or personal data: remove, never commit
   Move drops to `raw/_to_delete/`. Do not delete; the user reviews.
5. Distill: write pages from `$SKILL_DIR/templates/page.md` into `rules/ workflows/ projects/<name>/ knowledge/ reference/`. One topic per page, 50-300 lines, link instead of duplicating. Workflows: numbered steps, exact commands, expected output, resources.
6. Index: one line per page in `INDEX.md`: `path | summary | tags | last_verified`. Add one line to `log.md` (newest first).
7. Run lint (below) and fix errors.

### update (end of session)
Writes only in the wiki `KB_ROOT`, not in a nested `wikis/<name>/`. Content that belongs in another wiki: mode `note`.
1. Update the affected page(s) only; set `last_verified` to today if the content was tested.
2. A failed attempt becomes one "Known pitfalls" line on the page, not a new page.
3. Update `INDEX.md` if a page was added, renamed or deprecated; add one `log.md` line.
4. Commit: `git -C $KB_ROOT pull --rebase --autostash` first (skip when the repository has no remote; on a conflict stop and report), then `git -C $KB_ROOT add -A . && git -C $KB_ROOT commit -m "<summary>"`. Push only when the prompt asks for it.

### search (answer from the wiki)
1. Read the main index `$REPO/INDEX.md`.
2. Read the `INDEX.md` of each sub-wiki whose line in the main index matches the task (`$REPO/wikis/<name>/INDEX.md`). When `KB_ROOT` is a sub-wiki, its own `INDEX.md` is one of them.
3. If the indexes are not enough: `grep -ril "<term>" $REPO --include=*.md --exclude-dir=raw --exclude-dir=archive --exclude-dir=inbox`.
4. Read only matching pages. Between a sub-wiki rule and a main rule on the same point, the sub-wiki rule applies inside that sub-wiki.

### note (inbox note for another wiki)
Use when the session has content for a wiki it does not write: the target is not `KB_ROOT`, or another session is the writer of the target.
1. Create one new file `$REPO/inbox/<YYYY-MM-DD>-<theme>-<topic>.md` from `$SKILL_DIR/templates/inbox-note.md` (lowercase, hyphens). One topic per note. Never edit or delete an existing note.
2. Frontmatter: `target` (`main` or a sub-wiki name), `source` (session, project or file), `date` (YYYY-MM-DD), `status` (`tested` | `untested`). Body: facts, exact commands, numbers with units, pitfalls. No secrets.
3. Check: `bash $SKILL_DIR/scripts/lint_kb.sh $REPO` must report no line for this note.
4. Commit only this file: `git -C $REPO pull --rebase --autostash` (skip when there is no remote), then `git -C $REPO add inbox/<file> && git -C $REPO commit -m "inbox: <topic>"`. Push only when the prompt asks for it.

### curate (move inbox notes into their wikis)
Run with `KB_ROOT` = `$REPO`, in the session that is allowed to write in the target wikis.
1. `git -C $REPO pull --rebase --autostash`, then `bash $SKILL_DIR/scripts/lint_kb.sh $REPO`. Notes with errors (missing frontmatter, unknown target, possible secret) stay in `inbox/`; report them.
2. For each remaining `inbox/*.md`, oldest first. Target wiki: `$REPO` for `target: main`, else `$REPO/wikis/<target>`.
   - Topic already on a page of the target wiki: merge into that page; newest tested facts win; a failure becomes one "Known pitfalls" line. Otherwise write a new page from `$SKILL_DIR/templates/page.md`, with the note's `source` in `sources`.
   - `status: tested`: set `last_verified` to the note's `date`. `status: untested`: mark the added lines `(untested, <date>)` and leave the `last_verified` of an existing page unchanged; a new page gets the note's `date`.
   - Update the target wiki's `INDEX.md` if a page was added or renamed; add one line to the target wiki's `log.md`.
   - Delete the note file.
3. Lint the main wiki and each sub-wiki that received content; fix errors.
4. Commit: `git -C $REPO pull --rebase --autostash`, then `git -C $REPO add -A . && git -C $REPO commit -m "curate: <n> notes"`. Push only when the prompt asks for it.

### clean (audit existing pages)
Run when the wiki grows, when pages contradict each other, or once a month. No edits before the user confirms.
1. Baseline: `bash $SKILL_DIR/scripts/lint_kb.sh $KB_ROOT`. Note errors, warnings and the `INFO tokens` line.
2. Read `INDEX.md`, then pages one directory or tag at a time (not all at once). Find:
   - repeated commands or setups (lint `repeated command` warnings, same steps on several pages)
   - contradictions between pages, and between `rules/` and `CLAUDE.md`
   - narrative text, introductions, filler: candidates for short imperative bullets or numbered steps
   - procedures in `CLAUDE.md` (lint `code block` warning): move to `workflows/` or a skill, keep a one-line pointer
   - account-specific values on portable pages (lint warning): replace with `$USER`, `$HOME`, `$PROJECT`, `$SCRATCH`, or set `scope: account-specific`
   - stale pages (`last_verified` warnings), deprecated pages still in `INDEX.md`, pages under 10 lines that belong on another page
3. Propose, do not edit: one table `file | issue | proposed change | est. tokens saved` (tokens ~ characters / 4), then the diffs of the main changes. Merges keep one page as the single source; the other pages link to it.
4. Wait for explicit confirmation. Apply only the confirmed items:
   - merged or removed page: set `status: deprecated`, move to `archive/`, update links and `INDEX.md`
   - keep facts and "Known pitfalls" lines; only wording, duplication and placement change
5. Lint again; report tokens before/after (always loaded and total), changes applied, items left open.
6. One `log.md` line; commit as in update, step 4, with the message `clean: <summary>`.

### lint (check)
`bash $SKILL_DIR/scripts/lint_kb.sh $KB_ROOT` - fix errors, report warnings to the user.
One run checks one wiki. Nested wikis (`wikis/`, any subfolder with its own `INDEX.md`) are skipped and listed on an `INFO sub-wikis` line: run lint again with each `wikis/<name>` as `KB_ROOT`. `inbox/` notes are checked in the run on the main wiki.
Checks: frontmatter, sizes (CLAUDE.md 60, INDEX.md 150, pages 300 lines), staleness, index consistency, broken links and links leaving the repository (a sub-wiki page may link to a main page, for example `../../rules/x.md`), sub-wikis missing from the main `INDEX.md`, inbox notes (file name, frontmatter `target`, `source`, `date`, `status`), duplicate titles, secrets, account-specific values on `scope: portable` pages, code blocks in CLAUDE.md, commands repeated on several pages. The size limits apply to the `CLAUDE.md` and `INDEX.md` of the wiki being checked. Last lines: `INFO tokens` (always loaded and total) and the error/warning count.

## Rules

- Never read `raw/` or `archive/` unless the task requires it.
- `clean` mode edits only after the user confirms the proposal.
- Links stay inside the repository: relative paths `[text](path/page.md)`, no absolute paths. A sub-wiki page links to a main page with `../../<path>` from the sub-wiki root.
- One writer per folder: write pages only in the wiki `KB_ROOT`; content for another wiki goes through `inbox/` (modes `note`, `curate`).
- Git: `git pull --rebase --autostash` before each commit; `git push` only when the prompt asks for it.
- No account-specific values in pages: use `$USER`, `$HOME`, `$PROJECT`, `$SCRATCH`; otherwise set `scope: account-specific`.
- No PDFs or images in claude.ai Project knowledge; only converted `.md`.
- Commands for Nibi in workflow pages are documented, not run, on this machine.
- Writing style: objective, short sentences, numbers with units, dates as YYYY-MM-DD.
