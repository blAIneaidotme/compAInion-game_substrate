# WHM capability, command, and companion-state investigation

Investigation snapshot: 2026-12-20. This is an evidence report for later review; it does not define an authorization policy or change controller behavior.

## Scope and repository identity

The work was inspected in `/tmp/compainion-recovery-phase2`, branch `integration/reconcile-main-review-2026-12-20`, commit `e2729907bdc80e80976b8df5242e3e74eac62ec4`. The branch was clean before this document and its companion inventory were added. `review/control-contract-phase-2` points to the same commit, but was not checked out. The active `main` checkout remains separate at `cf8f037b6e2599b303d327fda746987e386fdfda`; it was not changed. The local `origin/main` ref in this worktree is stale relative to GitHub.

GitHub reports canonical default branch `main` at `25400e4e13a215ecc47ae02ba5283dd77884548c`. PRs #1, #2, and #3 are merged. PR #4, `docs/project-readme-and-status`, is still open and mergeable, head `33866ca802a413fdeb05812a2218f325de1f6cde`, based on that canonical main. Its README, PROJECT_STATUS, PROJECT_ORIENTATION, and a corrected `docs/job-capabilities.md` were read from the PR head using read-only GitHub access. They are not in the inspected `e272990` checkout and must not be represented as merged. In particular, the expanded orientation/status and the correction of the old 30% emergency wording exist on PR #4, not this worktree. The local worktree has no README, PROJECT_STATUS, or PROJECT_ORIENTATION. I did not update status or alter reading order because those project-entry documents are absent here and the current PR containing their replacement remains open.

The prescribed LandSandBoat checkout is present at `/run/media/deck/WD5T/data_archive/project_data/psms/games/final_fantasy_xi/source/LandSandBoat`, and its `HEAD` is exactly `38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc`, the pin recorded by the extractor and source map. This establishes which source revision was inspected, not that a running/deployed game server uses it. No game, controller, account, database, or server was contacted in this investigation.

Historical context was taken from the checked-out `PROJECT_CONTINUITY.md`, `RECONCILIATION_STATUS.md`, `JOB_CAPABILITY_CHECKPOINT.md`, the source map and capability/control documents, and their referenced code. The continuity and checkpoint files are chronological records, not current implementation authorities. The local Codex transcript archive was not comprehensively reread for this assignment; prior user requirements in this session and checked-in reconciliation records were treated as provenance, not as proof of implementation. The report marks the remaining historical audit limit below.

## Evidence vocabulary and limits

The following labels are used throughout:

| Label | What it establishes |
|---|---|
| **Pinned source** | Behavior implemented in the exact LandSandBoat revision above. It does not prove deployment parity or live behavior. |
| **Current code** | Behavior present in the inspected repository revision. It does not prove a game server accepted an action. |
| **Offline test** | A synthetic fixture or local unit test exercised code. It is not a game-server observation. |
| **Documented live** | A historical project record reports a live observation. Unless a matching capture and source/server identity are provided, it is not revision-correlated protocol proof. |
| **Unknown** | The relevant fact is missing, stale, conflicting, or not established by the available evidence. Unknown is not false. |

The machine-readable appendix, [whm-capability-inventory.csv](whm-capability-inventory.csv), is the complete extracted WHM template inventory from the local `generated/whm.json` bundle. The generated bundle is an ignored local artifact, not a tracked deliverable. Its provenance revision matches the pinned source; the CSV repeats that revision in `catalog_revision` on each row. It preserves each row's namespaced key, kind, native ID, modeled job level and gates, acquisition route, native invocation metadata, optional controller binding, source paths, mechanics fields, and uncertainties. JSON-valued columns contain compact JSON. This makes all 302 rows reviewable without reducing them to a spell list.

Inventory counts are 114 spells, 9 job abilities, 25 shared weapon skills, 23 passive trait ranks across 7 traits, 9 trained skills, and 122 Trust rows. The catalog also extracts 668 status IDs and 5,242 WHM equipment candidates. There are 270 active action rows; only `spell.cure` has a non-null controller binding. A row's `action.method`/packet is native action metadata; it is not evidence that this controller can send it. The catalog and CSV are a source-indexed inventory, not a complete simulation of every action script, every server override, or every account's current unlocks.

## Project architecture and relation of artifacts

The repository is an FFXI controller prototype and evidence/modeling layer within the wider CompAInion direction. Project records describe a future multi-companion system with game-specific adapters and a separate companion runtime; the boundary to PSMS and an Orchestrator remains unsettled. Later reconciliation says PSMS is a separate product rather than the parent subsystem of the companion runtime. Neither the durable architecture nor governance is fully decided.

