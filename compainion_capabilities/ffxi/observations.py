"""Versioned allowlist for detached WHM observation producers and replay."""
from datetime import datetime, timezone
import re
import struct

from .diagnostics import snapshot
from .extract import PIN
from .resolve import distance, number

TRACE_VERSION = 2
CURE_STAGES = ('movement_suspended', 'preparing', 'settle_sent', 'prepared', 'cancelled',
               'send_failed', 'timeout', 'casting_complete', 'hold_expired',
               'follow_released', 'movement_resumed', 'aborted')
POSITION_DIAGNOSTIC_STAGES = ('map_send', 'map_reply', 'position_request',
                              'position_update', 'position_gate', 'vitals_update',
                              'vitals_request', 'mp_threshold')
REASONS = ('unknown', 'automatic', 'tactical', 'disabled', 'recovery', 'healthy', 'preparing', 'lock',
           'hold', 'cooldown', 'stale', 'range', 'resources', 'status', 'target', 'manual')
POSITION_REASONS = ('usable', 'party_target_unavailable', 'target_despawned',
                    'target_index_missing', 'own_position_missing', 'own_position_invalid',
                    'target_position_missing', 'target_position_invalid',
                    'target_position_unobserved', 'position_clock_regression',
                    'target_position_stale', 'awaiting_post_rejection_position')
VITALS_REASONS = ('party_or_vitals_stale', 'party_or_vitals_refresh_due')
ERRORS = {5, 16, 17, 18, 34, 40, 47, 48, 49, 71, 78, 94, 155, 217, 219, 313}


def _truth(value):
    if value is not None and type(value) is not bool:
        raise ValueError('Expected boolean observation')
    return value


def _values(source, keys, validate):
    return {k: validate(source[k]) for k in keys if k in source}


def _quantity(value):
    if value is not None and number(value) is None:
        raise ValueError('Invalid quantity')
    return value


def _job(name):
    return name if name in (None, 'whm', 'none') else 'other'


def clean_snapshot(bundle, key, raw):
    """Keep only facts used by this capability. Collapse coordinates to distance."""
    character, runtime = snapshot(raw)
    entry = bundle.catalog.entries[key]
    rule = bundle.template.requirements[key]
    progression = character.progression
    p = _values(progression, ('effective_sublevel', 'subjob_ratio', 'jp_spent'), _quantity)
    for group, gate in (('merits', 'merit'), ('skills', 'skill')):
        if gate in rule.gates:
            p[group] = _values(progression.get(group, {}), [rule.gates[gate]], _quantity)
    learned = _values(character.learned, [key], _truth)
    ids = progression.get('learned_spell_ids')
    if entry.kind in ('spell', 'trust') and ids is not None:
        learned.setdefault(key, entry.native_id in ids)
    c = dict(name='observer', primary=_job(character.primary), level=character.level,
             secondary=_job(character.secondary), secondary_level=character.secondary_level,
             learned=learned, unlocked=_values(character.unlocked, [key], _truth), progression=p)

    facts, target = runtime.facts, runtime.target
    f = _values(facts, ('moving', 'resting', 'engaged', 'action_ready', 'zone_allowed',
                        'prevent_unengaged_ws', 'controller_ready'), _truth)
    f.update(_values(facts, ('hp', 'mp', 'tp', 'roster_age', 'vitals_age',
                             'omerta_power', 'impairment_power'), _quantity))
    t = _values(target, ('visible', 'targetable', 'in_party', 'same_zone', 'index_valid',
                         'facing', 'raise_pending', 'raisable', 'valid_cure_enemy'), _truth)
    t.update(_values(target, ('hp', 'hp_percent', 'position_age', 'vitals_age',
                              'combined_hitboxes'), _quantity))
    if target.get('name') is not None:
        t['name'] = 'Exotaru' if target['name'].casefold() == 'exotaru' else 'other'
    relation = target.get('relation')
    if relation not in (None, 'self', 'party', 'alliance', 'player', 'npc', 'enemy'):
        raise ValueError('Unrecognized relation')
    t['relation'] = relation
    gap = distance(runtime)
    if gap is not None:
        f['position'], t['position'] = [0, 0, 0], [_quantity(gap), 0, 0]
    if facts.get('statuses') is not None:
        effects = bundle.catalog.reference['effects']
        f['statuses'] = [s if s in effects else 'unrecognized' for s in facts['statuses']]
    if facts.get('abilities') is not None and entry.kind == 'ability':
        f['abilities'] = [entry.native_id] if entry.native_id in facts['abilities'] else []
    if 'supported_methods' in facts:
        methods = facts['supported_methods']
        method = entry.action.controller
        f['supported_methods'] = None if methods is None else ([method] if method in methods else [])
    f['mp_costs'] = _values(facts.get('mp_costs', {}), [key], _quantity)
    content = entry.mechanics.get('content')
    if content:
        f['content'] = _values(facts.get('content', {}), [content], _truth)
    slots = set(rule.gates.get('gear', {}))
    if entry.kind == 'weapon_skill':
        slots.add('main')
    equipment = _values(runtime.equipment, slots, _quantity)
    skill = runtime.equipment.get('weapon_skill')
    if entry.kind == 'weapon_skill' and skill is not None:
        equipment['weapon_skill'] = skill if skill == rule.gates['skill'] else 'other'
    timer = entry.mechanics.get('timer')
    r = dict(facts=f, target=t, equipment=equipment,
             cooldowns=_values(runtime.cooldowns, [timer] if timer else [], _quantity),
             permissions=_values(runtime.permissions, [key], _truth))
    return dict(game='ffxi', revision=PIN, schema=bundle.schema, character=c, runtime=r)


