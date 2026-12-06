# Knowledge wiki: team tutorial

Part 1 : What the wiki is\
Part 2 : How to use it\
Part 3 : How to install it

## 1. What the wiki is

The wiki is a set of markdown pages in a private GitHub repository that Claude creates and maintains. You give short commands, and Claude writes and updates the pages and the index. Claude reads it at the start of a session and records results in it at the end, so what one session learned is available to the next, on any machine.

- Claude first reads `INDEX.md` (one line per page), then opens only the pages the task needs. The whole wiki is never loaded.
- Project repositories stay the reference for their own rules and code. A wiki page summarizes them and names the file it comes from.
- The skill that builds and maintains the wiki comes from the public repository `QDher/kb_wiki_skill`: `kb-wiki` (Python, for clusters) and `kb-wiki-shell` (bash and jq, for computers). Both produce the same wiki.

### Why use it

| Benefit | Concrete example |
| --- | --- |
| Fewer tokens | Claude loads `CLAUDE.md` and `INDEX.md` (about 440 tokens in the current wiki), then the 1 to 3 pages the task needs (about 1,000 to 1,700 tokens each). Reading the markdown documentation of one of our project repositories instead costs over 120,000 tokens (measured 2026-12-05). |
| Same knowledge on every computer | The wiki is one git repository: laptop, office PC, cluster and cloud sessions read the same pages; `git pull` brings the latest version. |
| Reproducible work | Workflow pages hold exact commands, software and module versions, resources and expected output, with the date they were last verified. A step that fails on another machine is reported and becomes a Known pitfalls line. |
| Not tied to Claude | Pages are plain markdown files. Other AI assistants (paste or upload the pages) and people read the same files; only `CLAUDE.md` and the skill are specific to Claude. |
| One source of truth | Each fact lives on one page; other pages link to it instead of copying it. Project repositories stay the reference for their own rules, and the wiki names the file. The `clean` mode reports duplicates and contradictions. |
| Knowledge outlives sessions | Chats end and cloud session containers are reclaimed; what was recorded in the wiki stays. |
| Failures are not repeated | A failed approach is one Known pitfalls line (cause, then what works instead), read by the next session and by teammates. |
| Shared within the team | A command or result found by one member is available to every member with access to the repository. |

### Pages

Each page covers one topic in 50 to 300 lines. It starts with a header (title, type, status, scope, tags, sources, last\_verified) and has three parts: Purpose, Content, Known pitfalls. A failed attempt becomes one line under Known pitfalls (cause, then what works instead), not a new page.

### Rules for content

- No passwords, tokens or keys, no email addresses, no text written by other people.
- No personal paths: write `$HOME`, `$PROJECT`, `$SCRATCH`.
- Short sentences, numbers with units, dates as YYYY-MM-DD.

## 2. How to use it

