"""Where an event happened, for site navigation and search filters: countries and sub-national places read from an
event's free-text `region` (or, when it has none, its title).

This is a navigation aid, not data: it never changes a record. It matches place names against the small gazetteer
below, longest name first, so "New Mexico" is not read as Mexico. Seas and oceans file under "Oceans and seas",
space missions under "Space", the Antarctic under "Antarctica" (a group like seas and space). An event that matches nothing is "Place not given" and gets no country page.
Add names here when a new event's place is not picked up (the events index lists the unplaced ones).
"""
from __future__ import annotations

import functools
import re
import unicodedata

US = "United States"
SEA = "Oceans and seas"
SPACE = "Space"
ANTARCTICA = "Antarctica"
GROUPS = (SEA, SPACE, ANTARCTICA)   # not countries: listed after the countries, as their own groups

US_STATES = ["Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado", "Connecticut", "Delaware",
             "Florida", "Georgia", "Hawaii", "Idaho", "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky",
             "Louisiana", "Maine", "Maryland", "Massachusetts", "Michigan", "Minnesota", "Mississippi", "Missouri",
             "Montana", "Nebraska", "Nevada", "New Hampshire", "New Jersey", "New Mexico", "New York",
             "North Carolina", "North Dakota", "Ohio", "Oklahoma", "Oregon", "Pennsylvania", "Rhode Island",
             "South Carolina", "South Dakota", "Tennessee", "Texas", "Utah", "Vermont", "Virginia", "Washington",
             "West Virginia", "Wisconsin", "Wyoming"]
CA_PROVINCES = ["Alberta", "British Columbia", "Manitoba", "New Brunswick", "Newfoundland", "Nova Scotia", "Ontario",
                "Prince Edward Island", "Quebec", "Saskatchewan", "Yukon"]
AU_STATES = ["New South Wales", "Queensland", "South Australia", "Tasmania", "Victoria", "Western Australia",
             "Northern Territory"]
UK_PARTS = ["England", "Scotland", "Wales", "Northern Ireland"]

# name -> (country, sub-national place or None). Countries map to themselves.
COUNTRIES = ["Afghanistan", "Antarctica", "Argentina", "Australia", "Azerbaijan", "Belgium", "Brazil", "Canada",
             "Chile", "China", "Denmark", "Djibouti", "Finland", "France", "Germany", "Greece", "Hungary", "India",
             "Iran", "Iraq", "Italy", "Japan", "Kazakhstan", "Latvia", "Mexico", "Morocco", "New Zealand", "Norway",
             "Papua New Guinea", "Peru", "Puerto Rico", "Russia", "Saudi Arabia", "South Africa", "Spain", "Sweden",
             "Syria", "Turkmenistan", "Ukraine", "United Kingdom", "Yemen", "Zimbabwe"]
