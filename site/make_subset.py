"""Make a small copy of data/ that holds every page type, for fast checks of a template or style change.

Usage: python site/make_subset.py <output folder>   (then build with: python site/build_site.py --data <folder>/data --no-search ...)"""
import importlib.util, os, random, shutil, sys
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(sys.argv[1], "data")
spec = importlib.util.spec_from_file_location("xb", os.path.join(REPO, "build", "build.py"))
xb = importlib.util.module_from_spec(spec); spec.loader.exec_module(xb)
recs = xb.load_records(os.path.join(REPO, "data"))
by_id = {r["id"]: (t, r) for t, l in recs.items() for r in l}
random.seed(3)
events = recs["event"]
def kind(e): return e.get("event_kind") or "encounter"
stubs = [e for e in events if e.get("record_status") == "stub"]
procs = [e for e in events if kind(e) == "proceeding"]
full = [e for e in events if e not in stubs and e not in procs]
pick = []
pick += random.sample(stubs, min(6, len(stubs))) + random.sample(procs, min(5, len(procs)))
cats = {}
for e in full:
    cats.setdefault(e.get("category"), []).append(e)
for c, l in cats.items():
    pick += random.sample(l, min(2, len(l)))
for fid in ("evt-roswell-1947", "evt-socorro-new-mexico-1964-04-24", "evt-dexter-hillsdale-1966", "evt-phoenix-lights-1997",
            "evt-arnold-mount-rainier-1947-06", "evt-mcminnville-oregon-1950-05-11"):
    if fid in by_id and by_id[fid][1] not in pick:
        pick.append(by_id[fid][1])
keep = set()
for e in pick:
    keep.add(e["id"])
    for lst in (e.get("members") or {}).values():
        for m in lst or []:
            keep.add(m)
for t in ("collection", "claim", "topic", "source", "context", "link"):
    for r in recs.get(t) or []:
        keep.add(r["id"])
# pictures of the kept events (hosted figures and credited links), with the documents they come from
for r in recs.get("picture") or []:
    if any(e in keep for e in r.get("events") or []):
        keep.add(r["id"])
        if r.get("document"):
            keep.add(r["document"])
# extra reports for the browse pages, including Blue Book ones
reps = recs["report"]
bb = [r for r in reps if r.get("source") == "bluebook"]
oth = [r for r in reps if r.get("source") != "bluebook"]
for r in random.sample(bb, min(150, len(bb))) + random.sample(oth, min(150, len(oth))):
    keep.add(r["id"])
n = 0
for rid in keep:
    if rid in by_id:
        p = by_id[rid][1].get("_path")
        if not p:
            continue
        src = os.path.join(REPO, p)
        dst = os.path.join(OUT, os.path.relpath(src, os.path.join(REPO, "data")))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy(src, dst); n += 1
print("copied", n, "files; events", len(pick))