def server_result(evidence, message):
    if type(message) is not int or not 0 <= message <= 32767:
        raise ValueError('Invalid battle message')
    if evidence == 'magic_finish':
        return 'confirmed' if message == 7 else 'unknown'
    if evidence == 'magic_interrupt' and message == 16:
        return 'interrupted'
    if evidence == 'battle_message' and message in ERRORS:
        if message == 16:
            return 'interrupted'
        return 'rejected'
    raise ValueError('Unsupported server evidence')


def cure_evidence(kind, body, caster, target):
    """Decode a copied inbound map event for an already correlated Cure attempt.

    Called by a detached producer. Never store IDs, packet bytes or payload text.
    """
    if kind == 0x28 and len(body) >= 26:
        bits = int.from_bytes(body[:26], 'little')

        def field(start, width):
            return (bits >> start) & ((1 << width) - 1)

        if field(8, 32) != caster or not field(40, 6) or not field(150, 4):
            return None
        category, action, recipient = field(50, 4), field(54, 32), field(118, 32)
        if (category, action, recipient) == (4, 1, target):
            return dict(evidence='magic_finish', message=field(198, 10))
        if (category, action, recipient, field(181, 17)) == (8, 0x68777073, caster, 1):
            return dict(evidence='magic_interrupt', message=16)
    if kind == 0x29 and len(body) >= 22:
        actor, recipient, param = struct.unpack_from('<III', body)
        message = struct.unpack_from('<H', body, 20)[0] & 0x7fff
        if actor != caster or recipient not in (caster, target) or param not in (0, 1):
            return None
        if message in (5, 71, 78, 217, 219, 313) and recipient != target:
            return None
        if message in ERRORS:
            return dict(evidence='battle_message', message=message)
    return None


