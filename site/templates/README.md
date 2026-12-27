# Restyling the site: a guide

A redesign means editing **settings, templates and the stylesheet**, never Python. Python (`site/build_site.py`,
`site/browse.py`, `site/site_seo.py`) reads the records, works out what each page says and hands a template plain data.
The only HTML Python still produces is converting a Markdown write-up to HTML (`Site.md`), and the favicon file.
JSON-LD, JSON, CSV, XML and text files are data, not pages.

## Which file holds what

| You want to change | Edit |
|---|---|
| site name, URLs, navigation, footer text and links, home page sections and order, list sizes, month names | `site/site_config.yaml` |
| colours, fonts, corner radius | `:root` at the top of `site/site.css` (`--teal`, `--ground`, `--f-head`, `--r` ...) |
| spacing, font sizes, line heights, text widths | the design tokens in the same `:root` (`--space-*`, `--fs-*`, `--lh-*`, `--max-*`) |
| how one kind of block looks | the rule for its class in `site/site.css` |
| what a page contains, the order of its sections, which elements wrap what | the page's template (table below) |
| something on every page (`<head>`, header, footer, cite panel) | `base.html`, `partials/header.html`, `partials/footer.html`, `partials/cite_panel.html` |
| a small piece used in many places (badge, record link, card) | its macro in `macros/` |
| the logo | `site/logo.svg` (one shared file, copied to `/assets/logo.svg` and shown with an `<img>`; the share image is drawn separately by `site/make_og_image.py`) |
| the dot between items in a line | `formats.separator` in `site_config.yaml`; markup in `partials/dot.html` |

Class names are the contract between templates and CSS: keep them when you move markup around.

### Settings: `site/site_config.yaml`

Loaded once and given to every template as `site` (`{{ site.name }}`, `{% for item in site.nav %}`). The comments in the
file say what each key does. Highlights:

- `name`, `urls.*`, `og_image`: wordmark, page titles, canonical and share-image settings, links to the repository,
  dataset, licence. `urls.base` and `urls.repository` are the defaults of `--base-url` and `--repo-url`.
- `nav`: the header menu, in order (`label`, `href`, `current`: the path prefixes that mark it as the current section).
  `site/check_site.py` reads the same list, so a changed menu stays checked.
- `footer.about` (paragraphs: plain text and `{text, href}` links) and `footer.columns` (heading and links). In an `href`,
  `{repository}`, `{dataset}`, `{data_license}`, `{license}`, `{agents}` and `{release}` are filled in.
- `home.sections`: the home page is a list of partials `partials/home_<name>.html`. Reorder or delete names to rearrange
  the page; add a file `partials/home_<name>.html` and list it to add a section. `home.hero` holds the headline texts
  (they are written as HTML, so `&` must be `&amp;`), `home.suggestions` the "Try ..." links, `home.recent_count` the
  length of "New and revised".
- `limits`: when a case list turns into compact rows (`card_cap`), how long a list gets before "and N more" (`list_cap`,
  `cited_cap`), rows per page of a long table (`browse_rows`), URLs per sitemap file.
- `formats.months`: month abbreviations in every date (`24 Apr 1964`); `formats.separator`: the middle dot.

Not in the file, because they are wording rather than choices: the words readers see for record types, availability and
verdicts (the tables near the top of `build_site.py`), and the text drawn into the share image (`site/make_og_image.py`).

### Design tokens in `site/site.css`

Every spacing, font-size, line-height and max-width the rules use is a variable in `:root`:

- `--space-2` ... `--space-56`: the scale used by `padding`, `margin` and `gap`. `--space-12` is 12px; changing it
  changes every 12px gap, which is the point.
- `--fs-12` ... `--fs-30`: font sizes, named by their pixel size at the browser's default text size and written in
  `rem` so a reader's own text-size setting enlarges them (`--fs-14_5` is 14.5px, `.90625rem`). `--lh-100` ... `--lh-170`: line heights (`--lh-160` is 1.6).
