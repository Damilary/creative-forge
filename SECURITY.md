# Security Policy

## Supported version

The current v1.1 line on `main` receives fixes. The CLI reads local JSON and
writes reports to standard output; it does not upload files or publish content.
Keep real content plans, performance exports, and contact data outside Git.

## Reporting

Use the repository's private vulnerability reporting option under **Security**
if it is enabled. If unavailable, ask a maintainer for a private reporting
channel without disclosing issue details in public. Send a sanitized example,
affected version, impact, and steps to verify. Do not include credentials or
client data.

If you suspect a credential was exposed, revoke or rotate it promptly and notify
its owner privately. Coordinate any repository history remediation with the
maintainer; removing a file in a later commit does not erase prior copies.
