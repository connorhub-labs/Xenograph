# How the website is built and published

The public website is **https://xenograph.org**. It is a static site generated from the records; nothing on it is
edited by hand, and the records win if a page and the records disagree.

## Build and check locally

```
pip install -r site/requirements.txt
python site/build_site.py        # writes build/site/ (gitignored)
python site/check_site.py        # builds into a temp folder and checks it; must report 0 problems
```

`site/build_site.py` options: `--out`, `--base-url`, `--repo-url`, `--release`, `--data`. The base URL defaults to
`https://xenograph.org` (or `$XENOGRAPH_BASE_URL` when set) and is used only for absolute URLs: canonical links,
Open Graph tags, JSON-LD, `sitemap.xml`, `robots.txt` and `llms.txt`. Every link inside the site is root-relative
(`/records/...`), so the same build works on any host. `check_site.py` takes the same `--base-url` and fails if a
page's canonical link or `og:url` is not on the base URL, or if an in-page link hard-codes it.

On Windows, `check_site.py` reports one problem, `missing stubs/index.html`; it is a Windows path issue that does not
occur on Linux (where the deploy runs).

## Deploy

`.github/workflows/pages.yml` runs on every push to `main` (releases land there) and on manual dispatch (Actions >
pages > Run workflow). It installs `site/requirements.txt`, builds the site with `--base-url https://xenograph.org`,
runs `check_site.py` (a failure stops the deploy, and the live site stays as it was), writes `CNAME` containing
`xenograph.org` into the build, uploads it with `actions/upload-pages-artifact` and deploys it with
`actions/deploy-pages`. Deployments are serialized by the `pages` concurrency group.

The private preview on the archive host (https://xenograph.org) is a separate copy and keeps working: build it
with `--base-url https://xenograph.org` if its canonical links should point at itself, or leave the default
so search engines treat xenograph.org as the original.

## One-time repository setting

In the GitHub repository: **Settings > Pages**

1. **Build and deployment > Source: GitHub Actions.**
2. **Custom domain: `xenograph.org`**, then Save. GitHub checks the DNS records below.
3. When the certificate has been issued (the page says so; it can take up to about an hour after DNS resolves),
   tick **Enforce HTTPS**.

Optionally verify the domain for the organization (organization Settings > Pages > Add a domain), which stops anyone
else's Pages site from claiming it; GitHub gives a `TXT` record to add.

## DNS (Cloudflare)

The domain is registered at Cloudflare Registrar and its DNS is on Cloudflare. Records for the apex and `www`:

| Type | Name | Content | Proxy |
|---|---|---|---|
| A | `@` (xenograph.org) | 185.199.108.153 | DNS only |
| A | `@` | 185.199.109.153 | DNS only |
| A | `@` | 185.199.110.153 | DNS only |
| A | `@` | 185.199.111.153 | DNS only |
| AAAA | `@` | 2606:50c0:8000::153 | DNS only |
| AAAA | `@` | 2606:50c0:8001::153 | DNS only |
| AAAA | `@` | 2606:50c0:8002::153 | DNS only |
| AAAA | `@` | 2606:50c0:8003::153 | DNS only |
| CNAME | `www` | connorhub-labs.github.io | DNS only |

These are GitHub Pages' published addresses
([GitHub docs: managing a custom domain](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site));
check them there before adding. GitHub redirects `www.xenograph.org` to `xenograph.org` once both resolve.

Keep the records **DNS only** (grey cloud) while GitHub issues the certificate: with the Cloudflare proxy on, GitHub
cannot see its own addresses and the certificate request fails. Once **Enforce HTTPS** is on, the proxy may be turned
on if wanted; in that case set Cloudflare SSL/TLS to **Full (strict)** (Flexible causes a redirect loop). Leaving it
off is simplest. Delete any parking or default records Cloudflare created for the apex or `www` first.

## Checking after a deploy

- The Actions run for `pages` is green and its deploy step links the site.
- https://xenograph.org/ loads with a valid certificate; http:// and www. redirect to it.
- https://xenograph.org/llms.txt and /sitemap.xml list `https://xenograph.org/...` URLs.