The implementation has three materially distinct layers:

1. `psms_ffxi_control_v1.py` owns the map-protocol loop and deterministic gameplay policy. It consumes observations, tracks modes/casts/recovery, and itself decides whether to follow, rest, accept Raise, or send Cure. It remains the gameplay decision-maker.
2. `compainion_control/` provides a versioned local Unix-socket interface. Its FFXI adapter projects owner-loop state, changes a small allowlist of local modes, or prepares one party-leave game action. It is not a general game-action executor and does not bypass the controller.
3. `compainion_capabilities/` stores evidence contracts, a pinned-source FFXI extractor, resolver, WHM template, shadow capture and offline replay. It does not schedule or dispatch actions and has no controller write path. Its `Tactics` and Cure advice are presentation/proposal, not approved governance.

Related docs have different authority. `docs/whm-source-map.md` records source revision and extraction limits; `docs/job-capabilities.md` defines model semantics and snapshot assumptions; `docs/whm-shadow.md` describes detached sanitized capture/replay; `docs/control-interface-architecture.md` mixes recorded decisions with proposed boundaries; `docs/ffxi-controller-traceability.md` is an older source audit for a different controller baseline; and `docs/control-contract-phase-2-remediation-plan.md` is a plan whose individual items must be checked against code. `PROJECT_CONTINUITY.md`, `JOB_CAPABILITY_CHECKPOINT.md`, and `RECONCILIATION_STATUS.md` are historical/reconciliation records and may be superseded. PR #4 currently has the newer project orientation and corrected status text, but remains unmerged.

## WHM capability surface and source semantics

### What the inventory represents

The catalog derives potential/template rows primarily from `data/spells.yaml`, `data/abilities.yaml`, `data/traits.yaml`, `data/skills.yaml`, `data/weapon_skills.yaml`, `data/job_points.yaml`, `data/merits.yaml`, item SQL, and selected Lua scripts. For each action row it captures native ID, core source fields, a candidate acquisition route, source pointers, and extraction uncertainties. It records WHM as job ID 3. The `Requirement` separates level, main-job-only and additional gates. See `compainion_capabilities/ffxi/extract.py` (`Source`, `equipment`, `teaching_items`, `build`, `coverage`) and `compainion_capabilities/model.py` (`Capability`, `Requirement`, `Character`, `Runtime`, `Observation`, `Resolution`).

Potential/template membership, character-specific progression, learned/unlocked/equipped evidence, momentary mechanical availability, controller support, execution permission, request lifecycle, and server-confirmed result are separate concepts. The resolver may return unknown when facts are omitted. It is an offline evaluator over one supplied snapshot; observation ages do not advance unless a caller supplies a new snapshot. A model result does not activate a controller mode or transmit a packet (`docs/job-capabilities.md`, `compainion_capabilities/ffxi/resolve.py`).

### Native mechanics established by source

The source map identifies relevant validation paths: `CCharEntity::CanUseSpell` and base `CBattleEntity::CanUseSpell`; ability table construction and `CheckAbilityAddtype`; `CanUseWeaponskill` and weapon-skill table construction; and runtime states `magic_state.cpp`, `ability_state.cpp`, and `weaponskill_state.cpp`. The extractor records the corresponding source blob hashes and fails if an input differs from the pinned revision. Broadly, action rows include job route/level, learned spell possession or ability/weapon-skill gates, costs, base casting/recast values, range, target category, and selected status/content restrictions. Effective state may also depend on current action lock, status, zone/content settings, resources, range/visibility, equipment, trained skill, subjob/effective level, server modifiers, and action-specific Lua behavior. A YAML row alone does not establish action acceptance.

The source map's cross-file checks establish these specific cases and preserve these limits:

