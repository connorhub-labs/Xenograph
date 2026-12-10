"""Where an event happened, for site navigation and search filters: countries and sub-national places read from an
event's free-text `region` (or, when it has none, its title).

This is a navigation aid, not data: it never changes a record. It matches place names against the small gazetteer
below, longest name first, so "New Mexico" is not read as Mexico. Seas and oceans file under "Oceans and seas",
space missions under "Space", the Antarctic under "Antarctica" (a group like seas and space). An event that matches nothing is "Place not given" and gets no country page.
Add names here when a new event's place is not picked up (the events index lists the unplaced ones).
"""
from __future__ import annotations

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


def _fold(s):
    return "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))


def places(text):
    """[(country, place-or-None), ...] named in a piece of text, in first-seen order, without repeats."""
    s = _fold(text or "")
    found = []
    for name, val in GAZ:
        pat = r"(?<![\w-])" + re.escape(name) + (r"" if name.endswith(("-", ".")) else r"(?![\w])")
        for m in re.finditer(pat, s):
            found.append((m.start(), val, name))
            s = s[:m.start()] + " " * len(m.group(0)) + s[m.end():]   # longest names win
    found.sort(key=lambda x: x[0])
    out = []
    for _i, val, name in found:
        # "Georgia" alone in a diplomatic cable is the country, not the state
        if name == "Georgia" and "cable" in (text or "").lower() and len(found) == 1:
            val = ("Georgia", None)
        if val not in out:
            out.append(val)
    # a country named on its own beside one of its places adds nothing
    return [v for v in out if not (v[1] is None and any(o[0] == v[0] and o[1] for o in out))]


def event_places(ev):
    """Places for an event: its region when that names a known place, otherwise its title."""
    return places(ev.get("region") or "") or places(ev.get("title") or "")


def countries(pl):
    return list(dict.fromkeys(c for c, _p in pl))


def slugify(name):
    return re.sub(r"[^a-z0-9]+", "-", _fold(name).lower()).strip("-")
