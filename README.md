# ProdMate

**ProdMate** checks whether an app you built with an AI coding agent is ready for production launch, then helps you close the gaps.

You point your agent (Claude Code, Codex, Cursor) at a repo and say "Run ProdMate on this repo." ProdMate:

1. **Detects** what kind of app it is (web app, macOS app, LLM app and more) and reads the app's own promises, like "never touches the network".
2. **Triages** a checklist, skipping items that don't apply or would break those promises.
3. **Assesses** the rest with `file:line` evidence and free audit tools (Lighthouse, osv-scanner, gitleaks, MDN HTTP Observatory, checkdmarc, codesign). It asks before installing or running anything. See [What ProdMate checks](#what-prodmate-checks) for every item.
4. **Reports** a ranked list: launch blockers, then before you grow, then polish. Each item says who acts: the agent can fix it, the agent can check it, or you do it, with exact steps. The report opens as a guided page in your browser that crosses items off as they get fixed, and is saved as `.prodmate/report.md` too.
5. **Acts**: it offers fixes one approved change at a time and never commits, deploys or pushes on its own.

## How to install ProdMate

The easiest way to install the skill is to paste this into Claude Code, Codex, Cursor or your favorite coding agent:

```
Install the /prodmate skill globally from https://github.com/s3anstanz/ProdMate
```

Then open the project you want to check and say "Run ProdMate on this repo."

### Other ways to install

With the [skills CLI](https://www.npmjs.com/package/skills), into any supported agent:

```
npx skills add s3anstanz/ProdMate
```

Or copy the folder by hand:

- Claude Code: copy `skills/prodmate` to `.claude/skills/prodmate` in your repo (or `~/.claude/skills/prodmate` for every repo).
- Codex, Cursor and other agents that read `.agents/skills/`: copy `skills/prodmate` to `.agents/skills/prodmate`.

ProdMate checks what you have before it starts and works with it. Python 3.9 or newer makes it faster and more consistent (it runs ProdMate's helper scripts); without it, the agent does the same steps by hand. The audit tools are optional too: ProdMate explains what each one adds, asks before running any through `npx` or `pipx`, and marks an item "Can't verify" when a tool isn't there, with steps to check it yourself.

## What ProdMate checks

ProdMate has 57 checks in four checklists. Every app gets the common checklist; web apps and macOS apps add their own, and apps that call a model API (OpenAI, Anthropic, the `ai` package and others) add the LLM checklist on top. ProdMate also detects mobile apps, CLIs, API backends, libraries and browser extensions, but has no checklist for them yet: for those it checks the common items and says so.

Each item ends up **Done**, **Partial**, **Missing** or **Can't verify**, and is ranked as a **launch blocker**, **before you grow** or **polish**. An item is **Not applicable** when:

- the app doesn't have the thing it checks (no database, no accounts, no web pages),
- it would break one of the app's own promises (e.g. no analytics for an app that says "no tracking"; the report quotes the promise),
- you said the app is personal, which drops the launch items (domain, SEO, privacy pages, uptime, release process and the like), or
- you told ProdMate to skip it on an earlier run.

Not applicable items go in a collapsed list at the end of the report, each with a one-line reason.

The **How** column says how each item is judged:

- **Code**: the agent reads the repo and cites the `file:line` that proves it, or where it's missing.
- **An audit tool** (see [Audit tools](#audit-tools)): only a clean result can make the item Done.
- **Live site**: needs your deployed URL. Before launch it's Can't verify, "run again after launch".
- **You confirm**: the setting lives in an account the agent can't see (billing, backups, monitors, API keys). It stays Can't verify until you show it, and is never marked Done from code alone.

### Common checks (every app)

[`common.md`](skills/prodmate/references/app-types/common.md)

| Tier | Check | What it looks for | How |
|---|---|---|---|
| Launch blocker | `common.dependency-audit` | Known security holes in the packages the app uses. Holes only in dev tools that don't ship count as Partial, not a blocker. | osv-scanner |
| Launch blocker | `common.secrets-in-repo` | Passwords and API keys saved in the code or anywhere in git history, with values always hidden. Keys meant for the browser (Stripe `pk_`, Supabase anon, Firebase web config) aren't leaks; the protection behind them is checked instead. | gitleaks, Code |
| Launch blocker | `common.leaked-key-rotation` | Only after a real leak: that the key was revoked and replaced at the provider. | You confirm |
| Before you grow | `common.ci` | CI (automatic checks on every change) that builds the app and runs its tests. | Code |
| Before you grow | `common.unit-tests` | Unit tests for the core logic, and proof they run, locally or in CI. | Code |
| Before you grow | `common.smoke-tests` | One end-to-end test that starts the real app and tries its main flow. | Code |
| Before you grow | `common.readme` | A README that says what the app is, how to install or run it and how to test it, using commands that exist. | Code |
| Before you grow | `common.release-process` | Release steps that are written down and match the repo's real tags and GitHub releases. | Code, `git tag`, `gh` |
| Before you grow | `common.rollback-plan` | A written plan for getting the last good version back. | Code |
| Before you grow | `common.logging` | Errors logged through a real logger, with no passwords, tokens or personal data in the logs. | Code |
| Before you grow | `common.error-tracking` | Crash and error tracking wired up for production. Apps that promise no network or tracking only get a local, user-initiated option. | Code |
| Before you grow | `common.analytics` | Analytics set up and mentioned in the privacy policy. Skipped for apps that promise no analytics or tracking. | Code |
| Before you grow | `common.accessibility` | Web: a Lighthouse accessibility score of at least 0.9 and labeled form fields. Native: accessibility labels, Reduce Motion and system text size. | Lighthouse, Code |
| Before you grow | `common.multi-device-testing` | Tests on more than one browser or screen size, or a documented manual check. | Code |
| Polish | `common.regression-tests` | Fixed bugs come with tests that keep them fixed. | Code |
| Polish | `common.license` | A LICENSE file that matches the license the README or manifest names. | Code |
| Polish | `common.changelog` | A changelog or release notes once there's more than one version. | Code |
| Polish | `common.support-channel` | A way for people to report a bug or get help. | Code |

### Web app checks

[`web-app.md`](skills/prodmate/references/app-types/web-app.md)

| Tier | Check | What it looks for | How |
|---|---|---|---|
| Launch blocker | `web.auth-on-endpoints` | Every server route that writes, deletes or returns private data checks who's asking, and admin routes check the role. | Code |
| Launch blocker | `web.rate-limiting` | Rate limits on login, signup, password reset, contact forms and routes that call a paid API. | Code |
| Launch blocker | `web.spend-caps` | Spending limits or billing alerts on usage-billed hosting and services. | You confirm |
| Launch blocker | `web.db-backups` | Database backups are turned on. | You confirm, or a backup job in the repo |
| Launch blocker | `web.custom-domain-ssl` | The site loads over HTTPS on a custom domain, and HTTP redirects to HTTPS. | Live site |
| Launch blocker | `web.password-reset` | Email and password login has a reset flow with a single-use, expiring link. | Code |
| Launch blocker | `web.privacy-terms` | Privacy and terms pages, linked from the footer or signup, when the app collects personal data. | Code |
| Before you grow | `web.restore-tested` | A restore runbook with the date a restore was last tried. | Code |
| Before you grow | `web.staging-env` | Preview or staging deploys, with a separate staging database. | Code |
| Before you grow | `web.security-headers` | An MDN HTTP Observatory grade of A or B on the live site. Headers set in code only count as Partial until confirmed live. | HTTP Observatory |
| Before you grow | `web.email-auth` | SPF and DMARC records for the sending domain, with DMARC stricter than `p=none`. DKIM needs your provider's selector to confirm. | checkdmarc |
| Before you grow | `web.email-verification` | Signup confirms the email address. | Code |
| Before you grow | `web.account-deletion` | People can delete their account and its data. | Code |
| Before you grow | `web.cookie-consent` | Tracking and ad cookies load only after consent. | Code |
| Before you grow | `web.error-pages` | A custom 404 page, an error page, and loading and empty states. | Code |
| Before you grow | `web.performance-monitoring` | Real-user speed monitoring. Skipped for apps that promise no analytics or tracking. | Code |
| Before you grow | `web.uptime-monitoring` | Something checks that the site is up. | You confirm, or a monitor in the repo |
| Before you grow | `web.alerting` | Errors and downtime alert a person by email, Slack or phone. | Code, You confirm |
| Polish | `web.seo` | A sitemap, a robots file, page titles and descriptions, and a Lighthouse SEO score of at least 0.9. | Lighthouse, Code |
| Polish | `web.aeo` | Clear titles, ordered headings and structured data so AI assistants can find and quote the site. `llms.txt` is optional. | Code |
| Polish | `web.og-favicon` | A favicon and a share image, title and description for link previews. | Code |
| Polish | `web.image-optimization` | Images go through the framework's optimizer or use modern formats; flags files over 500 KB. | Code |
| Polish | `web.caching` | Long-lived cache headers on static files and a cache policy for data. | Code |
| Polish | `web.slow-networks` | A Lighthouse performance score of at least 0.9 on a throttled phone, plus loading states. | Lighthouse, Code |
| Polish | `web.landing-page` | A home page that says what the app does and gives one clear next step. | Code |
| Polish | `web.pricing-page` | A pricing page that matches the plans in the code, for apps that charge. | Code |

### macOS app checks

[`macos-app.md`](skills/prodmate/references/app-types/macos-app.md)

| Tier | Check | What it looks for | How |
|---|---|---|---|
| Launch blocker | `macos.developer-id-signing` | The app is signed with an Apple Developer ID, not ad-hoc. | codesign, build scripts |
| Launch blocker | `macos.notarization` | Apple's download check (Gatekeeper) accepts the app as notarized, and the release script notarizes and staples it. | codesign, build scripts |
| Launch blocker | `macos.distribution` | People can install it without developer tools: a signed download, a Homebrew cask or the Mac App Store. | Code |
| Launch blocker | `macos.usage-descriptions` | Every protected resource the code uses (camera, microphone, folders, contacts and more) has a matching reason in Info.plist. | Code |
| Before you grow | `macos.update-path` | A way to update without developer tools. An in-app auto-updater is only suggested when the app makes no no-network promise. | Code |
| Before you grow | `macos.min-os-tested` | The oldest macOS version the app claims to support is actually tested. | Code |
| Polish | `macos.app-icon` | An app icon in the bundle, named in Info.plist. | Code |
| Polish | `macos.store-listing` | A store listing or product page with a description, screenshots and a download link. | Code |

### LLM app checks (added on top)

[`llm-app.md`](skills/prodmate/references/overlays/llm-app.md). For repos of prompts or agent skills that run inside someone else's coding agent, only prompt injection and evals apply.

| Tier | Check | What it looks for | How |
|---|---|---|---|
| Launch blocker | `llm.prompt-injection` | User text stays out of the system prompt, the model's tools are narrow or need confirmation, and model output never runs as code or SQL. | Code |
| Launch blocker | `llm.spend-caps` | A monthly spending limit at the model provider. | You confirm |
| Before you grow | `llm.model-fallback` | Model calls retry with backoff and fall back to another model or a clear message. | Code |
| Before you grow | `llm.token-limits` | User input is length-checked and every call sets an output limit. | Code |
| Before you grow | `llm.evals` | Evals: fixed inputs with expected properties of the answer, run by a script or test. | Code |

### Audit tools

| Tool | Checks | Needs | How it runs |
|---|---|---|---|
| [osv-scanner](https://github.com/google/osv-scanner) | `common.dependency-audit` | The repo's lockfiles | Installed tool. Reads files only. |
| [gitleaks](https://github.com/gitleaks/gitleaks) | `common.secrets-in-repo` | The repo and its git history | Installed tool. Always runs with `--redact`, so no secret value is ever shown. |
| [Lighthouse](https://developer.chrome.com/docs/lighthouse) | `common.accessibility`, `web.seo`, `web.slow-networks` | A URL (your live site, or the dev server if you agree to start it) and Google Chrome | Through `npx`, after you agree. Uses the median of 3 runs. |
| [MDN HTTP Observatory](https://developer.mozilla.org/en-US/observatory) | `web.security-headers` | The live host name | Through `npx`, after you agree |
| [checkdmarc](https://github.com/domainaware/checkdmarc) | `web.email-auth` | The domain the app sends email from | Through `pipx`, after you agree |
| `codesign` and `spctl` | `macos.developer-id-signing`, `macos.notarization` | A built `.app`, on a Mac | Built into macOS. ProdMate asks before building the app. |

ProdMate also suggests a few tools it doesn't run for you, when they fit: axe or pa11y for deeper accessibility checks, testssl.sh for a live site's TLS setup, and promptfoo for LLM evals.

## Getting help

Found a bug, or did ProdMate get something wrong about your app? [Open an issue](https://github.com/s3anstanz/ProdMate/issues/new/choose).

## What's in this repo

- `skills/prodmate/`: the skill itself. This is the only folder an install copies.
- `tests/prodmate/`: unit tests for the skill's scripts. Run them with `python3 -m unittest discover -s tests/prodmate -t .` With gitleaks and osv-scanner installed, `python3 tests/prodmate/integration_check.py` also checks the real tools.
- `docs/`: design notes, [how to release](docs/releasing.md) and [how to roll back](docs/runbooks/rollback.md).
- `.github/`: the test workflow (Python 3.9 and latest, on Ubuntu and macOS), Dependabot config and issue templates.

## License

MIT. See [LICENSE](LICENSE).
