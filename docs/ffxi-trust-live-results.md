# Trust live validation · results sheet

**Unrun.** Use the [protocol and predictions](ffxi-trust-live-validation.md) at checkpoint 03. No deployed revision or qualifying trial has been entered. Keep identifying information and original recordings private. Copy the blank blocks for each run. Retain an earlier attempt when adding a repeat.

## Coverage ledger

Record each condition separately, even if the same clip answers several questions. Expand grouped rows by condition, level and deployment cohort as evidence arrives. Counts refer to qualifying opportunities. Keep excluded windows in the trial notes.

| ID | Conditions still needed | Qualifying count | Status | Run IDs |
|---|---|---:|---|---|
| F1 | Native decision trace, spacing, turns, stops and restarts | 0 | unrun | — |
| E1 | Select, draw, swing, live disengage, defeat, passive control | 0 | unrun | — |
| E2 | Cursor only, actual switch with both enemies alive | 0 | unrun | — |
| H1 | 75%, 74%, roaming below 75%, optional level 11 | 0 | unrun | — |
| H2 | Two recipients, routine control, later candidate at 25% and 24% | 0 | unrun | — |
| A1 | Completed, cropped control, natural interruption | 0 | unrun | — |
| R1 | Slow, fast, second combat reset on same summon | 0 | unrun | — |
| P1 | Each solo and both orders × HP bands, 51% and 50% boundary if available | 0 | unrun | — |
| Z1 | B first, M first, origin and return checks for each | 0 | unrun | — |
| K1 | Trust KO, living release control, new summon if available | 0 | unrun | — |
| K2 | Owner KO, healer removal, independent recovery source | 0 | unrun | — |
| K3 | Other PC KO, combat and idle, tier, offer and revival | 0 | unrun | — |

## F1 evidence status

- **Source-confirmed.** The [native audit and probe](ffxi-trust-live-validation.md#native-execution-path) establish how the pinned code selects the current predecessor and applies the two spacing bands.
- **Player report.** The player has seen sequential formation instead of stacking. This qualitative report has no run ID, measured gaps or decision trace. It contributes zero qualifying trials.
- **Runtime evidence needed.** Link an authorized trace by private alias, sequence range and tick markers. Include roster changes, selected target, movement request, pre/post positions, path outcome and timing uncertainty. Convert raw IDs to stable run-local aliases. Count traversals or opportunities separately from tick rows. Record incomplete windows.
- **Unknown.** Deployed revision, effective settings, mesh, actual timing, realized distances and path outcomes remain unverified. The [instrumented map build and controller-object tests](ffxi-trust-live-validation.md#isolated-native-build) passed offline using synthetic inputs and a flat mesh. The map engine has not been exercised with a test database, real zone mesh or client. No live verdict.

## Run record

Use a unique local alias such as `R001` for a recording. Use `R001-H1-01` for a condition and `R001-C01` for a shared cast. Define a zero-time event and use elapsed seconds throughout. Write `unknown` for missing values. Reserve zero for a measured zero.

| Field | Value |
|---|---|
| Run alias, UTC, deployment alias, revision and source of that information | |
| Engagement setting, known module or setting differences, provenance | |
| Observer aliases, views, local clip reference, language, filters, sampling rate | |
| Shared synchronization event, time zero, timestamp precision, latency estimate, gaps | |
| Zone, route landmarks, terrain, enemy aliases, species and difficulty | |
| M and B jobs, levels, gear, effects, party order, time since join | |
| Trust summon order and times, starting HP and MP caps, TP, readiness | |
| Controller comparison revision or separate trace alias, modes if known | |
| Linked trial IDs, control matches, deviations and early stops | |

### Timeline

Add a row for every state change and timing marker. Include start and end rows for quiet windows. Mark the source of each value, such as party pane, combat log or second view. Record the actor and recipient separately.

| Time ± error (s) | Trial / attempt | Actor → target | Event, action, tier, outcome | HP / max, HPP, MP / max, TP, effects | Position, zone, roster, combat state | Evidence locator |
|---|---|---|---|---|---|---|
| | | | | | | |

### Measurements

Use the relevant rows per condition. Keep raw observations above so another reviewer can reconstruct each result.

| Cases | Measurements to retain | Values |
|---|---|---|
| Formation | Slot, selected target, adjacent and master gaps, direction, latency, path requests, stops and restarts | |
| Combat | Draw to first attempt, first assist relative to swing, last attack relative to disengage, X/Y action sequence | |
| Healing | HP windows for each patient, order evidence, eligibility duration, first target and tier | |
| Confirmation | Attempt ID, start, explicit result, amount, net HP change, other sources, censored review | |
| MP | S, E, E2, predicted point, observed time, delta, cap, residual, phase | |
| Cooperation | Two cast intervals, recipient HPP at second start, certain overlaps / eligible first casts, ambiguous ties | |
| Zoning | Each PC's origin and destination roster, loss and return times, party continuity, new summons | |
| KO | Death, ownership, removal, spell and tier, menu, response, positive HP, Weakness, location and control | |

### Decision and handoff

| Claim / condition | Prediction | Measured outcome and sample size | Verdict | Confounders or exclusions | Next missing observation |
|---|---|---|---|---|---|
| | | | | | |

- **unrun** means no sampling yet. **blocked** means a prerequisite failed before a usable opportunity.
- **supported** means an attributable observation agrees with the stated prediction under the recorded conditions. Limit the claim to what was visible.
- **discrepant** means attributable evidence conflicts with the prediction beyond measured uncertainty under matched conditions. Keep the conflicting clip reference and check deployment differences, settings and competing triggers before attributing a cause.
- **inconclusive** means ambiguity, missing eligibility evidence, observation gaps or competing explanations prevent a decision. Keep exact-threshold and qualitative judgments on separate rows.

Summarize per condition with attempted, excluded, supported, discrepant and inconclusive counts. Include the timing range, comparison with the existing controller, relevant matrix keys and outstanding evidence. Record the last reviewed time and next unreviewed incident per recording. Resume at that point before collecting more data.
