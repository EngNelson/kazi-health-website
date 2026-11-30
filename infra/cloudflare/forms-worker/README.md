# Kazi Health forms API: Cloudflare Worker + Brevo

This API receives the website's four forms. It sends newsletter sign-ups to Brevo's double opt-in flow, and sends contact, early-access, and demo enquiries to the configured Kazi Health inbox through Brevo's transactional email API. The Brevo key stays in a Cloudflare Worker secret; it is never sent to the browser or stored in this repository.

## Data and safety controls

- Exact-origin CORS allowlist; JSON-only POST; 12 KB request ceiling; consent and field validation; bounded field lengths; honeypot; and a generic error response that never returns Brevo's response body.
- Cloudflare rate limits apply globally per edge location and per email address. Cloudflare describes these limits as approximate and locally scoped, so enable a Cloudflare WAF rate-limit rule for `/forms` as a second edge control.
- Newsletter data contains only the email address. Brevo sends the confirmation message and adds the contact to the selected list through its DOI endpoint. The site confirms subscription only after Brevo redirects the person back to `/?newsletter=confirmed`.
- Other form submissions are delivered to the private team mailbox as transactional email. No application database, analytics, or request-body logging is used here. Configure mailbox and Brevo transactional-log retention to match the published privacy notice.
- Forms are not for health details, emergencies, or crisis support. The public pages already direct urgent needs to the emergency finder.

## Set up Brevo once

1. Create/verify a sender address on a domain Kazi Health controls. Authenticate that sending domain in Brevo with its requested DNS records (SPF/DKIM; publish a suitable DMARC policy).
2. Create a dedicated newsletter contact list and a Double Opt-In email template. The confirmation template must include Brevo's `{{ params.DOIurl }}` link. Use a clear sender identity, purpose, and unsubscribe method in the resulting newsletter campaigns.
3. Record that list ID and DOI template ID. Create a Brevo API key with only the API access needed for contacts and transactional email, and save it as a Cloudflare Worker secret.
4. Check Brevo's current account data-region, DPA/subprocessors, transactional-message retention, and any tracking options before launch. The processing location must reflect the account and service actually selected; do not assume it from the vendor's headquarters.

## Configure and deploy

Install Node.js 22 or newer and authenticate Wrangler with the Cloudflare account. The production configuration attaches this Worker to the custom domain `api.kazihealthtechnologies.com`, so the Cloudflare account must contain an active `kazihealthtechnologies.com` zone. Cloudflare creates the API hostname and certificate during deployment. Before deploying, confirm the two rate-limit namespace IDs in `wrangler.toml` are unique within the Cloudflare account. Edit the non-secret variables in `wrangler.toml` with the verified sender, recipient, and Brevo list/template IDs. The allowed browser origins include both the apex and `www` website origins; add the exact `pages.dev` origin too if the public website is hosted there instead of on the custom domain.

From this directory:

```powershell
npx wrangler@4 secret put BREVO_API_KEY
npx wrangler@4 deploy
```

The deployment identity needs permission to edit this Worker and configure Worker routes for `kazihealthtechnologies.com`. Keep the API token in a password manager or CI secret store; never add it to `.env`, source control, or a command argument. `wrangler secret put` prompts for the key without putting its value in shell history.

Check the API health endpoint:

```powershell
Invoke-RestMethod https://api.kazihealthtechnologies.com/health
```

It reports whether required configuration exists, but never returns secret values. Then configure the static-site build/deploy environment with:

```text
FORM_ENDPOINT=https://api.kazihealthtechnologies.com/forms
FORM_PROCESSOR_NAME=Brevo
FORM_PROCESSING_LOCATION=<verify for your Brevo account and selected services>
FORM_RETENTION_PERIOD=<set and implement the company's actual retention periods>
```

The Python build intentionally refuses an endpoint without the privacy disclosure values. Also configure Brevo's list/template IDs, sender, and recipient in the Worker variables in `wrangler.toml`; use Cloudflare's dashboard or Wrangler vars command to update production values, and keep the API key as a secret. Worker vars are configuration, not secrets.

Add the same four `FORM_*` values to Jenkins global/job environment for every build target. After the API is deployed, rebuild and deploy the static site so its form endpoint and privacy disclosure are generated together. Do not enable the site endpoint until the sender, DOI template, destination inbox, retention policy, and account region have been verified.

## Local website preview on Windows

Build and preview the site with Python from the repository root:

```powershell
.\run-local.ps1
```

The no-endpoint preview deliberately keeps the email-app fallback. To exercise a real local form delivery, install Node.js, copy `.dev.vars.example` to `.dev.vars`, replace the example values with a Brevo development key, verified sender, test list and DOI template, then run this from the Worker directory:

