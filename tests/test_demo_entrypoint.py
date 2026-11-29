"""Cold reviewer command and real file-URL navigation, using only public sources."""
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from urllib.parse import unquote, urljoin, urlsplit
from urllib.request import url2pathname, urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import demo
from reviewer_output import retained_transaction_page, scratch_parent


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links = []
        self.ids = set()
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.add(attrs['id'])
        if tag == 'a' and 'href' in attrs:
            self.links.append(attrs['href'])


def walk_local_links(root):
    """Follow every HTML href as a file URL, including fragment destinations."""
    pages = {path: Page(path.read_text(encoding='utf-8'))
             for path in root.rglob('*.html')}
    count = 0
    for path, page in pages.items():
        for href in page.links:
            parsed = urlsplit(href)
            assert not parsed.scheme and not parsed.netloc and not parsed.query, href
            assert not parsed.path.startswith('/') and '\\' not in href, href
            target_url = urljoin(path.as_uri(), href)
            resolved = urlsplit(target_url)
            target = Path(url2pathname(resolved.path)).resolve(strict=True)
            assert target.is_relative_to(root.resolve()), href
            assert target.is_file(), f'Link opens a directory, not a record: {href}'
            if resolved.fragment:
                assert target in pages, href
                assert unquote(resolved.fragment) in pages[target].ids, href
            with urlopen(target.as_uri()) as opened:
                assert opened.read() == target.read_bytes(), href
            count += 1
    return len(pages), count


class DemoEntrypointTests(unittest.TestCase):
    def test_ordinary_pending_and_scripted_disposition_remain_distinct(self):
        with tempfile.TemporaryDirectory(dir=scratch_parent()) as scratch:
            store = Path(scratch) / 'store'
            demo.new_store(store)
            demo.register_capture(store)
            for expected in ('PENDING: no human decision recorded.',
                             'SCRIPTED: recorded fixture disposition APPROVE.'):
                snapshot = json.loads(demo.checked('report', '--store', store,
                    '--view', 'transaction', '--transaction-id', demo.CAPTURE, '--format', 'json'))
                before = demo.file_digests(store)
                with mock.patch.object(demo, 'production_main', side_effect=AssertionError('no replay')):
                    page = retained_transaction_page(snapshot,
                        member_prefix=f'store/transactions/{demo.CAPTURE}',
                        snapshot_name=f'transaction-{demo.CAPTURE}.json', scripted_actor=demo.ACTOR)
                self.assertIn(expected, page)
                self.assertEqual(demo.file_digests(store), before)
                if expected.startswith('PENDING'):
                    self.assertNotIn('href="store/transactions/' + demo.CAPTURE + '/review/human_decision.json"', page)
                    self.assertNotIn('SCRIPTED: recorded fixture disposition', page)
                    self.assertFalse((store / 'transactions' / demo.CAPTURE / 'review/human_decision.json').exists())
                    demo.decide(store, demo.CAPTURE, time='2026-10-18T10:00:02Z')
                else:
                    self.assertIn('No actual human acceptance.', page)
                    self.assertIn('href="store/transactions/' + demo.CAPTURE + '/review/human_decision.json"', page)
                    self.assertNotIn('PENDING: no human decision recorded.', page)

    def test_clean_sources_documented_command_and_offline_links(self):
        with tempfile.TemporaryDirectory(dir=scratch_parent()) as scratch:
            root = Path(scratch)
            checkout = root / 'clean sources'
            checkout.mkdir()
            # Explicit runtime closure: no untracked evidence, installed package,
            # prior demo output or developer test setup can satisfy this run.
            for name in ('demo.py', 'reviewer_output.py'):
                shutil.copyfile(ROOT / name, checkout / name)
            for name in ('src', 'fixtures'):
                shutil.copytree(ROOT / name, checkout / name,
                                ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
            self.assertFalse((checkout / 'evidence').exists())
            env = os.environ.copy()
            for name in ('REVIEWER_TEST_ROOT', 'PYTHONPATH', 'PYTHONHOME'):
                env.pop(name, None)
            output = checkout / 'fresh ordinary output'
            command = [sys.executable, '-S', '-B', 'demo.py', '--output', output.name]
            result = subprocess.run(command, cwd=checkout, env=env,
                                    capture_output=True, text=True, timeout=120)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, '')
            self.assertFalse((checkout / 'evidence').exists())
            summary = json.loads((output / 'summary.json').read_bytes())
            self.assertEqual(summary, json.loads(result.stdout))
            self.assertFalse(summary['provider_invoked'])
            self.assertEqual(summary['review_decision'], 'SCRIPTED_NOT_THOMAS_APPROVAL')
            self.assertEqual(summary['resolved_finding_ids'], [])
            for kind in ('directory', 'zip'):
                refusal = summary['missing_evidence'][kind]
                self.assertEqual(refusal['exit_code'], 3)
                self.assertIn('PACKAGE_TOPOLOGY_INVALID', refusal['verifier_result'])
            pages, links = walk_local_links(output)
            self.assertGreaterEqual(pages, 14)
            self.assertGreater(links, 188)
            report = (output / 'review.html').read_text(encoding='utf-8')
            self.assertNotIn('href="/', report)
            self.assertIn('Review evidence and decision:', report)
            parent = (output / f'transaction-{demo.PARENT}.html').read_text(encoding='utf-8')
            self.assertIn('SCRIPTED', parent)
            self.assertIn('REQUEST_REPAIR', parent)
            self.assertIn('F-SCRIPTED-ADVISORY-001', parent)
            self.assertIn('OPEN', parent)
            self.assertIn('No specific source citation was recorded', parent)
            self.assertIn('INJECTED_SYNTHETIC_ADVISORY_NOT_AI_DISCOVERED', parent)
            self.assertIn((checkout / 'fixtures/source.txt').read_text(), parent)
            for txid in (demo.CAPTURE, demo.PARENT, demo.CHILD, demo.RECOVERY):
                retained = output / 'store/transactions' / txid / 'quarantine/source.bin'
                self.assertEqual(retained.read_bytes(), (checkout / 'fixtures/source.txt').read_bytes())
            before = demo.file_digests(output)
            repeated = subprocess.run(command, cwd=checkout, env=env,
                                      capture_output=True, text=True, timeout=10)
            self.assertNotEqual(repeated.returncode, 0)
            self.assertIn('FileExistsError', repeated.stderr)
            self.assertEqual(demo.file_digests(output), before)


if __name__ == '__main__':
    unittest.main()
