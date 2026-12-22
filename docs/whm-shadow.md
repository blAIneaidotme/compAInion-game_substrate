# WHM shadow validation

The optional Hawtsforyou producer copies Cure observations into a bounded queue.
The writer sanitizes and flushes them to a private local JSON Lines file. The
matrix, resolver and comparison run offline. There is no feedback channel from
the writer or evaluator to a gameplay decision. Without --shadow-capture the
controller skips the capture module and creates no trace.

## Launch Hawtsforyou for the next live test

Use an interactive Bash shell in Konsole at the repository root. Confirm
Hawtsforyou and the companion controller are offline before starting another
session. Leave the game services running. Exotaru is the human player.
This command uses the existing local catalog and the saved WHM 1 progression
snapshot, which confirms learned Cure as of the earlier inspection.

```bash
trace="generated/hawtsforyou-$(date -u +%Y%m%dT%H%M%SZ).jsonl"
echo "$trace"
python3 -B psms_ffxi_control_v1.py --enter Hawtsforyou --party \
  --shadow-profile generated/hawtsforyou.json --shadow-capture "$trace"
```

Enter the companion account details only in the interactive prompts. The
controller uses its existing certificate discovery and local resource paths.
Check for SHADOW CAPTURE and ZONE PASS. Have Exotaru invite Hawtsforyou.
After PARTY PASS use /follow, /vitals and /autoheal on. Use /autorest on
only when testing the existing recovery behavior. For a single manual test
with autoheal off, use /cure Exotaru. A refresh request can require repeating
that command once observations arrive. For a movement test, have Exotaru
move within range, then leave enough distance for follow after the cast.
Use /logout and wait for normal disconnection and the writer summary.

The profile is optional. Omit --shadow-profile if saved progression is
outdated. Its runtime data is always discarded. The live producer does not
query the database or assert unobserved spell knowledge. It uses the
repository's generated/whm.json for sanitization. The trace path must be new.
An invalid profile or existing destination fails before login. Each file is
created with mode 0600. Keep it local. A full queue, observer error or write
failure stops capture and reports incomplete status on exit. Check the event
count. Zero events can mean there were no observed Cure decisions.

## Review the session

In the same shell after logout, use the following commands. In a new shell
set trace to the filename printed at launch. The second command saves a
machine-readable report beside the trace.

```bash
python3 -B -m compainion_capabilities.ffxi.shadow replay --catalog generated/whm.json --input "$trace"
(umask 077; set -C; python3 -B -m compainion_capabilities.ffxi.shadow replay --catalog generated/whm.json --input "$trace" --json > "$trace.report.json")
```

Inspect each attempt's timeline, elapsed seconds, MP, target HP, distance,
position age and hold remainder. The initial snapshot and the prepared
snapshot each get an independent prediction. The final comparison uses the
prepared check when present. The live observer records manual requests,
automatic selections and changed automatic blocker decisions. It does not
record every idle controller tick, but it records each map send/reply while
capture is enabled. Sanitized position telemetry records map reply wait time,
position snapshot request age, position update processing duration, and
changed follow/healing freshness-gate reasons. Vitals telemetry records
accepted kind `0xdd`/`0xdf` observations, stale group-list requests, and the
time the autorest MP threshold is recognized. It contains no entity IDs or
coordinates. A normal Cure trace can have fewer sends than decisions.

Position snapshots are requested once the cached position reaches two seconds
of age, with retries at most once per second. The independent three-second
position validity gate is unchanged; a request never refreshes an observation
timestamp. Roster/vitals snapshots are requested at nine seconds of vitals age
and retain the five-second minimum request interval; vitals older than ten
seconds remain unusable. The pre-send 250 ms pause is skipped for these
observation request frames while normal map-frame pacing remains unchanged.
The client source does not establish a server-side minimum `CHARREQ` or
`GROUP_LIST_REQ` interval, so the increased snapshot cadence should be checked
against server behavior before live use.