def sanitize(bundle, raw):
    """Normalize timestamps and rebuild events from trusted fields, including on replay."""
    if (type(raw['version']) is not int or raw['version'] not in (1, TRACE_VERSION) or
            raw['revision'] != PIN or type(raw['attempt_id']) is not int
            or not 0 < raw['attempt_id'] < 2**53):
        raise ValueError('Invalid trace header')
    key, stage = raw['key'], raw['stage']
    if key not in bundle.template.requirements or not bundle.catalog.entries[key].action:
        raise ValueError('Expected active WHM capability')
    stamp = raw['at']
    if not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?(?:Z|[+-]\d\d:\d\d)', stamp):
        raise ValueError('Expected timestamp with timezone')
    instant = datetime.fromisoformat(stamp.replace('Z', '+00:00')).astimezone(timezone.utc)
    if stage == 'command' and raw['version'] != TRACE_VERSION:
        raise ValueError('Command observations require trace version 2')
    event = dict(version=raw['version'], revision=PIN, key=key, stage=stage,
                 attempt_id=raw['attempt_id'], at=instant.isoformat(timespec='microseconds'))
    if stage in CURE_STAGES and key != 'spell.cure':
        raise ValueError('Expected Cure lifecycle event')
    if 'state' in raw:
        state = raw['state']
        if not isinstance(state, dict):
            raise ValueError('Expected stage observations')
        safe = _values(state, ('follow', 'autoheal', 'autorest', 'automatic', 'preparing', 'casting',
                               'pending', 'hold', 'timing_missing', 'dead', 'locked',
                               'recovering', 'position_changed', 'profile_supplied'), _truth)
        safe.update(_values(state, ('elapsed', 'cast_seconds', 'hold_remaining', 'retry_remaining',
                                    'hp', 'mp', 'target_hp', 'distance', 'position_age',
                                    'vitals_age', 'target_vitals_age', 'roster_age'), _quantity))
        event['state'] = safe
    if stage == 'command':
        if type(raw.get('recognized')) is not bool:
            raise ValueError('Expected command recognition boolean')
        event['recognized'] = raw['recognized']
    elif stage in POSITION_DIAGNOSTIC_STAGES:
        source = raw.get('diagnostic', raw)
        if not isinstance(source, dict):
            raise ValueError('Expected sanitized position diagnostic')
        fields = _values(source, ('wait_ms', 'processing_ms', 'age', 'own_age',
                                  'target_age', 'roster_age', 'hp', 'mp',
                                  'hp_percent', 'mp_percent', 'vitals_age'), _quantity)
        if 'full' in source:
            fields['full'] = _truth(source['full'])
        if 'accepted' in source:
            fields['accepted'] = _truth(source['accepted'])
        if 'own' in source:
            fields['own'] = _truth(source['own'])
        if 'payload_kind' in source:
            value = source['payload_kind']
            if value is not None and (type(value) is not int or not 0 <= value <= 255):
                raise ValueError('Invalid map payload kind')
            fields['payload_kind'] = value
        if 'source_kind' in source:
            value = source['source_kind']
            if type(value) is not int or value not in (0xdd, 0xdf):
                raise ValueError('Invalid vitals source kind')
            fields['source_kind'] = value
        if 'context' in source:
            if source['context'] not in ('distance', 'follow', 'healing'):
                raise ValueError('Invalid position gate context')
            fields['context'] = source['context']
        if 'reason' in source:
            if (source['reason'] not in POSITION_REASONS
                    and source['reason'] not in VITALS_REASONS):
                raise ValueError('Invalid position gate reason')
            fields['reason'] = source['reason']
        event['diagnostic'] = fields
    elif stage in ('decision', 'prepared'):
        reason = raw.get('reason')
        event.update(gate=_truth(raw.get('gate')), selected=_truth(raw.get('selected')),
                     reason=reason if reason in REASONS else 'unknown',
                     snapshot=clean_snapshot(bundle, key, raw['snapshot']))
    elif stage == 'server':
        if key != 'spell.cure':
            raise ValueError('Server evidence only supported for Cure')
        result = server_result(raw['evidence'], raw['message'])
        event.update(evidence=raw['evidence'], message=raw['message'], result=result)
    elif stage != 'sent' and stage not in CURE_STAGES:
        raise ValueError('Unsupported observation stage')
    return event