ALIASES = {
    # United States
    "USA": (US, None), "U.S.": (US, None), "United States": (US, None), "Washington, D.C.": (US, "District of Columbia"),
    "D.C.": (US, "District of Columbia"), "AFB": (US, None), "Air Force Base": (US, None), "FBI": (US, None),
    "Guam": (US, "Guam"), "Pantex": (US, "Texas"), "Savannah River": (US, "South Carolina"),
    "Wright Field": (US, "Ohio"), "Groom Lake": (US, "Nevada"), "Area 51": (US, "Nevada"),
    "Chicago": (US, "Illinois"), "Los Angeles": (US, "California"), "Phoenix": (US, "Arizona"),
    "St. Louis": (US, "Missouri"), "Anchorage": (US, "Alaska"), "Kecksburg": (US, "Pennsylvania"),
    "Lake Huron": (US, "Michigan"), "Gulf of Maine": (SEA, None), "Vandenberg": (US, "California"),
    "White Sands": (US, "New Mexico"), "Newport News": (US, "Virginia"), "Shelburne": ("Canada", "Nova Scotia"),
    # United Kingdom
    "UK": ("United Kingdom", None), "Britain": ("United Kingdom", None), "RAF": ("United Kingdom", None),
    "Belfast": ("United Kingdom", "Northern Ireland"), "Kent": ("United Kingdom", "England"),
    "Suffolk": ("United Kingdom", "England"),
    # elsewhere
    "Baku": ("Azerbaijan", None), "Kapustin Yar": ("Russia", None), "Kislovodsk": ("Russia", None),
    "Siberia": ("Russia", None), "Tunguska": ("Russia", None), "Soviet Union": ("Russia", None),
    "Sary Shagan": ("Kazakhstan", None), "Ladakh": ("India", None), "Kabul": ("Afghanistan", None),
    "Venice": ("Italy", None), "Tuscany": ("Italy", None), "Lombardy": ("Italy", None),
    "Trindade Island": ("Brazil", None), "Ubatuba": ("Brazil", None), "Malaga": ("Spain", None),
    "Halifax": ("Canada", "Nova Scotia"), "Territory of Papua": ("Papua New Guinea", None),
    "Tehran": ("Iran", None), "Budapest": ("Hungary", None), "Harare": ("Zimbabwe", None),
    "Cape Town": ("South Africa", None), "Cape Province": ("South Africa", None),
    "USSR": ("Russia", None), "South Shetland Islands": (ANTARCTICA, None), "King George Island": (ANTARCTICA, None),
    "Antarctic": (ANTARCTICA, None),
    "Sydney": ("Australia", "New South Wales"), "Cairns": ("Australia", "Queensland"),
    # seas and space
    "Atlantic": (SEA, None), "Pacific": (SEA, None), "Arabian Gulf": (SEA, None), "Persian Gulf": (SEA, None),
    "Arabian Sea": (SEA, None), "Aegean Sea": (SEA, None), "Caribbean Sea": (SEA, None),
    "East China Sea": (SEA, None), "South China Sea": (SEA, None), "Yellow Sea": (SEA, None),
    "Gulf of Aden": (SEA, None), "Gulf of Oman": (SEA, None), "Gulf of Mexico": (SEA, None),
    "Gulf of America": (SEA, None), "Mediterranean": (SEA, None), "Strait of Hormuz": (SEA, None),
    "Strait of Gibraltar": (SEA, None), "North Sea": (SEA, None), "Cook Strait": (SEA, None),
    "Apollo": (SPACE, None), "Gemini": (SPACE, None), "Mercury-Atlas": (SPACE, None),
    "Mercury-Redstone": (SPACE, None), "Skylab": (SPACE, None), "STS-": (SPACE, None),
}


def _gazetteer():
    g = {}
    for c in COUNTRIES:
        g[c] = (c, None)
    for s in US_STATES:
        g[s] = (US, s)
    for p in CA_PROVINCES:
        g[p] = ("Canada", p)
    for s in AU_STATES:
        g[s] = ("Australia", s)
    for p in UK_PARTS:
        g[p] = ("United Kingdom", p)
    g.update(ALIASES)
    return sorted(g.items(), key=lambda kv: -len(kv[0]))


GAZ = _gazetteer()


def _compiled(gaz):
    """(name, value, compiled pattern) for each gazetteer entry, built once (was rebuilt on every call)."""
    return [(name, val, re.compile(r"(?<![\w-])" + re.escape(name) + (r"" if name.endswith(("-", ".")) else r"(?![\w])")))
            for name, val in gaz]


_GAZ_RX = _compiled(GAZ)


def _fold(s):
    return "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))


def places(text):
    """[(country, place-or-None), ...] named in a piece of text, in first-seen order, without repeats."""
    return list(_places(text or ""))


@functools.lru_cache(maxsize=None)
def _places(text):
    s = _fold(text)
    found = []
    for name, val, rx in _GAZ_RX:
        if name not in s:   # a match needs the name itself; skips the regex for almost every entry
            continue
        for m in rx.finditer(s):
            found.append((m.start(), val, name))
            s = s[:m.start()] + " " * len(m.group(0)) + s[m.end():]   # longest names win
    found.sort(key=lambda x: x[0])
    out = []
    for _i, val, name in found:
        # "Georgia" alone in a diplomatic cable is the country, not the state
        if name == "Georgia" and "cable" in text.lower() and len(found) == 1:
            val = ("Georgia", None)
        if val not in out:
            out.append(val)
    # a country named on its own beside one of its places adds nothing
    return tuple(v for v in out if not (v[1] is None and any(o[0] == v[0] and o[1] for o in out)))


def event_places(ev):
    """Places for an event: its region when that names a known place, otherwise its title."""
    return places(ev.get("region") or "") or places(ev.get("title") or "")


def countries(pl):
    return list(dict.fromkeys(c for c, _p in pl))


