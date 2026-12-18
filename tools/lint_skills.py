#!/usr/bin/env python3
"""Lint the skill pack: front matter, agent files, eval JSON and relative Markdown links.

Usage: python3 tools/lint_skills.py [repo-root]   (exit 1 on any error)
"""
import json
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)#\s]+)(?:#[^)]*)?\)")


def front_matter(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    fields = {}
    for line in text[4:end].splitlines():
        if ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip().strip('"')
    return fields


def lint(root):
    errors = []
    skills = sorted(p for p in (root / "skills").iterdir() if p.is_dir())
    for skill in skills:
        md = skill / "SKILL.md"
        if not md.is_file():
            errors.append(f"{skill}: missing SKILL.md")
            continue
        fm = front_matter(md)
        if fm is None:
            errors.append(f"{md}: no YAML front matter")
            continue
        name = fm.get("name", "")
        if name != skill.name:
            errors.append(f"{md}: name '{name}' does not match folder '{skill.name}'")
        if not NAME_RE.match(name) or len(name) > 64:
            errors.append(f"{md}: name must be lowercase-hyphenated, at most 64 characters")
        if not 1 <= len(fm.get("description", "")) <= 1024:
            errors.append(f"{md}: description must be 1-1024 characters")
        for evals in skill.glob("evals/*.json"):
            try:
                cases = json.loads(evals.read_text(encoding="utf-8"))
                ok = isinstance(cases, list) and all(
                    isinstance(c.get("query"), str) and isinstance(c.get("should_trigger"), bool)
                    for c in cases
                )
            except (json.JSONDecodeError, AttributeError):
                ok = False
            if not ok:
                errors.append(f"{evals}: must be a list of {{query: str, should_trigger: bool}}")
    agents = sorted((root / "agents").glob("*.md"))
    for agent in agents:
        fm = front_matter(agent)
        if not fm or fm.get("name") != agent.stem or not fm.get("description"):
            errors.append(f"{agent}: front matter needs name '{agent.stem}' and a description")
    for md in root.rglob("*.md"):
        if ".git" in md.parts:
            continue
        for target in LINK_RE.findall(md.read_text(encoding="utf-8")):
            # "(...)" and "(<pr-url>)" are template placeholders, not links
            if "://" in target or target.startswith("mailto:") or set(target) == {"."} or target.startswith("<"):
                continue
            if not (md.parent / target).exists():
                errors.append(f"{md}: broken link {target}")
    return skills, agents, errors


if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    skills, agents, errors = lint(root)
    for e in errors:
        print(f"ERROR {e}")
    print(f"{len(skills)} skills, {len(agents)} agents, {len(errors)} errors")
    sys.exit(1 if errors else 0)
