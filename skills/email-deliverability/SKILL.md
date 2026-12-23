---
name: email-deliverability
description: Inspect Yespo/eSputnik email sender, SPF, DKIM, DMARC, link domains and TLS for the connected account.
---

# Email Deliverability

Use the selected Yespo or eSputnik connection. If the intended account is unclear, ask before calling any tool. Call `get_email_deliverability_setup(include_audit=true)`. Check that the response and `audit` both identify the selected `orgId`. Stop on an account mismatch. If no audit is available, report the limitation.

Use the server's status and evidence for each finding. Distinguish sender and Reply-To domains, DKIM selectors, SPF records for each configured domain, organizational DMARC, MX and short-link TLS. Report duplicate SPF records and monitoring-only DMARC as classified by the audit. Prioritize failures and warnings. Separate technical setup from inbox placement and reputation.

Check `audit.generatedAt`, `summary.overallStatus`, the full `checks` list and its length against `summary.total`. Verify every check has a subject, title, status and message. Preserve `network.incomplete` and the reasons for any gaps. Missing evidence, timeouts and skipped checks remain inconclusive. Never present an incomplete audit as a clean result.

When asked for files, use the client's file interface. Export the complete `audit` object unchanged for JSON. For Markdown include the organization, timestamp, overall status, counts, coverage gaps and every check's status, subject, title, message and recommendation when available. Verify the files against the response before sharing them. If the result is truncated or the client cannot deliver a file, explain what is unavailable.
