"""Narrative pages for readers: the opening notes about the record move to the end, the Summary comes first, and the
record citations in brackets become numbered footnotes with a source list at the foot of the page.

Pure functions (no Site object), so they can be tested alone: python site/test_narrative.py.

- split_narrative(text) -> (summary_md, lead_md, body_md, note_md): the Markdown of a narrative (its '# ' title
  already removed), sorted into the Summary (a '## Summary' section or a '**Summary.**' paragraph), the other opening
  paragraphs, the rest, and the notes about the record ('Narrative companion to ...', 'Record: ...', 'Source mix ...')
  that a reader does not need first. Nothing is dropped: the four parts hold every paragraph.
- footnote_html(html, resolve, link) -> (html, notes, stats): every bracketed aside '( ... )' that holds a record ID
  in <code> becomes a footnote marker; its text, with the IDs as links, becomes the footnote. IDs in tables and
  headings, IDs that are part of a sentence (not in brackets) and IDs in long bracketed prose stay in place, as links.
"""
import re

# opening paragraphs that describe the record rather than tell the story
META_PARA = re.compile(r"^(?:>\s*)?(?:\*\*|\*|_)?\s*(?:Narrative companion|Companion\b|Record:|Records:|Companion records|"
                       r"Everything below is attribut|The record IDs|Record IDs|Source mix)", re.I)
SUMMARY_PARA = re.compile(r"^\*\*Summary[.:]\*\*\s*", re.I)
SUMMARY_SEC = re.compile(r"^##\s+Summary\s*\n(.*?)(?=^##\s|\Z)", re.S | re.M)


def split_narrative(text):
    m = re.search(r"^## ", text, re.M)
    pre, body = (text[:m.start()], text[m.start():]) if m else (text, "")
    summary, lead, note = [], [], []
    for p in [p.strip() for p in re.split(r"\n\s*\n", pre) if p.strip()]:
        if SUMMARY_PARA.match(p) and not summary:
            summary.append(SUMMARY_PARA.sub("", p, count=1))
        elif META_PARA.match(p) or (p.startswith("*") and p.rstrip().endswith("*") and "`" in p):
            note.append(p)
        else:
            lead.append(p)
    sm = SUMMARY_SEC.search(body)
    if sm and not summary:
        summary.append(sm.group(1).strip())
        body = body[:sm.start()] + body[sm.end():]
    summary_md = ("## Summary\n\n" + "\n\n".join(summary) + "\n") if summary else ""
    return summary_md, "\n\n".join(lead), body.strip(), "\n\n".join(note)


CODE = re.compile(r"<code>([A-Za-z0-9:._-]+)</code>")
PROTECT = re.compile(r"<table\b.*?</table>|<h([1-6])\b[^>]*>.*?</h\1>", re.S)
BLOCK_TAG = re.compile(r"</?(?:p|li|ul|ol|td|th|tr|table|h[1-6]|blockquote|div|pre)\b", re.I)
SEP_ONLY = re.compile(r"^[\s,;:.]*(?:(?:and|see|also|e\.g\.|cf\.|pp?\.\s*[\d\s,\-–]+)[\s,;:.]*)*$", re.I)
LONG_PROSE = 160       # an aside with more words than this besides its IDs is part of the story: it stays in place


def _match_paren(s, i, limit=2000):
    """Index of the ')' closing the '(' at s[i], skipping tags; None if a block element starts or ends first."""
    depth, j, n = 0, i, min(len(s), i + limit)
    while j < n:
        ch = s[j]
        if ch == "<":
            k = s.find(">", j)
            if k < 0:
                return None
            if BLOCK_TAG.match(s, j):
                return None
            j = k + 1
            continue
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return j
        j += 1
    return None


def footnote_html(src, resolve, link, note_link=None):
    """resolve(code_text) -> record ID or None; link(rid) -> HTML link in the text; note_link(rid) -> HTML link in a
    footnote (default: link). Returns (html, notes, stats) where notes is
    [{n, html, refs: [ref ids]}] in order of first use and stats counts record citations before and after:
    {'before', 'inline', 'in_notes'} with before == inline + in_notes."""
    protected = [(m.start(), m.end()) for m in PROTECT.finditer(src)]
    stats = {"before": sum(1 for m in CODE.finditer(src) if resolve(m.group(1))), "inline": 0, "in_notes": 0}
    notes, by_key, out, pos, i = [], {}, [], 0, 0

    def in_protected(k):
        return any(a <= k < b for a, b in protected)

    def codes_to_links(fragment, fn=link):
        return CODE.sub(lambda m: fn(resolve(m.group(1))) if resolve(m.group(1)) else m.group(0), fragment)

    while True:
        i = src.find("(", i)
        if i < 0:
            break
        # skip '(' inside a tag (an attribute value)
        lt, gt = src.rfind("<", 0, i), src.rfind(">", 0, i)
        if lt > gt or in_protected(i):
            i += 1
            continue
        j = _match_paren(src, i)
        if j is None:
            i += 1
            continue
        inner = src[i + 1:j]
        ids = [m.group(1) for m in CODE.finditer(inner) if resolve(m.group(1))]
        prose = re.sub(r"<[^>]+>", "", CODE.sub("", inner))
        if not ids or len(prose.strip()) > LONG_PROSE:
            i += 1          # no record ID here, or an aside that is part of the story: look inside it later
            continue
        key = re.sub(r"\s+", " ", inner.strip())
        if key in by_key:
            note = by_key[key]
        else:
            body = codes_to_links(inner.strip(), note_link or link)
            if SEP_ONLY.match(prose):         # only IDs (and 'and', 'pp.'): no stray commas in the list
                body = re.sub(r"\s*[,;]\s*(?=<a )", "; ", body)
            body = body[:1].upper() + body[1:] if body[:1].isalpha() else body
            note = {"n": len(notes) + 1, "html": body, "refs": [], "ids": len(ids)}
            notes.append(note)
            by_key[key] = note
        ref = f"fnref-{note['n']}" + (f"-{len(note['refs']) + 1}" if note["refs"] else "")
        note["refs"].append(ref)
        stats["in_notes"] += len(ids)
        start = i
        while start > pos and src[start - 1] in "  ":    # the marker sits against the word before it
            start -= 1
        out.append(src[pos:start])
        out.append(f'<sup class="fn" id="{ref}"><a href="#fn-{note["n"]}" aria-label="Source {note["n"]}">'
                   f'{note["n"]}</a></sup>')
        pos = i = j + 1
    out.append(src[pos:])
    rest = "".join(out)
    stats["inline"] = sum(1 for m in CODE.finditer(rest) if resolve(m.group(1)))
    return codes_to_links(rest), notes, stats