| Stage | Meaning |
|---|---|
| decision | A Cure request or changed automatic blocker. Check selected and reason. A declined request has its own ID. |
| movement_suspended | Follow was enabled and the controller entered the stationary preparation branch. |
| preparing | The controller set its preparation target and reset the trail. |
| settle_sent | The position packet for the hold was fully transmitted. |
| prepared | A fresh snapshot at the final Cure check, including the controller gate. |
| sent | The map loop finished sending the full spell datagram. Timing starts here. |
| server | A correlated battle result, rejection or interruption. |
| casting_complete | The controller cleared the active cast. This alone cannot prove healing. |
| hold_expired | The minimum local cast duration elapsed. This may occur before or after the server result. |
| follow_released | The follow hold cleared. Check both completion and expiry. |
| movement_resumed | First transmitted follow position change after suspension. This records a local send, with no assertion of server movement confirmation. |
| cancelled, aborted, send_failed, timeout | Revalidation or preparation cancellation, death lock, unconfirmed transmission or unanswered cast respectively. A timeout can precede a late server result. |

Standing within follow distance can leave movement_resumed absent. Disabled
follow needs no movement events. Missing cast timing can keep follow suspended.
Review early_release and early_movement alongside the timeline before drawing
conclusions. A missing final event alone cannot establish a controller defect.

The UTC timeline uses elapsed monotonic time anchored at capture startup.
The observer derives moving from the last transmitted local follow position
change. A local retry deadline, post-result freshness barriers and controller
locks inform controller readiness. Server recast, zone permissions, status
effects, targetability and execution authorization can remain unknown. Expect
unknown availability or executability even on a server-confirmed Cure. The
controller does not receive or act on those predictions.

## Try the synthetic trace

Run from the repository root. The catalog is generated locally as described
in the [capability guide](job-capabilities.md).

```bash
python3 -B -m compainion_capabilities.ffxi.shadow example --catalog generated/whm.json |
  python3 -B -m compainion_capabilities.ffxi.shadow capture --catalog generated/whm.json |
  python3 -B -m compainion_capabilities.ffxi.shadow replay --catalog generated/whm.json
```

The first decision declines an executable Cure for a healthy target. The
second records a send followed by a synthetic server MP rejection despite a
prediction of sufficient MP. Expect two decisions, one send and one discrepancy.
These are test fixtures. No actual rejection has been observed in gameplay.

To save new local files, choose unused paths in the ignored generated directory.
The example below reads normalized observations from stdin until EOF. Use a
separate file for each capture and keep these files private.

```bash
umask 077
set -C
python3 -B -m compainion_capabilities.ffxi.shadow capture --catalog generated/whm.json > generated/session.jsonl
python3 -B -m compainion_capabilities.ffxi.shadow replay --catalog generated/whm.json --input generated/session.jsonl --json > generated/comparison.json
```

Capture sanitizes and flushes one JSON object per line. Replay sanitizes again,
checks correlation and retains the session in memory until EOF. Replay without
--json for a readable summary. A failed capture may leave a valid prefix, so
check the exit status. Invalid input errors suppress event bodies.

## Producer contract

Use the example command for the exact JSON Lines layout. Supply trusted
structured observations. Never send credentials, raw packets, chat, controller
logs or unsanitized connection data to this interface. The producer assigns a
positive, session-local integer attempt_id for each decision, including skips.
Use the same ID only for its subsequent events. Every event includes version 1,
the pinned catalog revision, the active WHM key, stage and an at timestamp
with date, time, seconds and UTC offset or Z. Timestamps are normalized to UTC.
Decisions may interleave. Reused IDs, duplicate sends, unknown keys, unmatched
results and reversed timestamps within an attempt fail replay.

