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

## Hawtsforyou recovery-priority validation · 2026-12-20

Added three focused tests in `tests/control/test_companion_gameplay.py`.
They verify that recovery ignores Exotaru movement, combat and non-emergency
damage; that emergency Cure is gated at 40% inclusive and blocked for 41%,
insufficient MP, dead or out-of-zone target, out-of-range target and stale
position; and that an interrupted emergency cast preserves recovery with 10 MP, respects the
recast window, blocks follow while HP/MP are partial, and releases recovery
only after full recovery and confirmed standing. The battle fixture accepts an
actor ID so the combat case represents Exotaru attacking another target.

No production code changed. Validation:

```text
python3 -B -m unittest tests.control.test_companion_gameplay -v
Ran 21 tests — OK

python3 -B -m unittest tests.control.test_control_interface tests.control.test_cast_timing -v
Ran 63 tests — OK

python3 -B -m unittest discover -v
Ran 161 tests — OK
```

The first sandboxed combined-suite attempt was denied temporary Unix socket
binds; the same command passed outside the sandbox. Full discovery also passed
outside the sandbox. All tests use offline fixtures; no game or server was
contacted. The active `main` checkout was not switched or edited; validation
and edits took place in the isolated worktree for
`review/control-contract-phase-2`.

The tested cases establish the requested local recovery invariants, including
the inclusive threshold and follower hold. They do not establish behavior in
a live game. A real authorized Hawtsforyou trace remains outstanding.

## Terminal autorest diagnosis and diagnostics · 2026-12-21

### Original live findings and limits

The reported live process was PID 978595, launched from this worktree with
`python3 -B psms_ffxi_control_v1.py --enter Hawtsforyou --party
--shadow-capture generated/hawtsforyou-20261221T012600Z.jsonl`. By the time of
this investigation the PID was absent from `/proc`; no terminal input,
descriptor, process environment, or loaded-code identity could be recovered.
The earlier read-only process check had identified the requested script and
worktree, but it could not preserve the input line or loaded Python code for
later inspection.

The capture contained 105 records, all `decision` events, from
2026-12-21T01:26:21.709245Z through 01:28:44.641500Z. Records showed
autoheal enabled, 2 MP, Exotaru at 52% HP, `recovering=false`, and snapshots
with the target in the same party and zone and Hawtsforyou not resting. No
terminal command or `autorest` value was recorded. At 2 MP, Cure was blocked
by its 8 MP cost; at 52%, Exotaru was above the 40% emergency threshold.

The inspected command parser accepts the exact normalized `autorest on` and
prints the expected confirmation when a target is present. Its generic help
is emitted by the unknown-command fallback. Therefore the reported help means
the line reached that fallback or the process was running different loaded
code. The capture and exited process do not establish which. The original
live failure remains unexplained; no root cause is claimed.

### Changes

- Added an offline `Controls.tick()` regression for the exact
  `/autorest on\n` input, a valid Exotaru party target, and 2 MP. It asserts
  recognition, confirmation output, autorest enablement, and recovery entry.
- Unknown-command output now gives a short per-process keyed HMAC fingerprint
  and explicitly suppresses the input text. Raw terminal input is not written
  to the diagnostic capture.
- Diagnostic captures now record a sanitized command-recognition boolean and
  autorest/recovery state at the end of the tick. Replay reports command
  observations separately from Cure trials. Trace format is version 2; the
  reader continues to accept version 1 traces.
- Added regressions for unknown-command privacy, capture fields, command event
  replay separation, and version 1 compatibility. No recovery decision logic
  changed. No game or companion process was contacted or restarted.

### Final validation

```text
python3 -B -m unittest tests.control.test_companion_gameplay tests.capabilities.test_live_capture tests.capabilities.test_shadow -v
Ran 51 tests — OK

python3 -B -m unittest tests.control.test_control_interface tests.control.test_cast_timing tests.capabilities.test_live_capture tests.capabilities.test_shadow -v
Ran 91 tests — OK

python3 -B -m unittest discover -v
Ran 166 tests — OK

git diff --check
Passed
```