* Subjob effective level is governed by `CBattleEntity` logic and `SUBJOB_RATIO`, after level sync; the default source setting uses half level. A displayed subjob level or a level route is not itself proof of trained skill or learned spell.
* Scroll scripts show teaching routes; `canLearnSpell` separately checks whether the spell is already known and job eligibility. Scroll ownership, vendor/quest/drop availability and a character's learned list are not implied by the catalog.
* `Daybreak` temporarily grants Dispelga and `Twilight Cloak` grants Impact. Equipment eligibility and actually equipping/retaining the item are different facts. Both are modeled as gear gates, not permanent learning.
* Level-0 abilities represent a special main-job-only route in the source. Ability `add_type`, not a generic assumption, determines restrictions. A merit recast modifier is not automatically a merit unlock requirement.
* `Devotion` and `Martyr` source scripts reject self-targeting and HP below 4, and consume `floor(current HP / 4)`. `Asylum` has a source conflict: YAML target is hostile, while its Lua action describes party protection. It remains uncertain in the inventory.
* Trait ranks are passive; skills are trained capabilities, not commands. Shared weapon-skill rows need the correct weapon skill, skill points, TP, target, and unlock/main-job constraints. The base minimum TP is normally 1000 in the checked source path, but action-specific rules/modifiers can matter.
* Job-point/gift override rows include Reraise IV and Full Cure thresholds. Learned spell possession remains separate. Full Cure's source comments/acquisition evidence remain incomplete. Merit-flagged scroll cases are not silently promoted to verified merit gates.
* Weakness reduces maximum HP/MP and adds slow in the inspected effect script; it does not itself prohibit Cure. Actual current MP and action timing matter. Other incapacitating statuses, silence/mute, amnesia, Omerta/Impairment powers and server-specific effects affect different action categories; the catalog models selected restrictions but is not a full effect simulator.
* Active settings, enabled modules, deployment-specific overrides, current level caps, effective formulas, and runtime scripts can alter outcomes. The checked-in configuration is not a deployment attestation.

The selected sample details are not substitutes for row-by-row review. The CSV is the traceable full inventory; uncertainty fields are intentionally retained. Known incompleteness includes vendor/quest routes, Trust eligibility/summoning rules, weapon-specific exceptions, all Lua effect formulas, dynamic recast modifiers, server overrides, and the Asylum/Full Cure/merit-scroll questions. A complete answer for every capability's exact rejection path would require reviewing each relevant action script and runtime branch, then adding those conditions to the model; the current catalog does not yet do that.

### Action and lifecycle distinctions

Native action packet metadata in this catalog uses `GP_CLI_COMMAND_ACTION` (packet `0x01A`): CastMagic category 3, Weaponskill category 7, and JobAbility category 9. The server validates and dispatches this operation through `src/map/packets/c2s/0x01a_action.cpp`, then action-specific state and scripts determine execution. Local controller readiness, packet construction, socket transmission, a returned action result, and a server-confirmed effect are different lifecycle stages. `Observation` in `model.py` has explicit requested/accepted/sent/confirmed/failed/unknown stages, but the package does not currently provide a universal correlated WHM action ledger.

Raise-menu acceptance is a different native category (13 in the existing traceability record) from casting Raise. The current companion's Raise acceptance is an offer-response path, not a binding for the Raise spell itself. Exact result/message interpretation still depends on the packet path and must not be inferred from local send success.

## Native FFXI invocation surface

