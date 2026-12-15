"""python site/compare_builds.py A B [--show N]: compare two built sites, whitespace-normalised.

Normalisation (rendering-neutral): runs of whitespace -> one space; whitespace next to block-level tags removed;
'&#x27;' -> '&#39;' (same character, Python's html.escape vs Jinja's escape).
Non-html files are compared byte for byte (after the same whitespace-run collapse only for .json? no: exact).
"""
import os, re, sys, difflib

BLOCK = ("html head body title meta link script style header footer nav main aside section article div p ul ol li dl dt dd "
         "table thead tbody tfoot tr td th form details summary h1 h2 h3 h4 h5 h6 blockquote figure figcaption br hr "
         "option select label button").split()
BLK = re.compile(r"\s*(</?(?:%s)\b[^>]*>)\s*" % "|".join(BLOCK), re.I)


def norm(t):
    t = t.replace("&#x27;", "&#39;").replace("&#34;", "&quot;")
    t = re.sub(r"\s+", " ", t)
    t = BLK.sub(r"\1", t)
    return t.strip()


A, B = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else (None, None)


def files(root):
    out = {}
    for d, _, fs in os.walk(root):
        for f in fs:
            full = os.path.join(d, f)
            out[os.path.relpath(full, root).replace("\\", "/")] = full
    return out



def check(k):
    ra = open(os.path.join(A, k), "rb").read(); rb = open(os.path.join(B, k), "rb").read()
    if ra == rb:
        return k, "same"
    if k.endswith(".html"):
        na, nb = norm(ra.decode("utf-8")), norm(rb.decode("utf-8"))
        return (k, "same") if na == nb else (k, "diff")
    return k, "diff"


def context(k):
    na = norm(open(os.path.join(A, k), encoding="utf-8").read()); nb = norm(open(os.path.join(B, k), encoding="utf-8").read())
    i = 0
    while i < min(len(na), len(nb)) and na[i] == nb[i]:
        i += 1
    return (f"=== {k}\n  A[{na[max(0,i-80):i+120]!r}]\n  B[{nb[max(0,i-80):i+120]!r}]")


if __name__ == "__main__":
    from multiprocessing import Pool
    A, B = sys.argv[1], sys.argv[2]
    show = int(sys.argv[sys.argv.index("--show") + 1]) if "--show" in sys.argv else 3
    fa, fb = files(A), files(B)
    only_a = sorted(set(fa) - set(fb)); only_b = sorted(set(fb) - set(fa))
    common = sorted(set(fa) & set(fb))
    with Pool(4) as pool:
        res = pool.map(check, common, chunksize=200)
    diff = [k for k, r in res if r == "diff"]
    print(f"compared {len(common)} common files: {len(common)-len(diff)} identical after normalisation, {len(diff)} different;"
          f" only in A: {len(only_a)}, only in B: {len(only_b)}")
    for k in only_a[:10]: print("  only A:", k)
    for k in only_b[:10]: print("  only B:", k)
    kinds = {}
    for k in diff:
        kinds.setdefault(k.split("/")[0], []).append(k)
    for k, v in sorted(kinds.items(), key=lambda x: -len(x[1])):
        print(f"  {k}: {len(v)} e.g. {v[0]}")
    for k in diff[:show]:
        print(context(k))