- `--max-1180` is the page column; `--max-760` the text measure of prose; the others are narrower panels.
- `--bp-*` list the breakpoints. A CSS `@media` rule cannot read a variable, so to move a breakpoint, change the number in
  `:root` (for your notes) and in the `@media (max-width: ...)` lines.

To make the whole site airier, scale the `--space-*` values; to make text larger, scale `--fs-*`.

## Where each page's layout lives

| Page | Template |
|---|---|
| every page | `base.html` (`<head>`, meta, JSON-LD, shell), `partials/header.html`, `partials/footer.html`, `partials/cite_panel.html`, `partials/search_tags.html` |
| home | `pages/home.html` (loops over `site.home.sections`) and `partials/home_*.html` |
| case (event) page, its narrative, short entries, hearings and briefings | `pages/event.html`, `event_narrative.html`, `stub.html`; sections in `partials/event_*.html`, `macros/event.html`; the "In short" box `partials/event_in_short.html` (data: `Site.event_glance`); a narrative's body, footnotes and source list `partials/narrative_body.html` (data: `Site.narrative_ctx`, `site/narrative.py`) |
| case lists: `/events/`, decades, categories, kinds, `/stubs/`, `/proceedings/`, `/government/` | `pages/events.html`, `hub_browse.html`, `categories.html`, `kinds.html`, `stubs.html`, `proceedings.html`, `government.html`; cards in `macros/cards.html` |
| file collections | `pages/collections.html`, `collection.html`, `collection_narrative.html`; `macros/collection.html` |
| topics and claims | `pages/topics.html`, `topic.html`, `claims.html`, `claim.html`; `macros/claim.html` |
| records (document, report, person, analysis ...), index, Books and media, write-ups | `pages/record.html`, `records.html`, `media.html`, `source_writeup.html`; `macros/record.html`, `partials/record_*.html` |
| years, countries, Project Blue Book, a Blue Book case | `pages/years.html`, `year.html`, `countries.html`, `country.html`, `bluebook*.html`; `macros/browse.html`, `partials/browse_*.html` |
| search, about (method), about the archive, data, API, 404 | `pages/search.html`, `about.html`, `about_archive.html`, `data.html`, `api.html`, `404.html` |

Page-type templates start with `{% extends "base.html" %}` and fill `{% block body %}`; `base.html` also has the blocks
`meta`, `head`, `content` and `scripts`. Shared pieces: `macros/ui.html` (search box, breadcrumbs, badges, record links).

## How the pieces fit

- `Site.page(path, title, desc, body, template="pages/x.html", page_ctx={...})` writes a page; `template` is required.
  The template gets `page_ctx` plus the basics (`title`, `description`, `url`, `release`, `nav`, `search`, `hub`, ...).
- In a template, `site` is the settings file; `py` is the Python `Site` object for helpers: `py.rec_link(id)`,
  `py.rec_url(id)`, `py.doc_badge(id)`. Filters: `clip`, `plural`, `human_date`, `expand` (fills `{repository}` etc. in a
  setting). Globals: `DOT`, `SEP`.
- Data attributes for the search index are template markup: `{% if search %} data-pagefind-ignore{% endif %}` on button
  rows, `{% if hub %} data-pagefind-weight="10"{% endif %}` on a hub page's `<h1>`.
- **Autoescape is on.** Record text is escaped for you; only HTML a template or macro built (an `Html` value from
  `site/templating.py`, or a variable piped through `|safe`) is written as is. Never pass pre-escaped text.
- Undefined variables are an error (`StrictUndefined`), so a typo fails the build instead of printing nothing. For optional
  keys of a record use `rec.get("key")`.
