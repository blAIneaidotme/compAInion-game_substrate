# Job Capability System engineering checkpoint

## Resuming
Read this file from the bottom for the latest completed phase, then
docs/whm-source-map.md, docs/job-capabilities.md when present, the local
reconciliation ledger and git status --short --branch. Preserve the untracked
controller, control package, UI, test suite and modified remediation plan.
Work on review/control-contract-phase-2, base 70207b3. No commits, server
writes, launches or restarts. The scope correction limits all templates to WHM.
The successor SHA-256 is 6a0655fccaba9591f01a70d8e2a1fdddb67c947f78b029e7a1d16730ca8dd7d3.
Existing offline suite had 98 passes. Run python3 -B -m unittest discover for
regression, with temporary Unix socket binding allowed. Keep generated data local.

## Phase 1 complete · 2026-12-20
Created this checkpoint and docs/whm-source-map.md. Inspected the pinned
checkout, scripts, settings, schema, recovered decisions and read-only WHM
progression. Found learned Cure independently of level. Verified job-point
gift and equipment exceptions. No new code tests yet. Open issues include
effective deployment overrides, Asylum, merit flags and missing Lua handlers.
Next implement game-neutral data contracts with explicit uncertainty and a
read-only FFXI boundary.

## Phase 2 complete
Added compainion_capabilities/model.py, package initializers, tests/capabilities
initializer and docs/job-capabilities.md. Schema 1 separates seven contracts,
unknown facts, deterministic gates and execution evidence. Passed a three-state
smoke test. Adapter inputs and resolution are pending. Next extract only WHM
from the pinned source and validate deterministic output.

## Phase 3 complete
Added compainion_capabilities/ffxi/extract.py, generated/.gitignore and
local-only generated/whm.json. Ran extraction twice and verified identical
bytes, restored model equality and SHA-256
59b5ca60e2d14c44982c41b1c17ba4a666393ef36c0c638b04a257084b756979.
302 rows including 122 shared Trust entries, 114 spells, 9 abilities, 25
weapon skills, 23 trait ranks and 9 skills. 109 scroll IDs verified through
SQL, 2 temporary grants, 2 JP gifts. Diaga II acquisition unknown. Trust
rules remain outside scope. Pinned git content only, no upstream data for
commit. Next add WHM tactical annotations and a readable full progression view.

## Phase 4 complete
Added compainion_capabilities/ffxi/white_mage.py. Verified reference projection
covers all 302 entries. Inspected tactical categories and upcoming levels
(Dia at 3, Paralyze at 4). Status lists derive from the source map. Priorities
and Cure advice are proposals, independent of mechanical checks. Other actions
need more situational evidence to recommend. Next resolve WHM main or subjob
against observations and execute no actions.

## Phase 5 complete
Added compainion_capabilities/ffxi/resolve.py and local-only
generated/hawtsforyou.json with dated persisted observations. Resolved all
302 rows without runtime telemetry. Cure is learned and eligible. Availability
and executable status remain unknown. Uses explicit job gates, conditional
statuses, target rules, timers, active weapon and ability evidence. No live
binding or other job path. Next add the read-only CLI, synthetic demos and
typed snapshot validation.

## Phase 6 complete
Added compainion_capabilities/ffxi/{__main__,diagnostics}.py. Smoke-tested all
views in readable and JSON form, including 270 native actions (one existing
controller method), six simulated Cure cases and persisted progression. No
runtime observations are attached to the database snapshot. Next add focused
tests, review conservative unknown handling, run full regression and update
documentation and the reconciliation record.

## Phase 7 complete · 2026-12-20

Added tests/capabilities/test_white_mage.py. Refined handling of stale
observations, unknown effects and active method evidence in ffxi/resolve.py
and filtering in ffxi/diagnostics.py under compainion_capabilities. Missing
spells require a confirmed unlock so that unverified job-point gifts stay
unknown. Updated docs/job-capabilities.md and docs/control-interface-architecture.md.
Restored the missing RECONCILIATION_STATUS.md from the main branch (original
blob e824c9cfae34d0fd05df75e9e00fd85bd5c4b13f) and appended the WHM update.

All 28 capability tests passed. Full discovery passed all 126 tests including
the 98 previous cases. The six simulated Cure scenarios agreed with the
existing Controls.cure_blocker check offline. Normal was executable. At 6 MP
with Weakness or 7 MP without it, MP was insufficient. Distance of 25 yalms,
resting and death blocked casting. A separate test allows Weakness with 8 MP
and a ready timer. Controller and catalog hashes match those recorded above.
Both local JSON files are ignored. No service interaction for gameplay.

