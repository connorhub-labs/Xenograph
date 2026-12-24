#!/usr/bin/env python3
"""Release text for the auto-release (release.py): VERSION bump, RELEASE_NOTES.md, README worked events, citation check.
No model. Usage: python -P release_notes.py <spec.json>
spec: {"repo": path, "msg": commit message file, "report": report file, "branches": [{"name","pre","post","tip"}],
       "jobs": optional folder of build job results (<nnnn>-xeno-<name>/result.md), "trailer": optional last line}
Everything claimed comes from the merged changes and the branch commits. A branch can carry its own one-paragraph
summary in a commit message body, as a paragraph starting "Release-Note:"; without "jobs" that is the summary used."""
import glob, json, os, re, subprocess, sys

import yaml

BANNED = [r"\w*craft\w*", r"\bships?\b", r"\bspaceships?\b", r"\bvehicles?\b", r"\bpropulsion\b", r"\bevasive\b",
          r"\bintelligent\w*", r"\bdebunk\w*", r"\bhoax\w*", r"\bgenuine\b", r"\bcredible\b", r"anti-?gravity",
          r"\bexplained away\b", r"\bcrackpot\w*", r"\bkooks?\b", r"\bnutcases?\b", r"\bcase closed\b",
          r"\bmystery solved\b"]
QUOTED = re.compile(r'"[^"\n]*"|“[^”]*”')

spec = json.load(open(sys.argv[1], encoding="utf-8-sig"))
REPO = spec["repo"]


def git(*a):
    return subprocess.run(["git", "-C", REPO, "-c", "core.quotepath=off", *a], capture_output=True, check=True,
                          encoding="utf-8", errors="replace").stdout


def read(rel):
    with open(os.path.join(REPO, rel), encoding="utf-8", newline="") as fh:
        return fh.read()


