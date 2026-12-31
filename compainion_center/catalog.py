"""Capability locations and explicit grammar. Evidence never confers permission."""
from dataclasses import dataclass
from enum import StrEnum
import re

from compainion_config.model import BehavioralDisposition
from compainion_cognition.formation import GAPS
from compainion_cognition.runtime import Declined

WHEEL = ('Formations', 'Behavior', 'Combat', 'Defense', 'Recovery', 'Movement',
         'Companions', 'Communication')
SECTIONS = ('Overview', *WHEEL[:7], 'Knowledge', 'Communication', 'Intelligence',
            'Governance', 'Controller', 'HUD', 'Diagnostics')
SCOPES = ('Party', 'Individual')


class Status(StrEnum):
    VERIFIED = 'Verified'
    PARTIAL = 'Partial'
    EXPERIMENT = 'Experimental'
    SPEC = 'Specified'
    PLAN = 'Planned'
    UNSUPPORTED = 'Unavailable'
    BLOCKED = 'Blocked'


@dataclass(frozen=True)
class Entry:
    id: str
    title: str
    section: str
    status: Status
    detail: str
    scopes: tuple = SCOPES
    adapter: str = ''
    alias: str = ''
    gap: int | None = None
    permission: str = ''
    requires: tuple = ()
    confirmation: str = 'Disabled'
    verification: str = ''
    audit: str = ''
    failure: str = 'Decline'


# The phrases are positive, unambiguous examples already accepted by FormationPolicy.
PHRASES = dict(roles='the healer in the rear', spread='a wide spread',
               close='a close formation', file='single file',
               columns='two marching columns', arc='a shallow arc')
POLICIES = {
    BehavioralDisposition.AGGRESSIVE: 'May initiate eligible combat within engagement limits.',
    BehavioralDisposition.NEUTRAL: 'May assist or react. No independent initiation.',
    BehavioralDisposition.PASSIVE: 'No offensive engagement. Support has separate gates.',
}
KNOWLEDGE = {
    'Immersive Adventurer': 'In-world discovery and experience, with future knowledge restricted.',
    'Experienced Adventurer': 'Practical guidance with spoiler limits.',
    'Expert Strategist': 'Authorized mechanics, optimization and encounter strategy.',
    'Research and Development': 'Separately authorized technical evidence. No admin rights.',
}
FREQUENCY = {
    'Quiet': 'Respond when addressed. Essential warnings remain visible.',
    'Balanced': 'Occasional observations with limited interruption.',
    'Social': 'More interaction and permitted banter.',
    'Dynamic': 'Adapt to activity and reduce speech during demanding play.',
}
HUD_PARTS = ('Formation', 'Command feedback', 'Controller hints', 'Runtime',
             'Companion status', 'Voice activity', 'Communication status', 'Orders',
             'Recovery', 'Warnings', 'Subtitles')
SETTINGS = ('Activation', 'Gesture', 'Hold duration', 'Chord window', 'Trigger threshold',
            'Confirm and cancel', 'Prompt family', 'Favorites', 'Native conflict', 'Exit rehearsal')


def slug(text):
    return re.sub('[^a-z0-9]+', '_', text.lower()).strip('_')