For the [cluster wiki](#cluster-wiki) and the [team wiki](#team-wiki), see the end of this page.

The wiki is structured with two layers: \
1\. a main wiki with broad and general infos that can be used from any session if needed. \
2\.  sub-wikis that will be read and updated by a session only when you specifically ask. The same wiki can be used by different sessions, keeping a common framework across sessions.\
Wiki commands can be typed at any point of a session. A session can either use an existing wiki, or create a new one. \
Give the reading command (`wiki:<name>` or `wiki:read=<name>`) early if relevant, so the whole task uses the wiki. \
Give `wiki:save` or `wiki:edit=<name>` once the work is done to record and update the wiki. The commands work once the wiki text is in your preferences (see Install).

### What a session needs

| Where | What must be connected |
| --- | --- |
| Claude Code in the Claude app or on claude.ai/code | Only the wiki repository. If it is not attached, the wiki command makes Claude attach it; this needs GitHub connected to claude.ai and the Claude GitHub App on the wiki repository. If Claude cannot attach it during the session, start a new session with the wiki repository selected. |
| claude.ai chat or Project | No repository can be connected. Claude reads the wiki only from pages added to the chat or Project; `wiki:save` returns the note as text to copy. |
| Claude Code in a terminal | The wiki clone in `~/kb`, set up by the installer. |

Project repositories are needed only for the work itself; the wiki commands need only the wiki repository.

### Session commands

| Command | Reads | Writes |
| --- | --- | --- |
| No command | Main wiki, when the task needs general information | Nothing |
| `wiki:<name>` | Reads and uses knowledge from the wiki named `<name>` | On `wiki:save`: one note in `inbox/` for `<name>` |
| `wiki:read=<name>` | Reads and uses knowledge from the wiki named `<name>` | Nothing |
| `wiki:edit=<name>` | Reads and uses knowledge from the wiki named `<name>` | At once: runs the skill on the pages of `<name>` (pages, `INDEX.md`, `log.md`, lint), commits and pushes |
| `wiki:create=<name>` | Nothing | Creates `wikis/<name>/`, then works as `wiki:<name>` |
| `wiki:save` | Nothing | The note set up by `wiki:<name>` |

`main` names the main wiki. Commands can be combined, e.g. `wiki:cheminteract wiki:read=dft`. Type `wiki:edit=<name>` only once the work it should record is done.

### Typical sessions

1. Claude Code session on a project: first message `wiki:cheminteract` followed by the task. When the work is done: `wiki:save`.
2. claude.ai chat: same commands. `wiki:save` returns the note as one markdown block. Paste it into a Claude Code session with `Save this note as inbox/<date>-<name>-<topic>.md in <owner>/<wiki-repo>, commit and push to main.`
3. Owner of a sub-wiki: `wiki:edit=<name>` once the results are checked.
4. Direct requests to the skill: "ingest these files into wiki dft", "clean wiki cheminteract" (a proposal comes first), "lint the wiki".

### Who writes what

Each sub-wiki has one owner session that edits its pages. Every other session adds a note to `inbox/`; a curation run moves the notes into the pages and deletes them. Notes never conflict, because each is a new file.

```mermaid
flowchart LR
  S["Session with wiki:name<br/>wiki:save writes a note"] --> I["inbox/<br/>one file per note"]
  C["claude.ai chat<br/>note pasted into a session"] --> I
  I -- curation run --> P["wikis/name/ pages<br/>INDEX.md, log.md<br/>lint, commit, push"]
  O["Owner session<br/>wiki:edit=name"] -- edits pages directly --> P
```

A note waits in `inbox/` until the curation run merges it; changes made by the owner session appear in the pages at once.

### What to record

- Results with numbers and units, and whether they were tested.
- Decisions with their reason.
- Exact commands that worked.
- Failures in one line each: cause, then what works instead.
- Open items.

## 3. How to install it

For the [cluster wiki](#cluster-wiki) and the [team wiki](#team-wiki), see the end of this page.

The main setup is the Claude app on a Mac or PC with GitHub connected: no terminal and no installer. The terminal installer is only for Claude Code in a terminal.

### 3.1 For all systems

### GitHub account and wiki repository

Create a new private, and separate repository separate from project repositories: it will keep your main and wiki info.\
 You only need access to the skill repository `QDher/kb_wiki_skill`: it is public and holds no wiki content.

To create one:

1. Create a GitHub account if needed.
2. On github.com: New repository, a name, Private, Create repository.

The wiki itself is created in the first Claude Code session (3.2, step 3).

### 3.2 Claude app with GitHub (Mac or PC)

1. Install the Claude app for Mac or Windows (claude.ai/download) and sign in, or use claude.ai in a browser.
2. Connect GitHub at https://claude.ai/connect-github. Install the Claude GitHub App on your wiki repository from the same page.
3. First time only: start a Claude Code session (Code in the Claude app, or claude.ai/code) with the new repository selected and ask `Create the wiki in this repository with the kb-wiki skill (init), commit and push to main.`
4. Paste the wiki commands text into your preferences (next section).
5. Start Claude Code sessions with the wiki repository selected. A session started with a project repository also works: a wiki command makes Claude attach the wiki.
6. Check: type `wiki:read=main What does the wiki contain?`

Nothing is installed: each session uses the skill from a fresh clone of `QDher/kb_wiki_skill` (public), so it is always the current version.

### Wiki commands in your preferences

Paste this text into claude.ai Settings, in the personal preferences field, with your wiki repository in place of `<owner>/<wiki-repo>`. In Claude Code in a terminal, also put it in `~/.claude/CLAUDE.md`: it is not verified that local Claude Code reads the claude.ai preferences.

```text
Wiki commands. My wiki: GitHub <owner>/<wiki-repo> (main wiki at the root, sub-wikis in wikis/<name>/; "main" = root). A message may start with one or more of:
- wiki:<name>: this session may read <name> (its INDEX.md, then only the pages the task needs). When I write wiki:save, write one inbox note for <name>: inbox/<YYYY-MM-DD>-<name>-<topic>.md, frontmatter target, source, date, status (tested|untested); body: results with numbers, decisions with reason, commands that worked, failures (cause -> what works instead), open items. Commit and push to main. Do not change pages.
- wiki:read=<name>: read <name> as above; never write to the wiki.
- wiki:edit=<name>: run the kb-wiki skill in update mode on <name> now, with the results of this session (pages, INDEX.md, log.md, lint), then commit and push to main.
- wiki:create=<name>: create the sub-wiki wikis/<name>/ with the kb-wiki skill (sub-wiki option) and its line in the main INDEX.md; then act as wiki:<name>.
No wiki command: the session may read the main wiki (root INDEX.md, then only the pages the task needs) for general information; it does not read sub-wikis and never writes to the wiki.
Only facts established in the session; no secrets, keys, email addresses, text written by other people, or account-specific paths (use $HOME, $PROJECT, $SCRATCH).
Access: in Claude Code, attach the repository with add_repo (read access for reading, push access for writing; pushing to main of this repository is permitted), run git pull --rebase before writing, and use the skill scripts from a clone of QDher/kb_wiki_skill. Without git (claude.ai chat): wiki:save returns the note as one markdown block to copy; wiki:edit and wiki:create are not possible there.
```

### 3.3 claude.ai Projects (optional)

Paste the wiki's `CLAUDE.md` into the Project instructions and upload `INDEX.md` and the pages you need as Project files. Upload them again after they change.

### 3.4 Claude Code in a terminal (Linux, macOS, WSL)

Needs bash, git and jq; pdftotext is optional.

Let git use your GitHub login on that machine: `gh auth login`, then `gh auth setup-git`. An SSH key also works.

```bash
curl -fsSL https://raw.githubusercontent.com/QDher/kb_wiki_skill/main/install.sh | bash -s -- --wiki-repo https://github.com/<owner>/<wiki-repo>
```

Then add to `~/.bashrc`:

```bash
export KB_ROOT=$HOME/kb
export SKILL_DIR="$(ls -td ~/.claude/plugins/cache/kb-wiki-skills/kb-wiki-shell/*/kb-wiki-shell | head -n 1)"
```

The installer installs the plugin with automatic updates, clones the wiki to `~/kb` and adds the wiki's `CLAUDE.md` to `~/.claude/CLAUDE.md`. It is safe to run again.

### Check and update

- In any session: `wiki:read=main What does the wiki contain?`
- Terminal: `claude plugin list` shows `kb-wiki-shell@kb-wiki-skills`.
- Sessions in the Claude app need no update. Terminal installs update by themselves at the next start of Claude Code; to update at once, run the command below, then restart Claude Code.

```bash
claude plugin marketplace update kb-wiki-skills && claude plugin update kb-wiki-shell@kb-wiki-skills
```

## Reference

### Layout

```text
<wiki-repo>/
  CLAUDE.md  INDEX.md  README.md  log.md   main wiki: knowledge that applies to all work
  rules/  workflows/  projects/  knowledge/  reference/  archive/
  wikis/<name>/    one sub-wiki per theme (e.g. cheminteract, dft), same layout as the main wiki
  inbox/           notes from sessions, waiting to be merged into a wiki
  raw/             originals and converted files; never committed
```

| Folder | Holds |
| --- | --- |
| `rules/` | Rules Claude follows over its general habits |
| `workflows/` | Numbered steps with exact commands and expected output |
| `projects/<name>/` | State of one project: where things live, decisions, open items |
| `knowledge/` | Results with numbers, method choices, limits |
| `reference/` | Templates, tables, assets |
| `archive/` | Deprecated pages; read only when asked |

The main `INDEX.md` lists each sub-wiki in one line. A sub-wiki follows the main `rules/` unless its own `rules/` say otherwise.

### Skill modes

| Mode | What it does |
| --- | --- |
| init | Creates a wiki or a sub-wiki |
| ingest | Adds sources: lists them, converts PDFs, images and chat transcripts, sorts out duplicates and outdated material, writes pages |
| update | Records the results of a session on the pages concerned |
| search | Answers a question from the wiki |
| clean | Looks for duplicates, contradictions and stale pages; proposes changes and waits for confirmation |
| lint | Checks headers, sizes, links, the index and secrets |

## Cluster wiki

A cluster wiki is used from Claude Code on an HPC cluster (e.g. Nibi), with the Python version of the skill (`kb-wiki`). Most users do not need it.

- What a session needs: the wiki clone in `~/kb`, set up by the installer below.
- Example: the cluster sessions own the `dft` sub-wiki and record with `wiki:edit=dft` once the results are checked.
- Git access on the cluster: `gh auth login`, then `gh auth setup-git`. An SSH key also works.
- Wiki commands: put the preferences text (3.2) in `~/.claude/CLAUDE.md` on the cluster.

### Install (e.g. Nibi)

```bash
module load python
curl -fsSL https://raw.githubusercontent.com/QDher/kb_wiki_skill/main/install.sh | bash -s -- --python --wiki-repo https://github.com/<owner>/<wiki-repo>
```

In `~/.bashrc`, use the Python skill:

```bash
export KB_ROOT=$HOME/kb
export SKILL_DIR="$(ls -td ~/.claude/plugins/cache/kb-wiki-skills/kb-wiki/*/kb-wiki | head -n 1)"
```

Run git pull and push from a login node; compute nodes usually have no internet access.

### Check and update on the cluster

`claude plugin list` shows `kb-wiki@kb-wiki-skills`. Updates arrive by themselves at the next start of Claude Code; to update at once, run the command below, then restart Claude Code.

```bash
claude plugin marketplace update kb-wiki-skills && claude plugin update kb-wiki@kb-wiki-skills
```

## Team wiki

A team wiki is a wiki repository owned by another person or by the team, which you join instead of creating your own.

1. Create a GitHub account if needed and send your username to the wiki owner.
2. The owner adds you: repository page > Settings > Collaborators > Add people. On a personal account every collaborator can push; read-only access needs a repository in a GitHub organization.
3. Accept the invitation (email, or github.com/notifications).
4. The owner installs the Claude GitHub App on the repository. You connect your own GitHub account to claude.ai (3.2).
5. Follow section 3, skipping the creation of the repository (3.1, step 2) and of the wiki (3.2, step 3), with the team repository in place of `<owner>/<wiki-repo>`.

Several people then write to the same wiki: each sub-wiki has one owner session that edits its pages, and the others record with `wiki:<name>` and `wiki:save` (see Who writes what).
