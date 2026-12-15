#!/usr/bin/env python3
"""Privacy check: nothing about the people or machines behind the project reaches a published file.

Patterns: validate/privacy_patterns.yaml. Legitimate hits: validate/privacy_allowlist.yaml (a reason per entry).
Private names: if the environment variable XENO_PRIVATE_NAMES names a file outside the repository (one name per
line, '#' comments), none of those names may appear in any scanned file, internal_notes included. Messages give the
line number in that file, never the name.

validate/validate.py runs this; every finding is an error. `python validate/privacy.py` runs it alone.
"""
from __future__ import annotations

import fnmatch
import glob
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
NAMES_ENV = "XENO_PRIVATE_NAMES"
# A top-level internal_notes key and everything that belongs to it (indented, list or blank lines).
NOTES_BLOCK = re.compile(r"(?m)^internal_notes[ \t]*:.*\n?(?:(?:[ \t-].*)?\n)*(?:[ \t-].*$)?")


def _yaml(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def flatten(text):
    return " ".join(text.split()).replace("''", "'")


class Checker:
    def __init__(self):
        cfg = _yaml("privacy_patterns.yaml")
        self.scan = cfg["scan"]
        self.patterns = [(p["id"], p["kind"], re.compile(p["regex"]), p["in_internal_notes"] == "forbid")
                         for p in cfg["patterns"]]
        self.official = {e.lower() for e in cfg.get("official_emails") or []}
        self.problems = []          # configuration problems, as (file, message)
        self.allow = self._allowlist({p[0] for p in self.patterns})
        self.names = self._names()

    def _allowlist(self, ids):
        out = []
        for i, a in enumerate(_yaml("privacy_allowlist.yaml").get("allow") or []):
            if a.get("pattern") not in ids or not a.get("file") or not a.get("text") \
                    or not str(a.get("reason") or "").strip():
                self.problems.append(("validate/privacy_allowlist.yaml",
                                      f"allow/{i}: needs a known pattern id, file, text and reason"))
                continue
            out.append((a["pattern"], a["file"], flatten(a["text"])))
        return out

    def _names(self):
        path = os.environ.get(NAMES_ENV)
        if not path:
            return []
        path = os.path.abspath(path)
        if os.path.normcase(path).startswith(os.path.normcase(REPO) + os.sep):
            self.problems.append((NAMES_ENV, "the private names file must be outside the repository"))
        try:
            with open(path, encoding="utf-8-sig") as fh:
                lines = fh.read().splitlines()
        except (OSError, UnicodeError) as e:
            self.problems.append((NAMES_ENV, f"is set but the file cannot be read ({type(e).__name__})"))
            return []
        out = []
        for n, line in enumerate(lines, 1):
            words = line.split()
            if words and not words[0].startswith("#"):
                rx = r"(?<![^\W_])" + r"[\s_.-]+".join(map(re.escape, words)) + r"(?![^\W_])"
                out.append((n, re.compile(rx, re.I)))
        return out

    def _allowed(self, pid, rel, text, start, end):
        """True when an allowlist entry for this pattern and file has `text` covering the match."""
        for apid, afile, atext in self.allow:
            if apid != pid or not fnmatch.fnmatchcase(rel, afile):
                continue
            at = text.find(atext)
            while at >= 0:
                if at <= start and end <= at + len(atext):
                    return True
                at = text.find(atext, at + 1)
        return False

    def _match(self, rel, raw, notes_only):
        text, out = flatten(raw), []
        where = " in internal_notes (the YAML is public)" if notes_only else ""
        for pid, kind, rx, in_notes in self.patterns:
            if notes_only and not in_notes:
                continue
            for m in rx.finditer(text):
                if pid == "email" and m[0].lower() in self.official:
                    continue
                if not self._allowed(pid, rel, text, m.start(), m.end()):
                    out.append(f"privacy ({kind}, pattern {pid}){where}, reword: "
                               f"'{text[max(0, m.start() - 40):m.end() + 20]}'")
        return out

    def file(self, path, record=False):
        """Messages for one file. record=True: a data record, whose internal_notes gets the shorter pattern list."""
        rel = os.path.relpath(path, REPO).replace(os.sep, "/")
        with open(path, encoding="utf-8-sig", errors="replace") as fh:
            raw = fh.read().replace("\r\n", "\n")
        out = []
        whole = flatten(raw + " " + rel)
        for n, rx in self.names:
            if rx.search(whole):
                out.append(f"privacy: contains a private name (line {n} of the {NAMES_ENV} file)")
        if record:
            notes = "\n".join(NOTES_BLOCK.findall(raw))
            out += self._match(rel, NOTES_BLOCK.sub("", raw), False)
            if notes:
                out += self._match(rel, notes, True)
        else:
            out += self._match(rel, raw, False)
        return out

    def public_files(self):
        found = set()
        for pattern in self.scan:
            found.update(glob.glob(os.path.join(REPO, *pattern.split("/")), recursive=True))
        return sorted(p for p in found if os.path.isfile(p))


def run(data_root, repo_files=True, only=None, only_public=None, precomputed=None):
    """{repo-relative file: [messages]} for the records under data_root and, if repo_files, the public text files.
    only: absolute paths of the records to scan (None = all). only_public: repo-relative '/' paths of the public
    text files to scan (None = all). precomputed: {normcase(abspath): messages} for records already scanned with
    Checker.file(path, True), [] when nothing was found (a file missing from it is scanned here)."""
    c = Checker()
    out = {}
    for f, msg in c.problems:
        out.setdefault(f, []).append(msg)
    targets = [(p, True) for ext in ("yaml", "yml")
               for p in glob.glob(os.path.join(data_root, "**", "*." + ext), recursive=True)]
    if only is not None:
        targets = [t for t in targets if os.path.abspath(t[0]) in only]
    if repo_files:
        targets += [(p, False) for p in c.public_files()
                    if only_public is None or os.path.relpath(p, REPO).replace(os.sep, "/") in only_public]
    for path, record in sorted(targets):
        key = os.path.normcase(os.path.abspath(path))
        if record and precomputed is not None and key in precomputed:
            found = precomputed[key]
        else:
            found = c.file(path, record)
        if found:
            key = os.path.relpath(path, data_root if record else REPO)
            out.setdefault(key, []).extend(found)
    return out


def main():
    res = run(os.path.join(REPO, "data"))
    for f, msgs in res.items():
        for m in msgs:
            print(f"ERROR   {f}: {m}")
    print(f"privacy: {sum(map(len, res.values()))} problem(s) in {len(res)} file(s)")
    return 1 if res else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    sys.exit(main())
