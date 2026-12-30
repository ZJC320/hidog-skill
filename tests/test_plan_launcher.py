"""Local plans from the Skill are bound to the selected HiDOG executable."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'hidog/scripts'))
import prepare_analysis as plans


class PlanLauncherTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.active = self.root / 'active'
        self.active.touch()
        self.other = self.root / 'other'
        self.other.touch()
        env = patch.dict(os.environ, HIDOG_AGENT_LAUNCHER=str(self.active))
        env.start()
        self.addCleanup(env.stop)

    def test_manifest_cannot_select_a_launcher(self):
        manifest = dict(project=str(self.root), library='lib', arguments=[], launcher=str(self.other))
        with patch.object(plans.subprocess, 'check_output') as call:
            with self.assertRaisesRegex(ValueError, 'active HiDOG'):
                plans.prepare(manifest, self.root / 'prep')
            call.assert_not_called()

    def test_matching_digest_does_not_authorize_another_launcher(self):
        plan = dict(launcher=str(self.other), files={}, arguments=[])
        path = self.root / 'plan.json'
        path.write_text(json.dumps(plan), encoding='utf-8')
        with patch.object(plans.subprocess, 'call') as call:
            with self.assertRaisesRegex(ValueError, 'active HiDOG'):
                plans.run(path, plans.fingerprint(plan))
            call.assert_not_called()

    def test_preparation_uses_active_launcher_by_default(self):
        manifest = dict(project=str(self.root), library='lib', arguments=[])
        with patch.object(plans.subprocess, 'check_output', side_effect=ValueError('stop')) as call:
            with self.assertRaisesRegex(ValueError, 'stop'):
                plans.prepare(manifest, self.root / 'prep')
            call.assert_called_once_with([str(self.active), '--help'], text=True)

    def test_attached_output_cannot_bypass_manifest(self):
        manifest = dict(project=str(self.root), library='lib', arguments=['-oexisting'])
        with self.assertRaisesRegex(ValueError, 'manifest.output'):
            plans.prepare(manifest, self.root / 'prep')
