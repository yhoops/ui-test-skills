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
        if not line.strip():
            continue
        key, separator, value = line.partition(":")
        if not separator or key.strip() != key or key in fields:
            raise ValueError(f"Invalid frontmatter line in {path}: {line}")
        fields[key] = value.strip()
    require(bool(fields.get("description")), f"Missing description in {path}")
    return fields


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def links(content: str) -> list[tuple[str, str]]:
    return re.findall(r"\[([^\]]*)\]\(([^)]+)\)", content)


def check_normal(normal_md: Path, adapter: Path) -> None:
    content = normal_md.read_text(encoding="utf-8")
    routes = {"网页": "references/browser.md", "桌面": "references/desktop.md", "移动": "references/mobile.md"}
    require(sorted(links(content)) == sorted(routes.items()), "Wrong platform routes")
    guard = "普通任务禁止调用 evolve-ui-tests 或读写 .ui-test-skill/。"
    require(content.count(guard) == 1, "Missing normal skill isolation rule")
    instructions = [content.replace(guard, ""), adapter.read_text(encoding="utf-8")]
    references = normal_md.parent / "references"
    for guide in references.glob("*.md"):
        instructions.append(guide.read_text(encoding="utf-8"))
    browser = (references / "browser.md").read_text(encoding="utf-8")
    require([path for _, path in links(browser)] == ["count.md"], "Missing count guide")
    count = (references / "count.md").read_text(encoding="utf-8")
    targets = {path for _, path in links(count)}
    require(targets == {"count-params.md", "../scripts/count_change.py"}, "Wrong count generator links")
    for token in ("evolve-ui-tests", ".ui-test-skill", "experience.md", "项目经验"):
        require(all(token not in text for text in instructions), f"Unexpected normal skill reference: {token}")


def main() -> None:
    normal = SKILLS / "python-ui-tests"
    evolve = SKILLS / "evolve-ui-tests"
    normal_md = normal / "SKILL.md"
    evolve_md = evolve / "SKILL.md"

    normal_fields = frontmatter_fields(normal_md)
    evolve_fields = frontmatter_fields(evolve_md)
    require(normal_fields.get("name") == "python-ui-tests", "Normal skill name mismatch")
    require("disable-model-invocation" not in normal_fields, "Normal skill must be discoverable")
    require(evolve_fields.get("name") == "evolve-ui-tests", "Evolution skill name mismatch")
    require(evolve_fields.get("disable-model-invocation") == "true", "Evolution skill must be explicit-only")

    for markdown in ROOT.rglob("*.md"):
        if ".ui-test-skill" in markdown.parts:
            continue
        for _, target in links(markdown.read_text(encoding="utf-8")):
            if "://" in target or target.startswith("#"):
                continue
            relative_path = target.split("#", maxsplit=1)[0]
            if relative_path:
                require((markdown.parent / relative_path).is_file(), f"Missing link target {target} from {markdown}")

    for name in ("python-ui-tests", "evolve-ui-tests"):
        adapter = ROOT / ".claude" / "skills" / name / "SKILL.md"
        fields = frontmatter_fields(adapter)
        require(fields.get("name") == name, f"Claude adapter name mismatch for {name}")
        targets = [(adapter.parent / path).resolve() for _, path in links(adapter.read_text(encoding="utf-8"))]
        require(targets == [(SKILLS / name / "SKILL.md").resolve()], f"Wrong Claude target for {name}")
        if name == "evolve-ui-tests":
            require(fields.get("disable-model-invocation") == "true", "Claude evolution adapter must be explicit-only")
        else:
            require("disable-model-invocation" not in fields, "Claude normal skill must be discoverable")
            check_normal(normal_md, adapter)

    for name, skill in (("python-ui-tests", normal), ("evolve-ui-tests", evolve)):
        codex_policy = (skill / "agents" / "openai.yaml").read_text(encoding="utf-8")
        require(bool(re.search(r'(?m)^  display_name: ".+"$', codex_policy)), f"Missing quoted display name for {name}")
        short_description = re.search(r'(?m)^  short_description: "(.+)"$', codex_policy)
        require(short_description is not None, f"Missing quoted short description for {name}")
        require(25 <= len(short_description.group(1)) <= 64, f"Short description length is invalid for {name}")
        interface, separator, policy = codex_policy.rstrip().partition("\npolicy:\n")
        require(interface.startswith("interface:\n") and len(interface.splitlines()) == 4, f"Bad interface for {name}")
        require(bool(re.search(rf'(?m)^  default_prompt: ".*\${name}\b.*"$', interface)), f"Bad prompt for {name}")
        if name == "evolve-ui-tests":
            require(policy == "  allow_implicit_invocation: false", "Codex evolution policy must be explicit-only")
        else:
            require(not separator, "Codex normal skill must be discoverable")

    print("Skill metadata, repository links, platform guides, and explicit invocation policies pass.")


if __name__ == "__main__":
    main()
