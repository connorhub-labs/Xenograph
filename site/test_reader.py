"""Small checks of the reader-facing helpers: narrative footnotes (site/narrative.py) and the plain sentences of the
"In short" box (site/build_site.py). Run: python site/test_reader.py (no build, a few seconds)."""
import importlib.util, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


NR = load("narrative_t", "narrative.py")
KNOWN = {"doc-a", "doc-b", "rpt-c", "person:x"}
resolve = lambda s: s if s in KNOWN else None
link = lambda rid: f'<a class="rlink" href="/r/{rid}/">T-{rid}</a>'


def test_split():
    md = ("*Narrative companion to the event record `evt-x`. Record IDs in `code`.*\n\n"
          "All times are local.\n\n**Summary.** It happened.\n\n## 1. Start\n\nText.\n")
    s, lead, body, note = NR.split_narrative(md)
    assert s.startswith("## Summary") and "It happened." in s, s
    assert lead == "All times are local.", lead
    assert body.startswith("## 1. Start"), body
    assert "Narrative companion" in note, note
    s, lead, body, note = NR.split_narrative("Record: `evt-x`.\n\n## Summary\n\nShort.\n\n## 1. A\n\nB.\n")
    assert "Short." in s and "## Summary" not in body and "Record:" in note


def test_footnotes():
    src = ('<p>He said so (<code>doc-a</code>, <code>doc-b</code>). Brazel (<code>person:x</code>), 48, came '
           '(<code>doc-a</code>, <code>doc-b</code>). The record <code>rpt-c</code> says (as printed) more '
           '(<code>unknown-id</code>).</p><table><tr><td>(<code>doc-a</code>)</td></tr></table>'
           '<h2 id="h">On <code>doc-b</code></h2>')
    out, notes, st = NR.footnote_html(src, resolve, link)
    assert st["before"] == 8 and st["before"] == st["inline"] + st["in_notes"], st
    assert len(notes) == 2, notes                       # the repeated (doc-a, doc-b) aside shares footnote 1
    assert notes[0]["refs"] == ["fnref-1", "fnref-1-2"], notes[0]
    assert 'so<sup class="fn" id="fnref-1">' in out     # marker against the word, aside gone
    assert "(as printed)" in out                        # an aside without IDs stays
    assert "<code>unknown-id</code>" in out             # an ID not in the release stays as it was
    assert 'The record <a class="rlink" href="/r/rpt-c/">' in out   # part of the sentence: linked in place
    assert '<td>(<a class="rlink"' in out and '<h2 id="h">On <a class="rlink"' in out   # tables, headings
    assert "; " in notes[0]["html"] and "," not in notes[0]["html"]


def test_long_aside_stays():
    long = "x " * 120
    out, notes, st = NR.footnote_html(f"<p>A ({long} <code>doc-a</code>).</p>", resolve, link)
    assert not notes and st["inline"] == 1


def test_sentences():
    BS = load("build_site_t", "build_site.py")
    s = "Lt. Col. J. Allen Hynek of the U.S. Air Force came at 8 p.m. on 3 May. He left. The record rests on one file."
    assert BS.split_sentences(s) == ["Lt. Col. J. Allen Hynek of the U.S. Air Force came at 8 p.m. on 3 May.",
                                     "He left.", "The record rests on one file."], BS.split_sentences(s)
    assert BS.plain_sentences(s) == "Lt. Col. J. Allen Hynek of the U.S. Air Force came at 8 p.m. on 3 May. He left."
    assert BS.plain_sentences("See `doc-a` here. Debris was found on the ranch.") == "Debris was found on the ranch."
    assert BS.plain_sentences("No press account was found. Lights were seen.") == "Lights were seen."
    assert BS.split_sentences('The form says "No action taken." The shape is round.') == \
        ['The form says "No action taken."', "The shape is round."]
    long = "A long sentence about lights. " * 30
    out = BS.plain_sentences(long, 100)
    assert out.endswith(".") and len(out) <= 100


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
