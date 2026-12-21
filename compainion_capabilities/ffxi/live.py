"""One-way Cure telemetry. Only detached scalar observations cross the queue."""
from datetime import datetime, timedelta, timezone
import json
import math
import os
from pathlib import Path
import queue
import threading
import time

from .diagnostics import snapshot
from .extract import PIN, load
from .observations import (POSITION_DIAGNOSTIC_STAGES, TRACE_VERSION,
                           clean_snapshot, cure_evidence, sanitize)

KEY = 'spell.cure'
CATALOG = Path(__file__).resolve().parents[2] / 'generated' / 'whm.json'


def _age(now, stamp):
    return now - stamp if stamp is not None and 0 <= now - stamp < math.inf else None


def _sample(c, now):
    """Read observations only. No controller methods, reference retention or raw coordinates."""
    uid = c.target
    own, own_at = c.vitals.get(c.cid, (None, None))
    ally, ally_at = c.vitals.get(uid, (None, None))
    point, stamp = c.visible.get(uid, (None, None))
    gap = math.dist(c.pos, point) if c.pos and point else None
    if gap is not None and not math.isfinite(gap):
        gap = None
    hold = None if c.cast_wait_until is None else max(0, c.cast_wait_until - now)
    return dict(follow=c.follow, autoheal=c.autoheal, autorest=c.autorest,
                preparing=c.preparing is not None,
                casting=c.casting is not None, pending=c.cast_packet_pending,
                hold=c.hold_for is not None, timing_missing=c.cast_wait_missing,
                dead=c.dead, locked=c.lock, recovering=c.recovering,
                cast_seconds=c.cast_wait_duration, hold_remaining=hold,
                retry_remaining=max(0, c.cure_ready - now), hp=own[0] if own else None,
                mp=own[1] if own else None, target_hp=ally[0] if ally else None,
                distance=gap, position_age=_age(now, stamp), roster_age=_age(now, c.party_observed_at),
                vitals_age=_age(now, own_at), target_vitals_age=_age(now, ally_at))


def _runtime(c, now, state, moving):
    uid = c.target
    ally, ally_at = c.vitals.get(uid, (None, None))
    own_at = c.vitals.get(c.cid, (None, None))[1]
    stamp = c.visible.get(uid, (None, None))[1]
    party = uid is not None and uid in c.party and c.cid in c.party
    stale = ((stamp is not None and stamp <= c.range_rejected) or
             (own_at is not None and own_at <= max(c.last_success, c.mp_rejected)) or
             (ally_at is not None and ally_at <= c.last_success))
    busy = (c.preparing is not None or c.lock or c.quit or c.cast_packet_pending or c.casting is not None or
            c.cast_wait_missing or bool(state['hold_remaining']) or now < c.cure_ready or stale)
    ready = False if busy or c.dead else (True if c.dead is False else None)
    facts = dict(hp=state['hp'], mp=state['mp'], resting=c.rest != 'idle', moving=moving,
                 controller_ready=ready, roster_age=state['roster_age'], vitals_age=state['vitals_age'])
    target = dict(name='Exotaru' if c.names.get(uid) == b'exotaru' else None,
                  relation='party' if party else None, in_party=party,
                  same_zone=c.party[uid] == c.party[c.cid] if party else None,
                  index_valid=bool(c.indices.get(uid)), hp=state['target_hp'],
                  hp_percent=ally[2] if ally else None,
                  position_age=state['position_age'], vitals_age=state['target_vitals_age'],
                  visible=uid in c.visible and uid not in c.despawned)
    if state['distance'] is not None:
        facts['position'] = [0, 0, 0]
        target['position'] = [state['distance'], 0, 0]
    # A local retry deadline does not establish the server's remaining recast.
    return dict(facts=facts, target=target)


