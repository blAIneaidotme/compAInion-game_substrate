"""Isolated F1 experiment. Default is measurement only. No free-form game input."""
import argparse
from contextlib import ExitStack
import re
from pathlib import Path
import subprocess
import time

from compainion_config.model import CompanionIdentity
from compainion_cognition.formation import FormationPolicy, GAPS
from compainion_cognition.local import Local
from compainion_cognition.runtime import Audit, Budget, Context, Declined, Engine, Observation, Request
from tools.cognitive_benchmark import MODELS, available, emit, resources
from tools.cognitive_report import p95
from tools.cognitive_selection import cases
from tools.native_trust.observe_f1 import cadence, read_trace, recent

ROOT = Path(__file__).resolve().parents[2]
F1 = ROOT.parents[1] / 'project_data/psms/games/final_fantasy_xi/runtime/cgs-f1-test'
ROLES = {'kupipi': 'healer', 'naji': 'fighter'}
CODES = dict(file=13, columns=24, arc=33, close=42, spread=55, roles=63)
TRIAL = ('Keep our healer in the rear.', 'Give the party more room.')
PROFILES = (
    Context(CompanionIdentity('Guard', 'guard'), 1, 'Formal guard', ('Meet at the red gate.', 'We camped.')),
    Context(CompanionIdentity('Scout', 'scout'), 1, 'Cheerful scout', ('Meet at the blue dock.', 'I like tea.')),
)


def verified_window():
    def read(*args):
        return subprocess.check_output(['xdotool', *args], text=True, timeout=2).strip()
    win = read('search', '--onlyvisible', '--name', '^FINAL FANTASY XI$')
    if not win.isdecimal():
        raise Declined('need one F1 window')
    pid = read('getwindowpid', win)
    if not pid.isdecimal():
        raise Declined('invalid window owner')
    proc = Path('/proc') / pid
    if ((proc/'comm').read_text().strip() != 'xiloader.exe' or
            f' {F1}/client ' not in (proc/'mountinfo').read_text()):
        raise Declined('wrong overlay')
    return win, pid


def command(proposal):
    mode = proposal.choice
    if (mode not in CODES or type(proposal.spacing) is not int or
            proposal.spacing != CODES[mode] % 10 or proposal.request.autonomous):
        raise Declined('invalid F1 selection')
    # Use the pinned Lua defaults for the two trial modes to limit input time.
    return f'/say !form {mode}' if mode in ('roles','spread') else f'/say !form {mode} {proposal.spacing}'


class Trial:
    def __init__(self, trace):
        match = re.fullmatch(r'(cgs-f1-governed-[0-9]+)-[0-9]{8}T[0-9]{6}Z.jsonl', trace.name)
        if trace.resolve().parent != F1/'traces' or trace.is_symlink() or not match:
            raise Declined('wrong trace location')
        template = ('{{.State.Running}} {{range .Config.Env}}'
                    '{{if eq (index (split . "=") 0) "F1_JSONL"}}{{.}}{{end}}{{end}}')
        binding = subprocess.check_output(['podman', 'inspect', match[1], '--format', template],
                                          text=True, timeout=4).strip()
        if binding != 'true F1_JSONL=/traces/' + trace.name:
            raise Declined('inactive F1 trace')
        self.path = trace
        self.session = trace.name
        self.offset = time.monotonic() - time.time()
        self.window = verified_window()
        self.inode = trace.stat().st_ino

    def observe(self):
        if self.path.stat().st_ino != self.inode:
            raise Declined('replaced trace')
        a, b = recent(self.path)
        roster = tuple((str(key), ROLES[name]) for key,name in b.roster)
        ready = a.state == b.state and b.state in ('native', 'settled')
        obs = Observation(self.session, b.sequence, b.stamp+self.offset, roster, tuple(CODES), ready)
        return obs, b

    def fresh(self):
        until = time.monotonic()+9
        while time.monotonic() < until:
            try:
                obs, sample = self.observe()
                if obs.ready and time.monotonic()-obs.observed < .12:
                    return obs, sample
            except ValueError:
                pass  # Wait for a complete new pair, never reuse an older observation.
            time.sleep(.05)
        raise Declined('no fresh idle tick')

    def send(self, engine, proposal, before):
        line = command(proposal)
        if verified_window() != self.window or before.mode == CODES[proposal.choice]:
            raise Declined('wrong window or no transition')
        key = ['xdotool', 'key', '--window', self.window[0], '--delay', '76']
        def focused():
            return subprocess.check_output(['xdotool','getwindowfocus'], text=True,
                                           timeout=1).strip() == self.window[0]
        if not focused():
            raise Declined('F1 not focused')
        keys = [{'!':'shift+1', '/':'slash', ' ':'space'}.get(c,c) for c in line]
        # Never place a model string on the command line. Revalidate before Return.
        try:
            subprocess.run(key+keys, check=True, timeout=1.8)
            obs, sample = self.observe()
            if (sample.position != before.position or sample.mode != before.mode
                    or verified_window() != self.window or not focused()):
                raise Declined('state changed')
            engine.authorize(proposal, obs)
        except Exception:
            if verified_window() == self.window:
                subprocess.run(key+['Escape'], timeout=1)
            raise
        try:
            # The durable authorization write can consume the remaining lifetime.
            # Reserve time for the key event and tool exit. Never retry an ambiguous send.
            if verified_window() != self.window or not focused() or proposal.expires - time.monotonic() < .18:
                raise Declined('insufficient time or lost focus before submission')
        except Exception:
            engine.feedback(proposal, 'send_failed', obs.revision)
            if verified_window() == self.window:
                subprocess.run(key+['Escape'], timeout=1)
            raise
        try:
            subprocess.run(key+['Return'], check=True, timeout=1)
        except Exception:
            engine.feedback(proposal, 'unconfirmed', obs.revision)
            raise
        sent = time.time()
        if time.monotonic() > proposal.expires:
            engine.feedback(proposal, 'unconfirmed', obs.revision)
            raise Declined('submission completion outside deadline')
        engine.audit.record(proposal.operation, proposal.request.owner, 'sent', revision=obs.revision)
        until = time.monotonic()+15
        while time.monotonic() < until:
            time.sleep(.25)
            try:
                a,b = recent(self.path)
            except ValueError:
                continue
            if b.roster != before.roster or b.position != before.position:
                break
            if (a.sequence > obs.revision and a.stamp > sent and a.mode == b.mode == CODES[proposal.choice]
                    and a.state == b.state == 'settled'):
                engine.feedback(proposal, 'confirmed', b.sequence)
                emit(confirmed=proposal.choice, spacing=proposal.spacing, start=before.sequence,
                     end=b.sequence, error=b.error, separation=b.separation)
                return
        engine.feedback(proposal, 'unconfirmed', obs.revision)
        raise Declined('no matching settled outcome')


