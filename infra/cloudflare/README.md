# Hosting: Cloudflare Pages

Why Cloudflare Pages for this site: the site is generated as static files, and Pages supports GitHub-connected builds, HTTPS, custom domains, `_headers`, and `_redirects`. Use Git integration for production so publishing a blog post from the editor commits it to the private GitHub repository and starts a site rebuild. The Jenkins direct-upload pipeline documented separately is an alternative deployment route; do not point both deployment systems at the same production project.

If you later move to server-side rendering, Cloudflare's current direction for full-stack apps is Workers with static assets; the same Jenkins pipeline can deploy to either.

## One-time setup

1. Create a Cloudflare account and add both domains: `kazihealthtechnologies.com` and `kazihealth.org`.
2. Create the production Pages project using **Connect to Git** and select the private website repository. Set:
   - Production branch: `main`
   - Root directory: `/`
   - Build command: `python build/build.py`
   - Build output directory: `dist`
   - Environment: `KAZI_ENV=production`, `SITE_URL=https://kazihealthtechnologies.com`, plus the configured `CMS_API_ENDPOINT` and form build values when their services are ready.
3. If separate `kazi-health-staging` and `kazi-health-dev` projects are needed, connect them to the staging and dev branches with `KAZI_ENV=staging` and `KAZI_ENV=dev` respectively. Keep `CMS_API_ENDPOINT` unset on those builds unless their exact origins are intentionally authorized.
4. Add custom domains:

| Project | Custom domains |
| --- | --- |
| kazi-health-prod | `kazihealthtechnologies.com`, `www.kazihealthtechnologies.com` |
| kazi-health-staging | `staging.kazihealthtechnologies.com` |
| kazi-health-dev | `dev.kazihealthtechnologies.com` |

5. Put `dev` and `staging` behind **Cloudflare Access** (allow only the team's email addresses). They also send `noindex` and a blocking `robots.txt`.
6. Redirect rules (Rules > Redirect Rules):
   - `www.kazihealthtechnologies.com/*` to `https://kazihealthtechnologies.com/${1}` (301)
   - `kazihealth.org/*` and `www.kazihealth.org/*` to `https://kazihealthtechnologies.com/${1}` (301)
7. Create an API token (My Profile > API Tokens) with **Account > Cloudflare Pages > Edit** only if using Jenkins. Save the token and your Account ID in Jenkins (see `infra/jenkins/README.md`).
8. Turn on: Always Use HTTPS, HSTS, DNSSEC, Bot Fight Mode, and a rate-limit rule for `/forms` once the forms API is deployed.

## Website forms and newsletter

The selected provider is Brevo, reached only through the Cloudflare Worker in [`forms-worker/README.md`](forms-worker/README.md). The newsletter uses Brevo double opt-in; contact, early-access, and demo requests are delivered as transactional email. The API key is a Worker secret. The source site does not enable hosted form submission until `FORM_ENDPOINT` and the matching privacy disclosure variables are present at build time.

Configure and verify a Brevo account, sender domain, newsletter list, DOI template, recipient mailbox, data location, and retention policy before setting the site variables. Deploy the Worker and verify `/health` first. Then add `FORM_ENDPOINT`, `FORM_PROCESSOR_NAME`, `FORM_PROCESSING_LOCATION`, and `FORM_RETENTION_PERIOD` to Jenkins' environment for every site build. The API endpoint and the privacy disclosure must ship together. Keep the website endpoint unset until these steps are complete; visitors then retain the existing email-app fallback.

## Email on kazihealth.org (contact@kazihealth.org)

Cloudflare Pages does not host email. Options: Google Workspace or Microsoft 365 for a real mailbox, or Cloudflare Email Routing to forward `contact@kazihealth.org` to a team inbox (free, receive only). Whichever you use, add SPF, DKIM and DMARC records on **both** domains. Start DMARC at `p=none`, read the reports for two weeks, then move to `quarantine` and `reject`. For a domain that sends no mail, publish `v=spf1 -all` and a null MX.

## Rollback

Pages keeps every deployment. In Cloudflare: Workers & Pages > project > Deployments > pick an older one > Rollback. Or re-run the Jenkins job on an earlier commit.