The socket-dependent suites required running outside the sandbox because
temporary Unix-domain socket binds were denied inside it. The final adjacent
and full-suite runs passed. The live command-input cause remains unverified;
the new offline regression establishes the current source behavior only.

## Position responsiveness · 2026-12-20

### Protocol findings and change

The active client sends one UDP map frame, waits for its matching map reply,
decodes all contained messages and applies `Controls.receive()` before the next
tick. Entity position observations are updated by inbound map message kind 13;
the handler has no request ID correlation. Stale position recovery sends a
`CHARREQ` (kind `0x16`) in the next map payload. The repository contains the
client packet implementation but not the LandSandBoat server handler, and the
recent capture has no prior request/reply timestamps. It therefore cannot
prove whether kind 13 updates are unsolicited or determine a server-safe
maximum snapshot request rate.

The old source retried a stale-position snapshot every three seconds while
also allowing positions up to three seconds old. The recent capture had 12 of
84 decision snapshots over the freshness boundary (position age p90 3.187 s,
maximum 5.602 s). It did not record CHARREQ or matching kind 13 timing. The
position refresh interval is now a separate one-second retry while the
three-second freshness gate remains unchanged. This permits at most one stale
position snapshot request per second, bounded by the map reply loop (which
also has its existing 250 ms sleep); it does not alter target identity,
coordinates, range validation, HP/MP refresh, recovery, or emergency Cure
policy.

Opt-in sanitized capture now records map send and reply timestamps (and reply
wait duration), position snapshot request age, kind 13 processing duration
and acceptance, and changed position-gate reason/age for distance, follow and
healing. It records no entity IDs or raw coordinates. These measures can
separate controller retry delay from server/forwarder response delay in a
future permitted live test. Source and replay tests do not establish the
server's rate limit, unsolicited update behavior or real-world responsiveness.

### Validation

```text
python3 -B -m unittest tests.control.test_companion_gameplay tests.capabilities.test_live_capture -v
Ran 41 tests — OK

python3 -B -m unittest tests.control.test_control_interface tests.control.test_cast_timing tests.capabilities.test_shadow tests.capabilities.test_live_capture -v
Ran 92 tests — OK

python3 -B -m unittest discover -v
Ran 168 tests — OK

git diff --check
Passed
```

Socket-backed tests required running outside the sandbox because temporary
Unix-domain socket binds were denied inside it. No game/controller was
launched, stopped or contacted; no changes were committed.

## HP/MP observation responsiveness · 2026-12-20

Kind `0xdd` and `0xdf` both call the same `observe()` path. A valid packet
updates the shared `(HP, MP, HP%, MP%, monotonic timestamp)` entry used by
both `/vitals` and `fresh_vitals()`; `/vitals` prints changed values from that
same entry. The packet handler runs synchronously before `tick()` on each map
reply, with no extra observation queue or display poll. The client accepts
these messages without request correlation, while it also sends a
`GROUP_LIST_REQ` when vitals or roster data are absent/stale. No server source
or packet trace establishes which updates are unsolicited or the server's
response cadence.

The existing five-second interval throttles repeated group-list requests
after data becomes stale; comments say unchanged values need not be polled
periodically. It is not a five-second delay applied to every incoming MP
change. `fresh_vitals()` accepts data up to ten seconds old. The saved live
capture has decision MP and vitals ages but no kind `0xdd`/`0xdf` timestamps,
group-list request times or threshold-recognition time. It therefore cannot
attribute the reported six-second observation delay. Its snapshots show MP 6
with autorest already in recovery and vitals ages ranging from near zero to
about 6.4 seconds. This establishes that the controller had recognized low MP
by those decisions, not when the server-side MP crossed the threshold.

Source did reveal a controller-side delay: while idle, `rest_tick()` returned
before checking low MP whenever a cast, cast hold, or preparation was active.
An accepted low-MP packet during that interval updated the displayed/cache
value immediately but recovery entry waited until the action gate cleared.
Recovery entry now occurs before that gate. The existing gate still blocks
resting, follow movement and emergency Cure until the action permits them; MP
threshold, freshness, party identity, range and emergency-Cure rules are
unchanged.

