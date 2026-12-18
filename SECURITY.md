# Security policy

## Reporting a vulnerability

Do not open a public issue for a security problem. Use GitHub's
[private vulnerability reporting](https://docs.github.com/code-security/security-advisories/guidance-on-reporting-and-writing-information-about-vulnerabilities/privately-reporting-a-security-vulnerability)
on this repository (Security tab, "Report a vulnerability").

In scope:

- a skill or agent instruction that would lead an agent to leak secrets, weaken access controls,
  or run destructive commands without a user gate;
- a script in `skills/*/scripts/` that is unsafe to run;
- a secret or identifying data committed to the repository.

## Using these skills safely

- Skills are instructions an agent follows. Read a skill before you install it.
- The agents are designed to leave applies, pipeline approvals and merges to you. Keep your
  agent's permission settings in line with that.
- Run `scripts/validate-all.sh` only on repositories you trust: `terraform init` downloads
  providers and modules.