class CureCapture:
    """Bounded best-effort writer. Replay and prediction only run offline."""

    def __init__(self, path, profile=None, catalog=CATALOG):
        self.bundle = load(catalog)
        self.path = Path(path)
        self.profile_supplied = profile is not None
        self.base = dict(schema=self.bundle.schema, game='ffxi', revision=PIN,
                         character=dict(name='observer'))
        if profile is not None:
            data = json.loads(Path(profile).read_text())
            data.pop('runtime', None)  # Persisted runtime observations cannot describe this session.
            character, _ = snapshot(data)
            if character.name.casefold() != 'hawtsforyou' or character.primary != 'whm':
                raise ValueError('Expected the Hawtsforyou WHM profile')
            self.base['character'] = clean_snapshot(self.bundle, KEY, data)['character']
        self.events = queue.Queue(maxsize=256)
        self.done = threading.Event()
        self.failed = False
        self.count = 0
        self.sequence = 0
        self.command_sequence = 0
        self.telemetry_sequence = 0
        self.active = None
        self.phase = None
        self.moved = False
        self.last_move = None
        self.automatic = False
        self.settled = False
        self.await_move = False

    def __enter__(self):
        fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        self.stream = os.fdopen(fd, 'w', encoding='utf-8')
        self.origin = datetime.now(timezone.utc)
        self.clock = time.monotonic()
        self.worker = threading.Thread(target=self._write, name='cure-observations', daemon=True)
        try:
            self.worker.start()
        except Exception:
            self.stream.close()
            raise
        return self

    def _write(self):
        try:
            with self.stream:
                while not self.done.is_set() or not self.events.empty():
                    try:
                        event = self.events.get(timeout=0.1)
                    except queue.Empty:
                        continue
                    clean = sanitize(self.bundle, event)
                    self.stream.write(json.dumps(clean, allow_nan=False, sort_keys=True) + '\n')
                    self.stream.flush()
                    self.count += 1
        except Exception:
            self.failed = True

    def __exit__(self, *exc):
        self.done.set()
        self.worker.join(timeout=1)
        if self.worker.is_alive():
            self.failed = True

    def _emit(self, c, stage, now, *, ident=None, **extra):
        state = _sample(c, now)
        state.update(automatic=extra.get('reason') == 'automatic' if ident else self.automatic,
                     profile_supplied=self.profile_supplied,
                     position_changed=self.last_move,
                     elapsed=0 if ident else max(0, now - self.started))
        if stage in ('decision', 'prepared'):
            extra['snapshot'] = dict(self.base, runtime=_runtime(c, now, state, self.last_move))
        stamp = self.origin + timedelta(seconds=now - self.clock)
        self.events.put_nowait(dict(version=TRACE_VERSION, revision=PIN, key=KEY,
                                    attempt_id=ident or self.active, at=stamp.isoformat(),
                                    stage=stage, state=state, **extra))

    def observe(self, c, stage, now, **info):
        if self.failed or not hasattr(self, 'origin'):
            return
        if stage in POSITION_DIAGNOSTIC_STAGES:
            self.telemetry_sequence += 1
            self._emit(c, stage, now, ident=(1 << 51) + self.telemetry_sequence, **info)
            return
        if stage == 'command':
            self.command_sequence += 1
            self._emit(c, stage, now, ident=(1 << 52) + self.command_sequence,
                       recognized=info['recognized'])
            return
        if stage == 'step':
            self.moved = True
            return
        if stage == 'frame':
            moved, self.moved = self.moved, False
            if info['packet'] == 0x15 and info['full']:
                self.last_move = moved
                if self.phase == 'preparing' and not self.settled and not moved:
                    self.settled = True
                    self._emit(c, 'settle_sent', now)
                if moved and self.await_move and self.phase in ('sent', 'casting_complete'):
                    self._emit(c, 'movement_resumed', now)
                    self.await_move = False
            if self.phase == 'prepared':
                if info['packet'] == 0x1a and info['full']:
                    self.phase = 'sent'
                    self._emit(c, 'sent', now)
                else:
                    self._emit(c, 'send_failed', now)
                    self.phase = None
            return
        if stage == 'check':
            if self.phase == 'preparing' and c.preparing is None:
                self._emit(c, 'cancelled', now)
                self.phase = None
                self.await_move = False
            if not c.follow or c.dead:
                self.await_move = False
            return
        if stage == 'decision':
            self.sequence += 1
            if not info['selected']:
                # A blocked manual request must never replace an outstanding cast.
                self._emit(c, stage, now, ident=self.sequence, gate=False, **info)
                return
            self.started, self.active = now, self.sequence
            self.automatic = info['reason'] == 'automatic'
            self.settled = False
            self.await_move = False
            self.phase = 'preparing'
            self._emit(c, stage, now, gate=None, **info)
            return
        if self.phase is None:
            return
        if stage == 'server':
            if self.phase not in ('sent', 'casting_complete'):
                return
            evidence = cure_evidence(info['kind'], info['body'], c.cid, info['uid'])
            if evidence:
                self._emit(c, stage, now, **evidence)
            return
        if stage == 'prepared':
            if self.phase != 'preparing':
                return
            self.phase = 'prepared'
        elif stage == 'casting_complete':
            if self.phase != 'sent':
                return
            self.phase = 'casting_complete'
        elif stage == 'movement_suspended':
            self.await_move = True
        elif stage == 'aborted' and self.phase == 'casting_complete' and not self.await_move:
            return
        elif stage in ('cancelled', 'aborted', 'send_failed'):
            self.phase = None
            self.await_move = False
        self._emit(c, stage, now, **info)