Opt-in diagnostics now record accepted vitals updates (packet kind and
sanitized HP/MP values), stale group-list requests with observation ages, and
the MP-threshold recognition time and vitals age. This can measure packet to
recognition latency in a future live capture. No five-second refresh interval
change was made because existing evidence does not prove it caused the six-
second report. Remaining uncertainty is packet arrival/update cadence and
whether the reported event occurred during a cast/hold or while cached vitals
were stale.

Validation for this change:

```text
python3 -B -m unittest tests.control.test_companion_gameplay tests.capabilities.test_live_capture -v
Ran 43 tests — OK

python3 -B -m unittest discover -v
Ran 170 tests — OK

git diff --check
Passed
```

The new regressions prove that low MP from an accepted self-vitals packet
starts recovery while a cast is active without clearing that cast, and that
capture records packet kind/value, stale snapshot request age, and threshold
recognition age. These offline checks do not measure live packet arrival or
explain the six-second report conclusively.

## Observation refresh timing · 2026-12-20

Position snapshots now prefetch at two seconds of cached position age. The
three-second position validity gate and one-second retry interval are
unchanged. Roster/vitals snapshots now prefetch at nine seconds of vitals age,
leaving one second for the measured map-cycle and reply latency; the ten-second
validity gate and five-second request minimum are unchanged. Request timestamps
do not update either cache. Only valid received observations can do that.

The owner map loop skips its 250 ms pre-send sleep only when the next payload is
a position (`0x16`) or roster/vitals (`0x76`) snapshot request. Ordinary map
frames retain existing pacing; there is no faster global poll or extra receive
thread. Existing recovery persistence, emergency Cure eligibility, target
validation, cast timing and cast-hold release behavior were not changed.

Validation:

```text
python3 -B -m unittest tests.control.test_companion_gameplay tests.capabilities.test_live_capture -v
Ran 47 tests — OK

python3 -B -m unittest tests.control.test_control_interface tests.control.test_cast_timing tests.capabilities.test_shadow -v
Ran 75 tests — OK

python3 -B -m unittest discover -v
Ran 174 tests — OK

git diff --check
Passed
```

The socket-backed adjacent and full suites required the approved external
socket permission. Protocol-side request limits remain unknown; no live
controller or game was contacted, and no capture was modified.

## WHM capability, command, and companion-state investigation · 2026-12-21

The investigation is complete as an evidence-gathering/documentation task.
Read [the full report](docs/whm-capability-and-state-investigation.md) and
[the machine-readable inventory](docs/whm-capability-inventory.csv) before
resuming WHM work. The CSV contains all 302 extracted entries: 114 spells, 9
job abilities, 25 shared weapon skills, 23 passive trait ranks, 9 skills and
122 Trust rows. Only Cure has a controller binding. The report records the
three separate command surfaces, required companion-state categories,
observation/freshness limits, actual interface operations, and evidence
classification. It is not an implementation or governance approval.

### Verified pinned-source protocol facts

LandSandBoat `38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc` establishes:

- C2S `0x076 GROUP_LIST_REQ` invokes `CParty::ReloadPartyMembers`; S2C `0x0DD`
  group-list `PacketData` carries exact party HP/MP (and TP/percentages).
- C2S `0x078 GROUP_CHECKID` returns group identity (`0x0E1`), not party
  vitals.
- Targeted C2S `0x016 CHARREQ` sends an entity update that can include Hpp,
  but it does not carry exact HP or MP. The controller does not use this
  update for Cure vitals.

This supersedes the prior checkpoint's unresolved question about whether
`0x078` or a targeted `0x0DD Check`/`0x0E2` path can retrieve exact party
vitals. It does not establish that the deployed server matches the pin, the
server's effective request limits, or the response cadence. The controller's
existing `Controls.refresh_observations()` already sends `0x076` at the
current nine-second vitals prefetch with a five-second minimum request
interval. Request time does not update cache timestamps; Cure decisions still
require valid observations under the existing position/vitals freshness
limits. No new query path or request cadence was implemented here.