def write(rel, text):
    with open(os.path.join(REPO, rel), "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def neutral(s):
    """A plain one-line fragment, or '' if it would put a banned word into our own text."""
    pieces = re.split(r'("[^"\n]*"|“[^”]*”|`[^`]*`)', s)
    pieces[::2] = [re.sub(r"\b([Aa])ircraft\b", lambda m: "Planes" if m.group(1) == "A" else "planes", x)
                   for x in pieces[::2]]
    s = "".join(pieces)
    s = " ".join(s.replace("**", "").split())
    bare = QUOTED.sub(" ", re.sub(r"`[^`]*`", " ", s))
    return "" if any(re.search(rx, bare, re.I) for rx in BANNED) else s


def clip(s, n):
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + " ..."


SKIP = re.compile(r"commit|branch|\bhead\b|push|checks?\b|validat|tidy|check_site|[A-Za-z]:\\|released", re.I)


def commit_note(b):
    """A 'Release-Note:' paragraph from the branch's own commit messages (newest first), or ''."""
    body = git("log", "--no-merges", "--format=%B%x00", f"{b['pre']}..{b['tip']}")
    for msg in body.split("\0"):
        for para in re.split(r"\n\s*\n", msg):
            m = re.match(r"\s*Release-Note:\s*(.+)", para, re.S)
            if m:
                p = neutral(m.group(1))
                if len(p) > 40 and not SKIP.search(p):
                    return clip(p, 400)
    return ""


def result_summary(name, b):
    """The summary in the build job's result.md: a 'Summary' section, else the opening before the first section.
    Lines about commits or checks are left out; nothing is taken from deeper in the file.
    Without a results folder, the branch's own Release-Note paragraph (commit_note)."""
    if not spec.get("jobs"):
        return commit_note(b)
    files = sorted(glob.glob(os.path.join(spec["jobs"], "[0-9][0-9][0-9][0-9]-xeno-" + glob.escape(name), "result.md")),
                   key=os.path.getmtime)
    if not files:
        return ""
    text = open(files[-1], encoding="utf-8-sig", errors="replace").read()
    skip = SKIP
    m = re.search(r"(?ims)^##+\s*summary\b[^\n]*\n(.*?)(?=^#|\Z)", text)
    head = m.group(1) if m else re.split(r"(?m)^##", text)[0]
    for para in re.split(r"\n\s*\n", head):
        p = para.strip()
        if not p or p[0] in "#|-*>`0123456789" and not p.startswith("**"):
            continue
        if skip.search(p):
            continue
        p = neutral(p)
        if len(p) > 40:
            return clip(p, 400)
    return ""


def count(n, one, many=None):
    return f"{n} {one if n == 1 else many or one + 's'}"


def load_record(path):
    try:
        return yaml.safe_load(read(path))
    except Exception:
        return None


# every record file once, for the citation check and event lookup
texts = {}
for p in glob.glob(os.path.join(REPO, "data", "**", "*.yaml"), recursive=True):
    texts[os.path.relpath(p, REPO).replace(os.sep, "/")] = open(p, encoding="utf-8").read()
TOKEN = re.compile(r"doc-[a-z0-9][a-z0-9.-]*[a-z0-9]")
cited_in = {}
for rel, t in texts.items():
    for tok in set(TOKEN.findall(t)):
        cited_in.setdefault(tok, set()).add(rel)
events = {}
for rel, t in texts.items():
    if rel.startswith("data/events/"):
        m = re.search(r"(?m)^write_up:\s*['\"]?([^'\"\s]+)", t)
        if m:
            events[m.group(1)] = rel

bullets, readme_add, titles, report, checks = [], [], [], [], []
for b in spec["branches"]:
    name = b["name"]
    changed = [l.split("\t") for l in git("diff", "--no-renames", "--name-status", b["pre"], b["post"]).splitlines()]
    new_writeups = [p for s, p in changed if s == "A" and re.fullmatch(r"docs/(events|collections|topics)/[^/]+\.md", p)
                    and not p.endswith("-narrative.md")]
    subjects = []
    for s in git("log", "--no-merges", "--reverse", "--format=%s", f"{b['pre']}..{b['tip']}").splitlines():
        s = neutral(s).rstrip(".")
        if s and s not in subjects and not re.match(r"(Release v|Merge )", s):
            subjects.append(s)
    parts = []
    for wu in new_writeups:
        head = re.search(r"(?m)^#\s+(.+?)\s*$", read(wu))
        title = re.sub(r"^Worked (example|event|collection|topic)\s*:\s*", "", head.group(1)) if head else name
        rec_rel = events.get(wu)
        rec = load_record(rec_rel) if rec_rel else None
        if rec:
            mem = rec.get("members") or {}
            n = {k: len(mem.get(k) or []) for k in ("reports", "documents", "people", "analyses")}
            cf = rec.get("conflicts") or []
            opn = sum(1 for c in cf if c.get("status") == "open")
            parts.append(f"New write-up: {title} (`{rec.get('id')}`): " + ", ".join([
                count(n["reports"], "report"), count(n["documents"], "document"), count(n["people"], "person", "people"),
                count(n["analyses"], "analysis", "analyses"), f"{count(len(cf), 'conflict')} ({opn} open)",
                count(len(rec.get("open_questions") or []), "open question")]) + ".")
            years = re.findall(r"\b(?:1\d|20)\d\d(?:-\d{2,4})?\b", title)
            place = clip(title.split(",")[0], 60)
            titles.append(place if not years or years[-1] in place else f"{place} {years[-1]}")
            narrative = wu[:-3] + "-narrative.md"
            links = [f"[write-up]({wu})"]
            if os.path.exists(os.path.join(REPO, narrative)):
                links.append(f"[narrative]({narrative})")
            links.append(f"[event record]({rec_rel})")
            kind = rec.get("event_kind") or "encounter"
            readme_add.append((kind, wu, f"{title} ({', '.join(links)})"))
        else:
            parts.append(f"New write-up: {title} (`{wu}`).")
            titles.append(clip(title, 60))
            report.append(f"{name}: {wu} has no event record; no README entry added")
    n_add = sum(1 for s, p in changed if s == "A" and p.startswith("data/"))
    n_mod = sum(1 for s, p in changed if s == "M" and p.startswith("data/"))
    if n_add or n_mod:
        parts.append(f"Record files: {n_add} added, {n_mod} changed.")
    if subjects:
        more = f" (and {len(subjects) - 8} more commits)" if len(subjects) > 8 else ""
        parts.append("Commits: " + "; ".join(clip(s, 160) for s in subjects[:8]) + more + ".")
    summary = result_summary(name, b)
    if summary:
        parts.append(("From the build job's result file: " if spec.get("jobs") else "From the branch's release note: ")
                     + summary)
    bullets.append(f"- **`{name}`.** " + " ".join(parts or ["Merged; see the commit log."]))

    # fold-in citation check: every document record added or changed is named by another record
    if not new_writeups:
        ids = []
        for s, p in changed:
            if s in "AM" and p.startswith("data/documents/") and p in texts:
                m = re.search(r"(?m)^id:\s*['\"]?(doc-[a-z0-9.-]+)", texts[p])
                if m:
                    ids.append((m.group(1), p))
        if ids:
            loose = [i for i, p in ids if not (cited_in.get(i, set()) - {p})]
            if loose:
                checks.append(f"`{name}`: {len(ids) - len(loose)} of {len(ids)} added or changed document records are "
                              f"cited by another record under `data/`; not cited: " + ", ".join(f"`{i}`" for i in loose))
            else:
                checks.append(f"`{name}`: all {len(ids)} added or changed document records are cited by at least one "
                              f"other record under `data/`")

# VERSION
old = read("VERSION")
m = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)\s*", old)
if not m:
    sys.exit(f"VERSION not understood: {old!r}")
