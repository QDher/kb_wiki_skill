# Sub-wiki __NAME__ - rules for Claude

Theme sub-wiki of the wiki repository two levels up (`../../`). The main `CLAUDE.md` and the main `rules/` apply here unless a page in this sub-wiki's `rules/` says otherwise.

1. Read `INDEX.md` of this sub-wiki first; read the main `../../INDEX.md` for topics it does not cover. Open only the pages the task needs.
2. If the indexes are not enough: `grep -ril "<term>" . --include=*.md --exclude-dir=raw --exclude-dir=archive`, then read matches.
3. Do not read `raw/` or `archive/` unless asked.
4. Rules, in this order: `rules/` here, the main `../../rules/`, general habits.
5. Use workflows in `workflows/` as written; report any step that fails.
6. Write only inside this folder. Content for the main wiki or another sub-wiki: one new file `../../inbox/<YYYY-MM-DD>-<theme>-<topic>.md` with frontmatter `target`, `source`, `date`, `status`.
7. At the end of a session that produced results or fixes, run the installed kb-wiki skill (kb-wiki or kb-wiki-shell) in `update` mode with `KB_ROOT` set to this folder. If the main `CLAUDE.md` has a section "Wiki commands", this applies only to maintenance sessions (ingest, clean, curate, lint).
8. No secrets, passwords or tokens in any page. No account-specific paths: use `$USER`, `$HOME`, `$PROJECT`, `$SCRATCH`.
9. Style: objective, short sentences, numbers with units, dates YYYY-MM-DD.
