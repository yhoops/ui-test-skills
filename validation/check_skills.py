from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents" / "skills"


def frontmatter_fields(path: Path) -> dict[str, str]:
    content = path.read_text(encoding="utf-8")
    match = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", content, re.DOTALL)
    if not match:
        raise ValueError(f"Missing or invalid frontmatter in {path}")

    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if line.startswith("  ") or not line.strip():
            continue
        key, separator, value = line.partition(":")
        if not separator:
            raise ValueError(f"Invalid frontmatter line in {path}: {line}")
        fields[key.strip()] = value.strip().strip("\"'")
    return fields


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    normal = SKILLS / "python-ui-tests"
    evolve = SKILLS / "evolve-ui-tests"
    normal_md = normal / "SKILL.md"
    evolve_md = evolve / "SKILL.md"

    normal_fields = frontmatter_fields(normal_md)
    evolve_fields = frontmatter_fields(evolve_md)
    require(normal_fields.get("name") == "python-ui-tests", "Normal skill name mismatch")
    require(evolve_fields.get("name") == "evolve-ui-tests", "Evolution skill name mismatch")
    require(evolve_fields.get("disable-model-invocation") == "true", "Evolution skill must be explicit-only")

    for markdown in ROOT.rglob("*.md"):
        for target in re.findall(r"\[[^]]+\]\(([^)]+)\)", markdown.read_text(encoding="utf-8")):
            if "://" in target or target.startswith("#"):
                continue
            relative_path = target.split("#", maxsplit=1)[0]
            if relative_path:
                require((markdown.parent / relative_path).is_file(), f"Missing link target {target} from {markdown}")

    for name in ("python-ui-tests", "evolve-ui-tests"):
        adapter = ROOT / ".claude" / "skills" / name / "SKILL.md"
        fields = frontmatter_fields(adapter)
        require(fields.get("name") == name, f"Claude adapter name mismatch for {name}")
        canonical = (adapter.parent / "../../../.agents/skills" / name / "SKILL.md").resolve()
        require(canonical.is_file(), f"Claude adapter cannot resolve canonical skill for {name}")
        require(name in adapter.read_text(encoding="utf-8"), f"Claude adapter must point to {name}")
        if name == "evolve-ui-tests":
            require(fields.get("disable-model-invocation") == "true", "Claude evolution adapter must be explicit-only")

    for name, skill in (("python-ui-tests", normal), ("evolve-ui-tests", evolve)):
        codex_policy = (skill / "agents" / "openai.yaml").read_text(encoding="utf-8")
        require(bool(re.search(r'(?m)^  display_name: ".+"$', codex_policy)), f"Missing quoted display name for {name}")
        short_description = re.search(r'(?m)^  short_description: "(.+)"$', codex_policy)
        require(short_description is not None, f"Missing quoted short description for {name}")
        require(25 <= len(short_description.group(1)) <= 64, f"Short description length is invalid for {name}")
        require(("$" + name) in codex_policy, f"Codex prompt must name {name}")
        if name == "evolve-ui-tests":
            require(bool(re.search(r"(?m)^  allow_implicit_invocation: false$", codex_policy)), "Codex evolution policy must be explicit-only")

    for platform in ("browser", "desktop", "mobile"):
        require((normal / "references" / f"{platform}.md").is_file(), f"Missing {platform} guide")

    print("Skill metadata, repository links, platform guides, and explicit invocation policies pass.")


if __name__ == "__main__":
    main()
