from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
import tempfile
import unittest

import kit
import clean


class CleanTests(unittest.TestCase):
    def test_only_stale_pictures_copied_logs_and_old_deployments_are_removed(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            now = datetime.now(timezone.utc)

            def write(name, age=0, content='data'):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
                t = (now - timedelta(days=age)).timestamp()
                os.utime(path, (t, t))
                return path

            runs = 'local/runs/20261201T120000Z-smoke'
            old = write(runs + '/screens/screen.png', 8)
            kept = [write(runs + '/result.json', 8), write(runs + '/screens/new.png', 6)]
            held = '20261201T130000Z-smoke'
            kept.append(write(f'local/runs/{held}/screens/a.png', 10))
            write('backlog/tasks/task-1.md', content=f'---\nstatus: In Progress\n---\n{held}')
            write('backlog/tasks/task-2.md', content=f'---\nstatus: Done\n---\n{Path(runs).name}')
            copies = [write(f'local/backups/before-deploy-2026120{n}T120000Z/copy.txt') for n in range(1, 7)]
            kept.extend(copies[1:])
            kept.extend(write(f'local/backups/{name}/old.png', 21) for name in ['registry', 'history', 'river-map', 'original-descriptors'])
            log = 'warnings.2026-12-01.14-00-00.txt'
            copied = write('logs/' + log)
            kept += [write(runs + '/logs/' + log), write('logs/scarlog.2026-12-01.14-00-00.txt', content='different')]
            write(runs + '/logs/scarlog.2026-12-01.14-00-00.txt', content='Hedgefire-TEST|T120000|')
            plan = clean.plan(root, now, root / 'logs')
            self.assertEqual({item.path for item in plan}, {old, copies[0].parent, copied})
            self.assertTrue(all(item.path.exists() for item in plan))
            clean.apply(root, plan, root / 'logs')
            self.assertFalse(any(item.path.exists() for item in plan))
            self.assertTrue(all(path.exists() for path in kept))