The official FFXI manual documents action menus and text commands. For spells, `/magic` and `/ma` are aliases; example: `/ma "Cure II" <stpc>`. Job abilities use `/jobability` or `/ja`; weaponskills use `/weaponskill` or `/ws`. Target strings such as `<me>`, `<t>`, or party-target placeholders resolve through the client/UI targeting context, not through the CompAInion terminal parser. The UI also exposes Magic and Ability menus, including JAs, WS, ranged and pet-command categories. The manual explicitly warns that its listed text commands may not be complete/current; command families do not establish per-character eligibility. See [Square Enix FFXI manual, command list and menus](https://support.na.square-enix.com/document/manual/20/FFXI_manual_vc09_AE5.pdf#page=12), [command syntax](https://support.na.square-enix.com/document/manual/20/FFXI_manual_vc09_AE5.pdf#page=14), and [slash-command convention](https://support.na.square-enix.com/document/manual/20/FFXI_manual_vc09_AE5.pdf#page=13).

There is no native slash command for every possible capability. Spells/JAs/WS are also invoked through the corresponding UI/action mechanisms and ultimately server action protocol. Character-specific learning/equipment, current lock/status/resource, target type and state, range, zone/content, recast, and server checks still decide acceptance. A syntactically valid command is not proof the action is learned, currently usable, authorized by a future companion policy, or server-confirmed.

Specific native packet question: the pinned source does **not** implement a targeted exact party HP/MP query via `0x0DD Check` -> `0x0E2 Char Info`. In this source, C2S `0x0DD` is equipment inspection; S2C `0x0DD` is the party group-list payload. `src/map/packets/c2s/0x016_charreq.cpp::GP_CLI_COMMAND_CHARREQ::process` accepts one ActIndex, resolves a nearby entity, checks hidden-GM/Moghouse conditions for PCs, and sends `UPDATE_ALL_CHAR`. The character-update payload includes HP percentage (`Hpp`) but not exact HP or MP (`src/map/packets/char_update.cpp`, `base_entity.h`). It is target-specific but not an exact vitals query, and it is not restricted to party members.

`0x017 CHARREQ2` similarly resolves up to three entity references and sends entity updates; it does not produce exact party vitals. `0x076 GROUP_LIST_REQ` invokes `CParty::ReloadPartyMembers`, which pushes member group-list updates; `GP_SERV_COMMAND_GROUP_LIST::PacketData` for S2C `0x0DD` contains exact `Hp`, `Mp`, `Tp`, `Hpp`, `Mpp`, unique ID, ActIndex, party attributes, zone, jobs, and name. It refreshes the party snapshot as a group and has no request correlation identifier. By contrast, `0x078 GROUP_CHECKID` has no parameters and returns S2C `0x0E1` group/party identity, not vitals. The S2C `0x0E2 GROUP_LIST2` declaration includes similar vitals fields but its constructor is marked TODO/unimplemented; it is not the response to `0x078` in this revision. See the pinned files `src/map/packets/c2s/0x016_charreq.cpp`, `0x017_charreq2.cpp`, `0x076_group_list_req.cpp`, `0x078_group_checkid.cpp`, `src/map/packets/s2c/0x0dd_group_list.h`, `0x0e2_group_list2.h`, `src/map/party.cpp::CParty::ReloadPartyMembers`, `src/map/packets/char_update.cpp`, and `src/map/entities/base_entity.h`.

Current controller handling matches part, but not all, of this protocol: `Controls.receive` routes `0xDD/0xDF` through `observe` into exact vitals, `0xC8` updates roster/indices, and kind 13 entity updates into the shared position cache. It does not ingest Hpp from `0x00D` character-update packets into the Cure HP cache, nor does it parse `0xE2`. The existing Cure path uses fresh 0xDD/DF vitals plus the shared target position cache, so there is no currently usable target-specific exact HP/MP query. The group request is client-throttled in the controller; the source handler shows no explicit rate limiter there, but this does not prove the deployed server or surrounding stack has no limit.

## Companion/controller terminal command surface

`Controls.command` in `psms_ffxi_control_v1.py` strips whitespace, lowercases, and removes leading `/`. It does not accept native FFXI spell syntax as a general command language. Current accepted commands and material behavior are:

| Input (slash optional) | Current effect / constraints |
|---|---|
| `raiseaccept` | Resend pending Raise acceptance only while confirmed dead and an offer is pending. Automatic acceptance is also enabled by default in controller state. |
| `sound party`, `sound local`, `sound off` | Change the local OOM notification mode. |
| `autorest on`, `autorest off`, `autorest` | Toggle/report automatic rest-on-low-MP and party OOM mode. Enabling requires an assigned target; it enables vitals watching. Turning it off clears recovery state. |
| `heal`, `heal on`, `rest` | Request rest through `camp`. |
| `stand`, `heal off` | Clear recovery and request standing if not already idle. |
| `autoheal on`, `autoheal off`, `autoheal` | Toggle/report automatic Cure policy. Enabling requires a target and starts vitals watching. The policy is not a general WHM spell executor. |
| `cure exotaru` | Manual one-shot Cure only for the configured Exotaru target; a necessary refresh consumes this request. Repeat the command after the update to attempt preparation. |
| `party`, `follow` | Arm invitation acceptance; `follow` also enables movement. |
| `stop` | Disable follow/accept and automatic modes; clears pending local movement/cast preparation state. |
| `vitals`, `vitals on`, `vitals off` | Turn vitals display/watch on (and print current cache) or off. This affects display/watch behavior, not a game action. |
| `track` | Toggle position diagnostics. |
| `bow`, `salute`, `laugh`, `no`, `yes`, `wave`, `goodbye`, `joy`, `cheer`, `clap`, `smile`, `dance` | Send a supported emote subject to a two-second local throttle; matching server feedback is separately observed. |
| `logout`, `quit` | Disable automatic modes and request logout/quit, standing first when needed. |

Unknown input is rejected; the controller stores a keyed short fingerprint rather than raw command text in the diagnostic path, prints help text, and sends no game packet. Important parser discrepancy: fallback tells the user “Use /help” but `/help` has no accepted branch and therefore falls back to unknown again. This is a current-code defect in help discoverability, not evidence that `/help` was ever a valid historical command. Historical command lists may differ; the table above is from the inspected implementation only.

Internal functionality not directly exposed as a terminal command includes the typed control setters, observation refresh machinery, controller status/capability reads, and typed `party_leave`. Native invocations such as `/ma`, `/ja`, and `/ws` are not accepted as general terminal actions. The terminal command parser and native in-game command parser are distinct surfaces.

## Local control-interface operations

`compainion_control/protocol.py` defines strict protocol-v2 JSON Lines. The exact request envelope is `{protocol, version, request_id, operation, arguments}`; unknown fields, invalid argument sets and unsupported operations are rejected. `request_id` is 1–64 safe characters. Operations are owner-loop applied by `FFXIAdapter` (`compainion_control/ffxi.py`), not directly by a separate thread against controller state.

| Operation | Arguments | Meaning / outcome boundary |
|---|---|---|
| `status` | none | Read snapshot of alive/dead, own position and age, target, rest/cast/hold/recovery, quit and loop/audit health. |
| `vitals` | none | Read observed HP/MP and percentages with age; `fresh` is a 10-second display field. No refresh is requested by the read itself. |
| `party` | none | Read roster, party observation age and state. |
| `target` | none | Read configured target and roster-derived identity/zone freshness. |
| `controller_modes` | none | Read follow, party acceptance, autoheal, autorest, raise acceptance and related local states. |
| `capabilities` | none | Read the adapter's implemented operation registry; this is not the complete WHM catalog. |
| `recent_events` | optional `after` (integer >=0), `limit` (1–100, default 50) | Read retained sanitized events. |
| `set_follow`, `set_party_accept`, `set_autoheal`, `set_autorest`, `set_raise_accept` | exactly `{"enabled": boolean}` | Change local controller mode through existing setter. Local acceptance/rejection is not a game action or server confirmation. |
| `party_leave` | none | Prepare and transmit one native leave packet after fresh observed party membership; fresh roster evidence is used to establish departure. Stages distinguish ingress, execution and delivery; if transmission/result/roster evidence is inconclusive, outcome remains unknown. |

The only operation exposed by `compainion_control.cli` is `python3 -m compainion_control.cli compainion party leave [--request-id ID]`. Reads and setters exist only through the typed protocol/adapter at present; they are not CLI subcommands. Local setters must not be described as game actions. For `party_leave`, local ingress acceptance, owner-loop execution, packet transmission, and server-confirmed roster departure are distinct. Existing tests exercise this lifecycle and failure states, but do not prove a live server outcome for this investigation.

## Companion-state model and observability

For eligibility, the state source must distinguish known true/false from missing, stale, malformed and conflicting evidence. `compainion_capabilities/model.py` uses nullable booleans/maps for many facts; its FFXI snapshot contract is static at an observation instant. The live controller has a narrower model and different freshness limits. The following matrix describes what is required and what is currently observed.

| State | Why it matters | Source/game exposure | Current controller/interface | Freshness / inference limits |
|---|---|---|---|---|
| Character ID/name | Bind observations and action owner | Packet IDs/names; current process config | Controller ID/name and party identity; interface exposes IDs/name | Identity changes/conflicts invalidate member data. Do not infer from label alone. |
| Main/subjob, levels, effective level, cap | Potential route, main-only gates, subjob access | Server entity/character data; persistent DB and client state | Catalog models route. Controller does not observe complete job progression. `0xDD` group entries expose main/sub job and levels for party members in this pinned source. | Snapshot can be stale; effective level after sync and current server settings matter. |
| Learned spells / ability unlocks / merits / job points | Character-specific eligibility | Persistent records and server actions; selected packets may expose portions | Extractor models acquisition; controller does not keep a full learned/unlocked inventory. No generic resolver-to-controller binding. | Missing data is unknown; catalog potential is not possession. |
| Skill points/rank, traits | Weapon-skill/passive eligibility/effect | Server records/config and source | Catalog contains rank/cap data; controller does not observe trained skill or active trait state. | Rank/cap is not actual trained value. Traits are passive, not dispatchable. |
| Equipment, inventory, temporary grants | Gear-mediated action availability (e.g. Impact/Dispelga) | Inventory/equipment state, equipment packets, source | No general current equipment/inventory cache in controller/interface | Unknown gear must remain unknown. Ownership does not mean equipped or eligible now. |
| HP/MP/TP, percentages | Resource sufficiency, death, healing thresholds | S2C `0xDD/0xDF`; party group-list contains exact HP/MP/TP and percentages in pinned source | `Controls.observe`; `/vitals` and typed `vitals`; Cure reads own/target cached vitals | Controller strict freshness 10s; post-success observations have additional `last_success` gate. Requests do not refresh timestamps. `0xDF`/`0xDD` structure/identity must validate. |
| Status effects and duration/power | Silence, incapacitation, Omerta/Impairment, Weakness and action-specific mechanics | Server status packets; server effect state | Controller tracks selected pose/death/cast and healing values, not a complete status-effect set. Resolver accepts status keys/powers only when supplied externally. | Missing status list is not “no status”; effects can change during action preparation. |
| Activity: rest, cast, movement, incapacitation | Prevent conflicting actions and control follow hold | Pose/action/result packets | Controller tracks rest, cast hold, lock, death, follow and recovery; interface status/modes exposes a subset | Unknown or timed-out cast remains uncertain; local cast duration is not proof server completed. |
| Spell/JA/WS recasts and global action lock | Legal time to next action | Server runtime state; action metadata and recast update packets | Controller models Cure cast/recast timing locally plus received action/result behavior; no general spell/JA/WS recast table observed. Resolver accepts caller-supplied cooldown/action-ready facts. | Static base recast is not effective remaining cooldown; modifiers and server reports matter. |
| Target identity/type/party/life | Legal target, correct person, prevent stale/misdirected action | `0xC8`, group vitals, entity updates and action results | Controller restricts automatic/manual Cure to same-zone party Exotaru, validates identity/index and alive HP; typed party/target projection is roster-based | Roster state is separately aged (controller gate 60s); conflicting indices invalidate observations. Enemy/NPC/alliance rules are not generalized by controller. |
| Target position, distance, visibility, range | Follow and casting-range check | Entity update/position packets; CHARREQ entity response | Shared `visible` position cache used by follow and healing; typed status/target reports age, Cure uses strict 3s position gate and 19-yalm controller limit | Snapshot request is not observation. Coordinates/index must be finite/valid and newer than rejection. Character update Hpp currently not integrated into vitals. |
| Target status/effects | Dispel/Esuna/removal or conditional action decisions | Server status/effect messages | Not a complete controller observation; resolver can accept supplied status set | No reliable “no effect” conclusion from absence in current cache. |
| Zone, encounter, environment, content settings | Zone restrictions, Moghouse, content toggles, battle-only prerequisites | Zone packets/server settings/actions | Controller tracks party zones and own transitions but not full encounter/world restrictions. Catalog reads configured source defaults only. | Active deployment settings/modules are not attested. Use server rejection as evidence only after correlating action. |
| Controller mode, pending lifecycle, timestamps | Avoid conflicting action and represent execution stage | Local owner loop and event journal | Status/modes/recent-events projection; follow/autoheal/autorest/raise and pending cast/recovery states | Read snapshots are local; `fresh` does not prove server state. The capability API reports implemented operations, not WHM capability completeness. |
| Player authorization / governance | Future authorization of distinct action classes and side effects | No game-provided fact; must be explicit project state | Not represented by current capability resolver-to-dispatch path; interface setters authorize local mode changes under local OS peer credential | This report establishes action distinctions only. It does not invent permission grants or policy. |

### Existing Cure safety path

`Controls.fresh_vitals` requires an observation timestamp at most 10 seconds old and newer than the last successful Cure result; own MP also must be newer than a recorded MP rejection. `position_unusable_reason` enforces the strict 3-second target position age, configured same-zone party identity, valid index/coordinates, and a post-range-rejection update. `cure_blocker` requires alive/unlocked/standing state (unless waking), no cast/recast hold, current same-zone Exotaru roster, fresh valid target position/index, range <=19, fresh own and target vitals, positive HP, and at least 8 MP. `needs_cure` preserves the automatic 75% normal threshold and emergency <=40% inclusive rule while recovery is active. `request_cure` separates preparation/hold from the transmitted Cure action. The capability resolver's generic Cure range and state inputs are not a replacement for these checks.

These limits are current code and testable in offline unit tests; they do not prove a deployed packet was accepted. The local server source confirms the group packet's fields, but no live packet trace was produced in this task. Do not relax the 10-second or 3-second gates based on the existence of request types.

## Current implementation and tests

### Capability package

The complete package is `compainion_capabilities/`: model contracts; FFXI `extract`, `matrix`, `resolve`, `white_mage`, `observations`, `diagnostics`, `live`, `shadow`, and CLI entry points. The adapter consumes pinned server files with blob checks; it does not execute SQL or scripts. The resolver checks supplied facts and returns separate dimensions plus blockers/unknowns. `white_mage.advice` is expressly proposed context and has no dispatcher.

The 302-row inventory's source list is not equivalent to a full static/dynamic program analysis. The catalog's acquisition routes can be unknown and it marks known conflicts, but several action-script formulas and conditional branches remain outside the model. The inventory is WHM-template scoped: shared spells and weapon skills are included where the extractor finds WHM routes; Trust rows are included separately but their summoning rules are unresolved. It is not an exhaustive index of all party/Trust/enemy interactions affecting an individual encounter.

### Controller and control interface

The deterministic game controller supports follow, party invitation acceptance, manual and automatic Cure, autorest, Raise-offer acceptance, OOM notification, vitals display, selected emotes, quit/logout and diagnostics. It does not implement arbitrary spells, JAs, WS, item use, gear changes, Trust control, full status removal, generic target selection, or the capability package's proposed tactics. Some safety-relevant behaviors (recovery persistence, emergency Cure, cast hold, death/Raise) have focused offline tests and historical live reports. The controller is not a general WHM runtime.

The typed interface has seven reads, five local setters, and one action (`party_leave`). Its operations are not in themselves native WHM actions. Adapter and CLI tests establish local protocol validation, same-owner-loop constraints, snapshot semantics and party-leave lifecycle simulation. CLI tests establish only the `party leave` subcommand. No typed `cast_spell`, `use_ability`, or generic action operation exists.

### What tests establish

The inspected suite includes `tests/capabilities/test_matrix.py`, `test_white_mage.py`, `test_shadow.py`, and `test_live_capture.py`; controller tests include `tests/control/test_companion_gameplay.py`, `test_cast_timing.py`, `test_control_interface.py`, and `test_cli.py`, plus configuration model tests. They use synthetic observations/fixtures and exercise repository code. For example, matrix tests cover distinctions among progression, unknown runtime state and execution freshness; white-mage tests cover synthetic advice and resolver cases; gameplay tests cover Cure/recovery/follow gates; interface and CLI tests cover local protocol/lifecycle.

These tests do not establish that every catalog rule matches a live server, that an account owns each capability, that an action was authorized, that packet transmission succeeded in a live session, or that the current deployed server matches the pinned source. The live-capture test suite validates sanitizer/replay behavior on fixtures. Historical project notes report live Cure, emergency recovery, follow and Raise observations, but the captures cited in historical work are local ignored artifacts and are not revision/server correlated here. This report does not claim new live verification. No tests were run as part of this documentation-only investigation.

## Discrepancies, unresolved facts, and risk

1. **Project docs vs checked-out files:** current local `e272990` lacks README, PROJECT_STATUS, and PROJECT_ORIENTATION. PR #4 has their newer versions but is open. Those records cannot be silently treated as canonical main. No project status update is made on this historical branch.
2. **Capability advice vs decisions:** old `docs/job-capabilities.md` in this checkout describes a proposed Cure advice threshold of 75%/30%. Current `white_mage.advice` code uses `<75%` for appropriateness and `<=40%` for urgent priority. The PR #4 version corrects the docs to 40%. These values are advisory model output; the controller's accepted emergency requirement is independently 40% inclusive. No policy approval follows from an advice field.
3. **`/help`:** fallback advertises `/help`, while the current parser does not implement it.
4. **Targeted vitals query:** the pinned handler proof disproves the earlier hypothesis that `0x078` is a roster request and that `0x0E2` is its usable response. `0x076` is the group-vitals request. `0x016` can return entity Hpp but not exact HP/MP and is not integrated into controller vitals. Server source does not reveal deployment-level throttles.
5. **No full runtime character profile:** a template catalog cannot establish learned spells, actual trained skills, current gear, merits, JP, statuses, effective recasts, or permissions for a particular character. A historical character-scoped DB lookup in the source-map record reported Hawtsforyou at WHM 1 with only Cure learned at that time; that is date-bound and is not a current state assertion.
6. **Incomplete source semantic coverage:** unresolved source findings include Asylum target/effect disagreement, Full Cure acquisition/behavior, merit-flagged spell routes, Trust restrictions, missing acquisition routes, Lua effect formulas, dynamic recast calculations and deployment overrides. Their values should remain unknown until source paths or correlated evidence resolve them.
7. **Historical evidence:** continuity/reconciliation records have selective transcript coverage; the full Codex archive was not exhaustively re-read during this assignment. Historical live observations are not proof of current behavior or source revision.
8. **Action outcomes:** an accepted local operation or transmitted packet is not a successful game effect. Future evidence must keep requested, locally accepted, sent, server-confirmed, failed, and indeterminate distinct and correlate by target/action/time where the protocol permits.

## What eventual governance must distinguish (without prescribing policy)

The native action surface contains materially distinct effects: healing/recovery; resurrection and Raise acceptance; status removal; protection/enhancement; enfeebling; direct offense; weapon skills; resource transfer/HP-sacrifice actions such as Devotion/Martyr; travel/teleport; Trust summoning and pet/Trust control; equipment and item-mediated grants; movement/follow; party acceptance/departure; emotes; logout. Some rows are passive traits or skills and are not invokable. Modes such as `autoheal` authorize the existing local Cure behavior; they do not grant every WHM action. This list identifies future policy-relevant distinctions only. It grants no permission and recommends no policy mapping.

## Recommended next investigation sequence

1. Review this inventory and confirm the source/repository scope and which class of WHM actions needs deeper semantic coverage first.
2. Expand the extraction audit by category: trace each spell/ability/WS runtime and Lua handler, record exact target/status/resource/recast/zone rejection paths, and add source evidence references without changing the controller.
3. Define an explicit evidence schema for persistent progression, learned/unlocked state, equipment, runtime status/recast and action lifecycle that preserves unknown/stale/conflicting values; compare it with actual packet availability and the interface's current projections.
4. Validate native action feedback and server-confirmed outcome interpretation against source packet handlers and, only after separate authorization, revision-correlated live traces. Do not infer success from terminal acceptance or send calls.
5. Review the state/action matrix before designing any governance framework. That later work should start only after the project resolves its architecture boundary and explicitly approves which action distinctions it controls.

## Source references

Repository paths refer to the inspected `e272990` worktree unless marked pinned source. LandSandBoat paths refer to revision `38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc`. The source map (`docs/whm-source-map.md`) lists broader data/settings/database paths and their interpretations.

| Finding | Primary local source path / symbol |
|---|---|
| Inventory and source blob verification | `compainion_capabilities/ffxi/extract.py`: `Source`, `build`, `coverage`; `generated/whm.json` (ignored source bundle) |
| Evidence/state contracts | `compainion_capabilities/model.py`: `Character`, `Runtime`, `Observation`, `Resolution`, `Checks` |
| Resolution, target, freshness, permission checks | `compainion_capabilities/ffxi/resolve.py`; `docs/job-capabilities.md` |
| Cure advice is non-dispatching | `compainion_capabilities/ffxi/white_mage.py::advice` |
| Cure/position/vitals runtime | `psms_ffxi_control_v1.py`: `observe`, `receive`, `fresh_vitals`, `position_unusable_reason`, `cure_blocker`, `needs_cure`, `request_cure`, `command`, `tick` |
| Interface operation list and request validation | `compainion_control/protocol.py`: `READ_OPERATIONS`, `SET_OPERATIONS`, `ACTION_OPERATIONS`, `parse_request` |
| Projection and typed operation effects | `compainion_control/ffxi.py::snapshot`, `execute`, `_capability` |
| CLI surface and outcome wording | `compainion_control/cli.py::build_parser`, `render_response`, `main` |
| Offline coverage | `tests/capabilities/`, `tests/control/`, `tests/configuration/` |
| Targeted entity update | Pinned `src/map/packets/c2s/0x016_charreq.cpp::GP_CLI_COMMAND_CHARREQ::process`; `0x017_charreq2.cpp::GP_CLI_COMMAND_CHARREQ2::process`; `src/map/packets/char_update.cpp` |
| Party/vitals request and payload | Pinned `src/map/packets/c2s/0x076_group_list_req.cpp::process`; `src/map/party.cpp::CParty::ReloadPartyMembers`; `src/map/packets/s2c/0x0dd_group_list.h::PacketData` |
| Group identity and incomplete `0xE2` | Pinned `src/map/packets/c2s/0x078_group_checkid.cpp::process`; `src/map/packets/s2c/0x0e2_group_list2.h` |
| Game action validation/dispatch | Pinned `src/map/packets/c2s/0x01a_action.cpp`; `src/map/entities/char_entity.cpp::CanUseSpell`; `src/map/utils/charutils.cpp`; `src/map/utils/battleutils.cpp`; `src/map/ai/states/{magic_state,ability_state,weaponskill_state}.cpp` |

## Documentation reconciliation follow-up · 2026-12-21

At the investigation snapshot above, README, PROJECT_STATUS, and
PROJECT_ORIENTATION were absent from the `e272990` worktree; the report's
repository-state notes describe that fact accurately for that snapshot. A
subsequent local review change set was prepared from PR #4 head
`33866ca802a413fdeb05812a2218f325de1f6cde` in a separate `/tmp` clone. It adds
this report and inventory, links them from the project entry/status/orientation
documents, and appends chronology-preserving updates to the reconciliation and
capability checkpoint. The remote PR branch was not changed; the local review
changes were uncommitted at review time. The [checkpoint](../JOB_CAPABILITY_CHECKPOINT.md) records their subsequent local recovery. No code, tests, controller, game, or server were
changed or contacted during that documentation reconciliation.
