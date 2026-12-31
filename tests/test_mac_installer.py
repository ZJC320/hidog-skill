"""Offline Mac bootstrap checks. No network requests or real package managers."""
import hashlib
import io
import os
from pathlib import Path
import platform
import re
import subprocess
import tarfile
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'hidog/scripts'
VERSION = '11.2.0-rc.5-preview.1'


@unittest.skipUnless(platform.system() == 'Darwin' and platform.machine() == 'arm64'
                     and int(platform.mac_ver()[0].split('.')[0]) >= 14, 'Apple Silicon macOS 14+')
class MacInstallerTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.home = Path(work.name).resolve() / 'clean home'
        self.home.mkdir()
        self.prefix = self.home / '.local/share/hidog'
        self.command = self.home / '.local/bin/hidog'
        self.archive = self.home / 'test.tar.gz'
        self.script = self.home / 'install-macos.sh'
        self.script.write_bytes((SCRIPTS / 'install-macos.sh').read_bytes())

    def fixture(self, failure=False, unsafe=False):
        files = {'bootstrap/install-python.sh': 'exit 0',
                 'bootstrap/install-tools.sh': 'exit 0',
                 f'runtime/mac-{VERSION}/bin/hidog':
                     '#!/bin/bash\nif [[ $1 == selftest ]]; then ' +
                     ('exit 35' if failure else 'echo SELFTEST PASS') + '; fi\n'}
        if unsafe:
            files['bootstrap/../escape'] = 'test'
        with tarfile.open(self.archive, 'w:gz') as tar:
            for name, text in files.items():
                entry = tarfile.TarInfo(name)
                entry.size, entry.mode = len(text), 0o755
                tar.addfile(entry, io.BytesIO(text.encode()))
        digest = hashlib.sha256(self.archive.read_bytes()).hexdigest()
        self.script.write_text(re.sub(r'(?m)^digest=[a-f0-9]{64}$', 'digest=' + digest,
                                      self.script.read_text()))

    def invoke(self):
        return subprocess.run(['/bin/bash', self.script, self.archive], text=True, capture_output=True,
                              env={'HOME': str(self.home), 'PATH': '/usr/bin:/bin'}, timeout=20)

    def test_bad_sha_rejected_before_extraction(self):
        self.archive.write_bytes(b'corrupt')
        result = self.invoke()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('SHA-256 mismatch', result.stderr)
        self.assertFalse(self.command.is_symlink())

    def test_traversal_rejected(self):
        self.fixture(unsafe=True)
        result = self.invoke()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Unexpected archive path', result.stderr)
        self.assertFalse(self.command.is_symlink())

    def test_failed_selftest_preserves_diagnostics_and_allows_retry(self):
        self.fixture(failure=True)
        result = self.invoke()
        self.assertEqual(result.returncode, 35, result.stderr)
        self.assertFalse(self.command.is_symlink())
        self.assertFalse((self.prefix / 'bin/hidog').is_symlink())
        self.assertTrue(list((self.prefix / 'macos').glob('failed.*/release/selftests/setup.*')))
        self.fixture()
        for _ in range(2):
            result = self.invoke()
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('SELFTEST PASS', result.stdout)
            self.assertTrue(self.command.samefile(self.prefix / 'bin/hidog'))

    def test_existing_command_preserved(self):
        self.command.parent.mkdir(parents=True)
        self.command.write_text('other software')
        result = self.invoke()
        self.assertIn('Preserving existing command', result.stderr)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.command.read_text(), 'other software')
        self.assertFalse(self.prefix.exists())
