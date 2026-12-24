"""Release logic with no git and no network, so it can be unit tested (tests/test_relcore.py).

Used by release.py (the auto-release workflow, .github/workflows/auto-release.yml) to decide which build/<name>
branches go into a release, whether a release is due, how to split a failing set, and whether the final push may go
ahead. Everything here is a pure function of its arguments.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

try:
    from zoneinfo import ZoneInfo
except ImportError:                                   # pragma: no cover - Python < 3.9
    ZoneInfo = None

# Branches that change these paths are never merged automatically: the checks themselves (validate/), the code that
# builds and checks the site and the tables (build/, site/, tools/) and the workflows (.github/). They run with the
# checker code from main, so a branch must not be able to change that code by being merged.
PROTECTED_PREFIXES = (".github/", "validate/", "build/", "site/", "tools/")
# Files the release itself writes. A branch that changes them is set aside rather than overwritten silently.
RELEASE_OWNED = ("VERSION", "README.md", "RELEASE_NOTES.md")
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

# reason codes in set-aside.json (docs: .github/release/README.md)
ASIDE_PROTECTED = "protected_paths"       # needs a maintainer; not for an automatic fix
ASIDE_CONFLICT = "merge_conflict"         # conflicts with main outside generated blocks
ASIDE_VALIDATE = "validate_failed"        # tidy or validate fails on main + this branch
ASIDE_COMBINED = "fails_in_combination"   # passes alone, fails together with the other branches of the release
ASIDE_SITE = "check_site_failed"          # the site check fails with this branch
ASIDE_MISSING = "branch_missing"
FIXABLE = {ASIDE_CONFLICT, ASIDE_VALIDATE, ASIDE_COMBINED, ASIDE_SITE}


@dataclass
class Settings:
    enabled: bool = False                 # AUTO_RELEASE == "on"
    hold: frozenset = frozenset()         # RELEASE_HOLD
    min_branches: int = 4                 # RELEASE_MIN_BRANCHES: release as soon as this many are ready
    max_wait_h: float = 2.0               # RELEASE_MAX_WAIT_H: or when the oldest has waited this long
    slots: tuple = (7, 19)                # RELEASE_SLOTS: or at these hours (first RELEASE_SLOT_WINDOW_MIN minutes)
    slot_window_min: int = 20
    tz: str = "UTC"                       # RELEASE_TZ: time zone of the slots
    quiet_min: int = 10                   # RELEASE_QUIET_MIN: a branch counts as finished this long after its last commit
    max_branches: int = 40                # RELEASE_MAX_BRANCHES: per release; the rest wait for the next one
    since: datetime | None = None         # RELEASE_SINCE: ignore branches whose last commit is older (old leftovers)
    precheck_jobs: int = 10               # RELEASE_PRECHECK_JOBS: parallel pre-check jobs
    require_ready_trailer: bool = False   # RELEASE_REQUIRE_TRAILER: only tips whose message has "Release: ready"
    bisect_jobs: int = 10                 # RELEASE_BISECT_JOBS: tests per search round (parallel matrix jobs)


def _int(v, default):
    try:
        return int(str(v).strip())
    except (TypeError, ValueError):
        return default


def _float(v, default):
    try:
        return float(str(v).strip())
    except (TypeError, ValueError):
        return default


def parse_hold(text):
    """Branch names separated by commas, spaces or new lines; '#' starts a comment. 'build/' prefixes are dropped."""
    out = set()
    for line in str(text or "").splitlines():
        line = line.split("#", 1)[0]
        for tok in re.split(r"[\s,]+", line):
            tok = tok.strip()
            if tok.startswith("build/"):
                tok = tok[len("build/"):]
            if tok:
                out.add(tok)
    return frozenset(out)


def parse_time(s):
    """ISO date or date-time; naive values are UTC. None/'' -> None."""
    s = str(s or "").strip()
    if not s:
        return None
    dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def zone(name):
    """A time zone by IANA name; 'UTC' and '' need no time zone database."""
    if not name or name.upper() == "UTC":
        return timezone.utc
    if ZoneInfo is None:
        raise ValueError("time zones need Python 3.9+")
    try:
        return ZoneInfo(name)
    except Exception:
        raise ValueError(f"unknown time zone {name!r} (RELEASE_TZ)") from None


def settings_from_env(env):
    """Settings from the repository variables (passed as environment variables of the same name)."""
    slots = tuple(sorted({_int(x, -1) for x in re.split(r"[\s,]+", env.get("RELEASE_SLOTS", "7,19") or "") if x}
                         - {-1}))
    try:
        since = parse_time(env.get("RELEASE_SINCE"))
    except ValueError:
        raise ValueError("RELEASE_SINCE is not an ISO date") from None
    tz = (env.get("RELEASE_TZ") or "UTC").strip()
    zone(tz)                                          # fail early on a misspelt zone, not at slot time
    return Settings(
        enabled=str(env.get("AUTO_RELEASE", "")).strip().lower() == "on",
        hold=parse_hold(env.get("RELEASE_HOLD", "")),
        min_branches=max(1, _int(env.get("RELEASE_MIN_BRANCHES"), 4)),
        max_wait_h=_float(env.get("RELEASE_MAX_WAIT_H"), 2.0),
        slots=slots,
        slot_window_min=_int(env.get("RELEASE_SLOT_WINDOW_MIN"), 20),
        tz=tz,
        quiet_min=max(0, _int(env.get("RELEASE_QUIET_MIN"), 10)),
        max_branches=max(1, _int(env.get("RELEASE_MAX_BRANCHES"), 40)),
        since=since,
        precheck_jobs=min(20, max(1, _int(env.get("RELEASE_PRECHECK_JOBS"), 10))),
        require_ready_trailer=str(env.get("RELEASE_REQUIRE_TRAILER", "")).strip().lower() == "on",
        bisect_jobs=min(20, max(1, _int(env.get("RELEASE_BISECT_JOBS"), 10))),
    )


# ---------------------------------------------------------------- mode and interlock
def run_mode(settings, event, dry_run_input, ref):
    """'off', 'dry' or 'live'. The AUTO_RELEASE switch is checked first: off means only a manual dry run works.
    Only the default branch's copy of the workflow may release."""
    if ref != "refs/heads/main":
        return "off"
    manual = event == "workflow_dispatch"
    dry = manual and str(dry_run_input).lower() not in ("false", "0", "no", "")
    if dry:
        return "dry"
    if not settings.enabled:
        return "off"
    return "live" if event in ("schedule", "workflow_dispatch") else "off"