def entries():
    S = Status
    for name in PHRASES:
        label = {'file': 'Single File'}.get(name, name.title())
        yield Entry('formation.' + name, label, 'Formations', S.VERIFIED,
                    'Player anchor. Fixed policy spacing. Verified on isolated F1 only.',
                    ('Party',), 'formation', 'form ' + name, GAPS[name], 'party.formation',
                    ('current session', 'fresh stable roster', 'ready', 'available layout'),
                    'Deliberate selection', 'Two settled observations', 'Operation lifecycle',
                    'Unconfirmed on ambiguity. Never retry.')
    for label in ('Protect Me', 'Defend Healer', 'Protect Companion', 'Resume Formation'):
        yield Entry('formation.' + slug(label), label, 'Formations', S.PLAN,
                    'Requires a fresh authorized anchor and safe restoration.',
                    ('Party',), alias=label.lower())
    for policy in (BehavioralDisposition.AGGRESSIVE, BehavioralDisposition.NEUTRAL,
                   BehavioralDisposition.PASSIVE):
        yield Entry('behavior.' + policy, policy.title(), 'Behavior', S.PARTIAL,
                    POLICIES[policy] + ' Saved disposition only. Enforcement pending.',
                    alias='set ' + policy)
    for label in ('Regroup', 'Hold Position', 'Follow Me'):
        yield Entry('order.' + slug(label), label, 'Movement', S.UNSUPPORTED,
                    'No party-wide Trust order binding.', alias=label.lower())

    def group(section, status, labels, detail):
        for label in labels.split('|'):
            yield Entry(slug(section) + '.' + slug(label), label, section, status, detail)

    yield from group('Formations', S.VERIFIED, 'Spacing|Native restoration',
                     'Isolated manual adapter supports gaps 2–5 and Native. Fixed presets here.')
    yield from group('Formations', S.EXPERIMENT, 'Custom slots|Role preferences|Anchor assignment',
                     'Offline planner only. Live layouts remain player-relative.')
    yield from group('Behavior', S.SPEC, 'Reactive behavior|Proactive behavior|Individual overrides',
                     'Proposed policy inheritance. Cannot increase authority.')
    yield from group('Combat', S.UNSUPPORTED,
                     'Engagement rules|Select target|Combat assist|Threat management|Resource conservation',
                     'No authorized tactical combat adapter.')
    yield from group('Defense', S.PLAN, 'Protect anchor|Defensive skills|Intercept',
                     'Position alone cannot guarantee protection.')
    yield from group('Recovery', S.PARTIAL, 'Cure|Rest and stand|MP recovery|Raise retry',
                     'Headless PC only. Existing owner loop controls retries and recovery.')
    yield from group('Recovery', S.BLOCKED, 'Healing thresholds',
                     'Fixed PC policy below 75% HP, emergency at 40% or less. No editor.')
    yield from group('Movement', S.PARTIAL, 'Stop|Follow restrictions|Position tracking',
                     'PC trail controller only. Stop does not cancel transmitted actions.')
    yield from group('Companions', S.VERIFIED, 'Identity|Configuration|Persistence|Relationships',
                     'Offline identity and schema v2 store. No runtime profile editing here.')
    yield from group('Companions', S.EXPERIMENT,
                     'Role assignments|Equipment|Job catalog|Fields of Valor|Emotes|Manual invite',
                     'See the adapter inventory. No general party dispatcher.')
    yield from group('Intelligence', S.EXPERIMENT,
                     'Model assignment|Inference preferences|Distributed inference|Scoped recall',
                     'Local specialists and synthetic tests. Remote gameplay disabled.')
    yield from group('Intelligence', S.SPEC,
                     'Personality|Motivation|Memory|Experience retention|Learned preferences',
                     'Profile and fixture evidence only. Persistent learning is pending.')
    yield from group('Governance', S.SPEC,
                     'Autonomy restrictions|Activity impedance|Emergency interruption|Item permissions',
                     'No global stop or autonomous execution granted by this interface.')
    yield from group('Governance', S.EXPERIMENT,
                     'Execution permissions|One-use authorization|Audit history|Outcome verification',
                     'Session-bound grants and outcome audit. No privilege editor.')
    for name, detail in KNOWLEDGE.items():
        yield from group('Knowledge', S.PLAN, name, detail)
    yield from group('Knowledge', S.PLAN,
                     'Quest assistance|Mission assistance|Proactive advice|Combat strategy|Equipment advice|'
                     'Navigation assistance|Crafting advice|Mechanics|Lore|Story spoilers|Future quests|'
                     'Optimization|Private server sources|Technical sources|Experience retrieval|'
                     'Shared party knowledge|Persistent acquisition|Source permissions|Provenance|'
                     'Confidence|Availability|Version compatibility|Specialization|Retrieval diagnostics|'
                     'Tactical assessment|Party readiness|Current objectives',
                     'Game Knowledge Substrate deferred. Knowledge grants no execution authority.')
    for name, detail in FREQUENCY.items():
        yield from group('Communication', S.PLAN, name, detail)
    yield from group('Communication', S.EXPERIMENT,
                     'Explicit voice orders|Spoken acknowledgements|Push to talk|Speech confidence',
                     'Separate Guard trial. Human approval required. No microphone here.')
    yield from group('Communication', S.BLOCKED, 'Direct voice execution|Explicit text orders',
                     'Grammar fixture only. No authenticated live channel in this host.')
    yield from group('Communication', S.PLAN,
                     'Ask companion|In-game conversation|Individual messages|Party conversation|'
                     'Microphone conversation|Text responses|Spoken conversation|Proactive speech|'
                     'Banter|Observations|Tactical advice|Quest hints|Warnings|Completion notices|'
                     'Voice assignment|Volume|Output device|Microphone|Speech interruption|Quiet mode|'
                     'History|Memory permission|Privacy|Retention|Context sharing|Availability|'
                     'Channel diagnostics|Speech mirroring|Voice indicators|Synchronized conversation',
                     'Independent input and output channels. Conversation cannot issue orders.')
    yield from group('Controller', S.EXPERIMENT, '|'.join(SETTINGS),
                     'Local rehearsal profile only. No Steam or game remapping.')
    yield from group('HUD', S.EXPERIMENT, 'Display profile|' + '|'.join(HUD_PARTS[:4]),
                     'Rehearsal visibility. Failures remain visible.')
    yield from group('HUD', S.PLAN, '|'.join(HUD_PARTS[4:]) + '|Position|Scale|Opacity|Fade rules',
                     'No live data or enforced display setting.')
    yield from group('Diagnostics', S.EXPERIMENT, 'Controller detection|Input arbitration|Last result',
                     'Local rehearsal diagnostics only.')
    yield from group('Diagnostics', S.BLOCKED,
                     'Model availability|Inference latency|Server connection|Live verification',
                     'No live session attached.')


def registry(extra=()):
    result = {}
    for item in (*entries(), *extra):
        if item.id in result or item.section not in SECTIONS:
            raise ValueError(item.id)
        result[item.id] = item
    return result


def parse(text, catalog, *, prefix='Party'):
    """Translate explicit player syntax only. A match is never an authorization."""
    if (not isinstance(text, str) or not text.isascii() or len(text) > 96
            or not re.fullmatch('[A-Za-z]{2,20}', prefix)
            or prefix.lower() in ('not', 'no', 'never', 'stop', 'dont')):
        raise Declined('Invalid address')
    match = re.fullmatch(prefix.lower() + r',? ([a-z]+(?: [a-z]+)*)[.!]?', text.lower())
    if match:
        for item in catalog.values():
            if item.alias == match[1]:
                return item.id
    raise Declined('No explicit party order')