Remaining limits include unverified effective server settings, Asylum targeting,
Diaga II acquisition, Full Cure handling, Protectra V and Shellra V merit
requirements, special weapon unlocks and Trust rules. Only Cure has a modeled
controller binding. Saved progression confirms WHM 1 and learned Cure. No
runtime availability or permission was inferred from it.

### Resume from here

Follow the Resuming section above. Recheck the local diagnostics with

```bash
python3 -B -m compainion_capabilities.ffxi demo --catalog generated/whm.json
python3 -B -m compainion_capabilities.ffxi character --catalog generated/whm.json --snapshot generated/hawtsforyou.json --key spell.cure
```

If the catalog is missing, regenerate it with
`python3 -B -m compainion_capabilities.ffxi.extract --output generated/whm.json`.
Use a new path for comparisons. If the character file is missing, omit
--snapshot and leave facts unknown until a fresh read-only observation exists.

Next engineering task is offline replay of a sanitized WHM runtime trace
against the resolver and Controls.cure_blocker around movement, cast hold,
target age and cooldown boundaries. Record any disagreements before considering
live integration. Preserve WHM-only scope and keep all dispatch in the existing
controller. No additional job generation or live testing is authorized here.

## WHM matrix · component 1 complete

Added compainion_capabilities/ffxi/matrix.py and the matrix view in diagnostics.py.
resolve.py now optionally reports named groups of the original checks and shares
its Cure age and range constants with the presentation. No eligibility rules in
the view. JSON smoke test returned all 302 entries. Persisted Cure showed
learned=yes and executable unknown. Existing 28 WHM tests passed.
Run python3 -B -m compainion_capabilities.ffxi matrix --catalog generated/whm.json
--snapshot generated/hawtsforyou.json --key spell.cure with optional --json.
Next add offline matrix regressions, then implement optional read-only shadow
comparison, sanitized event capture/replay, integration tests and documentation.
Continue with WHM only, leave gameplay files untouched.

## WHM matrix · component 2 complete

Created tests/capabilities/test_matrix.py. Seven matrix tests plus the original
28 WHM tests passed. Compared all 302 rows with the existing resolver and
checked dynamic costs, target and timing gates, stale evidence, gear, unknowns,
support and both output modes. Uses same local-source test guard as extraction.
Next implement opt-in shadow comparison from independent timestamped evidence.
Keep tactical selection separate from readiness and require explicit correlated
server results. Capture/replay and integration tests still pending.

## WHM shadow · component 3 complete

Added compainion_capabilities/ffxi/shadow.py. Correlates a decision snapshot,
optional observed send and independent server evidence by attempt ID and key.
Compares readiness with executability, and definitive server outcomes with
mechanical availability. Tactical abstention, missing observations and mid-cast
interruption alone are inconclusive. Three smoke checks passed for abstention,
rejection and missing result. This component currently expects normalized
records. Next build the strict sanitization boundary and JSONL capture/replay
interface, then integration tests and documentation. No controller changes.

## WHM shadow · component 4 complete

Added compainion_capabilities/ffxi/observations.py and extended shadow.py.
Version 1 JSONL capture consumes stdin or a file, emits allowlisted records,
normalizes UTC and replaces absolute positions with distance. Replay repeats
sanitization, validates chronology and correlation, produces a console report
or JSON with decision state and dated discrepancies. cure_evidence decodes
copied inbound Cure events for a future detached producer. No capture hook,
live connection, server write or dispatch. Trial IDs must be assigned by that
producer. Synthetic example | capture | replay reported two decisions, one
send and one deliberately unexpected rejection. The controller hash is unchanged.
Next integration tests for real offline controller checks, packet fixtures,
sanitization, malformed evidence and CLI round trips, then run the entire suite
and document commands and evidence limits.

## WHM integration tests complete · component 5 in progress

Added tests/capabilities/test_shadow.py with 12 tests. Compared pre-decision
facts with offline Controls.cure_blocker around position age, cast hold,
movement and cooldown. Preparation can begin during motion even when the
resolver predicts immediate casting blocked. Use a send-time gate comparison
for the final decision. Confirmed that all 270 active rows retain the same
resolution after capture of the synthetic snapshot. Tested copied 0x28/0x29
fixtures and detached CLI. Updated matrix.py for compact summary and resolve.py
to distinguish unknown range applicability. All 47 capability tests and full
145-test discovery passed with no skips, including all prior 126 tests.
Next finish documentation and check final file state. No real trace yet.

## WHM matrix and shadow validation · component 5 complete · 2026-12-20