# ---- witness reports: the place as the source wrote it ("Asbury Park, N.J.", "Lins, SP", "Arnheim, Holland")
# US state abbreviations as Blue Book's typed listing writes them, matched only as the last comma-separated part of
# the place (so "Del Rio" or "La Mesa" is never read as a state on its own).
US_ABBR = {
    "ala": "Alabama", "alas": "Alaska", "ak": "Alaska", "ariz": "Arizona", "az": "Arizona", "ark": "Arkansas",
    "calif": "California", "cal": "California", "ca": "California", "colo": "Colorado", "co": "Colorado",
    "conn": "Connecticut", "ct": "Connecticut", "del": "Delaware", "de": "Delaware", "fla": "Florida", "fl": "Florida",
    "ga": "Georgia", "ida": "Idaho", "id": "Idaho", "ill": "Illinois", "il": "Illinois", "ind": "Indiana",
    "in": "Indiana", "ia": "Iowa", "kan": "Kansas", "kans": "Kansas", "ks": "Kansas", "ky": "Kentucky",
    "la": "Louisiana", "me": "Maine", "md": "Maryland", "mass": "Massachusetts", "ma": "Massachusetts",
    "mich": "Michigan", "mi": "Michigan", "minn": "Minnesota", "mn": "Minnesota", "miss": "Mississippi",
    "ms": "Mississippi", "mo": "Missouri", "mont": "Montana", "mt": "Montana", "neb": "Nebraska", "nebr": "Nebraska",
    "ne": "Nebraska", "nev": "Nevada", "nv": "Nevada", "nh": "New Hampshire", "nj": "New Jersey", "nm": "New Mexico",
    "nmex": "New Mexico", "ny": "New York", "nc": "North Carolina", "nd": "North Dakota", "ndak": "North Dakota",
    "oh": "Ohio", "okla": "Oklahoma", "ok": "Oklahoma", "ore": "Oregon", "oreg": "Oregon", "or": "Oregon",
    "pa": "Pennsylvania", "penn": "Pennsylvania", "penna": "Pennsylvania", "ri": "Rhode Island",
    "sc": "South Carolina", "sd": "South Dakota", "sdak": "South Dakota", "tenn": "Tennessee", "tn": "Tennessee",
    "tex": "Texas", "tx": "Texas", "ut": "Utah", "vt": "Vermont", "va": "Virginia", "wash": "Washington",
    "wa": "Washington", "wva": "West Virginia", "westva": "West Virginia", "wv": "West Virginia",
    "wis": "Wisconsin", "wisc": "Wisconsin", "wi": "Wisconsin", "wyo": "Wyoming", "wy": "Wyoming",
    "dc": "District of Columbia", "hi": "Hawaii", "th": "Hawaii", "njersey": "New Jersey",
}
# Brazilian state codes, read only for reports from the Brazilian national archive's files (source: brazil),
# where the place is written "Lins, SP".
BR_STATES = {"AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS", "MG", "PA", "PB", "PR", "PE",
             "PI", "RJ", "RN", "RS", "RO", "RR", "SC", "SP", "SE", "TO"}