### Next evidence and review gates

Decide whether to propose changing the existing `0x076` refresh triggers or
cadence only after establishing deployed protocol parity, measuring
request/reply timing and limits, and specifying how received observations are
identified, timestamped, validated, and correlated with the target and
decision. Preserve existing strict freshness checks unless a separately
reviewed change is supported by evidence. Offline tests establish local code
behavior, not server limits or live timing. The previous checkpoint's general WHM inventory task is
superseded by the completed report, while its unresolved action-specific
mechanics and live-trace limitations remain.

Further capability work should select one category/action explicitly and
follow its source implementation, character-state evidence, offline tests,
and outcome evidence. Unresolved areas include action-specific Lua/runtime
checks, Trust eligibility, acquisition/equipment routes, effective recasts,
deployment configuration, and source-correlated live outcomes. The report
does not select an implementation design, authorize a controller action, or
settle governance.

Earlier entries that say no gameplay trace had been collected describe those
earlier checkpoints. Subsequent operator-run captures are reported in the
later terminal and vitals investigation sections. Those captures do not
establish that the deployed server matches the pinned LandSandBoat revision.

No tests were run for this documentation reconciliation. No controller, game,
server, live character, or configuration was changed or contacted.

## WHM documentation recovery · 2026-12-22

Recovered the nine-file WHM review from the 251,498-byte saved diff reported
in the Dec 20–21 Codex investigation. It applied cleanly at PR #4 head
`33866ca` on local `integration/ffxi-trust-resumption`. The review clone
is gone. The saved diff and PR remain untouched. Retain the investigation
as a dated source snapshot. Keep the CSV with its report so that the Trust
comparison can cite specific existing rows without creating another matrix.

Read-only verification against LandSandBoat `38d0a402` compared all 302
unique CSV entries (including requirements, action metadata and source paths)
to an in-memory extraction. The local ignored catalog loaded as the same
bundle. Only `spell.cure` has a controller binding. All seven
`python3 -B -m unittest tests.capabilities.test_matrix` tests passed.
Character availability, deployment parity, polling limits and action outcomes
still need separate evidence. No changes to refresh policy or gameplay.

## Trust resumption · 2026-12-22

Start with `git worktree list`, `git status -sb` and `git log -4 --oneline`.
Use local `integration/ffxi-trust-resumption` for this continuation. Its base
is the recovered WHM review `5df5e26` over PR #4, joined here with
`origin/main` and the research tip. This integrates documentation locally.
The original working directory is still on `main`. Later dated entries
below supersede this intake snapshot.

### Git and files at intake

Checked all eight GitHub heads on Dec 22. Fetched the two missing histories.
Before this continuation no local branch contained an unpushed commit.

| Branches | State before new work |
|---|---|
| main | Local `cf8f037` behind GitHub `7a3badb` by three documentation commits (`d0647c1`, `25400e4`, `7a3badb`). |
| research/ffxi-trust-behavior | Local and remote `a8fd566`. Common base with GitHub main `e272990`. Eight commits exclusive to main, three to research, all three research commits documentation only. |
| integration/reconcile-main-review-2026-12-20 and review/control-contract-phase-2 | Both local and remote at `e272990`, already ancestors of main. The old recovery and research worktrees are missing from /tmp. Their Git registrations remain. |
| docs/project-readme-and-status | Remote `33866ca`, open PR #4, ten commits beyond `25400e4`. Source of README, status, orientation and advice correction. |
| docs/reconcile-recovery-verification | Remote `36f09f1`, same tree as squash `d0647c1`. |
| test/oom-recovery-charreq-assertion and chore/reproducible-offline-tests | Remote `6cbda25` and `ce36b86`, merged on main. |

