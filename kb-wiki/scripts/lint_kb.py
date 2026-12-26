#!/usr/bin/env python3
"""Lint one wiki (main wiki or sub-wiki): frontmatter, sizes, staleness, index consistency, links, duplicates,
secrets, account-specific values, procedures in CLAUDE.md, repeated commands, inbox notes, token estimate.
Nested wikis (wikis/, any subfolder with its own INDEX.md) are skipped: lint each sub-wiki with its own run.

Exit code 1 if errors. Usage: lint_kb.py KB_ROOT [--stale-days 180]
"""
import argparse, datetime as dt, os, re, subprocess, sys

SKIP = {"raw", "archive", ".git", ".claude"}
TOP = {"CLAUDE.md", "AGENTS.md", "INDEX.md", "README.md", "log.md"}
REQUIRED = ["title", "type", "status", "scope", "tags", "sources", "last_verified"]
ENUMS = {"type": {"rule", "workflow", "project", "knowledge", "reference"},
         "status": {"active", "deprecated"}, "scope": {"portable", "account-specific"}}
LIMITS = {"CLAUDE.md": 60, "INDEX.md": 150}
PAGE_MAX = 300
NOTE_KEYS = ["target", "source", "date", "status"]
NOTE_NAME = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}-[A-Za-z0-9_]+-[A-Za-z0-9_-]+\.md$")
DATE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
SECRETS = [re.compile(p) for p in (
    r"AKIA[0-9A-Z]{16}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"ghp_[A-Za-z0-9]{36}",
    r"sk-[A-Za-z0-9_-]{20,}", r"xox[bap]-[A-Za-z0-9-]{10,}", r"(?i)(password|passwd|api[_-]?key|token)\s*[:=]\s*\S{6,}")]
LINK = re.compile(r"\[[^\]]*\]\(([^)#\s]+)")
# Literal user paths, cluster allocations, Slurm account/partition values (variables and <placeholders> are allowed).
# A path after '.' or '~' is relative (../projects/x.md, ~/projects) and is not flagged.
ACCT = re.compile(r"(^|[^$A-Za-z0-9_{}.~])/(home|Users|scratch|project|projects|nearline)/[A-Za-z][A-Za-z0-9._-]*"
                  r"|(^|[^A-Za-z0-9_-])(def|rrg|rpp|ctb)-[a-z][a-z0-9_]*"
                  r"|--(account|partition)[= ][^$<\s]")
FENCE = re.compile(r"^\s*```")


def frontmatter(text):
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end < 0:
        return None
    fm = {}
    for line in text[3:end].splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.split("#", 1)[0].strip()
    return fm


