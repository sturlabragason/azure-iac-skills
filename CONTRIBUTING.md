# Contributing

Thanks for helping. Issues and pull requests are welcome.

## Ground rules

- **Cite Microsoft Learn** (or the provider docs) for every Azure limit, default or behaviour
  you add. A claim without a source is marked UNCONFIRMED or left out.
- **No real environments in examples.** Use placeholders (`<subscription-id>`, `<rg>`,
  `contoso`). No tenant, subscription or resource IDs, hostnames, IPs, names or ticket numbers
  from real work. Built-in role IDs and well-known Microsoft app IDs are fine.
- **No secrets**, including in tests and examples. CI runs gitleaks.
- **Keep skills short.** `SKILL.md` holds the rules and the method; detail goes in
  `references/`. Write plainly: second person, active voice, present tense.

## Adding or changing a skill

1. Folder `skills/<name>/` with `SKILL.md`. Front matter `name` equals the folder name
   (lowercase, hyphens, at most 64 characters); `description` says what it does and when to use
   it, at most 1024 characters.
2. Add or update `evals/trigger.json`: at least five prompts that should load the skill and five
   near misses that should not.
3. Link references with relative paths and check they resolve.
4. Run the checks:

   ```bash
   python3 tools/lint_skills.py
   shellcheck skills/*/scripts/*.sh
   ```

5. Add a line to [CHANGELOG.md](CHANGELOG.md) under `Unreleased`.

## Pull requests

One topic per PR. Say what changed, why, and the source for any new Azure fact. Use
[Conventional Commits](https://www.conventionalcommits.org/) for the title (`feat:`, `fix:`,
`docs:`).
