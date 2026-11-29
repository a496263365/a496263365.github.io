"""Exercise mirror synchronization entirely against temporary local repositories."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/sync-mirror.sh'


class MirrorSyncTests(unittest.TestCase):
    def test_divergent_mirror_becomes_identical_and_sync_is_repeatable(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            def git(*args, cwd=root):
                return subprocess.check_output(['git', *args], cwd=cwd, stderr=subprocess.DEVNULL, text=True).strip()
            git('init', '--bare', 'mirror.git')
            git('init', '-b', 'master', 'source')
            source = root / 'source'
            git('config', 'user.name', 'Test', cwd=source)
            git('config', 'user.email', 'test@example.invalid', cwd=source)
            (source / 'page').write_text('original')
            git('add', '.', cwd=source)
            git('commit', '-m', 'original', cwd=source)
            git('remote', 'add', 'origin', str(root / 'mirror.git'), cwd=source)
            git('push', 'origin', 'master', cwd=source)
            git('clone', '-b', 'master', str(root / 'mirror.git'), 'checkout')
            checkout = root / 'checkout'
            git('config', 'user.name', 'Test', cwd=checkout)
            git('config', 'user.email', 'test@example.invalid', cwd=checkout)
            (checkout / 'mirror-only').write_text('discard this')
            git('add', '.', cwd=checkout)
            git('commit', '-m', 'mirror-only change', cwd=checkout)
            git('push', 'origin', 'master', cwd=checkout)
            (source / 'page').write_text('updated')
            git('commit', '-am', 'source update', cwd=source)
            target = git('rev-parse', 'HEAD', cwd=source)
            env = dict(os.environ, GITHUB_REPOSITORY='lixutian/lixutian.github.io',
                       MIRROR_UPSTREAM_URL=str(source), GITHUB_OUTPUT=str(root / 'output'))
            blocked = subprocess.run(['bash', str(SCRIPT)], cwd=checkout, env=env, capture_output=True)
            self.assertNotEqual(blocked.returncode, 0)
            env['GITHUB_REPOSITORY'] = 'a496263365/a496263365.github.io'
            for _ in range(2):
                subprocess.run(['bash', str(SCRIPT)], cwd=checkout, env=env, check=True, capture_output=True)
                self.assertEqual(git('rev-parse', 'master', cwd=root / 'mirror.git'), target)
                self.assertNotIn('mirror-only', git('ls-tree', '--name-only', 'master', cwd=root / 'mirror.git'))
            self.assertIn('target=' + target, (root / 'output').read_text())
