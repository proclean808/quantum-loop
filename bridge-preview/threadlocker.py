"""Local conversation-metadata registry. No network or model API required."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest


def ingest(source, root):
    raw = Path(source).read_bytes()
    rows = json.loads(raw)
    if not isinstance(rows, list):
        raise ValueError('Expected a list of conversation metadata records')
    root = Path(root)
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    count = 0
    for row in rows:
        if not isinstance(row, dict):
            continue
        cid, sid = row.get('conversation_id'), row.get('share_id') or row.get('id')
        if not all(isinstance(x, str) and x for x in (cid, sid)):
            continue
        key = hashlib.sha256(json.dumps([cid, sid]).encode()).hexdigest()
        record = {'conversation_id': cid, 'share_id': sid, 'source_sha256': hashlib.sha256(raw).hexdigest(), 'status': 'metadata_only'}
        target = root / (key + '.json')
        with tempfile.NamedTemporaryFile(dir=root, delete=False, mode='w') as tmp:
            name = tmp.name
            json.dump(record, tmp, sort_keys=True)
            tmp.flush()
            os.fsync(tmp.fileno())
        try:
            os.link(name, target)
            count += 1
        except FileExistsError:
            pass
        finally:
            os.unlink(name)
    return count


class SmokeTests(unittest.TestCase):
    def test_ingest_and_dedup(self):
        with tempfile.TemporaryDirectory() as d:
            source = Path(d) / 'input.json'
            root = Path(d) / 'registry'
            source.write_text(json.dumps([{'conversation_id': 'demo', 'id': 'share-demo'}, {'invalid': True}]))
            self.assertEqual(ingest(source, root), 1)
            self.assertEqual(ingest(source, root), 0)
            records = list(root.glob('*.json'))
            self.assertEqual(len(records), 1)
            record = json.loads(records[0].read_text())
            self.assertEqual(record['source_sha256'], hashlib.sha256(source.read_bytes()).hexdigest())
            self.assertEqual(record['status'], 'metadata_only')
            self.assertEqual(records[0].stat().st_mode & 0o777, 0o600)

    def test_invalid_input(self):
        with tempfile.TemporaryDirectory() as d:
            source = Path(d) / 'input.json'
            source.write_text('{}')
            with self.assertRaises(ValueError):
                ingest(source, Path(d) / 'registry')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', nargs='?')
    parser.add_argument('--root', default='registry')
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        unittest.main(argv=['threadlocker'], verbosity=2)
    elif args.source:
        print(json.dumps({'new_records': ingest(args.source, args.root)}))
    else:
        parser.error('Specify a source JSON file or --self-test')