new = f"v{m.group(1)}.{int(m.group(2)) + 1}.0"
write("VERSION", old.replace(old.strip(), new))

# README: encounters go before ' Hearings:', proceedings before ' Collections:'
if readme_add:
    readme = read("README.md")
    for kind, wu, entry in readme_add:
        start = readme.find("Worked events so far")
        if f"]({wu})" in readme:
            continue
        marker = " Collections:" if kind == "proceeding" else " Hearings:"
        pos = readme.find(marker, start) if start >= 0 else -1
        if pos < 1 or readme[pos - 1] != "." or "\n" in readme[start:pos]:
            report.append(f"README entry NOT added (list layout changed): {entry}")
            continue
        readme = readme[:pos - 1] + "; " + entry + readme[pos - 1:]
    write("README.md", readme)

nl = "\r\n" if "\r\n" in read("RELEASE_NOTES.md") else "\n"
n = len(spec["branches"])
intro = f"{n} build branch{'' if n == 1 else 'es'} merged. " + (
    f"New write-ups: {len(titles)}." if titles else "No new worked events.")
notes = [f"# {new}", "", intro, ""] + bullets
if checks:
    notes += ["", "Fold-in citation check (taken from the merged changes): " + ". ".join(checks) + "."]
notes += ["", "These notes were assembled by script from the merged changes and commit messages; "
              "the sources behind them were not re-read for the release."]
write("RELEASE_NOTES.md", nl.join(notes) + nl)

short = ", ".join(titles or [b["name"] for b in spec["branches"]])
others = len(spec["branches"]) - len(titles)
if titles and others > 0:
    short += f" and {others} other branch{'' if others == 1 else 'es'}"
trailer = spec.get("trailer", "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>")
msg = f"Release {new}: {clip(short, 150)}\n" + (f"\n{trailer}\n" if trailer else "")
open(spec["msg"], "w", encoding="utf-8", newline="\n").write(msg)
open(spec["report"], "w", encoding="utf-8", newline="\n").write("\n".join([new] + checks + report) + "\n")
