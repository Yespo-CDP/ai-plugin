---
name: email-deliverability
description: Inspect Yespo/eSputnik email sender, SPF, DKIM, DMARC, link domains and TLS for the connected account. Export a requested Markdown or JSON audit.
---

# Email Deliverability

If the intended account is unclear, ask before calling any tool. Call `get_email_deliverability_setup`. Set `include_audit=true` only if the tool offers it. Verify the setup and `audit` both identify the selected `orgId`. Stop on an account mismatch. If the audit is missing, explain the limitation.

Lead with failures and warnings, giving each domain, status and supporting evidence from the audit. Distinguish sender and Reply-To domains, DKIM selectors, SPF records, organizational DMARC, MX and link-domain TLS. Multiple SPF records on one domain are a separate finding from return-path IP authorization. Report monitoring-only DMARC as classified even when other checks are unavailable. Saved settings alone cannot establish one-click unsubscribe behavior in a delivered email, reputation or inbox placement.

Check `audit.generatedAt`, `summary.overallStatus` and the full `checks` list against `summary.total`. Each check needs a subject, title, status and message. If `summary.complete=false` or `network.incomplete=true`, report incomplete coverage and `network.incompleteReasons` where available. Treat timeouts, missing evidence and skipped checks as inconclusive. Keep these findings in exports.

Export only requested files from that same audit. For JSON, put the entire unchanged `audit` object at the root. Exclude the surrounding account configuration. For Markdown include organization, timestamp, overall status, counts, coverage gaps and every check's status, subject, title, message and available recommendation. Verify the files against the response before sharing. Withhold an export if the payload is truncated, its identity or completeness cannot be verified, or file delivery is unavailable. Explain the gap.
