from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import stat
from pathlib import Path

from validation.check_skills import NAMES, SKILLS, check_skills

CLIENTS = {"claude": ".claude", "codex": ".agents", "pi": ".agents", "deepseek-harness": ".agents"}
STAMP = ".ui-test-skills.sha256"
# LF-normalized Claude redirects shipped in d500b81.
LEGACY = {
    "python-ui-tests": "8cb156046dd80ea5ac6bce3d3cec45f3483d1115177f4600096b32cd7ab2716f",
    "evolve-ui-tests": "6b90e80f67b3b46e070eefcf010222b957ea7b999a6ca3b71c5731ed486ba90f",
}


def check_path(path: Path) -> None:
    if path.is_symlink():
        raise ValueError(f"拒绝通过符号链接安装：{path}")
    if os.name == "nt" and path.exists() and path.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"拒绝通过链接或目录联接安装：{path}")


def snapshot(folder: Path) -> dict[str, bytes]:
    files = {}
    for path in folder.rglob("*"):
        check_path(path)
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError(f"异常文件：{path}")
        if path.suffix == ".pyc" and "__pycache__" in path.relative_to(folder).parts:
            continue
        files[path.relative_to(folder).as_posix()] = path.read_bytes()
    return files


def fingerprint(files: dict[str, bytes]) -> bytes:
    digest = hashlib.sha256()
    for name, data in sorted(files.items()):
        digest.update(name.encode() + b"\0" + hashlib.sha256(data).digest())
    return digest.hexdigest().encode() + b"\n"


def needs_update(folder: Path, source: dict[str, bytes]) -> bool:
    check_path(folder)
    if not folder.exists():
        return True
    if not folder.is_dir():
        raise ValueError(f"目标不是目录：{folder}")
    current = snapshot(folder)
    stamp = current.pop(STAMP, None)
    if current == source:
        return stamp != fingerprint(source)
    if stamp == fingerprint(current) or not current:
        return True
    if current.keys() == {"SKILL.md"}:
        old = current["SKILL.md"].replace(b"\r\n", b"\n")
        if hashlib.sha256(old).hexdigest() == LEGACY.get(folder.name):
            return True
    raise ValueError(f"同名技能已有本地内容，请先移出并核对：{folder}")


def install(target: Path) -> None:
    check_path(target)
    target = target.resolve()
    source = SKILLS.resolve()
    if target == source:
        check_skills(SKILLS)
        print(f"当前项目直接使用源码：{target}")
        return
    if source in target.parents or target in source.parents:
        raise ValueError("安装目录与源码目录重叠")
    check_skills(SKILLS)
    target.mkdir(parents=True, exist_ok=True)
    stage = target / ".ui-test-skills-install"
    try:
        stage.mkdir()
    except FileExistsError:
        raise ValueError(f"正在安装或上次安装中断，请检查：{stage}") from None

    backups = stage / "old"
    pending = stage / "new"
    updates = []
    installed = []
    try:
        backups.mkdir()
        for name in NAMES:
            check_path(SKILLS / name)
            files = snapshot(SKILLS / name)
            if not needs_update(target / name, files):
                continue
            for relative, content in files.items():
                path = pending / name / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
            (pending / name / STAMP).write_bytes(fingerprint(files))
            updates.append(name)
        for name in updates:
            folder = target / name
            if folder.exists():
                folder.rename(backups / name)
            (pending / name).rename(folder)
            installed.append(name)
        check_skills(target)
    except BaseException:
        for name in reversed(installed):
            (target / name).rename(pending / name)
        for name in updates:
            if (backups / name).exists():
                (backups / name).rename(target / name)
        shutil.rmtree(stage)
        raise
    shutil.rmtree(stage)
    result = "已安装或更新 " + ", ".join(installed) if installed else "已是最新"
    print(f"{result}：{target}")


def main() -> None:
    parser = argparse.ArgumentParser(description="将两项 UI 测试技能安装到指定目录")
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--project", type=Path, help="已有业务项目根目录，需指定 --client")
    scope.add_argument("--skills-dir", type=Path, help="直接指定客户端的 skills 目录")
    parser.add_argument("--client", choices=CLIENTS)
    args = parser.parse_args()
    try:
        if args.project:
            if not args.client:
                parser.error("--project 需要 --client")
            project = args.project.expanduser().resolve(strict=True)
            if not project.is_dir():
                parser.error("--project 需要已有目录")
            parent = project / CLIENTS[args.client]
            check_path(parent)
            install(parent / "skills")
        else:
            if args.client:
                parser.error("--skills-dir 直接指定目标，无需 --client")
            install(args.skills_dir.expanduser())
    except (OSError, ValueError, AssertionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
