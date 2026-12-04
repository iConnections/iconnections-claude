#!/usr/bin/env python3
"""Checks the violet plugin's inventory and safety rules that `claude plugin validate` does not."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "violet"

EXPECTED_SKILLS = {"using-violet", "new-lps", "event-outreach", "roadshow", "profile-review",
                   "fund-shortlist", "triage", "diligence", "meeting-briefs", "plan-my-day",
                   "follow-up", "pipeline", "combine"}
EXPECTED_AGENTS = {"lp-matcher", "fund-matcher", "pipeline-auditor", "request-writer", "reply-drafter",
                   "request-grader", "profile-reviewer", "diligence-questioner", "meeting-briefer", "day-planner"}
READ_TOOLS = ["mcp__plugin_violet_violet__list_violet_agents", "mcp__plugin_violet_violet__ask_violet"]
AGENT_KEYS = {"name", "description", "model", "color", "skills", "tools"}
AGENT_LIKE = re.compile(r"-(matcher|writer|drafter|grader|reviewer|questioner|briefer|planner|auditor|finder|screener)$")
FALLBACK = "If agents are not available"
CONTRACT_PHRASES = ["investorPreferenceId", "theirs only", "200", "32 characters", "do not broaden",
                    "args", "reject", "at most 5", "Drafts", "25–70 words", "30 minutes",
                    "Never put the user's", "calls of 200", "35–90 words", "`NOT_FOUND` error code",
                    "Never guess an email address"]
# Content each agent's output must carry for the skills that consume it.
AGENT_PHRASES = {
    "lp-matcher": ["Possible matches", "contactId", "dateAdded", "email"],
    "fund-matcher": ["Excluded", "Possible matches"],
    "request-writer": ["Subject", "[first name]"],
    "pipeline-auditor": ["exactly one pipeline"],
}
SKILL_PHRASES = {
    "triage": ["confirmed meetings", "**meet:**", "**hold:**", "**pass:**"],
    "event-outreach": ["sender's name and role"],
    "roadshow": ["sender's name and role"],
    "plan-my-day": ["15 minutes"],
}
SKILL_FORBIDDEN = {"fund-shortlist": ["reply-drafter"]}
README_FORBIDDEN = ["Follow-ups and cancellations"]


def parse(path):
    """Returns (frontmatter dict, body) for a markdown file with simple `key: value` frontmatter."""
    text = path.read_text()
    if not text.startswith("---\n"):
        return {}, text
    head, _, body = text[4:].partition("\n---\n")
    meta = {}
    for line in head.splitlines():
        key, sep, value = line.partition(":")
        if sep:
            meta[key.strip()] = value.strip()
    return meta, body


def skills():
    return {p.parent.name: parse(p) for p in sorted(PLUGIN.glob("skills/*/SKILL.md"))}


def agents():
    return {p.stem: parse(p) for p in sorted(PLUGIN.glob("agents/*.md"))}


def check_inventory():
    errors = []
    for label, found, expected in (("skills", set(skills()), EXPECTED_SKILLS),
                                   ("agents", set(agents()), EXPECTED_AGENTS)):
        if missing := sorted(expected - found):
            errors.append(f"{label} missing {missing}")
        if extra := sorted(found - expected):
            errors.append(f"{label} unexpected {extra}")
    return errors


def check_agent_frontmatter():
    errors = []
    for stem, (meta, _) in agents().items():
        if set(meta) != AGENT_KEYS:
            errors.append(f"{stem}: keys {sorted(meta)}")
        if meta.get("name") != stem:
            errors.append(f"{stem}: name {meta.get('name')!r}")
        if meta.get("model") != "inherit":
            errors.append(f"{stem}: model {meta.get('model')!r}")
        if meta.get("skills") != "[using-violet]":
            errors.append(f"{stem}: skills {meta.get('skills')!r}")
        if [t.strip() for t in meta.get("tools", "").split(",")] != READ_TOOLS:
            errors.append(f"{stem}: tools {meta.get('tools')!r}")
        if not meta.get("description", "").startswith("Use this agent when"):
            errors.append(f"{stem}: description must start 'Use this agent when'")
    return errors


def check_agents_read_only():
    errors = []
    for stem, (_, body) in agents().items():
        for line in body.splitlines():
            if "execute_violet_action" in line and not re.search(r"\b(cannot|never)\b", line, re.I):
                errors.append(f"{stem}: mentions execute_violet_action: {line.strip()[:80]}")
    return errors


def check_skill_frontmatter():
    errors = []
    for name, (meta, body) in skills().items():
        if meta.get("name") != name:
            errors.append(f"{name}: name {meta.get('name')!r}")
        if not meta.get("description"):
            errors.append(f"{name}: no description")
        if name == "using-violet":
            if meta.get("user-invocable") != "false":
                errors.append("using-violet: needs user-invocable: false")
        elif "using-violet" not in body:
            errors.append(f"{name}: does not point to using-violet")
    return errors


def referenced_agents(body):
    return {t for t in re.findall(r"`([a-z-]+)`", body) if t in EXPECTED_AGENTS or AGENT_LIKE.search(t)}


def check_agent_refs():
    errors = []
    for name, (_, body) in skills().items():
        if unknown := sorted(referenced_agents(body) - EXPECTED_AGENTS):
            errors.append(f"{name}: unknown agents {unknown}")
    return errors


def check_fallback():
    """Each skill that dispatches agents says what to do without them, and where each agent's method lives."""
    errors = []
    for name, (_, body) in skills().items():
        refs = referenced_agents(body)
        if name == "using-violet" or not refs:
            continue
        if FALLBACK not in body:
            errors.append(f"{name}: no '{FALLBACK}' line")
        if missing := sorted(a for a in refs if f"${{CLAUDE_PLUGIN_ROOT}}/agents/{a}.md" not in body):
            errors.append(f"{name}: fallback does not point to {missing}")
    return errors