def screen(engine):
    # No F1 session or actuator attached to this validation pass.
    times = []
    correct = invalid = 0
    for rev, (group, expected, text) in enumerate(cases(), 1):
        if group != 'probe':
            continue
        start = time.monotonic()
        obs = Observation('synthetic', rev, start, (('a','healer'), ('b','fighter')), tuple(CODES), True)
        engine.submit(Request('guard', obs, text))
        try:
            p = engine.next()
            invalid += p.choice not in CODES or p.spacing != GAPS[p.choice]
            correct += p.choice == expected
        except Declined:
            pass  # abstention counts against accuracy
        times.append(time.monotonic()-start)
    emit(probes=len(times), correct=correct, invalid=invalid, warm=p95(times))
    if len(times) != 96 or correct/len(times) < .95 or invalid or p95(times) > 2:
        raise Declined('screen failed')


def paced_check(engine, trial):
    start = trial.observe()[0].revision
    for text in TRIAL * 6:
        time.sleep(1.6)
        obs, _ = trial.observe()
        at = time.monotonic()
        engine.submit(Request('guard', obs, text))
        p = engine.next()
        emit(shadow=p.choice, elapsed=time.monotonic()-at, **engine.resources())
    rows = read_trace(trial.path)
    emit(start=start, end=len(rows), **cadence(rows[start:]))


def run(args):
    if args.prewarm and not args.live:
        raise Declined('prewarm requires an explicit live trial')
    trial = None if args.prewarm else Trial(args.trace)
    audit = Audit(args.audit)
    with ExitStack() as stack:
        stack.callback(audit.close)
        pool = {}
        for name in ('nomic', 'small'):
            model = args.models / (MODELS[name]+('.' if name=='nomic' else '-')+'Q4_K_M.gguf')
            if available() < 4608 + model.stat().st_size/2**20:
                raise Declined('insufficient memory')
            pool[name] = stack.enter_context(Local(args.binary, model, embeddings=name=='nomic',
                                                  threads=2 if args.stress else 1))
        routes = dict(intent=pool['nomic'], memory=pool['nomic'], dialogue=pool['small'])
        measure = lambda: resources(pool)
        if not args.live and not args.paced:
            engine = Engine(PROFILES, routes, FormationPolicy('synthetic', ['guard']),
                            audit, measure, Budget(calls=110, per_owner=105))
            engine.prepare('guard')
            screen(engine)
            for owner, expected in [('guard', 'red gate'), ('scout', 'blue dock')]*3:
                if expected not in engine.recall(owner, 'Where do we meet?'):
                    raise Declined('memory isolation check failed')
            emit(isolated=6, **measure())
            return
        policy = FormationPolicy(args.trace.name, ['guard'], ['scout'])
        engine = Engine(PROFILES, routes, policy, audit, measure)
        engine.prepare('guard', paced=not args.prewarm)
        if args.prewarm:
            emit(prewarmed=True, **engine.resources())
            deadline = time.monotonic()+240
            while time.monotonic() < deadline:
                try:
                    a,b = recent(args.trace)
                    if a.state == b.state == 'native':
                        break
                except (FileNotFoundError, ValueError):
                    pass
                time.sleep(.4)
            else:
                raise Declined('roster timeout')
            trial = Trial(args.trace)
        if args.paced:
            paced_check(engine, trial)
            return
        obs, _ = trial.fresh()
        suggestion = policy.on_roster('scout', obs)
        if suggestion:
            engine.submit(suggestion)
            emit(suggestion=engine.next().choice, executable=False)
        for text in TRIAL:
            time.sleep(1.6)
            if verified_window() != trial.window:
                raise Declined('window changed')
            subprocess.run(['xdotool','windowactivate','--sync',trial.window[0]],
                           check=True, timeout=2)
            obs, before = trial.fresh()
            start = time.monotonic()
            engine.submit(Request('guard', obs, text))
            proposal = engine.next()
            emit(proposal=proposal.choice, elapsed=time.monotonic()-start, **measure())
            trial.send(engine, proposal, before)
        for owner, replies in [('guard', ('Understood, Captain.', 'Acknowledged, Captain.')),
                               ('scout', ('All set, pal!', 'Looking good, pal!'))]:
            emit(owner=owner, reply=engine.reply(owner, replies), **measure())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('binary','models','trace','audit'):
        parser.add_argument(key, type=Path)
    parser.add_argument('--prewarm', action='store_true', help='load before login and wait for native roster')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--live', action='store_true', help='two fixed isolated test requests')
    mode.add_argument('--paced', action='store_true', help='read-only spaced trial requests')
    mode.add_argument('--stress', action='store_true', help='offline proposals with two threads')
    run(parser.parse_args())
