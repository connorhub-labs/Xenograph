# Worked example: Business jet LXJ359 reports a bright light above it and instrument failures near Kessel, West Virginia, 21 April 2022

> **Narrative:** the full account in event order, with how the stories shifted, is in [west-virginia-airliner-2022-narrative.md](west-virginia-airliner-2022-narrative.md).

At 9:52 pm EDT on 21 April 2022 (01:52 UTC on 22 April), the pilot of LXJ359 was flying at 45,000 feet about 3 miles south-west of the Kessel VOR/DME (ESL) in West Virginia. The FAA type code for the plane is E55. The pilot told Washington Center (ZDC) of an object at about 55,000 feet: an extremely bright light that turned into a string or line of lights. As the jet passed underneath, the lights went off, but the pilot could still see something there. While underneath, the jet had a double Attitude Reference System (ARS) failure and a double autopilot failure. Crews on three other flights (SWA368, SWA1393, UAL46) reported seeing it, and pilots discussed it on the guard frequency. The FAA logged a Mandatory Occurrence Report (MOR) and sent an alert. An anonymous Reddit poster published the alert two days later. John Greenewald of The Black Vault obtained the draft MOR and the ATC audio under FOIA in May 2022. A Metabunk thread proposed the Starlink 4-14 satellite train, launched that afternoon. Ryan Graves retold the case as a "commercial aircraft over West Virginia" in December 2022 and in a written statement for the July 2023 House hearing. A 2025 AIAA committee paper lists it as an electrical failure "caused" by a bright light passing overhead. The event exercises:

- **a stub corrected by its own source chain:** the stub was titled "airliner" from Graves's wording. Following the link in Graves's 2022 article back to the FOIA release showed the plane was LXJ359, type E55, called a Flexjet Embraer Phenom business jet by the only source that names a model (`cf-wv22-plane`, `ana-xenograph-2026-wv22-graves-alert-is-lxj359`);
- **cause added in retelling:** the FAA records the failures as happening "while underneath" and names no cause. The retellings move from "apparently disrupted" to "while passing beneath a UAP" to "caused" (`cf-wv22-failure-link`);
- **a satellite hypothesis checked against the sky, not settled:** sun and shadow geometry for the jet's position is computed (`ctx-astro-2022-04-22-kessel`), but the position of the Starlink train is not (`oq-wv22-starlink-position`).

> **Records are authoritative.** This is the readable companion to the records in `data/` (event snapshot: `data/events/2022/west-virginia-airliner-2022.yaml`, `evt-west-virginia-airliner-2022`). Where the two disagree, the records win. The event was a stub referenced by the July 2023 House hearing (`evt-house-oversight-uap-hearing-2023`). It keeps its ID (which still says "airliner") and that reference. Its title changed once the FAA record was read.

<!-- xenograph:counts evt-west-virginia-airliner-2022 -->
| Kind | Count | Breakdown |
|---|---|---|
| Reports | 1 | 0 Project Blue Book, 1 from other documents |
| Documents | 15 | 12 verified, 1 located, 1 sought, 1 secondary_only |
| People | 6 | 2 named (public role or publicly tied to the case), 1 groups, 3 pseudonymous individuals |
| Analyses | 8 | 6 different authors |
| Links | 0 |  |
| Context facts | 2 | astronomy 1, launches 1 |
| Conflicts | 6 | 3 open, 3 resolved_by_primary |
| Open questions | 6 |  |
| Timeline entries | 13 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## 1. Scope

The core is the single report from LXJ359 at 01:52 UTC on 22 April 2022 and what the FAA recorded about it. Also in scope: the other flights' sightings as the MOR mentions them, the Reddit post, the FOIA release and The Black Vault's article, the Metabunk Starlink thread, the same-evening Starlink sightings reported in Michigan and Ohio, Graves's two retellings and the AIAA paper. The ATC audio, the final CEDAR entry and any operator record are listed but not read.

## 2. Reports

| Report | When | Where | What | Main source |
|---|---|---|---|---|
| `rpt-2022-04-21-kessel-lxj359` | 21 Apr 2022, 21:52 EDT (22 Apr 01:52 UTC) (`cf-wv22-date`, `cf-wv22-local-time`) | FL450, 3 mi SW of the Kessel VOR (ESL), West Virginia | extremely bright light at about FL550 that turned into a string or line of lights; lights went off as the jet passed underneath, something still visible; double ARS and double autopilot failure while underneath; three other flights reported seeing it | `doc-faa-2022-05-09-foia-2022-06785-lxj359-mor` (pp. 1-2) |