```powershell
Copy-Item .dev.vars.example .dev.vars
npx wrangler@4 dev --port 8787
```

For a local-only build, stop the static preview, set `$env:KAZI_ENV='dev'`, `$env:FORM_ENDPOINT='http://127.0.0.1:8787/forms'`, `$env:FORM_PROCESSOR_NAME='Brevo'`, and set `$env:FORM_PROCESSING_LOCATION` and `$env:FORM_RETENTION_PERIOD` to accurate values. Then run `& ..\..\..\run-local.ps1 -Build -Port 9090` from the Worker directory. The build permits HTTP only for loopback URLs in `KAZI_ENV=dev`; production and staging still require HTTPS. Use a separate Brevo test list and a verified test sender. Do not use real subscriber lists for local testing. The static site can always be previewed with Python without Node; Node/Wrangler is needed only for the API. `.dev.vars.example` allows the exact local origins `http://localhost:9090` and `http://127.0.0.1:9090` to match this launcher.

## Private blog editor

The site build includes `/admin/`, a bilingual editor for company blog posts. The editor stores drafts on private `kazi-blog/<slug>` branches. **Request publication** opens a pull request instead of writing directly to the production branch. A reviewer merges the pull request to publish; the Pages Git integration then rebuilds the site. The Python build turns each published JSON file under `content/blog/` into both language pages, blog cards, and article metadata. Draft files are never copied into the public site. The editor supports plain paragraphs, `##` section headings, `- ` bullet lists, and `[source](https://example.com)` links; it escapes HTML instead of accepting arbitrary markup. Do not put patient details, health records, or other confidential information in blog posts.

Authors sign in with Auth0 Universal Login, so they can use Google, Facebook, LinkedIn, or any other social connection enabled for the Auth0 application; they do not need GitHub accounts. Create an Auth0 **Regular Web Application**, add `https://api.kazihealthtechnologies.com/cms/callback` to its Allowed Callback URLs, and add `https://kazihealthtechnologies.com` and `https://www.kazihealthtechnologies.com` to Allowed Web Origins. Enable the desired social connections for this application in Auth0. The editor offers direct Google, Facebook, and LinkedIn buttons plus a general button for the Auth0-hosted provider chooser. The worker requires the provider to return a verified email address.

Create a GitHub App for private publishing, with repository **Contents: Read and write** and **Pull requests: Read and write** permissions. Install it only on the private website repository and record the App ID, installation ID, and private key. User authorization and a GitHub callback are not required: the Worker uses the App installation token only on the server. It requests a short-lived token limited to `CMS_REPO_NAME` and the required permissions. Add only approved author email addresses, comma-separated, to `CMS_ALLOWED_EMAILS`.

Configure these non-secret values in `wrangler.toml`: `CMS_AUTH0_DOMAIN` (tenant domain only, without `https://`), `CMS_AUTH0_CLIENT_ID`, `CMS_REPO_OWNER`, `CMS_REPO_NAME`, `CMS_BRANCH`, `CMS_DRAFT_BRANCH_PREFIX`, `CMS_GITHUB_APP_ID`, `CMS_GITHUB_INSTALLATION_ID`, `CMS_ALLOWED_EMAILS`, `CMS_ADMIN_URL`, and `CMS_CALLBACK_URL`. Use the exact website origins in `ALLOWED_ORIGINS`.

Store the Auth0 client secret, GitHub App private key, and a random 32-byte cookie-encryption key as Worker secrets:

```powershell
npx wrangler@4 secret put CMS_AUTH0_CLIENT_SECRET
npx wrangler@4 secret put CMS_GITHUB_APP_PRIVATE_KEY
npx wrangler@4 secret put CMS_COOKIE_SECRET
```

Generate a cookie secret locally (for example, `node -e "console.log(require('crypto').randomBytes(32).toString('hex'))"`) and paste it only into Wrangler's secret prompt. Never put secrets in `wrangler.toml`, source control, or chat. Then deploy the Worker. The editor encrypts the author session in a Secure, HttpOnly cookie. The six-hour session is tied to an allowlisted, verified email address. Keep the repository's protected production branch and review rules enabled; the editor opens a pull request and does not bypass those rules.

For Cloudflare Pages Git integration, set the build command to `python build/build.py` and the output directory to `dist`. Set `SITE_URL=https://kazihealthtechnologies.com` and `CMS_API_ENDPOINT=https://api.kazihealthtechnologies.com/cms` in the production Pages build variables. The CMS API origin is added to the generated Content Security Policy from `CMS_API_ENDPOINT`. Confirm Pages is connected to the same repository and production branch. Merging an approved blog pull request triggers the production build. Draft branch builds, if enabled, do not include draft content in `dist`.