# Countries and places that occur in report locations but not in event regions (report places only, so the events
# browse pages are unchanged). Historic names map to today's country only where the place is unambiguous.
REPORT_ALIASES = {
    "Holland": ("Netherlands", None), "Netherlands": ("Netherlands", None), "Labrador": ("Canada", "Newfoundland"),
    "Crete": ("Greece", None), "Turkey": ("Turkey", None), "Paraguay": ("Paraguay", None),
    "Azores": ("Portugal", None), "Portugal": ("Portugal", None), "Bermuda": ("Bermuda", None),
    "Panama": ("Panama", None), "Canal Zone": ("Panama", None), "South Korea": ("South Korea", None),
    "Korea": ("Korea", None), "Philippines": ("Philippines", None), "Philippine Islands": ("Philippines", None),
    "Okinawa": ("Japan", None), "Greenland": ("Greenland", None), "Iceland": ("Iceland", None),
    "Libya": ("Libya", None), "Lybia": ("Libya", None), "Mozambique": ("Mozambique", None), "Tripoli": ("Libya", None), "Egypt": ("Egypt", None), "Israel": ("Israel", None),
    "Cuba": ("Cuba", None), "Venezuela": ("Venezuela", None), "Colombia": ("Colombia", None),
    "Austria": ("Austria", None), "Switzerland": ("Switzerland", None), "Poland": ("Poland", None),
    "Thailand": ("Thailand", None), "Vietnam": ("Vietnam", None), "Formosa": ("Taiwan", None),
    "Taiwan": ("Taiwan", None), "Ethiopia": ("Ethiopia", None), "Kuwait": ("Kuwait", None),
    "Pakistan": ("Pakistan", None), "Indonesia": ("Indonesia", None), "Algeria": ("Algeria", None),
    "Tunisia": ("Tunisia", None), "Ireland": ("Ireland", None), "Luxembourg": ("Luxembourg", None),
    "Dominican Republic": ("Dominican Republic", None), "Haiti": ("Haiti", None), "Jamaica": ("Jamaica", None),
    "Bahamas": ("Bahamas", None), "Nicaragua": ("Nicaragua", None), "Guatemala": ("Guatemala", None),
    "Honduras": ("Honduras", None), "Costa Rica": ("Costa Rica", None), "Ecuador": ("Ecuador", None),
    "Bolivia": ("Bolivia", None), "Uruguay": ("Uruguay", None), "Nigeria": ("Nigeria", None),
    "Kenya": ("Kenya", None), "Nairobi": ("Kenya", None), "Lebanon": ("Lebanon", None), "Jordan": ("Jordan", None),
    "Singapore": ("Singapore", None), "Malaya": ("Malaysia", None), "Burma": ("Myanmar", None),
    "Ceylon": ("Sri Lanka", None), "Nepal": ("Nepal", None), "Cyprus": ("Cyprus", None), "Malta": ("Malta", None),
    "Gibraltar": ("Gibraltar", None), "Romania": ("Romania", None), "Bulgaria": ("Bulgaria", None),
    "Newfoundland": ("Canada", "Newfoundland"), "Saudi Arabia": ("Saudi Arabia", None),
    "Dhahran": ("Saudi Arabia", None), "Tokyo": ("Japan", None), "Germany": ("Germany", None),
    "England": ("United Kingdom", "England"), "Scotland": ("United Kingdom", "Scotland"),
    "Wake Island": (US, "Wake Island"), "Wake, Island": (US, "Wake Island"), "Midway": (US, "Midway"),
    "Hawaiian Islands": (US, "Hawaii"), "Honolulu": (US, "Hawaii"), "Caribbean": (SEA, None),
    "Carribean": (SEA, None), "Gulf of Mexico": (SEA, None), "Atlantic Ocean": (SEA, None),
    "Pacific Ocean": (SEA, None), "Antartic": (ANTARCTICA, None), "Antartica": (ANTARCTICA, None),
}
_RGAZ = sorted(list(dict(GAZ).items()) + list(REPORT_ALIASES.items()), key=lambda kv: -len(kv[0]))
_RGAZ_RX = _compiled(_RGAZ)


def report_places(loc, source=None):
    return list(_report_places(loc or "", source))


@functools.lru_cache(maxsize=None)
def _report_places(loc, source):
    """[(country, place-or-None)] for a witness report's place as written, or [] when it names no known place.
    Reads the gazetteer (as for events) plus report-only names, a US state abbreviation as the last part of the
    place ("Fruita, Colo."), and, for the Brazilian archive's reports, a Brazilian state code ("Lins, SP"). Nothing is
    inferred from anything but the words of the place."""
    s = _fold(loc or "").strip()
    if not s:
        return ()
    last = re.split(r",", s)[-1].strip() if "," in s else ""
    if last:
        if source == "brazil" and re.sub(r"[^A-Z]", "", last) in BR_STATES and len(last.strip(" .()")) <= 3:
            return (("Brazil", None),)
        key = re.sub(r"[\s.]", "", last).lower()
        if key in US_ABBR and len(last) <= 9 and source != "brazil":
            return ((US, US_ABBR[key]),)
    found = []
    for name, val, rx in _RGAZ_RX:
        if name not in s:
            continue
        for m in rx.finditer(s):
            found.append((m.start(), val))
            s = s[:m.start()] + " " * len(m.group(0)) + s[m.end():]
    found.sort(key=lambda x: x[0])
    out = []
    for _i, val in found:
        if val not in out:
            out.append(val)
    return tuple(v for v in out if not (v[1] is None and any(o[0] == v[0] and o[1] for o in out)))


def slugify(name):
    return re.sub(r"[^a-z0-9]+", "-", _fold(name).lower()).strip("-")
