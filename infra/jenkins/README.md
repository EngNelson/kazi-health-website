# Jenkins: deployments for dev, staging and production

The pipeline is `Jenkinsfile` at the repository root (Multibranch Pipeline).

| Branch | What Jenkins does | Where it deploys |
| --- | --- | --- |
| any `feature/*`, pull request | build, static checks, browser checks | nowhere |
| `dev` | build, checks, deploy, smoke test | dev.kazihealthtechnologies.com |
| `main` | build, checks, deploy to staging, smoke test, **wait for approval**, rebuild for production, deploy, smoke test | staging, then kazihealthtechnologies.com |

Production is approved by a person in the `release-managers` group (change `submitter` in the Jenkinsfile to match your Jenkins roles). The approval prompt expires after 24 hours.

## Jenkins requirements

- Jenkins LTS 2.4xx or newer, with plugins: Pipeline, Pipeline: Multibranch, Docker Pipeline, Git, GitHub Branch Source (or the one for your Git host), Credentials Binding, Timestamper, Mailer, Role-based Authorization Strategy.
- A build agent with Docker. The pipeline runs each stage in a container (Playwright image, Node image, Python image), so nothing else is installed on the agent.
- Controller with **0 executors**: builds run on agents only.

## Credentials (Manage Jenkins > Credentials, type "Secret text")

| ID | Value |
| --- | --- |
| `cloudflare-api-token` | Cloudflare token with Pages: Edit |
| `cloudflare-account-id` | Cloudflare account ID |
| `cloudflare-worker-api-token` | Optional if you later automate Worker deployment in Jenkins; the current Jenkinsfile does not consume it. If used, grant access only to edit `kazi-health-forms` and configure its `api.kazihealthtechnologies.com` route. |

Create the Worker secret and configure it using the steps in [`infra/cloudflare/forms-worker/README.md`](../cloudflare/forms-worker/README.md). Do not reuse the Pages-only token. Keep Brevo and Cloudflare credentials in their respective secret stores.

Optional environment variables: `NOTIFY_EMAIL` (Jenkins build alerts; defaults to `contact@kazihealth.org`), `CONTACT_EMAIL` (the website's public contact address; set it to the monitored company mailbox before launch), `FORM_ENDPOINT` (where forms post once the API exists), and `AUTH_URL` (the MindCare Connect sign-in address). To enable footer social icons, set one or more of `SOCIAL_FACEBOOK_URL`, `SOCIAL_X_URL`, `SOCIAL_LINKEDIN_URL`, `SOCIAL_INSTAGRAM_URL`, `SOCIAL_YOUTUBE_URL`, and `SOCIAL_TIKTOK_URL` to the company's official HTTPS profile URLs in Jenkins global or job properties. The build only accepts HTTPS URLs on the matching platform domain with a profile path and omits profiles that are unset or invalid.

For live forms, set all four `FORM_*` build values documented in `infra/cloudflare/forms-worker/README.md` in Jenkins. Confirm the actual Brevo region and retention behavior first; the build blocks incomplete privacy disclosure. Use a separate, locked-down Brevo test list for staging and development. Leave `FORM_ENDPOINT` unset until the Worker is deployed and its `/health` endpoint reports `configured: true`.

## Create the job

1. New Item > Multibranch Pipeline > name `kazi-health-website`.
2. Branch Sources: add the Git repository. Behaviours: discover branches and pull requests.
3. Build configuration: by Jenkinsfile, path `Jenkinsfile`.
4. Scan triggers: a webhook from the Git host is best; otherwise poll every 5 minutes.
5. Run `dev` first. Check dev.kazihealthtechnologies.com. Then merge to `main` and approve production.

## Checks that gate a deploy

- `ci/check_site.py`: HTML structure, language alternates, canonical links, broken internal links, images and alt text, emergency data shape, contrast of the colour tokens.
- `ci/browser_checks.py`: every page in a real browser at phone and desktop width, in both themes: no horizontal scroll, one `h1`, tap targets of at least 24 px, no console errors, finder and form behaviour.
- `ci/smoke.py`: after deploy, fetches the live host and checks `version.json`, key pages, security headers, robots and the 404 page.

## Good practice

- Keep secrets only in Jenkins credentials. Never in the repository or the Jenkinsfile.
- Protect `main`: pull request, one human review, all checks green.
- Back up `JENKINS_HOME`, keep plugins updated, and put Jenkins behind SSO with multi-factor sign-in.
- Rollback is a re-run of an earlier commit or the Cloudflare rollback button.
