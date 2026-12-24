import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from readme_twin import commands, differences


class CompareTests(unittest.TestCase):
    def test_reorder_and_comments(self):
        en = commands("```bash\n# Set up\n$ make\nmake test\n```")
        zh = commands("~~~sh\nmake test\n# 构建\nmake\n~~~")
        self.assertEqual(en, {"make": 3, "make test": 4})
        self.assertEqual(differences(en, zh), [])

    def test_other_fences(self):
        self.assertEqual(commands("````markdown\n```bash\nwrong\n```\n````\n"), {})

    def test_multiple_occurrences(self):
        self.assertEqual(commands("~~~zsh\nfoo\nfoo\n~~~~\nbar"), {"foo": 2})

    def test_history_ignores_local_variations(self):
        self.assertEqual(differences({"v2": 1}, {"mirror": 1, "v1": 2, "new": 3},
                                     {"v1": 1, "new": 3}, {"mirror": 1, "v1": 2}), [(2, "v1")])

    def test_git_and_cli(self):
        script = str(Path(__file__).resolve().with_name("readme_twin.py"))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            def git(*args):
                subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)

            def check(*opts):
                return subprocess.run([sys.executable, script, "en.md", "中文.md", *opts],
                                      cwd=root, capture_output=True, text=True)

            def write(name, lines):
                (root / name).write_text(f"```sh\n{lines}\n```\n", encoding="utf-8")

            git("init", "-q")
            write("en.md", "install v1")
            write("中文.md", "install v1\nmirror")
            git("add", ".")
            git("-c", "user.name=test", "-c", "user.email=test@example.invalid",
                "-c", "commit.gpgsign=false", "commit", "-qm", "baseline")
            self.assertEqual(check("--base", "HEAD").returncode, 0)
            write("en.md", "install v2")
            result = check("--base", "HEAD", "--json")
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertEqual(json.loads(result.stdout), [
                dict(file="中文.md", line=2, command="install v1", reason="possibly-stale")])
            self.assertEqual(check("--base", "nonexistent-ref").returncode, 2)
            write("中文.md", "install v2\nmirror")
            self.assertEqual(check("--base", "HEAD").returncode, 0)
            self.assertEqual(check().returncode, 1)

    def test_example(self):
        folder = Path(__file__).parent / "examples"
        def read(name):
            return commands((folder / name).read_text(encoding="utf-8"))
        self.assertEqual(differences(read("README.md"), read("README.zh-CN.md")),
                         [(7, "pip install demo-tool==1.0")])


if __name__ == "__main__":
    unittest.main()
