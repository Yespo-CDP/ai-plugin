# Yespo AI Plugin

Version **0.5.1-dev.7** includes four Markdown skills for Yespo and eSputnik. Versions marked `dev` are for review. Choose the account you want to use. The skill name alone does not select an account.

## Included skills

| Skill | What it does |
| --- | --- |
| [`email-deliverability`](skills/email-deliverability/SKILL.md) | Audits sender setup and public DNS/TLS checks, including SPF, DKIM, DMARC, MX and short-link SSL. Produces Markdown and JSON reports. |
| [`yespo-analytics`](skills/yespo-analytics/SKILL.md) | Reads available messaging, event, contact, form/widget, recommendation, In-App and order reports. Preserves native metric definitions, dates, currencies and attribution limits. |
| [`segment-designer`](skills/segment-designer/SKILL.md) | Inspects audiences and prepares validated dynamic-segment rules for creation, updates or an unsaved count. Uses live account definitions and server-side validation. |
| [`workflow-designer`](skills/workflow-designer/SKILL.md) | Reads, creates and edits workflow definitions using existing account assets and message IDs. New workflows remain inactive. SDK execution and validation take place on the server. |

Email creation, editing, cloning, translation and onboarding skills are outside this package. Installing skills does not grant account permissions or add tools to the shared MCP servers. Each operation depends on the tools and permissions exposed by the selected connection.

## Prerequisites

- A plugin-capable Codex client or Claude Code.
- A Yespo or eSputnik account and permission to use the requested features.
- For file requests, a client that can download and verify signed exports or create the requested report.

The four skills contain Markdown only. The selected MCP connection runs the SDK, DNS and TLS checks, and account operations. No local skill runtime is required.

## Install in Codex

For the stable release, register the marketplace with `codex plugin marketplace add Yespo-CDP/ai-plugin`. To test a draft, add `--ref` followed by the review branch name from the pull request.

In the desktop app’s Plugins Directory, select **Yespo Plugins** and install **Yespo**. Refresh the marketplace or reinstall after an update. Check that the installed version matches `release.json` on the selected branch and open a fresh chat. See the [Codex plugin guide](https://developers.openai.com/plugins/build/plugins).

## Claude Code

To test the downloaded package, run `claude --plugin-dir /absolute/path/to/yespo-release`. The four skill names are `/yespo:email-deliverability`, `/yespo:yespo-analytics`, `/yespo:segment-designer` and `/yespo:workflow-designer`. See the [Claude Code plugin guide](https://code.claude.com/docs/en/plugins).

## Connect your account

Sign in separately for Yespo (`https://mcp.yespo.io`) and eSputnik (`https://mcp.esputnik.com`) using OAuth. Sign in only to the accounts you intend to use. Follow the host's connection prompts. In Claude Code, inspect connections with `/mcp`.

When both connections are enabled, name the intended account in your request.

- “Use Yespo to audit my email deliverability setup.”
- “Use eSputnik to summarize messaging performance for the last seven days.”
- “Use Yespo to count this audience without saving a segment.”
- “Use eSputnik to prepare an inactive workflow using these existing message IDs.”

The assistant prepares segment changes against live account definitions and makes authorized live calls through the selected connection. Workflow changes use the server's SDK and are read back for verification. A saved workflow definition does not prove how existing participants will behave. Saving segment rules does not prove that saved membership has been recalculated.

## Data and external services

The selected service supplies account data to your AI client and processes authorized segment and workflow changes under your account permissions. Deliverability checks query public DNS and test TLS for relevant domains. For report downloads, your client may open a signed link returned by the service. Keep those links private. Your AI client applies its own data settings to the information it receives. See the [Yespo privacy policy](https://yespo.io/privacy-policy).

## Current limits

Testing covers selected accounts and scenarios. Claude Code acceptance is pending. Populated In-App and recommendation metrics remain unverified. Historical seen/not-seen conversion depends on available channel data and confirmed calculation rules. Financial reports retain their native attribution scope. Do not infer same-order-period contribution. See the packaged [metric definitions](skills/yespo-analytics/references/metric-definitions.md) for interpretation guidance.

The root manifests, marketplace files, `skills/`, assets and this README form the installable payload. `release.json` records its version and SHA-256 file inventory. The public repository contains only this assembled output. Development notes, acceptance reports, tests and build scripts are maintained separately.
