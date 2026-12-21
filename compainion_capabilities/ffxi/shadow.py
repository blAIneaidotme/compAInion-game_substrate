"""Compare WHM predictions against correlated, sanitized observations only."""
import argparse
from contextlib import nullcontext
import json
from pathlib import Path
import sys

from .diagnostics import example, snapshot
from .extract import PIN, build, load
from .observations import POSITION_DIAGNOSTIC_STAGES, TRACE_VERSION, sanitize
from .resolve import resolve


def _predict(bundle, event):
    # Only sampled facts enter the resolver. Never supply the choice or the outcome.
    c, r = snapshot(event['snapshot'])
    result = resolve(bundle, c, r, event['key'])
    return dict(available=result.available, executable=result.executable,
                implemented=result.implemented, blockers=result.blockers,
                unknowns=result.unknowns, execution_reasons=result.execution_reasons)


def compare(bundle, observations):
    """Validate records in capture order. IDs are unique within a trace."""
    trials = {}
    for raw in observations:
        event = sanitize(bundle, raw)
        if event['stage'] == 'command' or event['stage'] in POSITION_DIAGNOSTIC_STAGES:
            continue
        ident, key = event['attempt_id'], event['key']
        stage, at = event['stage'], event['at']
        trial = trials.get(ident)
        if stage == 'decision':
            if trial is not None:
                raise ValueError('Reused decision ID')
            prediction = _predict(bundle, event)
            trials[ident] = dict(attempt_id=ident, key=key, decision_at=at, evaluated_at=at,
                                 snapshot=event['snapshot'], prediction=prediction,
                                 gate=event['gate'], selected=event['selected'],
                                 reason=event['reason'], sent_at=None, server=[],
                                 timeline=[dict(event, prediction=prediction)],
                                 outcome='unobserved', discrepancies=[])
            continue
        if trial is None or trial['key'] != key or at < trial['timeline'][-1]['at']:
            raise ValueError('Unmatched observation or invalid chronology')
        seen = {e['stage'] for e in trial['timeline']}
        if stage != 'server' and stage in seen:
            raise ValueError('Duplicate lifecycle stage')
        if stage in ('prepared', 'preparing', 'settle_sent', 'movement_suspended', 'cancelled', 'send_failed'):
            if trial['sent_at'] is not None:
                raise ValueError('Unexpected preparation after transmission')
        if stage in ('server', 'casting_complete', 'hold_expired', 'timeout', 'follow_released',
                     'movement_resumed') and trial['sent_at'] is None:
            raise ValueError('Expected a prior send')
        if stage == 'prepared':
            # Re-evaluate at the final check. The initial decision remains in the timeline.
            event['prediction'] = _predict(bundle, event)
            trial.update(evaluated_at=at, snapshot=event['snapshot'], gate=event['gate'],
                         prediction=event['prediction'])
        elif stage == 'sent':
            if 'cancelled' in seen or 'send_failed' in seen:
                raise ValueError('Send after cancelled attempt')
            trial['sent_at'] = at
        elif stage == 'server':
            trial['server'].append(event)
        trial['timeline'].append(event)
    for trial in trials.values():
        _assess(trial)
    return list(trials.values())


def _assess(trial):
    prediction = trial['prediction']
    available = prediction['available']
    executable = prediction['executable']
    gate = trial['gate']
    sent = trial['sent_at']

    def mismatch(at, code, explanation):
        trial['discrepancies'].append(dict(at=at, code=code, explanation=explanation))

    if gate is not None and executable is not None and gate != executable:
        mismatch(trial['evaluated_at'], 'gate_disagreement',
                 f"Controller readiness was {gate}, resolver executability was {executable}.")
    if sent is not None:
        if gate is False or trial['selected'] is False:
            mismatch(sent, 'send_after_decline', 'Send recorded after a blocked or declined decision.')
        if executable is False:
            mismatch(sent, 'unexpected_send', 'Controller sent despite a predicted execution block.')
    # Tactical abstention, preparation and missing results are never failures by themselves.
    seen = set()
    for event in trial['timeline']:
        stage = event['stage']
        if stage == 'follow_released' and not {'casting_complete', 'hold_expired'} <= seen:
            mismatch(event['at'], 'early_release', 'Follow released without both observed completion and hold expiry.')
        if stage == 'movement_resumed' and 'follow_released' not in seen:
            mismatch(event['at'], 'early_movement', 'Follow movement transmitted before observed hold release.')
        seen.add(stage)
    outcomes = {event['result'] for event in trial['server']}
    if 'confirmed' in outcomes and outcomes & {'interrupted', 'rejected'}:
        trial['outcome'] = 'conflict'
        mismatch(trial['server'][-1]['at'], 'conflicting_results',
                 'Contradictory server observations for the same send. Review correlation.')
        return
    for outcome in ('confirmed', 'rejected', 'interrupted', 'unknown'):
        if outcome not in outcomes:
            continue
        trial['outcome'] = outcome
        evidence = next(e for e in trial['server'] if e['result'] == outcome)
        if outcome == 'confirmed' and available is False:
            mismatch(evidence['at'], 'unexpected_success',
                     'Server confirmed healing despite a predicted mechanical block.')
        if outcome == 'rejected' and available is True:
            mismatch(evidence['at'], 'unexpected_rejection',
                     'Server rejected a predicted available action. Check timing and state changes.')
        # Interruption during a cast cannot disprove eligibility at the decision instant.
        break