def check_content():
    errors = []
    agent_bodies = {stem: body for stem, (_, body) in agents().items()}
    for stem, phrases in AGENT_PHRASES.items():
        errors += [f"{stem}: missing {p!r}" for p in phrases if p not in agent_bodies.get(stem, "")]
    skill_bodies = {name: body for name, (_, body) in skills().items()}
    for name, phrases in SKILL_PHRASES.items():
        errors += [f"{name}: missing {p!r}" for p in phrases if p not in skill_bodies.get(name, "")]
    for name, phrases in SKILL_FORBIDDEN.items():
        errors += [f"{name}: must not contain {p!r}" for p in phrases if p in skill_bodies.get(name, "")]
    readme = (PLUGIN / "README.md").read_text()
    errors += [f"README: must not contain {p!r}" for p in README_FORBIDDEN if p in readme]
    return errors


def check_contract():
    contract = PLUGIN / "skills" / "using-violet" / "SKILL.md"
    if not contract.exists():
        return ["using-violet/SKILL.md missing"]
    text = contract.read_text()
    return [f"using-violet: missing {p!r}" for p in CONTRACT_PHRASES if p not in text]


def check_manifest():
    errors = []
    plugin = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())
    if plugin.get("version") != "0.3.0":
        errors.append(f"plugin.json version {plugin.get('version')!r}")
    url = json.loads((PLUGIN / ".mcp.json").read_text())["mcpServers"]["violet"]["url"]
    if url != "https://violet.iconnections.io/mcp":
        errors.append(f".mcp.json url {url!r}")
    market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
    if market.get("name") != "iConnections":
        errors.append(f"marketplace name {market.get('name')!r}")
    return errors


CHECKS = [check_inventory, check_agent_frontmatter, check_agents_read_only, check_skill_frontmatter,
          check_agent_refs, check_fallback, check_content, check_contract, check_manifest]


def main():
    failed = False
    for check in CHECKS:
        errors = check()
        failed |= bool(errors)
        print(f"PASS {check.__name__}" if not errors else f"FAIL {check.__name__}: " + "; ".join(errors))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
