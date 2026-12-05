#!/usr/bin/env bash
# Create the wiki skeleton, or a sub-wiki inside an existing wiki. Existing files are not overwritten.
# Usage: init_kb.sh [KB_ROOT]                               main wiki (default $HOME/kb)
#        init_kb.sh --sub NAME [--summary TEXT] [KB_ROOT]   sub-wiki KB_ROOT/wikis/NAME, one line in KB_ROOT/INDEX.md, inbox/
set -euo pipefail
SUB=""; SUMMARY=""; KB=""
while [ $# -gt 0 ]; do
  case "$1" in
    --sub|--summary)
      [ $# -ge 2 ] && [ -n "$2" ] || { echo "$1 needs a value" >&2; exit 1; }
      if [ "$1" = --sub ]; then SUB="$2"; else SUMMARY="$2"; fi
      shift 2 ;;
    -h|--help) sed -n '2,4p' "$0"; exit 0 ;;
    -*) echo "unknown option: $1" >&2; exit 1 ;;
    *) KB="$1"; shift ;;
  esac
done
KB="${KB:-$HOME/kb}"
SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [ -n "$SUB" ]; then
  case "$SUB" in
    main|-*|*[!a-z0-9_-]*) echo "sub-wiki name '$SUB': use lowercase letters, digits, - and _; 'main' is reserved" >&2; exit 1 ;;
  esac
  [ -f "$KB/INDEX.md" ] || { echo "no wiki at $KB (INDEX.md missing): create the main wiki first" >&2; exit 1; }
  W="$KB/wikis/$SUB"
  mkdir -p "$W"/{rules,workflows,projects,knowledge,reference/assets,archive,raw/converted,raw/_to_delete} "$KB/inbox"
  # git does not store empty folders: .gitkeep keeps the layout in the repository (raw/ is not committed)
  for d in "$W"/{rules,workflows,projects,knowledge,reference/assets,archive} "$KB/inbox"; do
    [ -n "$(ls -A "$d")" ] || : > "$d/.gitkeep"
  done
  for f in CLAUDE.md INDEX.md README.md; do
    [ -e "$W/$f" ] || sed "s/__NAME__/$SUB/g" "$SKILL_DIR/templates/sub-wiki/$f" > "$W/$f"
  done
  [ -e "$W/log.md" ] || printf '# Log (newest first)\n\n- %s init sub-wiki %s\n' "$(date +%F)" "$SUB" > "$W/log.md"
  # One line in the main INDEX.md, under "## Sub-wikis" (section added before the first section if missing)
  if grep -Fq "wikis/$SUB/INDEX.md" "$KB/INDEX.md"; then
    echo "main INDEX.md already lists wikis/$SUB/INDEX.md"
  else
    export LINE="- wikis/$SUB/INDEX.md | sub-wiki: ${SUMMARY:-<theme of $SUB, one line>} | $SUB | $(date +%F)"
    TMP="$KB/INDEX.md.tmp.$$"
    if grep -q '^## Sub-wikis[[:space:]]*$' "$KB/INDEX.md"; then
      awk 's && !d && (/^[[:space:]]*$/ || /^## /) { print ENVIRON["LINE"]; d = 1 } { print }
        /^## Sub-wikis[[:space:]]*$/ { s = 1 } END { if (s && !d) print ENVIRON["LINE"] }' "$KB/INDEX.md" > "$TMP"
    else
      awk '/^## / && !d { print "## Sub-wikis"; print ENVIRON["LINE"]; print ""; d = 1 } { print }
        END { if (!d) { print ""; print "## Sub-wikis"; print ENVIRON["LINE"] } }' "$KB/INDEX.md" > "$TMP"
    fi
    cat "$TMP" > "$KB/INDEX.md"; rm -f "$TMP"
    echo "added to $KB/INDEX.md: $LINE"
  fi
  echo "sub-wiki ready at $W (not committed)"
  exit 0
fi

mkdir -p "$KB"/{rules,workflows,projects,knowledge,reference/assets,archive,raw/converted,raw/_to_delete}
for f in CLAUDE.md INDEX.md README.md; do
  [ -e "$KB/$f" ] || cp "$SKILL_DIR/templates/$f" "$KB/$f"
done
[ -e "$KB/log.md" ] || printf '# Log (newest first)\n\n- %s init wiki\n' "$(date +%F)" > "$KB/log.md"
[ -e "$KB/.gitignore" ] || printf 'raw/\n*.pdf\n*.jsonl\n.DS_Store\n' > "$KB/.gitignore"

if [ ! -d "$KB/.git" ]; then
  git -C "$KB" init -q
  git -C "$KB" add -A
  # use a placeholder identity for this first commit only if git has none configured
  if [ -z "$(git -C "$KB" config user.email 2>/dev/null)" ]; then
    export GIT_AUTHOR_NAME=kb-wiki GIT_AUTHOR_EMAIL=kb-wiki@localhost GIT_COMMITTER_NAME=kb-wiki GIT_COMMITTER_EMAIL=kb-wiki@localhost
  fi
  git -C "$KB" commit -qm "init wiki" || echo "note: first commit skipped; set git user.name and user.email, then commit" >&2
fi
echo "wiki ready at $KB"
