"""Offline shell integration tests. Only the three entry scripts run from the package."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


REPO = Path(__file__).resolve().parents[1]
LAUNCHER = r'''
printf '%s\0' "$@" >> "$LOG"
printf '\n' >> "$LOG"
if [[ "$1" == "$FAIL_ACTION" ]]; then exit 37; fi
if [[ "$1" == --version ]]; then echo 'hidogV11.2 11.2.0'; fi
'''


def executable(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/bin/bash\n" + body + "\n", encoding="utf-8")
    path.chmod(0o700)


@unittest.skipUnless(os.name == "posix" and Path("/bin/bash").is_file(), "requires Bash")
class AgentPlatformTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        self.home = root / "test home"
        self.home.mkdir()
        self.prefix = self.home / ".local/share/hidog"
        self.active = self.prefix / "bin/hidog"
        self.skills = self.home / ".codex/skills"
        self.target = self.skills / "hidog/SKILL.md"
        self.log = root / "calls"
        self.package = root / "skill package"
        scripts = self.package / "hidog/scripts"
        scripts.mkdir(parents=True)
        self.agent = scripts / "agent.sh"
        self.installer = self.package / "install-skill.sh"
        for path in (self.agent, scripts / "agent-macos.sh", self.installer):
            shutil.copyfile(REPO / path.relative_to(self.package), path)
        (self.package / "hidog/SKILL.md").write_bytes(b"candidate")
        # No real runtime installer, package manager or downloaded binary in this fixture.
        executable(scripts / "install.sh", 'echo install >> "$LOG"; exit 79')
        tools = root / "tools"
        executable(tools / "uname", 'case "$1" in -s) echo "$OS";; -m) echo "$ARCH";; *) exit 2;; esac')
        self.env = dict(HOME=str(self.home), PATH=f"{tools}:/bin:/usr/bin",
                        LOG=str(self.log), OS="Darwin", ARCH="arm64", FAIL_ACTION="")

    def call(self, *args, install=False, status=0):
        script = self.installer if install else self.agent
        self.log.write_bytes(b"")
        result = subprocess.run(["/bin/bash", script, *args], cwd=self.home, env=self.env,
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return [line.rstrip(b"\0").decode().split("\0") for line in self.log.read_bytes().splitlines()]

    def mac_runtime(self):
        pinned = self.prefix / "runtime/ba814dc-s128-mac2/bin/hidog"
        executable(pinned, LAUNCHER)
        self.active.parent.mkdir(parents=True)
        self.active.symlink_to(pinned)

    def test_mac_requires_active_mac2_and_rejects_conflicts(self):
        self.assertEqual(self.call("setup", status=2), [])
        self.mac_runtime()
        self.assertEqual(self.call("--prefix", str(self.home), "check", status=2), [])
        self.assertEqual(self.call("install", status=2), [])
        public = self.home / ".local/bin/hidog"
        executable(public, LAUNCHER)
        self.assertEqual(self.call("check", status=2), [])
        public.unlink()
        old = self.prefix / "runtime/ba814dc-s128-mac1/bin/hidog"
        executable(old, LAUNCHER)
        self.active.unlink()
        self.active.symlink_to(old)
        self.assertEqual(self.call("setup", status=2), [])

    def test_mac_actions_preserve_arguments_and_exit_status(self):
        self.mac_runtime()
        args = ["-i", "R1 * [test].fq.gz", "-o", "新 结果"]
        extra = ["--sample-sheet", "plate 1.tsv", "--abd-design", "design a.json"]
        self.assertEqual(self.call("validate", "--", *args), [["check", *args]])
        self.assertEqual(self.call("run", "--", *args), [args])
        self.assertEqual(self.call("example", "out dir"), [["selftest", "out dir"]])
        self.assertEqual(self.call("check"), [["doctor"]])
        self.assertEqual(self.call("run", "setup", status=2), [])
        self.assertEqual(self.call("analyze", "--sample-sheet", status=2), [])
        self.env["FAIL_ACTION"] = "run"
        self.assertEqual(self.call("analyze", *extra, "--", *args, status=37), [["run", *extra, *args]])

    def test_failed_setup_preserves_old_skill(self):
        self.mac_runtime()
        self.target.parent.mkdir(parents=True)
        self.target.write_bytes(b"previous")
        for action, calls in (("doctor", [["doctor"]]), ("selftest", [["doctor"], ["selftest"]])):
            with self.subTest(action=action):
                self.env["FAIL_ACTION"] = action
                self.assertEqual(self.call("--client", "codex", install=True, status=37), calls)
                self.assertEqual(self.target.read_bytes(), b"previous")
                self.assertEqual(list(self.home.rglob("SKILL.md")), [self.target])

    def test_mac_first_registration_uses_client_directories(self):
        self.mac_runtime()
        for client in ("codex", "claude"):
            self.call("--client", client, install=True)
            target = self.home / f".{client}/skills/hidog/SKILL.md"
            self.assertEqual(target.read_bytes(), b"candidate")
        self.assertFalse((self.home / ".agents/skills/hidog").exists())
        self.assertFalse(list(self.home.rglob("hidog-backup.*")))

    def test_linked_skill_or_candidate_is_preserved(self):
        self.mac_runtime()
        self.skills.mkdir(parents=True)
        elsewhere = self.home / "external"
        elsewhere.mkdir()
        self.target.parent.symlink_to(elsewhere)
        self.assertEqual(self.call("--client", "codex", install=True, status=1), [])
        self.assertTrue(self.target.parent.is_symlink())
        self.assertFalse(list(elsewhere.iterdir()))
        self.target.parent.unlink()
        (self.package / "hidog/link").symlink_to(elsewhere)
        self.assertEqual(self.call("--client", "codex", install=True, status=1), [])
        self.assertFalse(self.target.exists())

    def test_upgrade_backs_up_outside_skills_only_once(self):
        self.mac_runtime()
        self.target.parent.mkdir(parents=True)
        self.target.write_bytes(b"previous")
        self.assertEqual(self.call("--client", "codex", install=True), [["doctor"], ["selftest"]])
        self.assertEqual(self.target.read_bytes(), b"candidate")
        backup, = set(self.home.rglob("SKILL.md")) - {self.target}
        self.assertNotIn(self.skills, backup.parents)
        self.assertEqual(backup.read_bytes(), b"previous")
        self.call("--client", "codex", install=True)
        self.assertEqual(set(self.home.rglob("SKILL.md")), {self.target, backup})
        self.assertEqual(backup.read_bytes(), b"previous")

    def test_existing_shared_skill_is_reused_and_duplicates_blocked(self):
        self.mac_runtime()
        shared = self.home / ".agents/skills/hidog/SKILL.md"
        shared.parent.mkdir(parents=True)
        shared.write_bytes(b"previous")
        self.call("--client", "codex", install=True)
        self.assertEqual(shared.read_bytes(), b"candidate")
        self.assertFalse(self.target.exists())
        self.target.parent.mkdir(parents=True)
        self.target.write_bytes(b"another")
        self.assertEqual(self.call("--client", "codex", install=True, status=1), [])
        self.assertEqual(self.target.read_bytes(), b"another")

    def test_linux_routes_to_core_and_report_interpreter(self):
        self.env.update(OS="Linux", ARCH="x86_64")
        prefix = self.home / "custom prefix"
        launcher = prefix / "bin/hidog"
        executable(launcher, LAUNCHER)
        executable(prefix / "reporting-1.2.0/bin/python", LAUNCHER)
        opts = ["--prefix", str(prefix)]
        args = ["-i", "sample A.fq.gz"]
        self.assertEqual(self.call(*opts, "check"), [["--version"]])
        self.assertEqual(self.call(*opts, "run", *args), [args])
        wrapper = str(self.agent.parent / "analyze.py")
        self.assertEqual(self.call(*opts, "validate", "--", *args),
                         [[wrapper, "--launcher", str(launcher), "--validate-only", "--", *args]])
        self.assertEqual(self.call(*opts, "analyze", "--launcher", "other", status=1), [])

    def test_unsupported_platforms_stop_before_setup(self):
        self.mac_runtime()
        for system, arch in (("Darwin", "x86_64"), ("Linux", "aarch64"), ("FreeBSD", "x86_64")):
            with self.subTest(system=system, arch=arch):
                self.env.update(OS=system, ARCH=arch)
                self.assertEqual(self.call("check", status=1), [])
                self.assertEqual(self.call("--client", "codex", install=True, status=1), [])
                self.assertFalse(self.target.exists())


if __name__ == "__main__":
    unittest.main()