Original checkout had nothing staged. The 56 added lines in
`psms_ffxi_control_v1.py`, untracked `compainion_control/ffxi_events.py`
and `tests/control/test_fields_of_valor.py` implement a manual FoV exchange
including explicit repeat choice and page-mask cancellation. No observer,
mirror or proven registration. Another 39 untracked files were bytecode.
The five ignored generated artifacts comprise a WHM catalog, character
snapshot, synthetic JSONL and report, and a separate 145-event Cure trace.
Keep them private. No Trust recordings or populated worksheet found here.
The later 105-decision autorest trace described above is a different capture.

Stash `57ae9bf` remains intact. Its Python tree differs from main only
in `tests/control/test_companion_gameplay.py`. Thirteen tests survived there
alongside a weaker opcode-only assertion. Preserve main's CHARREQ assertion and
recover only missing tests. This explains the earlier 177 vs 164 counts.
The historical 174 run predates three Cure readiness tests.

### What the sessions establish

The Dec 20–21 WHM and recovery session recorded the review diff recovered
above. The interrupted FoV thread and Dec 21 direction document describe a
separate line of work. The Dec 21 Codex session **Review FFXI Trust
architecture** began in PSMS and used a separate CGS worktree. Its last
request was to prepare validation, preserve checkpoint 02, and defer
companion behavior. Its final report and Git push reflog agree on checkpoint
03. No subsequent Trust implementation or scored run surfaced in the
accessible local records. Missing temporary worktrees, remote-only
conversations and deployment history cannot be reconstructed from Git.

* `455b7e4` traced shared behavior and 12 examples.
  [Checkpoint 02](docs/ffxi-trust-checkpoint-02.md) at `1ce180c`
  completed the 12-area source pass and [catalog](docs/ffxi-trust-catalog.md).
* [Checkpoint 03](docs/ffxi-trust-live-validation.md) at `a8fd566` added
  12 cases across eight areas and a [blank ledger](docs/ffxi-trust-live-results.md).
  It completed preparation. **F1 is the first missing observation**. Review
  an authorized recording of the marked turn, stop and return with Naji
  first, then Kupipi first. Record both adjacent gaps, leader gap, turn
  order and timing uncertainty. No qualifying recording is available here.
  Leave counts at zero. New play requires separate authorization.
* [Offline evidence](docs/ffxi-trust-evidence.md) and session command
  output agree on 24,156 Lua profile invocations (122 × 99 × 2), 39 listener
  and 34 TP-setting sites. The stub probed callbacks and registrations.
  It did not execute C++ combat. Historical unittest results were 163/164
  on research, 171/171 on dirty main including seven FoV tests, and
  26/27 vs 27/27 on targeted runs. The single failure was the old OOM
  refresh expectation fixed on main. No rerun of those historical trees.
