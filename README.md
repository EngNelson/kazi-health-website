# Kazi Health website

A bilingual (English and French), static website built with Python's standard library. It has no tracking or third-party scripts. The same source and commands work on Ubuntu and Windows.

## Requirements

- Python 3.10 or newer to rebuild the site from source
- Node.js to use the Windows local preview launcher
- Optional: Playwright and Chromium for browser checks (`python -m pip install playwright` and `python -m playwright install chromium`)

Node.js is not needed to build the site. You can serve `dist` with any static web server; the included Windows launcher uses Node.js.

## Build and check

Run these commands from this directory (`kazi-health`).

### Ubuntu

```sh
python3 --version
python3 build/build.py
python3 ci/check_site.py dist
python3 ci/browser_checks.py dist  # optional; requires Playwright and Chromium
```

If Python is missing on Ubuntu, install it with `sudo apt update && sudo apt install python3 python3-venv python3-pip`.

### Windows PowerShell

```powershell
py -3 --version
py -3 build/build.py
py -3 ci/check_site.py dist
py -3 ci/browser_checks.py dist  # optional; requires Playwright and Chromium
```

Install Python from [python.org](https://www.python.org/downloads/windows/) and enable **Add Python to PATH**. The `py -3` launcher works even when the `python` command is unavailable.

## Preview locally

For the complete site behavior, serve `dist` over HTTP. Browsers limit service workers and some storage behavior for `file://` pages, so use the local launcher instead of double-clicking the root file.

Ubuntu:

```sh
python3 -m http.server 8000 --directory dist
```

Windows PowerShell (serves the included `dist` copy; Python is not needed unless you pass `-Build`):

```powershell
powershell -ExecutionPolicy Bypass -File run-local.ps1
```

Then open <http://localhost:9090>. Stop the server with Ctrl+C. Add `-Port 8000` to choose a port, or `-Build` to rebuild from source before serving (requires Python 3).

## Build configuration

Environment variables: `KAZI_ENV` (`production`, `staging`, or `dev`), `SITE_URL`, `CONTACT_EMAIL` (defaults to `contact@kazihealth.org` and must be set to the monitored company mailbox before launch), `FORM_ENDPOINT`, `FORM_PROCESSOR_NAME`, `FORM_PROCESSING_LOCATION`, `FORM_RETENTION_PERIOD`, `AUTH_URL`, `BUILD_VERSION`, and `GIT_SHA`. Non-production builds include `noindex` and a blocking `robots.txt`.

The bilingual Careers page lists no openings until the company publishes them; it does not imply that a position is available.

The emergency finder currently imports its broad number list from the public, crowd-sourced Wikipedia reference list. The displayed date is when that list was read; it does not mean every number was verified. Some crisis-line entries are separately marked Confirmed and link to their checking source. The finder links to the ITU-T E.129 national important-numbers database as an additional cross-reference; ITU reporting is not a substitute for checking each country's current official emergency-service source. Before publishing or relying on any number, verify it with the local emergency service or government, preserve the supporting source and review date, and route corrections to the contact team. The static checker warns when the dataset read date is more than 90 days old; a warning is a release prompt, not evidence that a number has been verified.

Generate a country-by-country review queue with `python3 ci/emergency_audit.py` on Ubuntu or `py -3 ci/emergency_audit.py` on Windows. It writes `reports/emergency-number-review.csv`; emergency-service entries are marked as needing local verification, and the source and review-date columns are provided for maintainers to fill as each country is checked. Crisis entries marked source-checked are listed separately. Do not change an entry to confirmed until its cited primary source and date have been reviewed.

Brevo is the chosen provider for hosted forms. The Cloudflare Worker at `infra/cloudflare/forms-worker/` protects the Brevo API key, validates form input, applies rate limits, uses Brevo double opt-in for newsletter sign-ups, and sends other requests to the team inbox. Follow its README to configure the Brevo account and deploy the API. The website does not enable the endpoint by default. Set `FORM_ENDPOINT` to the deployed HTTPS API and also set `FORM_PROCESSOR_NAME`, `FORM_PROCESSING_LOCATION`, and `FORM_RETENTION_PERIOD`; the build discloses these values on the privacy page and refuses incomplete configuration. Verify the account's region, mailbox retention, sender domain, DOI template, and unsubscribe flow before enabling hosted forms. If the endpoint is unset, forms use the existing email-app fallback.

Footer social icons are generated only for official HTTPS profile URLs supplied at build time. Set any of these optional variables to the company's real profile URL: `SOCIAL_FACEBOOK_URL`, `SOCIAL_X_URL`, `SOCIAL_LINKEDIN_URL`, `SOCIAL_INSTAGRAM_URL`, `SOCIAL_YOUTUBE_URL`, and `SOCIAL_TIKTOK_URL`. Each URL is checked against its platform domain and must include a profile path; the social section stays hidden when no valid profiles are configured. In Jenkins, add the URLs as global or job environment variables so they are present for both the build and deploy stages. No third-party icon library is loaded.

Before launch, confirm that `CONTACT_EMAIL` reaches a monitored company mailbox; configure and test the hosted form Worker and its privacy disclosures; supply only official social profile URLs; and have counsel review the English and French legal-page drafts. The emergency finder labels its broad reference data as unverified unless an entry has a cited primary source review. A current review date does not mean every number has been verified.

Images are original vector artwork named `<type>-<subject>-<width>x<height>.<ext>`; see `build/images.py`.

## Deployment

- Hosting: `infra/cloudflare/README.md`
- Jenkins deployments: `infra/jenkins/README.md`
- Private blog editor setup: `infra/cloudflare/forms-worker/README.md` (section **Private blog editor**)

The bilingual blog editor is served at `/admin/` after building the site. Bloggers sign in with Google, Facebook, LinkedIn, or another provider enabled in Auth0; no GitHub account is needed. The Auth0 and GitHub App/Worker setup is documented in `infra/cloudflare/forms-worker/README.md`. Draft posts are kept outside `dist`; requesting publication opens a review pull request, and approved posts are generated into the site from `content/blog/*.json` when `python build/build.py` runs. The editor supports paragraphs, headings, bullet lists, and HTTPS links. The source can be previewed locally, but social sign-in and publishing require the deployed HTTPS Worker and configured Auth0/GitHub App credentials.
