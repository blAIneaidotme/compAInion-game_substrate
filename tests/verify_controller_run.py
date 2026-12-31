"""Read-only check of the December 30–31 DualSense Edge rehearsals, without a game."""
import hashlib
from itertools import islice
import json
from pathlib import Path
import sqlite3
import sys
import unittest


class ControllerRun(unittest.TestCase):
    def test_desktop_rehearsal(self):
        root = Path(sys.argv[1]).resolve()
        with (root/'checks/controller-5u599js2.jsonl').open('rb') as f:
            lines = list(islice(f, 218))
        self.assertEqual(hashlib.sha256(b''.join(lines)).hexdigest(),
                         '499b0f71b8d7939e43ec0caaae64afdc81f8555d2f08a20a1d7a6ceb8d8674b6')
        rows = [json.loads(line) for line in lines]
        self.assertTrue(all(r['kind']=='rehearsal' for r in rows))
        self.assertEqual({r['device_family'] for r in rows if r['attached']}, {'DualSense Edge'})
        self.assertEqual([rows[i]['phase'] for i in (2, 3, 5, 6)],
                         ['pending', 'menu', 'drain', 'idle'])
        self.assertFalse(rows[5]['attached'])
        self.assertEqual(rows[5]['simulations'], 0)
        self.assertEqual(len({r['choice'] for r in rows if r['page']=='wheel'}), 8)
        self.assertEqual(rows[103]['choice'], 'hud.display_profile')
        self.assertEqual(rows[180]['choice'], 'formation.spread')
        self.assertEqual(rows[181]['page'], 'wheel')
        self.assertEqual(rows[180]['simulations'], rows[181]['simulations'])
        self.assertGreater(rows[110]['downstream'], rows[108]['downstream'])
        self.assertEqual(rows[110]['phase'], 'idle')
        events = [(a, b) for a, b in zip(rows, rows[1:]) if b['simulations'] > a['simulations']]
        self.assertEqual([b['layout'] for _, b in events], ['roles', 'spread', 'close'])

        self.verify_operations(root, events, 1, 27,
                               '31ed3b9e8c8fac8ef07e0a327c48a64ee04d20894f218a511fa010ce559c14e6')

    def test_linux_trigger_rehearsal(self):
        root = Path(sys.argv[1]).resolve()
        with (root/'checks/controller-lnptioyu.jsonl').open('rb') as f:
            lines = list(islice(f, 107))
        self.assertEqual(hashlib.sha256(b''.join(lines)).hexdigest(),
                         'adfb16bb238520e093e9990c59b19c1e63a7fae30362a05f772a4e53f6dd38c7')
        rows = [json.loads(line) for line in lines]
        self.assertTrue(all(r['kind']=='rehearsal' and r['backend']=='linux' and
                            r['device_family']=='DualSense Edge' for r in rows))
        self.assertEqual(rows[3]['page'], 'wheel')
        self.assertEqual(rows[3]['activation'], ['lb','lt','rb','rt'])
        self.assertEqual(rows[12]['section'], 'HUD')
        self.assertEqual(rows[54]['hud'], 'Expanded')
        self.assertEqual(rows[55]['page'], 'wheel')
        self.assertEqual(rows[59]['choice'], 'formation.spread')
        self.assertEqual(rows[60]['page'], 'wheel')
        self.assertEqual(rows[60]['simulations'], 0)
        self.assertEqual(rows[64]['downstream'], 0)
        self.assertEqual(rows[66]['downstream'], 2)
        events = [(a, b) for a, b in zip(rows, rows[1:]) if b['simulations'] > a['simulations']]
        self.assertEqual([b['layout'] for _, b in events], ['spread', 'close'])
        self.verify_operations(root, events, 28, 45,
                               '08d05aa8db65c51a0a1650af3c63156f3428e85b4fdcc6f9ca702570ab3a56c0')

    def test_linux_disconnect_and_focus(self):
        root = Path(sys.argv[1]).resolve()
        with (root/'checks/controller-eiu9ll9d.jsonl').open('rb') as f:
            lines = list(islice(f, 70))
        self.assertEqual(hashlib.sha256(b''.join(lines)).hexdigest(),
                         '11bed2c035998038ac10538eedeeefe7f961c97c6ba793eb26360b48bc7fda12')
        rows = [json.loads(line) for line in lines]
        self.assertTrue(all(r['kind']=='rehearsal' and r['backend']=='linux'
                            and r['simulations']==0 for r in rows))
        self.assertEqual(rows[4]['page'], 'wheel')
        self.assertFalse(rows[5]['attached'])
        self.assertEqual(rows[5]['page'], 'hud')
        self.assertTrue(rows[6]['attached'] and rows[6]['armed'])
        self.assertEqual(rows[9]['page'], 'wheel')
        self.assertFalse(rows[10]['focused'] or rows[10]['armed'])
        self.assertEqual(rows[10]['page'], 'hud')
        self.assertEqual(rows[62]['choice'], 'controller.hold_duration')
        self.assertEqual((rows[62]['hold_ms'], rows[63]['hold_ms']), (500, 650))
        self.assertEqual(rows[67]['phase'], 'pending')
        self.assertEqual((rows[68]['page'], rows[68]['hold_ms']), ('wheel', 650))

    def verify_operations(self, root, events, first, last, digest):
        db = sqlite3.connect((root/'operations.sqlite').as_uri()+'?mode=ro', uri=True)
        self.addCleanup(db.close)
        ledger = db.execute('SELECT id,operation,at,owner,state,detail FROM event '
                            'WHERE id BETWEEN ? AND ? ORDER BY id', (first, last)).fetchall()
        encoded = json.dumps(ledger, separators=(',', ':')).encode()
        self.assertEqual(hashlib.sha256(encoded).hexdigest(), digest)
        for i, (before, after) in enumerate(events):
            self.assertTrue(before['focused'] and before['attached'])
            self.assertEqual(before['choice'], 'formation.'+after['layout'])
            self.assertEqual(after['outcome'], 'confirmed')
            batch = ledger[i*9:(i+1)*9]
            self.assertEqual([r[4] for r in batch], [
                'selected', 'received', 'reserved', 'measured', 'validated', 'linked',
                'authorized', 'sent', 'confirmed'])
            info = {r[4]: json.loads(r[5]) for r in batch}
            self.assertEqual(info['selected'], dict(command=before['choice'], source='controller'))
            self.assertEqual(info['validated']['choice'], after['layout'])
            self.assertEqual({batch[j][1] for j in (1,4,6,7,8)}, {info['linked']['operation_id']})
            self.assertGreater(info['confirmed']['revision'], info['authorized']['revision'])


if __name__ == '__main__':
    unittest.main(argv=sys.argv[:1])