def standby_may_release(auto_release_value):
    """The home release script (the standby) may release only while the cloud release is switched off.
    AUTO_RELEASE is the one owner switch read by both sides; an unreadable value counts as 'on' (do nothing)."""
    if auto_release_value is None:
        return False
    return str(auto_release_value).strip().lower() != "on"


def push_decision(base, remote_main, on_top_of_base, protected, attempt, max_attempts=3):
    """What the push job does with a built release.
    base: main when the release was built; remote_main: main now; on_top_of_base: the release descends from base;
    protected: protected paths changed between base and the release (must be empty).
    Returns ('push' | 'restart' | 'refuse', why)."""
    if protected:
        return "refuse", "the release changes protected paths: " + ", ".join(sorted(protected)[:10])
    if not on_top_of_base:
        return "refuse", "the release does not descend from the main it was built on"
    if remote_main != base:
        if attempt >= max_attempts:
            return "refuse", f"main moved {attempt} times in a row; giving up until the next scheduled run"
        return "restart", "main moved while the release was built; starting again from the new main"
    return "push", "main unchanged since the release was built"


# ---------------------------------------------------------------- selection
@dataclass
class Branch:
    name: str
    tip: str = ""
    tip_time: datetime | None = None
    files: list = field(default_factory=list)      # changed since the merge base with main
    in_main: bool = False
    ready_trailer: bool = False
    contained_in: list = field(default_factory=list)   # other candidates whose tip contains this tip