All five requested components complete. Updated docs/job-capabilities.md and
RECONCILIATION_STATUS.md, added docs/whm-shadow.md. Local ignored fixtures
generated/whm-synthetic.jsonl and generated/whm-synthetic-report.json show
a tactical skip plus a deliberate MP rejection. Replayed from disk with two
decisions, one send and one discrepancy. git diff --check passed. Controller
and catalog SHA-256 match the original checkpoint. Tests passed 145 of 145
(126 preserved, 7 matrix and 12 shadow). No live capture or gameplay test.

### Latest resume point

Read the Resuming section at the top and docs/whm-shadow.md. Keep the existing
uncommitted work. Run the following from the repository root.

```bash
python3 -B -m compainion_capabilities.ffxi matrix --catalog generated/whm.json --snapshot generated/hawtsforyou.json --key spell.cure
python3 -B -m compainion_capabilities.ffxi.shadow replay --catalog generated/whm.json --input generated/whm-synthetic.jsonl
python3 -B -m unittest discover
```

If the synthetic trace is absent, pipe the shadow example command to replay as
shown in docs/whm-shadow.md. Next engineering task is to replay an independently
captured, authorized WHM trace with explicit final decision timestamps. Check
settling versus send, stale target retries and cast hold transitions. Treat
ambiguous packet correlation as unobserved. No live producer exists yet. The
detached capture interface expects structured input, and only Cure has server
outcome support. Keep shadow one-way and leave PSMS and gameplay unchanged.

## Hawtsforyou controller connection · implementation in progress

User requested an optional diagnostic connection on the successor. Updated
psms_ffxi_control_v1.py, added compainion_capabilities/ffxi/live.py, extended
observations.py and shadow.py. The former controller checksum is now historical.
Off by default, --shadow-capture NEW_JSONL enables a bounded local writer.
--shadow-profile optionally supplies persisted WHM progression. No resolver
runs on the gameplay path. Initial 26 controller timing/gameplay and 12 prior
shadow regressions passed separately. Next verify lifecycle capture end to end
with simulated controller packets, error handling, consent-free offline CLI
preflight without authentication, full discovery, launch and review guide.
No game launch, service change or server write.

## Hawtsforyou optional diagnostic connection complete · 2026-12-20

This supersedes the earlier detached-only status. User requested the explicit
connection to psms_ffxi_control_v1.py. Its new SHA-256 is
c9c6cecf1765683b64e70cb78df7faf40946b725baee35ae58c0a1b4f79319d8.
Added compainion_capabilities/ffxi/live.py and tests/capabilities/test_live_capture.py.
Extended observations.py and shadow.py for sanitized lifecycle events and
separate initial and final predictions. Updated docs/whm-shadow.md,
docs/control-interface-architecture.md and RECONCILIATION_STATUS.md.

The controller only publishes observations when explicitly enabled. The
bounded writer uses a private new file. Overflow or a writer failure stops
capture and reports incomplete status on exit. Replay alone runs predictions.
Cure attempts receive unique local IDs. Follow suspension and position settling
precede the final check. Actual datagram transmission, server outcomes, cast
completion, hold expiry, follow release and the first moving follow transmission
have separate evidence. A follow release need not produce movement.

All 158 tests passed with no skips, including the previous 145 and 13 new.
Verified identical outgoing gameplay payloads with a simulated map loop,
blocked and revalidated casts, rejection and retry IDs, timeout, timing,
early movement, partial sends, sanitization and observer failure isolation.
Offline launch preflight passed the local resource and profile checks and
stopped before certificate lookup and authentication. Simulated replay using
generated/whm.json and generated/hawtsforyou.json recorded 11 events, one
confirmed Cure and zero discrepancies. git diff --check passed. No live login,
service restart, database change or commitment of local data.

### Resume from here

Read docs/whm-shadow.md and check git status --short --branch first. Preserve
all existing uncommitted work. No further implementation is required to start
the first live test. Next task is reviewing a real trace after the operator
launches Hawtsforyou. Do not launch a character or restart a service without
authorization. Use Bash in Konsole from this repository, with no other active
Hawtsforyou session or controller.

```bash
trace="generated/hawtsforyou-$(date -u +%Y%m%dT%H%M%SZ).jsonl"
echo "$trace"
python3 -B psms_ffxi_control_v1.py --enter Hawtsforyou --party --shadow-profile generated/hawtsforyou.json --shadow-capture "$trace"
python3 -B -m compainion_capabilities.ffxi.shadow replay --catalog generated/whm.json --input "$trace"
```

Use the last command after logout, adding --json for structured review. Compare
the preparation and final checks, look for movement before both completion
and hold expiry, and check rejected attempts and retries. Known limitations
include unobserved zone, statuses, global action readiness, actual server recast,
targetability and permission. The saved level and learning are historical.
Unknown predictions can coexist with confirmed outcomes. No real gameplay
trace has yet been collected. Stay focused on Hawtsforyou WHM only.
