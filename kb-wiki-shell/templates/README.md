# kb - knowledge wiki

## Variables (set per account in ~/.bashrc)
```bash
export KB_ROOT=$HOME/kb
export PROJECT=def-<pi>            # Slurm account / project allocation
# $USER, $HOME, $SCRATCH are set by the cluster
```

## Setup on a new account or machine
```bash
git clone <repo-url> "$KB_ROOT"
mkdir -p ~/.claude/skills && cp -r "$KB_ROOT/.claude/skills/kb-wiki" ~/.claude/skills/   # if the skill is stored in the repo
echo '@'"$KB_ROOT"'/CLAUDE.md' >> ~/.claude/CLAUDE.md   # Claude Code loads wiki rules in every session
```

## claude.ai Projects
- Project instructions: content of `CLAUDE.md`.
- Project knowledge: `INDEX.md` + the relevant `projects/<name>/` and `workflows/` pages. Re-upload after changes.

## Update
`git pull --rebase` before work; after a session run the kb-wiki skill `update` mode (it pulls with rebase, then commits); `git push`.

## Layout
`rules/ workflows/ projects/ knowledge/ reference/ archive/ raw/` - see INDEX.md. `raw/` is not committed.

## Sub-wikis and inbox
- This folder is the main wiki: broadly applicable knowledge. Theme sub-wikis are in `wikis/<name>/`, each with the same layout and its own `CLAUDE.md`, `INDEX.md`, `README.md`, `log.md`. `INDEX.md` here has one line per sub-wiki.
- New sub-wiki: `bash $SKILL_DIR/scripts/init_kb.sh --sub <name> --summary "<theme>" "$KB_ROOT"`. To work in one: `export KB_ROOT=<this folder>/wikis/<name>`.
- One writer per folder. A session that does not write a wiki adds one new file `inbox/<YYYY-MM-DD>-<theme>-<topic>.md` (frontmatter: `target`, `source`, `date`, `status`; skill mode `note`). Skill mode `curate` moves each note into its wiki and deletes it.
- Lint runs on one wiki at a time: the main wiki (also checks `inbox/`), then each `wikis/<name>`.
