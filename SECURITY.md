# Security Policy

## Reporting

Please do not publish exploitable vulnerabilities or secrets in public issues. Contact the repository maintainer through the GitHub profile for a private report.

## Scope and safety

Model Ascension is an agent workflow guide and a small local toolkit. It does not sandbox host agents or make tool execution inherently safe. Host environments must enforce their own permissions, network policies, and approval gates.

Never store API keys, passwords, tokens, or sensitive personal data in project memory, logs, benchmark fixtures, or commits. Review generated changes before running them.
