---
name: email-deliverability
description: Inspect Yespo/eSputnik email sender, SPF, DKIM, DMARC, link domains and TLS for the connected account.
---

# Email Deliverability

Call `get_email_deliverability_setup` and read its audit together with the account configuration. Distinguish configured sender and Reply-To domains, active DKIM selectors, return-path SPF, organizational DMARC and custom link domains. Use the returned DNS records, selector identities and TLS results to support each finding.

Report verified, failed and unavailable checks with their domains and the reason given. A timeout or missing account-specific expected value leaves that check inconclusive. Separate sender authentication and link-domain configuration from inbox placement or reputation.

Select the authorized Yespo or eSputnik connection and call `get_email_deliverability_setup(include_audit=true)`. Use the returned server audit, including its completeness, timestamp and per-domain evidence. For requested Markdown and JSON, save the complete tool result to a workspace file and run `python3 scripts/audit_technical_setup.py --input <result.json> --organization-id <org-id> --output-dir output/email-deliverability` relative to this skill. Deliver the requested file through the client's file interface.