| Stage | Required evidence and interpretation |
|---|---|
| decision | A pre-decision snapshot in the [matrix input format](job-capabilities.md#input-evidence). Optional gate is the independently observed controller readiness check. Optional selected is its tactical choice. Both use true, false or null. Optional reason is a code from observations.REASONS. |
| sent | Actual observed transmission. A request, preparation, position hold or queued packet does not establish a send. |
| server | Correlated Cure evidence and numeric message from an inbound map result. The outcome is derived on replay. An input result label carries no authority. |

Use the final pre-send check for gate. Leave it null if only the choice was
observed. Never derive input facts such as controller_ready from gate, selected
or a later result. Use independently observed lock, cast and retry state.
The controller can start settling while moving. Comparing that preparation
check with immediate casting eligibility can produce a gate disagreement.
An offline regression exercises this distinction. Only a sent event establishes transmission.

The shared decoder observations.cure_evidence(kind, body, caster,
target) inspects a copy of an inbound 0x28 or 0x29 body and returns evidence
and message fields or None. Bind these only to an unambiguous outstanding
Cure send for the same caster and intended target. The map messages lack a
local attempt ID. Generic errors and late results require producer-side
correlation. Omit ambiguous evidence. Replay cannot authenticate the source of
a supplied trace. Only Cure currently has a server decoder.

A magic_finish with message 7 confirms healing. Other finish messages are
unknown. Magic interruption and message 16 indicate interruption. Recognized
battle_message errors indicate rejection. An interruption followed by a more
specific error uses that rejection. Contradictory success and failure evidence
is flagged for review. Missing evidence remains unobserved.

## Reviewing a report

Each JSON trial records UTC decision and send times, the sanitized snapshot,
resolver prediction and reasons, controller gate, selection, server events,
outcome and timestamped discrepancies. The report counts discrepancies
individually. A single trial can expose more than one disagreement.

* gate_disagreement compares a known controller gate with known executability.
* send_after_decline and unexpected_send identify sends conflicting with
  observed decisions or predicted execution blocks.
* unexpected_success and unexpected_rejection compare definitive outcomes
  with mechanical availability. A controller-only range, freshness or permission
  restriction does not prove the server would reject a cast.
* conflicting_results indicates ambiguous server evidence.

An unselected action alone produces no discrepancy. Unknown predictions,
timeouts and interruptions cannot establish that the initial eligibility
prediction was wrong. Inspect timing and changing state before attributing a
mismatch to a defect.

The allowlist retains key-specific progression and runtime fields, statuses,
timers, permissions, relative distance, decision codes and evidence. It removes
free text, identity fields, absolute positions and unrelated capabilities.
The caster is labeled observer. The target label preserves only the distinction
between Exotaru, other and unknown. Unknown status names become unrecognized.
A sanitized snapshot is scoped to its own key. Never use it as a full character
inventory. Ages are relative to the decision instant and remain fixed on replay.

## A1 player comparison · 2026-12-22

Replayed the existing Dec 20 22:45:41 UTC version 1 capture offline with
the matching local catalog. The time identifies the file, not a deployment.
The 145 observations yielded 86 decisions, 80 without a send and six sent
Cures. All six had a prepared check and a correlated MagicFinish message 7.
Send to result ranged from 2.201 to 2.564 seconds. Five results followed
hold expiry and one preceded it. All six released follow after both events.
Five recorded subsequent movement. The absent sixth movement is inconclusive.

For each sent attempt, select its records by attempt ID in file order. Call
`shadow.summary` on the prefix ending just before the first server event,
then on the complete attempt. All six prefixes returned `unobserved`. All
six complete attempts returned `confirmed` with unchanged predictions.
Availability and executability stayed unknown for all six. Examples of
missing evidence include server cooldown and targetability. Zero reported
discrepancies does not measure prediction accuracy here. Separately, the
four-event synthetic control produced two decisions, one send and the one
expected rejection discrepancy.

The pin identifies the catalog. Exact running controller code, deployed
server version, raw correlation and independent HP changes cannot be
verified from this file. The decoder records the result message without a
recovery amount. No interrupted attempt appeared in the six. The existing
offline late-result test in `tests/capabilities/test_live_capture.py` now
checks the cropped control and an unrelated target. Keep this PC evidence
separate from [native A1](ffxi-trust-live-validation.md#a1--reconstruct-one-cure-from-start-to-effect).