def repo_root(root):
    """Limit for relative links: git top level; else the main wiki two levels up (root = <main>/wikis/<name>); else root."""
    try:
        r = subprocess.run(["git", "-C", root, "rev-parse", "--show-cdup"], stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, universal_newlines=True)
        if r.returncode == 0:
            return os.path.realpath(os.path.join(root, r.stdout.strip()))
    except OSError:
        pass
    real = os.path.realpath(root)
    main_wiki = os.path.dirname(os.path.dirname(real))
    if os.path.basename(os.path.dirname(real)) == "wikis" and os.path.isfile(os.path.join(main_wiki, "INDEX.md")):
        return main_wiki
    return real


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--stale-days", type=int, default=180)
    a = ap.parse_args()
    root = os.path.abspath(os.path.expanduser(a.root))
    repo = repo_root(root)
    errors, warns, titles, pages, nested = [], [], {}, [], []
    sizes, code = {}, {}
    today = dt.date.today()

    # Nested wikis: outermost subfolders with their own INDEX.md. Their pages, wikis/ and inbox/ are not pages of this wiki.
    for d, dirs, files in os.walk(root):
        keep = []
        for x in dirs:
            sub = os.path.join(d, x)
            if x in SKIP or (d == root and x == "inbox"):
                continue
            if os.path.isfile(os.path.join(sub, "INDEX.md")) and not os.path.islink(sub):
                nested.append(os.path.relpath(sub, root))
            else:
                keep.append(x)
        dirs[:] = keep
        if os.path.relpath(d, root).split(os.sep)[0] == "wikis":
            continue
        for fn in files:
            if fn.endswith(".md"):
                pages.append(os.path.relpath(os.path.join(d, fn), root))
    nested.sort()

    for rel in sorted(pages):
        path = os.path.join(root, rel)
        text = open(path, encoding="utf-8", errors="replace").read()
        n = text.count("\n") + 1
        sizes[rel] = len(text)
        if rel in LIMITS and n > LIMITS[rel]:
            errors.append(f"{rel}: {n} lines > {LIMITS[rel]}")
        for rx in SECRETS:
            if rx.search(text):
                errors.append(f"{rel}: possible secret ({rx.pattern[:25]})")
        for target in LINK.findall(text):
            if re.match(r"^[a-z]+:", target):
                continue
            if target.startswith(("/", "~")):
                errors.append(f"{rel}: link outside wiki (absolute path) {target}")
                continue
            dest = os.path.normpath(os.path.join(os.path.dirname(path), target))
            ddir = os.path.realpath(os.path.dirname(dest))
            if os.path.isdir(ddir) and ddir != repo and not ddir.startswith(repo + os.sep):
                errors.append(f"{rel}: link outside repository {target}")
            elif not os.path.exists(dest):
                errors.append(f"{rel}: broken link {target}")
        if rel == "CLAUDE.md" and any(FENCE.match(l) for l in text.splitlines()):
            warns.append("CLAUDE.md: code block; move procedures to workflows/ or a skill")
        if rel in TOP:
            continue
        inside = False
        for line in text.splitlines():
            if FENCE.match(line):
                inside = not inside
                continue
            norm = " ".join(line.split())
            if inside and len(norm) >= 40:
                code.setdefault(norm, set()).add(rel)
        if n > PAGE_MAX:
            warns.append(f"{rel}: {n} lines > {PAGE_MAX}, consider splitting")
        fm = frontmatter(text)
        if fm is None:
            errors.append(f"{rel}: missing frontmatter")
            continue
        for k in REQUIRED:
            if not fm.get(k):
                errors.append(f"{rel}: missing '{k}'")
        for k, allowed in ENUMS.items():
            if fm.get(k) and fm[k] not in allowed:
                errors.append(f"{rel}: {k}='{fm[k]}' not in {sorted(allowed)}")
        try:
            age = (today - dt.date.fromisoformat(fm.get("last_verified", ""))).days
            if age > a.stale_days and fm.get("status") == "active":
                warns.append(f"{rel}: last_verified {age} days ago")
        except ValueError:
            errors.append(f"{rel}: last_verified not YYYY-MM-DD")
        if fm.get("scope") == "portable":
            lines = text.splitlines()
            start = next(i for i in range(1, len(lines)) if lines[i].startswith("---")) + 1
            hits = [str(i + 1) for i in range(start, len(lines)) if ACCT.search(lines[i])][:5]
            if hits:
                warns.append(f"{rel}: account-specific value on portable page (lines {','.join(hits)}): "
                             "use $USER, $HOME, $PROJECT, $SCRATCH or set scope: account-specific")
        t = fm.get("title", "").lower()
        if t:
            titles.setdefault(t, []).append(rel)

    # Inbox notes: inbox/<YYYY-MM-DD>-<theme>-<topic>.md, frontmatter target (main | sub-wiki name), source, date, status
    inbox = os.path.join(root, "inbox")
    notes = sorted(f for f in os.listdir(inbox) if f.endswith(".md")) if os.path.isdir(inbox) else []
    subs = {n.split(os.sep)[1] for n in nested if n.startswith("wikis" + os.sep) and n.count(os.sep) == 1}
    for fn in notes:
        rel = "inbox/" + fn
        text = open(os.path.join(inbox, fn), encoding="utf-8", errors="replace").read()
        for rx in SECRETS:
            if rx.search(text):
                errors.append(f"{rel}: possible secret ({rx.pattern[:25]})")
        if not NOTE_NAME.match(fn):
            warns.append(f"{rel}: name is not <YYYY-MM-DD>-<theme>-<topic>.md")
        fm = frontmatter(text)
        if fm is None:
            errors.append(f"{rel}: missing frontmatter")
            continue
        for k in NOTE_KEYS:
            if not fm.get(k):
                errors.append(f"{rel}: missing '{k}'")
        if fm.get("target") and fm["target"] != "main" and fm["target"] not in subs:
            errors.append(f"{rel}: target='{fm['target']}' not allowed (main | <sub-wiki name>)")
        if fm.get("date") and not DATE.match(fm["date"]):
            errors.append(f"{rel}: date not YYYY-MM-DD")
        if fm.get("status") and fm["status"] not in ("tested", "untested"):
            errors.append(f"{rel}: status='{fm['status']}' not allowed (tested | untested)")

    for t, rels in titles.items():
        if len(rels) > 1:
            errors.append(f"duplicate title '{t}': {', '.join(rels)}")

    idx_path = os.path.join(root, "INDEX.md")
    if os.path.exists(idx_path):
        idx = open(idx_path, encoding="utf-8").read()
        content_pages = [p for p in pages if p not in TOP]
        for p in content_pages:
            if p not in idx:
                warns.append(f"not in INDEX.md: {p}")
        for ref in re.findall(r"^\s*[-*]?\s*`?([\w./-]+\.md)`?\s*\|", idx, re.M):
            if not os.path.exists(os.path.join(root, ref)):
                errors.append(f"INDEX.md lists missing page: {ref}")
        for n in nested:
            if f"{n}/INDEX.md" not in idx:
                warns.append(f"sub-wiki not in INDEX.md: {n}/INDEX.md")
    else:
        errors.append("INDEX.md missing")

    for line, rels in code.items():
        if len(rels) > 1:
            warns.append(f"repeated command on {' '.join(sorted(rels))}: {line[:70]}")

    for e in errors:
        print("ERROR", e)
    for w in warns:
        print("WARN ", w)
    if nested:
        print("INFO  sub-wikis, not checked in this run:", " ".join(nested))
    always = sum(sizes.get(f, 0) for f in ("CLAUDE.md", "INDEX.md"))
    largest = ", ".join(f"{r} {s // 4}" for r, s in sorted(sizes.items(), key=lambda x: -x[1])[:3])
    print(f"INFO  tokens (~chars/4): always loaded (CLAUDE.md + INDEX.md) {always // 4}; "
          f"all pages {sum(sizes.values()) // 4}; largest: {largest}")
    print(f"{len(pages) + len(notes)} files checked: {len(errors)} errors, {len(warns)} warnings")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