- Whitespace between inline elements shows on the page (`</a> <span>` is a space). Keep it when you reformat.
- Page size matters (GitHub Pages allows 1 GB per site, and there are 60,000 record pages): markup on every page costs
  about 60 MB per kilobyte. `Site.page()` drops whitespace between block-level tags (`trim_whitespace`), never inside
  `pre`, `textarea`, `script`, `style` or running text. Keep the space in `<dt>X</dt> <dd>` in pages that are indexed
  for search: Pagefind runs a `dt` and its `dd` together without it. `check_site.py` prints the size and warns past
  850 MB or a 16 KB average record page.

## Worked examples

**New accent colour.** `site/site.css`: change `--teal: #0E6B60;` (and `--teal-h`, `--teal-tint`, `--teal-ink`).

**Add a menu item or reorder the menu.** `site/site_config.yaml`, `nav:`. Add `- {label: Media, href: /media/, current: [/media/]}`.

**Change the footer text or links.** `site/site_config.yaml`, `footer:`. No template edit.

**Hide or move a home page section.** `site/site_config.yaml`, `home.sections`: remove `topics` or put `recent` before `popular`.

**Change a repeated piece.** `macros/cards.html`, the `event_card` macro: every list of cases changes at once.

**Add a new page type end to end.** Say a page `/glossary/` listing terms.

1. *Data (Python, once).* In `site/build_site.py` add a method that collects what the page needs and calls the page writer, and
   call it where the other builders are called (`Site.build`). It passes plain values only:

       def build_glossary(self):
           terms = [{"term": t["term"], "text": t["text"]} for t in self.glossary]
           self.page("/glossary/", "Glossary", "Terms used in the archive.", "",
                     crumbs=[("Home", "/"), ("Glossary", None)], sidebar=self.ai_box(),
                     template="pages/glossary.html", page_ctx={"terms": terms})

2. *Template.* `site/templates/pages/glossary.html`:

       {% extends "base.html" %}
       {% block body %}
       <p class="eyebrow">Glossary</p><h1{% if hub %} data-pagefind-weight="10"{% endif %}>Glossary</h1>
       <dl class="facts">{% for t in terms %}<div><dt>{{ t.term }}</dt><dd>{{ t.text }}</dd></div>{% endfor %}</dl>
       {% endblock %}

3. *Navigation.* Add `- {label: Glossary, href: /glossary/, current: [/glossary/]}` to `nav` in `site_config.yaml` (and a link in
   `footer.columns` if wanted). Add the path to the sitemap list if the page should be indexed (`self.pages` does this for
   every page written with `page()`).
4. *Style.* Any new class goes in `site/site.css`, using the `--space-*` and `--fs-*` tokens.
5. *Check.* Run the subset check below, then `python site/check_site.py`.

## Checking a change

Build and check the site:

    pip install -r site/requirements.txt
    python site/build_site.py --out build/site --no-search     # add no flag for the full build with the search index
    python site/check_site.py --checked-build build/site       # links, titles, banned words, privacy, navigation, SEO files

**Quick check (about 10 seconds): a small data copy that holds every page type.** Build it with the old and the new code
into two folders and compare:

    python site/make_subset.py /tmp/subset                                             # once
    python site/build_site.py --out /tmp/sub-old --data /tmp/subset/data --no-search   # from a checkout of the old code
    python site/build_site.py --out /tmp/sub-new --data /tmp/subset/data --no-search   # from your checkout
    python site/compare_builds.py /tmp/sub-old /tmp/sub-new --show 3

`site/make_subset.py` copies `data/` with a sample of every record type (a few events of each category, stubs, proceedings,
collections, claims and topics, and about 300 reports including Blue Book ones). `site/compare_builds.py` walks both folders, compares
every file, and for HTML ignores whitespace and equal entity spellings (`&#34;` and `&quot;`); it lists files that differ with
the first point of difference. A restyle changes CSS and some markup on purpose, so read the list; a refactor must show none.

**Full comparison against `main`.** Build `origin/main` and your branch with `--no-search` into two folders (about 2 to 3
minutes each on an SSD), then run the same comparison. Expect only the files you meant to change. Finish with a full build
*with* search and `python site/check_site.py --checked-build <folder>` (0 problems), because the search index is only built then.