def example_events():
    """Synthetic decisions and a deliberately unexpected MP rejection."""
    header = dict(version=TRACE_VERSION, revision=PIN, key='spell.cure')

    def event(stage, second, attempt=2, **fields):
        return dict(header, attempt_id=attempt, stage=stage, at=f'2026-12-20T00:00:{second:02}Z',
                    **fields)

    idle = example()
    idle['runtime']['target']['hp_percent'] = 90
    yield event('decision', 0, 1, gate=True, selected=False, reason='healthy', snapshot=idle)
    yield event('decision', 5, gate=True, selected=True, snapshot=example())
    yield event('sent', 6)
    yield event('server', 7, evidence='battle_message', message=34)


def summary(bundle, observations):
    events = [sanitize(bundle, raw) for raw in observations]
    commands = [event for event in events if event['stage'] == 'command']
    diagnostics = [event for event in events if event['stage'] in POSITION_DIAGNOSTIC_STAGES]
    trials = compare(bundle, [event for event in events
                              if event['stage'] not in POSITION_DIAGNOSTIC_STAGES])
    mismatches = sum(len(t['discrepancies']) for t in trials)
    return dict(version=TRACE_VERSION, revision=PIN, job='whm', trials=trials,
                commands=commands, diagnostics=diagnostics, discrepancies=mismatches,
                sends=sum(t['sent_at'] is not None for t in trials))


def readable(report):
    for event in report.get('diagnostics', ()):
        yield (f"{event['at']} {event['stage']} " +
               ' '.join(f"{k}={v}" for k, v in event.get('diagnostic', {}).items()))
    for event in report.get('commands', ()):
        state = event.get('state', {})
        yield (f"{event['at']} terminal command recognized={event['recognized']} "
               f"autorest={state.get('autorest')}")
    for trial in report['trials']:
        p = trial['prediction']
        yield (f"{trial['decision_at']} #{trial['attempt_id']} {trial['key']}  "
               f"available={p['available']} executable={p['executable']} gate={trial['gate']} "
               f"selected={trial['selected']} ({trial['reason']}) sent={trial['sent_at'] or '?'} "
               f"outcome={trial['outcome']}")
        for event in trial['timeline']:
            state = event.get('state', {})
            details = ' '.join(f"{k}={state[k]}" for k in
                               ('elapsed', 'follow', 'hp', 'mp', 'target_hp', 'distance',
                                'position_age', 'hold_remaining', 'retry_remaining') if k in state)
            if event['stage'] == 'server':
                details += f" {event['result']} {event['evidence']} message={event['message']}"
            if 'prediction' in event:
                details += f" gate={event['gate']} executable={event['prediction']['executable']}"
            yield f"  {event['at']} {event['stage']} {details}"
        for issue in trial['discrepancies']:
            yield f"  {issue['at']} {issue['code']}  {issue['explanation']}"
        for field in ('blockers', 'unknowns', 'execution_reasons'):
            if p[field]:
                yield f"  {field}  " + ', '.join(p[field])
    yield (f"{len(report['trials'])} decisions  {report['sends']} sends  "
           f"{report['discrepancies']} discrepancies")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('capture', 'replay', 'example'))
    parser.add_argument('--catalog', type=Path)
    parser.add_argument('--input', type=Path, help='JSON Lines file, defaults to stdin')
    parser.add_argument('--json', action='store_true', help='Structured replay report')
    args = parser.parse_args(argv)
    if args.json and args.mode != 'replay':
        parser.error('Only replay takes --json')
    if args.mode == 'example' and args.input:
        parser.error('Example uses fixed synthetic events')
    line_no = 0
    try:
        bundle = load(args.catalog) if args.catalog else build()
        with (args.input.open(encoding='utf-8') if args.input else nullcontext(sys.stdin)) as stream:
            def events():
                nonlocal line_no
                if args.mode == 'example':
                    yield from example_events()
                    return
                for line_no, line in enumerate(stream, 1):
                    if line.strip():
                        yield json.loads(line)

            if args.mode == 'replay':
                report = summary(bundle, events())
                if args.json:
                    print(json.dumps(report, allow_nan=False, sort_keys=True))
                else:
                    for text in readable(report):
                        print(text)
            else:
                for event in events():
                    print(json.dumps(sanitize(bundle, event), allow_nan=False, sort_keys=True), flush=True)
    except (KeyError, TypeError, ValueError, OSError, AttributeError, OverflowError, RecursionError):
        parser.error(f'Invalid catalog, observation or correlation at line {line_no}. Input suppressed.')


if __name__ == '__main__':
    main()
