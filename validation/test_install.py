import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import install
from validation.check_skills import NAMES, ROOT, SKILLS, check_skills


class InstallTests(unittest.TestCase):
    def setUp(self):
        workspace = TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name).resolve()
        self.target = self.root / "custom skills"

    def cli(self, *args):
        subprocess.run([sys.executable, ROOT / "install.py", *args], cwd=self.root, check=True)

    def test_project_clients(self):
        for client in ("claude", "codex", "pi", "deepseek-harness"):
            with self.subTest(client=client):
                project = self.root / ("业务项目 " + client)
                project.mkdir()
                self.cli("--client", client, "--project", project)
                parent = ".claude" if client == "claude" else ".agents"
                target = project / parent / "skills"
                check_skills(target)
                for name in NAMES:
                    files = install.snapshot(target / name)
                    files.pop(install.STAMP)
                    self.assertEqual(files, install.snapshot(SKILLS / name))
                self.assertEqual(list(project.iterdir()), [project / parent])

    def test_repeat_and_conflict(self):
        self.cli("--skills-dir", self.target)
        normal = self.target / "python-ui-tests" / "SKILL.md"
        timestamp = normal.stat().st_mtime_ns
        self.cli("--skills-dir", self.target)
        self.assertEqual(normal.stat().st_mtime_ns, timestamp)
        (self.target / "evolve-ui-tests" / "local.md").write_text("local")
        normal.parent.joinpath(install.STAMP).unlink()
        before = install.snapshot(self.target)
        with self.assertRaises(ValueError):
            install.install(self.target)
        self.assertEqual(install.snapshot(self.target), before)

    def test_update_and_rollback(self):
        source = self.root / "source"
        for name in NAMES:
            shutil.copytree(SKILLS / name, source / name)
        with patch.object(install, "SKILLS", source):
            install.install(self.target)
            (self.target / "other.md").write_text("other")
            before = install.snapshot(self.target)
            for name in NAMES:
                (source / name / "new.md").write_text("added")
            rename = Path.rename

            def fail_second(path, destination):
                if path.parent.name == "new" and path.name == "evolve-ui-tests":
                    raise PermissionError("simulated failure")
                return rename(path, destination)

            with patch.object(Path, "rename", fail_second), self.assertRaises(PermissionError):
                install.install(self.target)
            self.assertEqual(install.snapshot(self.target), before)
            install.install(self.target)
            for name in NAMES:
                self.assertTrue((self.target / name / "new.md").is_file())
            self.assertEqual((self.target / "other.md").read_text(), "other")