There is one report. The other crews' sightings are known only from one line in the MOR, so they are kept inside it as a witness group (`group:wvairliner-2022-other-aircrews`) and do not get reports of their own.

## 3. People

The LXJ359 pilot is unnamed in every source (`anon:wvairliner-2022-lxj359-pilot`). The other crews are `group:wvairliner-2022-other-aircrews`. The anonymous Reddit poster (`anon:wvairliner-2022-reddit-poster`) and the Metabunk staff member who opened the Starlink thread (`anon:wvairliner-2022-metabunk-thread-starter`) are known only by forum handles, which are not repeated here. Named for their public work on the case: John Greenewald of The Black Vault (`person:john-greenewald`) and Ryan Graves (`person:ryan-graves`). The FAA employee who printed the MOR and the FAA officials who signed the FOIA letter are not named here.

## 4. Documents and how they were read

- **Read on the page image:** the FAA FOIA release (`doc-faa-2022-05-09-foia-2022-06785-lxj359-mor`). Both MOR pages were rendered and read, because the text layer garbles the form. The MOR alert screenshot (`doc-faa-2022-04-22-zdc-mor-alert-lxj359`) was read on the image too. It came from an anonymous poster, and its summary matches the FAA's own MOR word for word.
- **Read as clean text:** The Black Vault article (`doc-blackvault-2022-05-19-lxj359-kessel`, from the site's WordPress API), the Metabunk thread, the Michigan and Ohio Starlink stories, Spaceflight Now's launch report, Graves's Debrief article, Graves's written testimony (p. 4), the AIAA paper (both uploads) and the AirNav navaid page.
- **Known only by quotation:** the Reddit post and its update (`doc-reddit-2022-04-23-faa-memo-ufo-sighting`, `secondary_only`). Reddit refused automated access and the Wayback Machine rate-limited the request.
- **Located, not read:** the ATC recordings (`doc-faa-2022-lxj359-atc-audio`; YouTube uploads and a WAV, not downloaded under the job's no-audio rule).
- **Sought:** the final CEDAR MOR entry 150306662 (`doc-faa-2022-lxj359-cedar-mor-entry`).
- **Checked, nothing found:** Graves did not raise the case in the oral hearing (the hearing's captions were searched). No NTSB record or later FAA statement turned up in web searches. No Newspapers.com pages were supplied for this event.

Evidence copies are in `a local archive copy` (source list); records hold pointers only.

## 5. Analyses

| Analysis | Author, date | Reading | Responds to |
|---|---|---|---|
| `ana-faa-zdc-2022-04-mor-classification` | FAA Washington Center, Apr 2022 | significant occurrence, type "other"; equipment outage not marked as contributing; failures recorded "while underneath", no cause | |
| `ana-reddit-2022-04-23-avionics-disrupted` | anonymous Reddit poster, Apr 2022 (secondary_only) | passing beneath apparently disrupted the avionics; a reported silhouette may rule out Starlink | |
| `ana-metabunk-2022-05-19-starlink-train` | Metabunk thread starter, May 2022 | the Starlink 4-14 train; the lights went out as it entered the Earth's shadow | |
| `ana-graves-2022-12-31-uap-safety-incident` | Ryan Graves, Dec 2022 | an FAA alert shows UAP safety incidents reach commercial aviation | |
| `ana-graves-2023-07-26-wv-safety-of-flight` | Ryan Graves, Jul 2023 | the same alert shows UAP are a safety-of-flight concern | agrees with Graves's 2022 view |
| `ana-aiaa-uapioc-2025-04-electrical-failure-incident` | AIAA UAPIOC, 2025 | an "incident": a bright light passing overhead caused the failures | |
| `ana-xenograph-2026-wv22-graves-alert-is-lxj359` | Xenograph, Dec 2026 | Graves's "commercial aircraft" is LXJ359 of the MOR | |
| `ana-xenograph-2026-wv22-sky-check` | Xenograph, Dec 2026 | the sky and same-evening reports partly fit a satellite train; the height, the "something there" and the failures are not covered | partly agrees with the Metabunk thread |

None is ranked above another. The two Xenograph analyses record what complicates them.

## 6. Context

- `ctx-astro-2022-04-22-kessel`: at 01:52 UTC the Sun was 20.3° below the horizon at the jet, in the north-west. The Earth's shadow reached about 420 km straight up. Objects at 310 km were sunlit only toward the north-west, below about 42° elevation. Script: `context/sky_wvairliner2022.py`.
- `ctx-launches-2022-04-21-starlink-4-14`: 53 Starlink satellites were launched at 13:51 EDT that day, for release into an orbit of about 304 x 318 km.

## 7. Conflicts

| ID | About | Status |
|---|---|---|
| `cf-wv22-plane` | LXJ359, type E55 (FAA) vs a Flexjet Phenom business jet (Reddit) vs a "commercial aircraft" (Graves) vs an "airliner" (the stub title) | open |
| `cf-wv22-failure-link` | failures "while underneath", no cause (FAA) vs "apparently disrupted" (Reddit) vs "while passing beneath a UAP" (Graves) vs "caused" (AIAA) | open |
| `cf-wv22-date` | 22 April (UTC) vs 21 April (local; the MOR number) vs "April 2022" vs 9 May 2022 (AIAA's date for the MOR) | resolved by primary |
| `cf-wv22-local-time` | 8:52 pm EST (Reddit) vs 9:52 pm EDT (from 0152Z) | resolved by primary |
| `cf-wv22-release-recipient` | The Black Vault (FAA letter) vs the National Security Archive (AIAA) | resolved by primary |
| `cf-wv22-alert-recipients` | an MOR alert for ZDC vs "its operation managers" (Graves) | open |

## 8. Source register

### Verified

Official: `doc-faa-2022-05-09-foia-2022-06785-lxj359-mor`, `doc-faa-2022-04-22-zdc-mor-alert-lxj359` (content confirmed by the FOIA copy).

Statements and papers: `doc-debrief-2022-12-31-graves-science-not-stigma`, `doc-graves-2023-07-26-written-testimony`, `doc-aiaa-2025-04-uapioc-uap-reporting-aviation-safety`.

Press, forums and reference: `doc-blackvault-2022-05-19-lxj359-kessel`, `doc-metabunk-2022-05-19-blackvault-starlink-thread`, `doc-fox2detroit-2022-04-22-starlink-string`, `doc-wdiv-2022-04-21-starlink-metro-detroit`, `doc-wkkj-2022-04-23-ohio-starlink`, `doc-spaceflightnow-2022-04-21-starlink-4-14`, `doc-airnav-2026-esl-kessel-vor`.

### Quoted elsewhere (secondary_only)

`doc-reddit-2022-04-23-faa-memo-ufo-sighting`.

### Located, not read

`doc-faa-2022-lxj359-atc-audio`.

### Sought

`doc-faa-2022-lxj359-cedar-mor-entry`.

## 9. Timeline

The full timeline, with sources and their strength, is in the event record. In brief:

- **21 April 2022, 13:51 EDT:** Starlink 4-14 launches 53 satellites.
- **21 April, from about 21:30 EDT:** strings of lights are reported over Cleveland and Southeast Michigan and put down to Starlink.
- **21 April, 21:52 EDT (22 April 01:52 UTC):** the LXJ359 report; the other flights report seeing it.
- **22-26 April:** the MOR alert; the Reddit post (23rd); the FOIA request (25th); the draft MOR is printed (26th).
- **9 May:** the FAA releases the MOR and ATC audio to The Black Vault.
- **19-20 May:** The Black Vault's article and the Metabunk Starlink thread.
- **31 December 2022:** Graves's article in The Debrief.
- **26 July 2023:** Graves's written testimony for the House hearing.
- **2025:** the AIAA committee paper.
- **8 April 2026:** a Metabunk member links the ATC audio.

## 10. Claims ledger and drift

See `claims_ledger` and `narrative_drift` in the event record and the narrative's comparison table. The largest drifts:

- **The plane:** LXJ359, type E55, a business jet, becomes "a commercial aircraft" (Graves) and then "an airliner" (this archive's own stub title);
- **Cause:** "Also, while underneath" becomes "apparently disrupted", then "while passing beneath a UAP", then "caused";
- **What was seen:** a bright light that became a string of lights becomes "a UAP", and later "a bright light passing overhead";
- **The FAA's role:** a routine MOR and an automated alert become "FAA Confirmed UFO Sighting" (headline) and "an alert to its operation managers";
- **The release:** FOIA 2022-06785 to The Black Vault becomes a release "to the National Security Archive".

## 11. What this example adds to the design

- A stub whose title came from a retelling and was corrected from the primary record. The ID is kept, and the old title is recorded as a conflict candidate and in the drift table.
- An anonymous online poster's screenshot treated as verified for its content only, because the agency's own FOIA copy matches it word for word.
- A sky computation that tests what a hypothesis needs (where sunlight could reach) without placing the satellites, and an open question for the orbital step.
