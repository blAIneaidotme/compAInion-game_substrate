"""Link a DB-free test main with the pinned Ninja xi_map objects in an isolated builder."""
import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.native_trust.review import review

SOURCE = Path('/server')
BUILD = SOURCE / 'build-f1'
PIN = '38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc'
TC = 'src/map/ai/controllers/trust_controller.cpp'


def compile_inputs(out):
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=SOURCE, text=True).strip()
    if head != PIN:
        raise RuntimeError(f'expected {PIN}, got {head}')
    commands = json.loads((BUILD / 'compile_commands.json').read_text())
    entry, = (c for c in commands if c['file'] == str(SOURCE / TC))
    flags = shlex.split(entry['command'])
    flags = flags[:flags.index('-o')] + ['-I', str((SOURCE / TC).parent), '-I', str(out)]
    (out / 'original.cpp').write_bytes(subprocess.check_output(['git', 'show', f'{PIN}:{TC}'], cwd=SOURCE))
    tests = (SOURCE / 'src/test/tests/pathfind_region_tests.cpp').read_text()
    fixture = tests[tests.index('class FlatNavMesh'):tests.index('auto squareWithHole')]
    fixture = fixture.replace('StubOwner(position_t position,', 'StubOwner(position_t& position,')
    fixture = fixture.replace('position_t  position_;', 'position_t& position_;')
    if 'position_t& position_;' not in fixture:
        raise RuntimeError('path owner must update the same position as the Trust')
    (out / 'fixture.inc').write_text(fixture)
    for src in (out / 'original.cpp', Path(__file__).with_name('roam.cpp').resolve()):
        subprocess.run([*flags, '-c', src, '-o', out / (src.stem + '.o')], cwd=BUILD, check=True)


def link(out):
    # Preserve the generated object list and link order. Never relink over xi_map.
    rule = (BUILD / 'build.ninja').read_text().split('build src/map/xi_map: ', 1)[1]
    libs = shlex.split(rule.split('  LINK_LIBRARIES = ', 1)[1].splitlines()[0])
    controller, = (obj for obj in libs if obj.endswith('/trust_controller.cpp.o'))
    for name in ('instrumented', 'baseline'):
        if name == 'baseline':
            libs[libs.index(controller)] = out / 'original.o'
        subprocess.run(['g++', out / 'roam.o', *libs, '-o', out / name], cwd=BUILD, check=True)


class MapObjectsTest(unittest.TestCase):
    def test_native_roam(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            compile_inputs(out)
            link(out)
            env = os.environ.copy()
            for key in ('F1_OWNER_ID', 'F1_JSONL'):
                env.pop(key, None)

            def run(binary='instrumented', *args, **settings):
                result = subprocess.run([out / binary, *args], env={**env, **settings},
                                        cwd=out, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                return result

            baseline = run('baseline').stdout
            self.assertEqual(len(baseline.splitlines()), 12)
            original_files = set(out.iterdir())
            self.assertEqual(run().stdout, baseline)
            self.assertEqual(set(out.iterdir()), original_files)
            trace = out / 'capture.jsonl'
            self.assertEqual(run(F1_JSONL=trace).stdout, baseline)
            self.assertFalse(trace.exists())
            other = out / 'filtered.jsonl'
            self.assertEqual(run(F1_OWNER_ID='8', F1_JSONL=other).stdout, baseline)
            self.assertEqual(other.read_bytes(), b'')
            enabled = dict(F1_OWNER_ID='7', F1_JSONL=trace)
            self.assertEqual(run(**enabled).stdout, baseline)
            raw = trace.read_bytes()
            rows = [json.loads(line) for line in raw.splitlines()]
            self.assertEqual([r['action'] for r in rows],
                             'separate clear hold approach step step warp separate clear hold approach hold'.split())
            # The penultimate sloped step finishes in range, so no path remains
            # to clear on the final in-band tick after the roster changes.
            self.assertIsNone(rows[10]['path_after'])
            self.assertIsNone(rows[11]['path_before'])
            self.assertEqual([r['follow'] for r in rows], [7] * 7 + [11] * 4 + [7])
            self.assertEqual([r['master'] for r in rows], [7] * 12)
            self.assertTrue(all(e['relationship'] == 'match' for e in review(raw.splitlines())))
            for i, (row, state) in enumerate(zip(rows, baseline.splitlines(), strict=True)):
                fields = state.split()
                self.assertEqual(row['trust'], int(fields[0]))
                self.assertEqual(row['seq'], i + 1)
                self.assertEqual(row['tick_us'] - rows[0]['tick_us'], i * 400000)
                for xyz, value in zip(row['after'], fields[1:4], strict=True):
                    self.assertAlmostEqual(xyz, float.fromhex(value), delta=1e-5)
                self.assertEqual(row['path_after'] is not None, fields[6] == '1')
                self.assertEqual(row['chunks_after'], int(fields[7]))
            self.assertEqual([r['path_result'] for r in rows],
                             [True, None, None, True, None, None, None, True, None, None, True, None])
            self.assertIn('disabled', run(**enabled).stderr)
            self.assertEqual(trace.read_bytes(), raw)
            limited = out / 'limit.jsonl'
            self.assertIn('limit reached', run('instrumented', 'long', F1_OWNER_ID='7', F1_JSONL=limited).stderr)
            events = list(review(limited.read_bytes().splitlines()))
            self.assertEqual(len(events), 4500)
            print('12 matching states, SHA256', hashlib.sha256(baseline.encode()).hexdigest())
            print('12 relationships, owner filter, exclusive create and 4500/4501 cap verified')


if __name__ == '__main__':
    unittest.main()
