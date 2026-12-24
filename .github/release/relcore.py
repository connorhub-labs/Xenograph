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