@dataclass
class Selection:
    ready: list = field(default_factory=list)      # Branch, in merge order
    skipped: list = field(default_factory=list)    # (name, reason): not part of this release, nothing to fix
    aside: list = field(default_factory=list)      # (name, code, reason): needs someone to look
    deferred: list = field(default_factory=list)   # (name, reason): ready, but over the limit
    merged: list = field(default_factory=list)     # names already in main


def protected_hits(paths):
    return sorted(p for p in paths if p.startswith(PROTECTED_PREFIXES) or p in RELEASE_OWNED)


def select(branches, settings, now):
    sel = Selection()
    live = []
    for b in branches:
        if not NAME_RE.match(b.name):
            sel.skipped.append((b.name, "name is not a plain build name"))
        elif b.in_main:
            sel.merged.append(b.name)
        elif b.name in settings.hold:
            sel.skipped.append((b.name, "held"))
        elif settings.since and b.tip_time and b.tip_time < settings.since:
            sel.skipped.append((b.name, "last commit is older than RELEASE_SINCE"))
        elif b.tip_time and now - b.tip_time < timedelta(minutes=settings.quiet_min):
            mins = int((now - b.tip_time).total_seconds() // 60)
            sel.skipped.append((b.name, f"last commit {mins} min ago; waiting {settings.quiet_min} min for it to settle"))
        elif settings.require_ready_trailer and not b.ready_trailer:
            sel.skipped.append((b.name, "tip has no 'Release: ready' trailer"))
        else:
            live.append(b)
    names = {b.name for b in live}
    for b in live:
        inside = sorted(set(b.contained_in) & names)
        if inside:
            sel.skipped.append((b.name, f"included in build/{inside[0]}"))
            continue
        hits = protected_hits(b.files)
        if hits:
            sel.aside.append((b.name, ASIDE_PROTECTED,
                              "changes paths the release does not merge automatically: " + ", ".join(hits[:8])
                              + (f" and {len(hits) - 8} more" if len(hits) > 8 else "")))
            continue
        sel.ready.append(b)
    epoch = datetime.min.replace(tzinfo=timezone.utc)
    sel.ready.sort(key=lambda b: (b.tip_time or epoch, b.name))
    for b in sel.ready[settings.max_branches:]:
        sel.deferred.append((b.name, f"over the per-release limit of {settings.max_branches}"))
    sel.ready = sel.ready[:settings.max_branches]
    return sel


def cadence(ready, settings, now, last_release, force=False):
    """(due, why). The home script's rules: enough branches, or the oldest has waited long enough, or a release
    slot (07:00 / 19:00 by default) that has not had a release yet. last_release: time of main's last release
    commit (None if unknown); it replaces the home script's 'last slot handled' file."""
    if not ready:
        return False, "nothing ready"
    if force:
        return True, "forced"
    if len(ready) >= settings.min_branches:
        return True, f"{len(ready)} branches ready"
    times = [b.tip_time for b in ready if b.tip_time]
    if times and now - min(times) >= timedelta(hours=settings.max_wait_h):
        return True, f"oldest ready since {min(times).isoformat(timespec='minutes')}"
    local = now.astimezone(zone(settings.tz))
    if local.hour in settings.slots and local.minute < settings.slot_window_min:
        slot_start = local.replace(minute=0, second=0, microsecond=0)
        if last_release is None or last_release < slot_start:
            return True, f"{local.hour:02d}:00 release slot"
    return False, f"not due: {len(ready)} ready, oldest since " + (
        min(times).isoformat(timespec="minutes") if times else "unknown")


def chunks(items, n):
    """Split items into at most n contiguous groups of nearly equal size (order kept)."""
    items = list(items)
    n = max(1, min(n, len(items)))
    if not items:
        return []
    k, r = divmod(len(items), n)
    out, i = [], 0
    for j in range(n):
        size = k + (1 if j < r else 0)
        out.append(items[i:i + size])
        i += size
    return out


# ---------------------------------------------------------------- finding the bad branches in a failing set
def bisect(items, test, base=()):
    """Largest-first search for the branches that break a combined set, keeping merge order.

    test(list) -> bool says whether main + those branches (in order) passes the checks; test(list(base)) is assumed
    to pass. Returns (accepted, rejected, calls): main + base + accepted passes (one of the calls tested exactly
    that list, unless accepted is empty), and every rejected branch failed when added to what was accepted before
    it. With one bad branch among n this takes about 2*log2(n) tests; results are cached, so no set is tested twice.
    """
    cache = {}
    calls = []

    def t(lst):
        key = tuple(lst)
        if key not in cache:
            calls.append(key)
            cache[key] = bool(test(list(lst)))
        return cache[key]

    def go(its, pre):
        if not its:
            return [], []
        if t(pre + its):
            return its, []
        if len(its) == 1:
            return [], its
        mid = (len(its) + 1) // 2
        acc_a, rej_a = go(its[:mid], pre)
        acc_b, rej_b = go(its[mid:], pre + acc_a)
        return acc_a + acc_b, rej_a + rej_b

    acc, rej = go(list(items), list(base))
    return acc, rej, calls


# ---------------------------------------------------------------- blame: map failure messages to branches
# When the combined set fails, every validator / site-check failure line names a file, a page or a record ID. A branch
# is a suspect when it changed or added that file, or a record whose ID (or page slug) the line names: a branch that
# edits a shared record breaks the records citing it without touching them, and the validator names the shared
# record in each of those lines.
ID_LINE = re.compile(r"^id:[ \t]*['\"]?([^'\"\s#]+)", re.M)
_WORD = re.compile(r"[A-Za-z0-9_.:-]+")
_PATH = re.compile(r"[A-Za-z0-9_.\-/]+\.(?:ya?ml|md|html|json|txt|xml)\b")
_EXT = (".yaml", ".yml", ".json", ".html", ".md")
SLUG_PREFIXES = ("evt-", "col-", "clm-", "top-")   # site/build_site.py: page slugs drop these
MIN_KEY = 6                                        # shorter keys match too much by chance


def record_keys(rid):
    """The ways a record ID shows up in messages: the ID, its file-safe form (pages, API files), its page slug."""
    keys = {rid, re.sub(r"[^A-Za-z0-9._-]", "-", rid)}
    if rid[:4] in SLUG_PREFIXES:
        keys.add(rid[4:])
    return {k for k in keys if len(k) >= MIN_KEY}


def branch_keys(files, ids):
    """(paths, words) a failure line can name for a branch that changed `files` and records with `ids`.
    Data paths also count relative to data/ (validate.py prints them that way); a docs/**/<stem>.md write-up
    counts by its stem (its page path ends in that stem)."""
    paths, words = set(), set()
    for f in files:
        paths.add(f)
        if f.startswith("data/"):
            paths.add(f[len("data/"):])
        if f.startswith("docs/") and f.endswith(".md"):
            stem = f.rsplit("/", 1)[-1][:-3]
            if len(stem) >= MIN_KEY and stem.lower() not in ("readme", "index"):
                words.add(stem)
    for rid in ids:
        words |= record_keys(rid)
    return paths, words


def message_terms(msg):
    """(paths, words) named in one failure line. Windows separators are folded to '/'."""
    msg = msg.replace("\\", "/")
    paths = set(_PATH.findall(msg))
    words = set()
    for w in _WORD.findall(msg.replace("/", " ")):
        w = w.strip(".:,;")
        if not w:
            continue
        words.add(w)
        for ext in _EXT:
            if w.endswith(ext):
                words.add(w[:-len(ext)])
    return paths, words


def blame(failures, keys, order, max_suspects=6):
    """Which branches the failure lines point at.
    failures: the ERROR / FAIL lines of a failing check; keys: {name: (paths, words)} from branch_keys; order: merge
    order. Returns {'suspects': [names in merge order], 'unmapped': [lines naming no branch], 'owned': [lines on a
    release-owned file], 'clean': bool}. Clean means every line names at least one branch and the suspects are a
    proper subset of the release of at most max_suspects branches: only then is setting them aside worth a test."""
    hit, unmapped, owned = set(), [], []
    for line in failures:
        paths, words = message_terms(line)
        if paths & set(RELEASE_OWNED) or re.match(r"^\S+\s+VERSION:", line):
            owned.append(line)
        names = [n for n in order if (paths & keys[n][0]) or (words & keys[n][1])]
        if names:
            hit.update(names)
        else:
            unmapped.append(line)
    suspects = [n for n in order if n in hit]
    clean = bool(failures) and not unmapped and 0 < len(suspects) < len(order) and len(suspects) <= max_suspects
    return {"suspects": suspects, "unmapped": unmapped, "owned": owned, "clean": clean}


# ---------------------------------------------------------------- bounded, parallel search
# Every test is a full release candidate (main + an ordered subset of the branches, tidy, notes) checked in full, so a
# passing test's tree can be released as it is. Tests of one round run at the same time (matrix jobs); a round's tests
# are chosen from what the earlier rounds showed. After `max_rounds` rounds the largest set that passed is released,
# the branches proven to break a passing set are set aside, and the rest wait for the next run.
def in_order(order, names):
    s = set(names)
    return tuple(n for n in order if n in s)


def _known(results):
    """results: {tuple(names): True/False} (unknown tests left out); main alone (the empty set) passes."""
    res = {tuple(k): bool(v) for k, v in results.items() if v is not None}
    res.setdefault((), True)
    return res


def proven_failures(results):
    """{name: failing set} for every branch that failed when added to a set that passed (P passes, P + name fails).
    That is the evidence for setting a branch aside; the smallest failing set is kept."""
    res = _known(results)
    passing = [frozenset(k) for k, v in res.items() if v]
    out = {}
    for k, v in sorted(res.items(), key=lambda kv: len(kv[0])):
        if v:
            continue
        ks = frozenset(k)
        for p in passing:
            extra = ks - p
            if len(extra) == 1 and p <= ks:
                out.setdefault(next(iter(extra)), k)
    return out


def best_passing(order, results):
    """The largest set that passed (ties: the one whose branches come earliest in merge order); () if none."""
    pos = {n: i for i, n in enumerate(order)}
    cands = [k for k, v in _known(results).items() if v and all(n in pos for n in k)]
    return max(cands, key=lambda k: (len(k), [-pos[n] for n in k]))


def prefix_lengths(n, k):
    """k prefix lengths spread evenly over 1..n-1 (all of them when k >= n-1)."""
    if k <= 0 or n < 2:
        return []
    if k >= n - 1:
        return list(range(1, n))
    return sorted({max(1, min(n - 1, round(n * i / (k + 1)))) for i in range(1, k + 1)})


def _adder(order, results, tests):
    known = set(_known(results))

    def add(names):
        t = in_order(order, names)
        if t not in known and t not in tests:
            tests.append(t)
    return add


def first_round(order, results, suspects, slots):
    """Tests for round 1, after the full set failed.
    With clean blame (suspects): the rest without the suspects; the rest with all suspects but one (each); the rest
    with one suspect (each). Then, in the slots left (at least min(3, slots-1) when there are suspects), prefixes of
    the merge order spread evenly, so a wrong blame costs no extra round."""
    order = tuple(order)
    tests = []
    add = _adder(order, results, tests)
    S = [n for n in order if n in set(suspects or ())]
    if S:
        budget = max(1, slots - min(3, slots - 1))
        rest = [n for n in order if n not in S]
        cands = [rest]
        if len(S) > 1:
            cands += [rest + [x for x in S if x != s] for s in S] + [rest + [s] for s in S]
        for c in cands:
            if len(tests) >= budget:
                break
            add(c)
    for L in prefix_lengths(len(order), slots - len(tests)):
        add(order[:L])
    return tests[:slots]


def later_round(order, results, slots):
    """Tests for a later round: on top of the largest passing set B, the branches not yet settled (U).
    When B is a prefix and a longer failing prefix is known, the first bad branch lies in the window between them.
    Tests: B + all of U; B + U's prefixes inside the window (pins the first bad one); B + U without one window
    branch (each: releases everything else when that is the only bad one); then, while slots remain, shorter tails
    for each window branch (salvages more when there are two bad ones). Two bad branches in the window: B + U
    without each pair of window branches, while slots remain."""
    order = tuple(order)
    res = _known(results)
    B = list(best_passing(order, res))
    proven = proven_failures(res)
    U = [n for n in order if n not in B and n not in proven]
    if not U:
        return []
    a, w = len(B), len(U)
    if tuple(B) == order[:a]:
        longer = [len(k) for k, v in res.items() if not v and len(k) > a and k == order[:len(k)]]
        b = min(longer, default=len(order))
        if tuple(U[:b - a]) == order[a:b]:
            w = max(1, b - a)
    tests = []
    add = _adder(order, res, tests)
    add(B + U)
    inner = [B + U[:m] for m in range(1, w)]
    abo = [B + U[:i] + U[i + 1:] for i in range(w)] if len(U) > 1 else []
    for i in range(max(len(inner), len(abo))):
        for lst in (abo, inner):
            if i < len(lst):
                add(lst[i])
    # two bad branches: one in the window and one further on (shorter tails), or a pair in the window
    pairs = [B + [n for k, n in enumerate(U) if k not in (i, j)] for i in range(w) for j in range(i + 1, w)]
    tails = []
    for i in range(w):
        tail = U[:i] + U[i + 1:]
        tails += [B + tail[:L] for L in prefix_lengths(len(tail), 2) if L > i]
    for i in range(max(len(pairs), len(tails))):
        for lst in (tails, pairs):
            if i < len(lst) and len(tests) < slots:
                add(lst[i])
    return tests[:slots]


def settles_alone(order, results, test, rounds_done, slots, suspects=(), max_rounds=2):
    """Whether `test` passing would settle the search by itself: with what is known so far plus this test, decide()
    gives the final choice, releases exactly this test's set and proves every other branch bad (nothing deferred).
    After round 0 this holds for the rest-without-the-suspect test when blame names one suspect: the full set failed,
    so no larger set can pass, and the suspect is proven bad. The workflow runs such a test as its own job and
    releases as soon as it passes, without waiting for the other tests of the round (README, "fast path")."""
    res = dict(_known(results))
    res[tuple(test)] = True
    kind, v = decide(order, res, rounds_done, slots, suspects, max_rounds)
    return kind == "final" and not v["deferred"] and tuple(v["release"]) == tuple(test)


def fast_test(order, results, tests, slots, suspects=(), max_rounds=2):
    """The index of the round-1 test that settles the search alone if it passes (the rest of the release without
    the blamed suspects), or None. Only with clean blame: the suspects named, the rest of the set untouched."""
    S = set(suspects or ())
    if not S:
        return None
    rest = tuple(n for n in order if n not in S)
    for i, t in enumerate(tests):
        if tuple(t) == rest and settles_alone(order, results, t, 1, slots, suspects, max_rounds):
            return i
    return None


def decide(order, results, rounds_done, slots, suspects=(), max_rounds=2):
    """Next step after round `rounds_done` (0 = the full set alone was tested).
    Returns ('tests', [sets]) or ('final', {'release', 'rejected', 'deferred'}):
    release = the largest set that passed; rejected = {name: failing set} proven to break a passing set and not
    released; deferred = everything else (tried again on the next run)."""
    order = tuple(order)
    res = _known(results)
    if not res.get(order) and rounds_done < max_rounds:
        tests = first_round(order, res, suspects, slots) if rounds_done == 0 else later_round(order, res, slots)
        if tests:
            return "tests", tests
    release = best_passing(order, res)
    rejected = {n: k for n, k in proven_failures(res).items() if n not in release and n in order}
    deferred = [n for n in order if n not in release and n not in rejected]
    return "final", {"release": list(release), "rejected": rejected, "deferred": deferred}
