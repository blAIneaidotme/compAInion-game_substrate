"""Opt-in compile test. Exercise the pinned formation block with fake path operations."""
import json
import os
from pathlib import Path
import shlex
import subprocess
import tempfile
import unittest

from tools.native_trust.review import review


TOOLS = Path(__file__).resolve().parents[1] / 'tools/native_trust'
CONTROLLER = Path('src/map/ai/controllers/trust_controller.cpp')

HARNESS = r'''
#include <chrono>
#include <cmath>
#include <iostream>
#include <vector>
#include <string>
using uint8 = unsigned char;
struct position_t { float x{}, y{}, z{}; unsigned rotation{}; };
#include "f1_trace.h"
float distance(position_t a, position_t b) { return std::hypot(a.x-b.x, a.y-b.y, a.z-b.z); }
unsigned worldAngle(position_t, position_t) { return 0; }
position_t nearPosition(position_t p, float r, float) { p.x += r; return p; }
constexpr int PATHFLAG_RUN = 1;
constexpr float RoamDistance = 3, WarpDistance = 30;
struct Path {
    bool valid = true, success = true, active = false;
    position_t dest{};
    bool IsFollowingPath() const { return active; }
    position_t GetDestination() const { if (!active) std::abort(); return dest; }
    int ChunkCount() const { return active; }
    bool ValidPosition(position_t) { std::cout << "V"; return valid; }
    bool PathTo(position_t p, int) { std::cout << "T"; dest=p; return active=success; }
    bool PathAround(position_t p, float, int) { std::cout << "A"; dest=p; return active=success; }
    void FollowPath(auto) { std::cout << "F"; }
    void StepTo(position_t, bool) { std::cout << "S"; }
    void WarpTo(position_t) { std::cout << "W"; active=false; }
    void Clear() { std::cout << "C"; active=false; }
};
struct AI { Path* PathFind; };
struct CBattleEntity {
    unsigned id;
    struct { position_t p; } loc{};
    AI* PAI{};
    CBattleEntity* PMaster{};
    std::vector<CBattleEntity*> PTrusts{};
    unsigned speed = 1;
    unsigned GetSpeed() const { return speed; }
    unsigned getZone() const { return 100; }
    std::string getName() const { return "Test\"\\\n"; }
};
using CCharEntity = CBattleEntity;
struct CTrustController {
    CBattleEntity* POwner;
    uint8 GetPartyPosition() const;
    void run(auto m_Tick) {
        auto* PMaster = POwner->PMaster;
        // FORMATION
    }
};
#define TracyZoneScoped
// LOOKUP
int main(int argc, char**) {
    Path path;
    AI ai{&path};
    CBattleEntity m{7}, first{11}, second{12}, last{13};
    m.PTrusts = {&first, &second, &last};
    auto tick = std::chrono::steady_clock::now();
    auto test = [&](CBattleEntity& trust, float gap) {
        trust.PAI = &ai;
        trust.PMaster = &m;
        trust.loc.p.x = gap;
        tick += std::chrono::milliseconds(400);
        CTrustController{&trust}.run(tick);
        trust.loc.p.x = 0;
        std::cout << '|';
    };
    if (argc > 1) {
        for (int i=0; i<4501; ++i) test(first, 2);
        return 0;
    }
    test(first, 0.5); test(first, 1); test(first, 2);
    test(second, 1.5); test(second, 3.5); test(last, 4);
    path.success = false;
    test(last, 4); test(first, 9); test(first, 30); test(first, 31);
    test(first, 0); path.valid = false; test(first, 0);
    first.speed = 0; test(first, 8);
    m.PTrusts = {&first, &last}; test(last, 2);
    m.PTrusts = {&last}; test(last, 2);
    m.PTrusts.clear(); test(last, 2);
    m.id = 8; test(first, 8);
}
'''


@unittest.skipUnless(os.environ.get('LSB_SOURCE'), 'set LSB_SOURCE for pinned C++ probe test')
class NativeProbeTest(unittest.TestCase):
    def test_roam_calls_and_capture(self):
        source = (Path(os.environ['LSB_SOURCE']) / CONTROLLER).read_text()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            copy = root / CONTROLLER
            copy.parent.mkdir(parents=True)
            copy.write_text(source)
            subprocess.run(['git', 'apply', TOOLS / 'f1.patch'], cwd=root, check=True)
            env = os.environ.copy()
            for key in ('F1_OWNER_ID', 'F1_JSONL'):
                env.pop(key, None)

            def build(code):
                block = code[code.index('    const uint8          currentPartyPos'):code.index('    if (POwner->CanRest()')]
                lookup = code[code.index('auto CTrustController::GetPartyPosition()'):].split('\n}', 1)[0] + '\n}'
                harness = HARNESS.replace('// FORMATION', block).replace('// LOOKUP', lookup)
                subprocess.run([os.environ.get('CXX', 'g++'), *shlex.split(env.get('CXXFLAGS', '')),
                                '-std=c++23', '-I', TOOLS, '-x', 'c++', '-', '-o', root / 'probe'],
                               input=harness, text=True, check=True)

            def run(*args, **settings):
                return subprocess.run([root / 'probe', *args], env={**env, **settings}, check=True,
                                      capture_output=True, text=True)

            build(source)
            baseline = run().stdout
            build(copy.read_text())
            trace = root / 'trace.jsonl'
            self.assertEqual(run(F1_JSONL=trace).stdout, baseline)
            self.assertFalse(trace.exists())
            other = root / 'other.jsonl'
            self.assertEqual(run(F1_JSONL=other, F1_OWNER_ID='9').stdout, baseline)
            self.assertEqual(other.read_bytes(), b'')
            self.assertEqual(run(F1_JSONL=trace, F1_OWNER_ID='7').stdout, baseline)
            rows = [json.loads(line) for line in trace.read_text().splitlines()]
            self.assertEqual([r['action'] for r in rows],
                             'separate clear hold hold hold approach step step step warp separate separate approach hold hold hold'.split())
            self.assertEqual([r['follow'] for r in rows], [7,7,7,11,11,12,12,7,7,7,7,7,7,11,7,7])
            self.assertEqual(rows[0]['goal'], [2, 0, 0])
            self.assertEqual(rows[1]['path_before'], rows[0]['goal'])
            self.assertIsNone(rows[1]['path_after'])
            self.assertTrue(rows[5]['path_result'])
            self.assertFalse(rows[6]['path_result'])
            self.assertIsNone(rows[7]['path_result'])
            self.assertFalse(rows[10]['path_result'])
            self.assertFalse(rows[11]['valid'])
            self.assertIsNone(rows[11]['path_result'])
            self.assertEqual(rows[13]['order'], [11, 13])
            self.assertEqual(rows[-1]['order'], [])
            self.assertEqual(rows[0]['name'], 'Test"\\\n')
            events = list(review(trace.read_text().splitlines()))
            self.assertEqual([r['relationship'] for r in events], ['match'] * 15 + ['absent'])
            original = trace.read_bytes()
            self.assertIn('disabled', run(F1_JSONL=trace, F1_OWNER_ID='7').stderr)
            self.assertEqual(trace.read_bytes(), original)
            limited = root / 'limited.jsonl'
            self.assertIn('limit reached', run('limit', F1_JSONL=limited, F1_OWNER_ID='7').stderr)
            self.assertEqual(len(limited.read_bytes().splitlines()), 4500)