* Rechecked clean local LandSandBoat `38d0a402` read-only. Matched all
  122 files to summon IDs and all 440 active registration lines across
  61 scripts. Checked 151 specific-magic requests against assigned YAML
  lists and the recovered inventory. See the [nine exceptions](docs/ffxi-trust-evidence.md#specific-magic-cross-check).
  Verified the 12 protocol IDs against the zero-count ledger. The merged
  Python tree matches GitHub main. No live or database checks.

### Design, implementation and proof

| Area | Designed or learned from source | Implemented in CGS | Evidence and remaining gap |
|---|---|---|---|
| Identity and direction | PSMS manages servers. CGS supplies gameplay infrastructure. Each ImAgInary Friend plays an independent PC with account, inventory, jobs, progression and memory. | Headless selected-character session, in-memory profile, character snapshot. | Configuration tests and historical operator observations. No durable personality, learning or multi-account coordinator. [DEC-042](RECONCILIATION_STATUS.md#decision-register) keeps current player settings authoritative. |
| Position and lifecycle | Predecessor spacing bands, role distances, bounded replanning. Summoner zoning clears Trusts. Ordinary PC party membership can reload. | Single-leader trail, position and roster checks, regroup pause, KO and Raise acceptance. Map transfer stops the session. | Offline movement and invalidation fixtures plus operator follow observations. No peer formation, hostile assist or verified transfer continuation. Retain stable identity across zones but discard local targets, paths and pending actions before reacquisition. |
| Evaluation | Ordered gambits may attempt several actions per pass. Target order, suppression by other casts, TP, chains and bursts depend on current observations. | [WHM matrix](docs/job-capabilities.md), [source map](docs/whm-source-map.md), resolver and advisory healer profile. Controls handles one Cure recipient, below 75% normally and at most 40% during recovery. | Matrix tests verify projection. No imported gambit engine, tier chooser, party triage, peer reservations or policy integration. Summon rows describe spells. They confer no NPC skills. |
| Execution | Candidate, selection, final check, send, result and measured effect need separate evidence. | [Owner loop](docs/control-interface-architecture.md), typed v2 requests, retries, post-result freshness, one-way [shadow replay](docs/whm-shadow.md). Cure alone has a binding and result decoder. | [Traceability](docs/ffxi-controller-traceability.md) covers an older baseline. Controller fixtures and operator Cure, rest, emergency and KO reports support specific PC behavior. They cannot prove Trust outcomes or deployed revision. |

### Resume sequence

1. Preserve the existing controller comparison baseline by restoring the
   missing observation, Cure, recovery and command regressions. Run gameplay,
   timing, matrix, replay and full offline tests with temporary local sockets.
2. While native F1 evidence is missing, exercise the **PC side** of F1
   in the existing gameplay fixtures and A1 in existing shadow replay.
   Compare a cropped attempt to the complete result. A send or timer
   alone leaves success unknown. Never enter PC or synthetic evidence
   in Trust trial counts.
3. Score native observations in worksheet order as material becomes
   available. Split deployments, account for missing settings and record
   exclusions. Resolve conflicts with the pinned predictions first.
4. Proposed first decision experiment after validation and review is
   offline Cure comparison using existing snapshots, resolver and advice.
   Contrast Kupipi's combat-only strict 25/75 thresholds with PC 40/75,
   including 24/25, 40/41, 74/75, unknown combat, stale evidence, low MP,
   recast and rejection. Keep profile preferences subordinate to evidence,
   permission and controller revalidation. Do not feed replay into Controls.
   Multi-recipient ranking, peer intent expiry, role formation and zone
   reconciliation each need their own evidence before execution changes.

## Player controller baseline restored · 2026-12-22

After reconciliation `3fc08e3`, recovered the 13 missing regression cases
from `57ae9bf` without applying or dropping the stash. They cover prefetch,
timestamps and pacing, low MP during a cast, post-result readiness, terminal
input, emergency eligibility and interrupted recovery. The only remaining
difference from that stashed test file is main's stronger exact position
request check. Research expected silence, the stash checked opcode 0x16,
and main checks all eight bytes. No controller changes were needed.

`python3 -B -m unittest tests.control.test_companion_gameplay tests.control.test_cast_timing`
passed 27 tests before restoration and 40 after. `git diff --check` passed.
These are offline fixtures for the PC comparison, with no live samples.

## Player comparisons for F1 and A1 · 2026-12-22

Local `integration/ffxi-trust-resumption` after `3697015`. Locate the
current checkpoint commit with `git log -1 integration/ffxi-trust-resumption -- JOB_CAPABILITY_CHECKPOINT.md`.
The branch is durable even if the temporary worktree disappears. Inspect
worktrees before resuming. Keep the original dirty main separate.

Added the [F1 player trail fixture](docs/ffxi-trust-evidence.md#player-comparisons-for-checkpoint-03)
and extended the late-result test with the A1 cropped control. Reviewed the
existing [Cure trace and synthetic control](docs/whm-shadow.md#a1-player-comparison--2026-12-22)
in memory. Six matching finishes, zero measurable effect amounts. The
capture cannot attest the running versions. The current controller,
capability rows, tactical thresholds and shadow data format are unchanged.

`python3 -B -m pytest -p no:cacheprovider -q` with temporary Unix sockets
passed **178 tests and 55 subtests** on this branch, including the 13
restored regressions and the new F1 fixture. This excludes the separate
seven FoV tests. Verified original local file checksums and preserved the
stash. No launches, server or database access, upstream edits or push.

**Resume at native F1.** The [worksheet](docs/ffxi-trust-live-results.md)
still has zero samples across all 12 cases. Obtain the authorized paired
formation observations described above before scoring. Retain unknown
deployment facts. For A1 still seek native full, cropped and interrupted
casts with independent HP evidence. No policy change follows from PC replay.

Final checks passed for whitespace against GitHub main and 238 relative
Markdown links (including heading targets) outside fenced code in changed
documents. All 47 original local file checksums matched. The pinned source
checkout remained clean.

## F1 native formation audit · 2026-12-22

The [native source trace](docs/ffxi-trust-live-validation.md#native-execution-path)
supersedes the earlier request for a manual predecessor comparison. The
pinned code uses the owner's active Trust vector and a 3D spacing band.
The reported sequential formation is qualitative. [F1 has zero qualifying
trials](docs/ffxi-trust-live-results.md#f1-evidence-status).

The [diagnostic](docs/ffxi-trust-live-validation.md#dedicated-f1-diagnostic)
is packaged in CGS only. The isolated C++ probe test compares the original
and instrumented decision blocks with simulated path operations. Resume
with isolated map build verification before any live collection. No
LandSandBoat checkout, running server or PC capture changes.

## F1 isolated map build and verification · 2026-12-22

On `integration/ffxi-trust-resumption` after `bcb20c0`, the
[isolated build and verification record](docs/ffxi-trust-live-validation.md#isolated-native-build)
supersedes the previous build handoff. The unchanged diagnostic applied to
LandSandBoat `38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc`. The retained binary
is `/var/tmp/cgs-f1-bcb20c0-38d0a402/server/xi_map`. It identifies itself as
`HEAD (38d0a402d0-dirty)` and uses unoptimized C++ with IPO disabled.

CMake configuration, native link, shared-library resolution, CLI checks
and the separate map-object test passed. Twelve synthetic movement states
matched the uninstrumented controller. The reader confirmed all 12 target
relationships. Default-off behavior, filtering, exclusive creation and the
4,500-row limit passed. The full offline suite passed 182 tests and 61
subtests with the pinned source and temporary Unix sockets.

**Resume with isolated runtime setup.** Provision a disposable test database,
services and matching zone meshes disconnected from the live environment.
Verify map startup there before collecting any authorized runtime trace.
No server session, deployment or gameplay test occurred. The
[worksheet](docs/ffxi-trust-live-results.md#f1-evidence-status) still has
zero qualifying F1 trials.

## F1 persistent build checkpoint · 2026-12-22

Preserved the diagnostic verified at CGS `44718e1` on WD5T under
`/run/media/deck/WD5T/data_archive/project_data/psms/games/final_fantasy_xi/builds/landsandboat/f1-38d0a402-bcb20c0/`.
The [canonical build record](docs/ffxi-trust-live-validation.md#isolated-native-build)
indexes the archive and records the manifest hash. The executable is
`xi_map`. All 26 copied files matched their originals and all 28 entries in
`SHA256SUMS.txt` verified. The existing builder and 22 dependency revisions
were verified in place. Keep `/var/tmp/cgs-f1-bcb20c0-38d0a402/server`
for the native link test. No runtime was provisioned and F1 remains unrun.

## Formation System design · 2026-12-22

On `integration/ffxi-trust-resumption` after `55a32a0`, [CGS-114](RECONCILIATION_STATUS.md#formation-capabilities)
and [DEC-043–044](RECONCILIATION_STATUS.md#decision-register) record the
[Formation System](PROJECT_DIRECTION_AND_PROGRESS.md#formation-system).
CGS slots share a player reference. Native retains the game's own behavior
where available. Geometry, tuning and the FFXI integration point are proposals.
No movement, control, capture or server changes were made.

**Resume design review** at [roadmap step 1](PROJECT_DIRECTION_AND_PROGRESS.md#formation-roadmap).
For Trusts and headless PCs separately, record which pose, route, endpoint,
cancellation and handoff capabilities are confirmed, missing or unknown.
Resolve [OPEN-059–061](RECONCILIATION_STATUS.md#open-issue-register) before
depending on those capabilities or persisted profiles. Keep the preceding
WD5T checkpoint for native F1. The [worksheet](docs/ffxi-trust-live-results.md#f1-evidence-status)
still has zero qualifying trials. This design authorizes no runtime work.

## OPEN-059 adapter source review · 2026-12-22

On `integration/ffxi-trust-resumption` after `f8d41bb`, the [capability matrix and contracts](PROJECT_DIRECTION_AND_PROGRESS.md#formation-adapter-capabilities) and [source evidence](docs/ffxi-controller-traceability.md#open-059-movement-evidence) complete the source portion of roadmap step 1. LandSandBoat `38d0a402d0` owns Trust routing. Existing PC controls expose trail follow without slot or route input. Neither offers a confirmed movement-only handoff. OPEN-059 remains partially resolved. OPEN-060 and OPEN-061 remain open.

**Resume at [roadmap step 2](PROJECT_DIRECTION_AND_PROGRESS.md#formation-roadmap).** Use offline, read-only fixtures for native path replacement and stalled completion, PC refresh versus actual payload, and stop after payload selection. Verify unsupported operations stay disabled. Keep [runtime evidence](PROJECT_DIRECTION_AND_PROGRESS.md#remaining-validation-for-open-059) separate. No movement implementation, server changes or F1 trials occurred. The preserved native build and zero-count worksheet are unchanged.

## Offline formation adapter validation · 2026-12-22

On `integration/ffxi-trust-resumption` after `c05db8b`, [offline validation](PROJECT_DIRECTION_AND_PROGRESS.md#offline-formation-validation) covers editable and custom layouts, role and personal preferences, revision-bound requests, simulated route evidence and protected owners. Reproduce the 25 new cases with `python3 -B -m unittest tests.test_formation tests.test_formation_replay`. All passed, including 42 preset and size combinations within the layout tests.

The initial full run hit sandbox restrictions on temporary Unix sockets and missing host C++ headers (`features.h`). The final offline run passed 206 Python tests with temporary local sockets and the existing C++ probe separately in the cached [builder](docs/ffxi-trust-live-validation.md#isolated-native-build) with no network and read-only inputs. Total 207 tests, zero failures. The probe used temporary copies. No map server, archived build, controller, protocol or diagnostic changes. F1 still has zero qualifying observations.

**Resume at [roadmap step 3](PROJECT_DIRECTION_AND_PROGRESS.md#formation-roadmap).** Replay group transitions with crossing routes, roster changes, blocked passages and stale evidence. Preserve the read-only boundary. The prototype cannot validate real terrain, authority restoration or calibrated movement tolerances. OPEN-059, OPEN-060 and OPEN-061 remain open.

## Isolated F1 governance and voice · 2026-12-30 Phoenix

Resume at the [development checkpoint](docs/ffxi-governed-checkpoint-2026-12-30.md). The [worksheet](docs/ffxi-trust-live-results.md) now records two native F1 traversals. Keep the six governed layouts, two revised model submissions and one separately approved voice-driven Spread outcome outside native counts. These trials add no WHM bindings or PC movement authority. The 302-row WHM inventory remains job-specific. See the [cross-component inventory](docs/REPOSITORY-ARCHITECTURE-RECONCILIATION.md#december-30-capability-inventory) for coverage and gaps.

## Controller rehearsal · 2026-12-30 Phoenix

[Command Center evidence](docs/command-center.md) covers virtual input, six simulated layouts, the PC capability projection and the hardware acceptance gap. Keep these results outside the live and WHM counts. [Voice recovery](docs/voice-f1.md#session-recovery) records the operator's audible confirmation separately from the server trace.
