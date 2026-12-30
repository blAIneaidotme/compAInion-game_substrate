# Trust live validation · checkpoint 03

**F1 measured on the isolated deployment.** This is the field protocol for the deployed LandSandBoat instance. The [results sheet](ffxi-trust-live-results.md) tracks each condition separately. The baseline remains [checkpoint 02](ffxi-trust-checkpoint-02.md) at `1ce180cb4fb532adf54541751f436bcb12475fbe`. Its [catalog](ffxi-trust-catalog.md) and [offline checks](ffxi-trust-evidence.md) establish script registration and source behavior. Deployment parity is open.

| Question | Trials | Most useful comparison |
|---|---|---|
| How does the formation execute on the deployed build? | F1 | Relate native roaming decisions to measured displacement |
| When do attacks begin and stop? | E1, E2 | Target selection, draw, first swing, disengage and a live target change |
| Which injured player gets priority? | H1, H2 | 75 vs 74 percent, then two recipients competing at 25 vs 24 percent |
| Did the action actually resolve? | A1 | Matched Cure result vs interruption or missing result |
| What restores MP? | R1 | Uninterrupted roaming vs a second combat interval |
| Do two healers avoid overlap? | P1 | Single healers vs both orders, above and below the same-target veto |
| What persists across a boundary? | Z1 | Ordinary party member crosses first vs master crosses first |
| Who can recover after KO? | K1, K2, K3 | Trust, owner and other player have different outcomes |

## How to collect comparable runs

1. **Scope.** Use existing authorized recordings under a no-change constraint. The steps below describe events to find or reproduce during separately authorized normal play. Even a summon can update a quest or record. Do not start a session as part of preparation, change settings, inspect the database, deploy code, send synthetic traffic or use admin commands. Use ordinary client views and existing permitted read-only records only. Keep raw material private. Use aliases in notes.
2. **Identify the run.** Record UTC, deployment alias, known build and settings with provenance, client/log language, log filters, capture rate, timestamp precision and any gaps. Enter `unknown` for an unverified build, modules, Trust engagement option or inaccessible state. Local predictions use LandSandBoat `38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc`. Never relabel that hash as the deployed build without evidence. Split cohorts at build, setting or party changes.
3. **Set the baseline.** M is party leader and summoner, B is a consenting ordinary player. Form the PC party first when B is needed. Use the same jobs, levels, equipment, zone, terrain, enemy species and con estimate within a comparison. Default to a level 10 M, ordinary open ground in West Ronfaure, no level sync, battlefield, alliance, pets, extra Trusts or outside assistance. Where a different level or site is needed, record it and match controls. Use only learned summons in an enabled area, out of enmity, no seeking, with free slots and at least 120 s since the last party join. Confirm recasts ready and each actual roster addition in order. A blocked summon ends that condition. See `scripts/globals/trust.lua:283–411`.
4. **Observe.** Include the party pane, both PCs' views when applicable, status icons, enemy identity, combat messages including misses and interruptions, and continuous movement. Synchronize views on a shared visible event. Use elapsed seconds from a named marker. Preserve at least 5 s of lead-in and 10 s after the last relevant event where possible. Record each change, including a zero count over a measured window. Carry forward neither missing vitals nor a zone-local target index. `src/map/packets/s2c/0x0df_group_attr.cpp:57–73` includes Trust HP, MP, TP and percentages. Use only values actually visible in the recording. A bar alone cannot resolve an exact threshold.
5. **Control the comparison.** Repeat each ordinary condition three times with independent encounters or traversals. Alternate which condition runs first. Reset position, HP/MP, effects, cooldowns and combat state to the documented baseline or log differences and split the sample. Do not assume resummoning is immediately available. For incident-only conditions, use all qualifying incidents and publish the sample size. Never arrange a KO, seek danger, delay aid or hold combat open for data. End sampling on danger, third-party interference, disconnect or lost visibility. Keep incomplete attempts.
6. **Score each claim separately.** Use the [worksheet](ffxi-trust-live-results.md) to separate observed outcomes from explanations. Numerical boundaries need values bracketing the decision with no intervening change. Where only animation is visible, score direction or posture separately. Compare time ranges using measured capture uncertainty. A missing action in a short window alone cannot establish a failed rule. Retain outliers and explain conflicts before proposing changes.

**Source key.** TC means `src/map/ai/controllers/trust_controller.cpp`, G means `src/map/ai/helpers/gambits_container.cpp`. Named Trust scripts are under `scripts/actions/spells/trust/`. Controller lines refer to `psms_ffxi_control_v1.py` at checkpoint 02. Compare against that source or an existing independent PC trace, never an automated healer in the Trust trial. The PC controller follows a designated player, Exotaru. Its shadow events describe its own actions.

**Matrix key.** The [job matrix](job-capabilities.md) is a WHM projection. Of 302 rows, only `spell.cure` has an execution binding. Each `trust.*` entry here is an unsupported summon spell with a nominal 2 s cast and 240 s recast. It identifies the scenario actor. It grants no NPC behavior to the PC. Spell costs and levels below are WHM base data. Check the Trust's own spell list, level, available MP and recasts separately. Availability on a particular account remains unknown without current evidence.

## Following and formation

### F1 · Native Trust formation and positional hysteresis

**Current objective.** Establish the native roaming algorithm from the pinned source, then measure its execution where a deployment can supply evidence. The player already reports a sequential formation instead of stacking. This supports the visible pattern only. No timestamped run, measured spacing, target ID or deployed build accompanies that report. [The F1 ledger](ffxi-trust-live-results.md#coverage-ledger) now records two measured traversals separately from this report.

#### Native execution path

References below use LandSandBoat `38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc`. C++ paths are relative to `src/map/` unless otherwise marked. TC is `ai/controllers/trust_controller.cpp`.

1. **Cast and creation.** `ai/states/magic_state.cpp:93,305` calls the casting check and, on completion, `OnCastFinished`. Follow `entities/char_entity.cpp:1522–1543`, `entities/battle_entity.cpp:2390–2512` and `lua/luautils.cpp:3543–3559,4944` to the spell callbacks. Both `scripts/actions/spells/trust/naji.lua:7–22` and `kupipi.lua:7–22` use `xi.trust.canCast` and `xi.trust.spawn` in `scripts/globals/trust.lua:283–411`. The latter passes the spell ID to `CLuaBaseEntity::spawnTrust` (`lua/lua_base_entity.cpp:16261–16270`), which requires a PC and calls `trustutils::SpawnTrust`.
2. **Insertion.** `utils/trustutils.cpp:167–200,329–360` calls `LoadTrust` and returns early on failure. The constructor installs the master, AI, pathfinder and controller (`entities/trust_entity.cpp:51–68`). Initial placement uses `nearPosition(master, 3 × (1 + prior count), π)`, a facing-relative offset despite the nearby comment about randomness. If needed, the server creates and marks a Trust-formed party. It appends to the owner's `std::vector<CTrustEntity*> PTrusts`, then inserts into the zone, spawns and reloads the party. See `zone.cpp:688–690`, `zone_entities.cpp:341–363,684–734` for dynamic ID assignment and `entities/trust_entity.cpp:150–166` for spawn callbacks. Dynamic IDs can be reused.
3. **Three orders.** The vector preserves successful insertion order among surviving Trusts. `entities/char_entity.h:474–504` iterates PCs first, then each owner's Trusts in `ForPartyWithTrusts`. `party.cpp:873–972` sends the leader's vector inside the resolved-PC list loop. `packets/s2c/0x0c8_group_tbl.cpp:46–99` appends it after PC rows when enabled. Full party indices, historical summon numbers and zero-based formation indices are not interchangeable. Tick traversal uses a separate hash map keyed by zone target ID (`zone.h:157`, `zone_entities.h:151`). A predecessor may already have moved during that zone tick.
4. **Dispatch.** `map_constants.h:44–50` and `zone.cpp:1015–1019,1135–1138` schedule nominal 400 ms logic updates. `CZoneEntities::ZoneServer` snapshots the Trust map and awaits each `trustTick` (`zone_entities.cpp:1899–1914,2037–2049`). `CAIContainer::Tick` calls the enabled controller after entity and queue work (`ai/ai_container.cpp:480–524`). TC 102–138 exits on missing master and despawns on charm. An engaged master with a NON_COMBAT Trust uses `DoNonCombatTick` (TC 268–354, guarded predecessor lookup, 3-yalm follow distance and separate sidestep logic). Engaged Trusts otherwise use combat positioning (TC 140–267). A living unengaged Trust takes `DoRoamTick`. Its engagement check can call `Internal_Engage` and still reach formation in that tick (TC 356–392).
5. **Selection.** `CTrustController::GetPartyPosition` scans the master's current vector for the Trust's entity ID. Both a first match at index zero and no match return zero (TC 688–700). TC 390–392 calls the lookup twice, selects `PMaster` at zero and `PMaster->PTrusts.at(i - 1)` otherwise. The selected pointer is local. Thus M leads T1, T1 leads T2, T2 leads T3, and so on. Current target coordinates are read each time. No player trail, turn detector or stationary-target timer participates.
6. **Removal.** A normal release marks the Trust and queues a 2 s delayed lookup with an ownership check (`packets/c2s/0x01a_action.cpp:208–245`). Death calls `RemoveTrust` from `entities/trust_entity.cpp:135–147`. `entities/char_entity.cpp:1116–1143` guards on spawn state, despawns and erases a found pointer, compacting the vector. The next roaming lookup uses the new predecessor, or M for the promoted first Trust. An animation or release request alone does not establish erasure. `ClearTrusts` clears the whole vector, including on leadership transfer (`party.cpp:1096–1115`) and zone request (`packets/c2s/0x05e_maprect.cpp:160`).

#### Spacing and path decisions

TC 390–444 and `ai/controllers/trust_controller.h:53–56` use pre-move **3D Euclidean distance** d, including Y (`src/common/utils.h:90–101`). All distances below are in yalms.

| Follow target | Separate | Separation goal radius | Hold or clear | Approach | PathAround radius |
|---|---|---:|---|---|---:|
| M at index 0 | d < 1 | 2 | 1 ≤ d ≤ 2 | d > 2 | 1.5 |
| Previous Trust at index i > 0 | d < 1.5 | 3.5 | 1.5 ≤ d ≤ 3.5 | d > 3.5 | 3 |

The controller uses a dead band with inclusive endpoints. There is no latched pursuit mode. Every roaming decision reevaluates d, even after a turn, stop or restart. Reentry clears an active path immediately, so a Trust can stop before reaching the requested radius. Final gaps and turn order depend on pathing and tick timing.

Path references below use `ai/helpers/pathfind/` and PF means `pathfind.cpp`.

- **Too close.** `worldAngle(target, trust)` uses the XZ bearing, falling back to target facing within 0.1 horizontally. `nearPosition` projects from the target at its Y with radius + 0.5 (`src/common/utils.cpp:94–104,184–198`). Only successful `ValidPosition` and `PathTo(..., PATHFLAG_RUN)` lead to `FollowPath`. No direct step fallback here. Validity can be cached for under 10 s within 0.05. `PathTo` protects existing scripted paths (PF 119–132,209–238).
- **Too far.** Above 30, `WarpTo` clears the path, writes a point 2 yalms behind the target, resets the movement counter and faces it (PF 174–193, `pathfind.h:80`). Otherwise, below 9, `PathAround` clears and requests a new path to the current target with the specified stopping radius. Success calls `FollowPath`. Failure or **9 through 30 inclusive** permits `StepTo(target, true)` only with positive speed. This direct step uses the pathfinder's current stop-short value, normally zero after a clear (PF 85–99,150–158,393–431,621–645).
- **Route and movement.** PF 433–487 calls `NavPathBuilder::findPath` (`path_builder.cpp:37–89`) with hitbox clearance and nearest-valid endpoint fallbacks. `navmesh/detour_navmesh.cpp:323–400,483–504` searches polygons and generates waypoints. `zone.cpp:95,529–555` starts with a null mesh and can install Detour. `navmesh/null_navmesh.cpp:24–42` accepts validity checks but returns no path, which can prevent separation while approach falls back to stepping.
- **Stopping.** PF 253–391,399–414,568–603,694–765 handles pauses, waits, waypoint consumption, partial-path continuation and clearing. The movement budget uses speed / 17 × nominal tick seconds before caps. A ranged path can finish within radius + 0.2 and caps advance by remaining distance beyond the radius. Ordinary waypoints use 0.1 tolerance. `pathfind_step.cpp:33–97` uses horizontal distance for zero stop-short and 3D otherwise, turns toward the point and adjusts height. `GetDestination` can return the eventual chunk goal. Path activity, animation counter and actual displacement are separate measurements.

#### Existing observability

Use only existing authorized evidence under the no-change constraint. None of these facilities was enabled during preparation.

| Interface | Available evidence and limits |
|---|---|
| `zone_entities.cpp:1899–1905`, `settings/default/logging.lua:52`, `src/common/logging.h:222`, PF 453,743 | Trace can identify a Trust tick. Optional navmesh debug output includes coordinates, failures and stalls. It cannot tie every query or stationary decision to the selected predecessor. `tools/capture.py:1–18` collects Tracy profiling data. |
| `scripts/commands/pos.lua:34–65`, `lua/lua_base_entity.cpp:1750,2266–2274,2407–2416,3461–3470,6106,11876–11893,16802,19174–19187` | Position inspection and Lua access to IDs, names, XYZ, master, membership and path activity. `hasFollowTarget` requires TYPE_MOB and `getTarget` resolves a battle target. Neither reads the local roaming pointer. A new listener or module would require server setup. |
| `utils/moduleutils.h:63–64`, `zone_entities.cpp:2270` | A C++ zone hook could sample state after updates, including active path destinations. It misses transient requests, before-move coordinates and cleared paths. |
| `modules/tools/packetcap/packetcap.cpp:4–5,59–93,98–145`, `packets/s2c/0x0dd_group_list.cpp:82–112`, `packets/entity_update.cpp:324–334` | Already authorized captures may contain timestamped roster IDs, names, member numbers, XYZ, facing and movement counters. Enabling PacketCap uses a character variable. `entity_path_owner.cpp:44–68` marks position updates and `entities/trust_entity.cpp:101–124` gates dirty updates with a 250 ms timer. Packets omit internal target selection, branch and destination. Silence cannot prove a stop. |

#### Dedicated F1 diagnostic

The [optional patch](../tools/native_trust/f1.patch) and [writer](../tools/native_trust/f1_trace.h) observe only TC 390–444. The isolated diagnostic build reads the actual local target, thresholds, path attempts and branch before those locals disappear. The original source checkout and running server remain unchanged.

**Offline check.** From the CGS root with `LSB_SOURCE` pointing to the pinned checkout, run `python3 -B -m pytest -p no:cacheprovider -q tests/test_native_trust_probe.py tests/test_native_trust_review.py`. The C++23 test applies the patch to a temporary file, compiles the original and patched lookup and movement blocks with test doubles and compares call sequences. It skips without `LSB_SOURCE`. It does not exercise a real map server or navmesh.

**Apply once to a new clone.** From the integration worktree, set `LSB_SOURCE` to the original checkout and `DIAG_TREE` to a new, unused directory. The build below already has this patch. Do not reapply it there.

```bash
(
    set -eu
    umask 077
    PROBE="$PWD/tools/native_trust"
    test ! -e "${DIAG_TREE:?}"
    git clone --local --no-hardlinks --no-checkout "${LSB_SOURCE:?}" "$DIAG_TREE"
    cd "$DIAG_TREE"
    git checkout --detach 38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc
    git remote remove origin
    test "$(git rev-parse HEAD)" = 38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc
    git apply --check "${PROBE:?}/f1.patch"
    cp "$PROBE/f1_trace.h" src/map/ai/controllers/
    git apply "$PROBE/f1.patch"
    git diff --check
)
```

**Enable and disable.** The diagnostic map process reads its environment once on first roaming use. Set both `F1_OWNER_ID` (one positive decimal character ID) and `F1_JSONL` (new absolute local file in a private directory, process umask 077) before starting that build. Omit both on the next launch to disable. No runtime settings, commands or PC tooling are involved. An invalid owner or failed exclusive file creation disables output. The writer buffers local file writes, flushes every 16 rows and closes at 4,500 rows or normal shutdown. Check stderr for failure or cutoff. A crash can lose buffered rows. File I/O can affect timing. Keep IDs and raw files private.

**Read the trace.** `python3 -B tools/native_trust/review.py "$F1_JSONL"` emits derived JSONL to standard output. Preserve the original file. Each `f1.roam.1` row records sequence, UTC epoch milliseconds at write, monotonic zone tick microseconds, zone, master and XYZ, pre-decision roster IDs, zero-based slot, Trust ID/name, selected ID and XYZ, before/after XYZ, d, thresholds, action, requested goal, validity, path result, active destinations before/after and remaining chunk count. A null request result means no request. False means a failed request. A failed approach may end in `step`. A speed-blocked approach may have no movement. Warp goal denotes its reference point. Use `after` for its landing.

The reader compares actual and roster-derived targets, flags missing membership separately, computes both gaps and reports changes in per-decision displacement across adjacent observed ticks with continuous positions and stable membership. Check elapsed time and recording gaps before scoring. A warp resets movement comparison. Repeated path requests are visible even if the goal is unchanged. The probe cannot count individual Detour retries, show every intermediate waypoint, explain missing controller ticks or establish client interpolation.

#### Isolated native build

**Persistent WD5T checkpoint.** The PSMS archive for CGS `44718e1` is at
`/run/media/deck/WD5T/data_archive/project_data/psms/games/final_fantasy_xi/builds/landsandboat/f1-38d0a402-bcb20c0/`.
Use this copy for recovery. The temporary build below was retained.

| Relative path | Contents |
|---|---|
| `xi_map`, `runtime-elf.txt` | Verified executable, ELF loader, shared libraries and version requirements |
| `tools/native_trust/`, `build/` | Patch, writer, reader, patched controller, generated version, CMake and Ninja records, compile commands and dependency pins |
| `logs/build.log`, `logs/deps.log` | Successful build and 22 resolved Git revisions. The other logs cover superseded fetch attempts. |
| `README.md`, `tests/`, `docs/`, `JOB_CAPABILITY_CHECKPOINT.md` | Recovery commands, fixtures, prior verification results and source references at preservation time |

The 26 copied files matched their originals. All 28 payload files passed the manifest check, including the recovery notes and ELF report. The manifest SHA-256 is `3265c017ca689e1fcebecf9796fce0928dc095a7fc93ac176202602c4f34e4b8`. From the archive root, run `sha256sum -c SHA256SUMS.txt`.

The existing PSMS `acquisitions/dependencies/cmake/cpm/` cache matched all 22 pins. The cached `acquisitions/containers/ffxi-builder-38d0a402.tar` matched its recorded checksum. Both remain in place under the same FFXI game directory. The archive omits duplicate dependencies, the source clone and intermediate objects. The native link test requires the retained build tree or a fresh build using the commands below.

On 2026-12-22 the build used CGS diagnostic input `bcb20c08df7d1f284c4ac8a0b40ae34152a3ffd8` (parent `5847c0b`). The isolated root is `/var/tmp/cgs-f1-bcb20c0-38d0a402` on this host. Its `server/` directory is an independent local clone of the [pinned checkout](whm-source-map.md) with no hardlinks, no remote and detached HEAD `38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc`. Git reports `38d0a402d0-dirty` in CMake because the probe is applied. Only `src/map/ai/controllers/trust_controller.cpp` and its new neighbor `f1_trace.h` differ. The private tree is disposable. No binaries, credentials or captures belong in Git.

**Preparation.** The patch above passed `git apply --check` and applied unchanged. Reverse check, header comparison and `git diff --check` passed. The host lacked CMake and complete development headers. The local Podman image `localhost/psms-ffxi-builder:38d0a402` supplied GCC/G++ 15.2.0, Ninja 1.13.2, CMake 4.2.3 and Python 3.14.4. The initial default preset began fetching Git tags. That configure and a parallel archive fallback were stopped once the matching PSMS cache was found. Neither incomplete dependency tree supplied the build.

**Dependency provenance.** In the isolated root, `stage.py` resolved each of the 22 `GIT_TAG` values in `ext/CMakeLists.txt` and `src/test/CMakeLists.txt` against the existing `acquisitions/dependencies/cmake/cpm` Git caches under the same PSMS game directory. It exported each commit with `git archive` to `server/build-local/<name>`. `deps.log` records resolved hashes. `server/build-local/pins.cmake` sets each `CPM_<name>_SOURCE` to that export inside the container. The CPM 0.40.2 bootstrap matched both the project SHA-256 and the local copy. The final configure and build used no network. The [portable staging helper](../tests/native_trust/stage_cache.py) reproduced the bootstrap, dependency manifest and CMake pins byte-for-byte. To restage from the CGS root after patching a fresh clone, use absolute paths and a new manifest destination. The existing build already has these outputs.

```bash
(
    set -euo pipefail
    set -C
    umask 077
    cache="$LSB_SOURCE/../../acquisitions/dependencies/cmake/cpm"
    python3 -B tests/native_trust/stage_cache.py "$DIAG_TREE" "$cache" > "$DIAG_TREE/../deps.log"
)
```

Mesh submodules were omitted, consistent with the Ubuntu build recipe.

**Build command.** Only the clone was mounted writable. The commands below use the retained path. For a fresh build, substitute the new clone for `tree`. The single-config Ninja Release build follows `docker/ubuntu.Dockerfile` with precompiled headers, C++23 and warnings as errors. C++ optimization and IPO were disabled to limit resource use. This build is unsuitable for performance comparisons with an optimized deployment. The full log is `build.log`.

```bash
image=a7c848a185b5ffdb53e74e3cc83a2301328b620148671562ec5a056788a4d35f
tree=/var/tmp/cgs-f1-bcb20c0-38d0a402/server
podman run --pull=never --rm --network=none --entrypoint /bin/bash \
  -v "$tree:/server:rw" -w /server -e CCACHE_DISABLE=1 "$image" -ec '
    cmake -G Ninja -S /server -B /server/build-f1 -C /server/build-local/pins.cmake \
      -DCMAKE_BUILD_TYPE=Release -DENABLE_IPO=OFF -DPCH_ENABLE=ON -DTRACY_ENABLE=OFF \
      -DCMAKE_CXX_FLAGS_RELEASE="-O0 -DNDEBUG"
    cmake --build build-f1 --target xi_map --parallel 3
  '
```

**Native verification.** From the CGS integration root with the same `tree` and `image`, the [link test](../tests/native_trust/verify_map.py) substitutes a [test main](../tests/native_trust/roam.cpp) for the application entry point. It links the exact instrumented controller object from the map target and, separately, the original controller compiled from the pinned Git blob with the same flags. Both use the native controller tick and pathfinder, in-memory entities, and the pinned test suite's flat mesh and stub path owner adapted to share entity coordinates. The test never starts the map engine, loads accounts, connects to a database or summons a Trust in game. Each run creates a private temporary directory.

```bash
podman run --pull=never --rm --network=none --entrypoint /bin/bash \
  -v "$tree:/server:ro" -v "$PWD/tests/native_trust:/cgs/tests/native_trust:ro" \
  -v "$PWD/tools/native_trust:/cgs/tools/native_trust:ro" -w /server "$image" \
  -ec 'python3 -B /cgs/tests/native_trust/verify_map.py'
```

| Check | Isolated result |
|---|---|
| Patch and configure | Passed without compatibility edits. CMake identified `38d0a402d0-dirty` and generated Ninja files in `build-f1/`. |
| Native compilation and link | Passed. `build-f1/src/map/xi_map` and staged `xi_map` matched byte-for-byte. SHA-256 `7be747c4939386587bed74364682ef58527d54f3392f4e96d3618ba1cb45e664`. |
| Binary checks in builder | `ldd -r ./xi_map` reported no missing libraries or symbols. `./xi_map --version` returned `HEAD (38d0a402d0-dirty)`. `./xi_map --help` printed map options. Neither started the game engine. |
| Activation and filtering | No new files with variables unset. Output path alone produced no file. An unmatched owner produced an empty file. The selected owner produced 12 records. |
| JSONL and safety | All 12 selected IDs matched the expected predecessors or master, including after roster compaction. Checked sequence, injected 400 ms ticks, post-move XYZ, path presence, requests and chunk counts. Exclusive re-open failed and the bytes stayed identical. 4,501 calls yielded exactly 4,500 parseable rows. |
| Gameplay comparison | The 12 synthetic decisions produced byte-identical state output with original code, capture disabled, owner filtered and capture enabled. Compared IDs, XYZ, rotations, movement counters, active paths, destinations and chunk counts. State output SHA-256 `e2fd84ef692f131f9c671c5f7dbea3124b8f5240748e9b7c1f1998e9eb26ecf2`. This covers the selected inputs only. |
| Existing offline F1 tests | Four tests and six subtests passed, including simulated request failures. The native link test above runs separately from pytest. |

**Fixture issues resolved.** The initial baseline process faulted in the logging fallback for a missing `map.ENMITY_CAP` during `CEnmityContainer` construction. The fixture now seeds the pinned default of 30,000 from `settings/default/map.lua:66`. A second run matched movement but exposed a bad test expectation. The sloped step finished its path within the final waypoint tolerance (PF 583–588). The next decision was `hold`. The corrected test checks for no active path on both sides of that boundary. The final link test passed. Neither issue required changing the diagnostic or gameplay code.

**Original validation plan, completed for the [isolated F1 trial](ffxi-governed-f1.md).** In a separate disposable test environment, first provision a test-only database, matching services, settings and verified zone meshes at the same revision. Keep all live credentials, volumes and endpoints out of the test environment. Smoke-test map startup there and confirm the diagnostic writes to a new private file for one authorized test character. Verify deployed revision, effective modules and mesh availability separately. Then use authorized traces to quantify actual tick intervals, movement start/stop timing, final gaps, turns, retries and roster changes where present. Keep controller requests separate from measured XYZ movement and client presentation. No repeat formation demonstration is needed. For interpreting older recordings only, the original CGS `5847c0b` comparison used both Naji/Kupipi orders, a 10 s wait, two roughly 12-yalm legs with a 90° corner, a 10 s stop and the same route back. Only attributable native evidence belongs in the [worksheet](ffxi-trust-live-results.md#run-record). Keep `trust.naji` and `trust.kupipi` as actor identifiers only.

## Combat engagement and disengagement

### E1 · Draw, swing and disengage

**Procedure.** Use Naji and Moogle, with Moogle as the passive control. After at least 5 s idle, select one safe enemy for 3 s. Draw while outside melee reach for 3 s if feasible, then approach normally. Record the first attempted swing, including a miss. Compare a normal defeat with an ordinary disengage while the enemy is still alive and safely handled. Observe the next 10 s or until combat resumes.

**Expected Trust behavior.** Selection alone is insufficient. By default M needs engagement, a battle target and an attack attempt less than 1 s old. `TrustEngageType=1` removes the attempt gate. Naji should join on the same target and disengage when M does. An action in progress can finish. Moogle follows passively during combat. TC 102–188, 268–388, `src/map/entities/char_entity.cpp:1511–1520`, `moogle.lua:20–40`.

**Observable evidence.** Record target, draw, first M attempt, first Naji combat stance and attributed attack or Provoke, M disengage, target survival, last Naji action and return to following. Distinguish a newly started attack sequence from a late result. Compare early engagement against both setting branches if unknown. A follow step or Moogle animation cannot confirm an attack. If Moogle is unavailable, score Naji alone and leave the passive control blocked.

**Controller.** `Controls.tick` and `step` (1358–1543) implement movement and support without autonomous melee assist. Movement toward the leader says nothing about hostile target choice.

**Matrix.** `trust.naji`, `trust.moogle` (931). Auto-attack, disengage and Naji's Provoke have no corresponding WHM action row.

### E2 · Switch between two living enemies

**Procedure.** Incident only. Find a normal two-enemy encounter with Naji attacking X. Compare moving the selection cursor to Y while still fighting X with M actually switching to Y and landing an action on Y. Require X to remain alive and visible throughout the switch.

**Expected Trust behavior.** TC 140–188 requests a switch when M's new battle target has an active enmity entry for M with positive combined enmity. Some work on the previous target can still occur in that pass.

**Observable evidence.** Trace M's and Naji's next two attributable hostile actions by target, with both enemies' life state and the interval between changes. A switch before X dies supports retargeting. A death or ambiguous enemy name loses the comparison. The internal enmity gate remains unverified from client views.

**Controller.** `same_party_target` (939–944) identifies a friendly anchor. There is no hostile target change policy or enmity table.

**Matrix.** `trust.naji` identifies the actor. No WHM row conveys target selection or enemy enmity.

## Healing and emergency decisions

Use Kupipi alone, with sufficient MP, an active enemy except in the roaming control, recipients alive, same zone and comfortably within 15 yalms. Record TP, recent spells, recasts, other missing HP, Sleep, Silence and movement. Prefer TP below 1000 and no competing effects. G 106–319 checks busy states, schedules roughly 2–3 s evaluations with a slot adjustment and can select a TP skill first. A visible 10 s window is a sampling convention. It cannot reveal the exact decision tick. For every cast, apply A1.

### H1 · Routine threshold and combat gate

**Procedure.** Compare naturally stable single-recipient windows at 75% and 74% HP during combat. Include a below-75% roaming control with no outstanding cast. Begin at the first reliable HP reading. End at 10 s, the first Cure start or any eligibility change. At level 10 only Cure I is in Kupipi's Cure progression. Optionally repeat at 11 with sufficient MP and both tiers ready.

**Expected Trust behavior.** The routine rule is strict below 75. With no other trigger, 75% alone does not prompt Cure. At 74% the first matching member is eligible for the highest available family member. At 11 that can be Cure II. No roaming gambit pass starts a new heal. `kupipi.lua:31–42`, `data/mob_spell_lists.yaml:1419–1449`, TC 184–265, 356–468.

**Observable evidence.** Record HP and maximum or exact reported HPP, combat state, cast start, named tier, target and outcome. Compare starts per eligible window. A fresh Cure on a stable 75% target merits review for Sleep, prior HP or intervening events. A cast finishing after disengagement belongs to its start window.

**Controller.** `cure_blocker` and `needs_cure` (1009–1050) gate normal autoheal below 75% on Exotaru only, including outside combat. They require same-zone membership, fresh position and vitals, distance at most 19, a living unlocked caster, valid posture, recast readiness and at least 8 MP.

**Matrix.** `trust.kupipi`, `spell.cure` (1, WHM 1, 8 MP), `spell.cure_ii` (2, WHM 11, 24 MP), `spell.protectra` (125, WHM 7, 9 MP) as a competing action.

### H2 · Emergency priority over a routine patient

**Procedure.** Incident only. Use two ordinary members with stable order. Establish a control where both are routinely injured, e.g. A at 60% and D at 35%, and A consistently receives the first Cure. Compare A at 60% with D at 25%, then D at 24%. A and D name the earlier and later candidates among M and B. Require no Sleep or other critical candidate. Never wait for a percentage before providing care.

**Expected Trust behavior.** Kupipi tests below 25% before Sleep I/II and then below 75%. With known A-first traversal, D at 25 competes in the routine rule and A should win. D at 24 qualifies first for the critical rule. A lone 25% recipient can still be cured. `kupipi.lua:31–38`, G 146–319, `src/map/entities/char_entity.h:477–504` and `battle_entity.cpp:291–305` in that directory.

**Observable evidence.** Record both HP histories, range, effects and the first new cast's target before either changes. Compare recipient order against the control. Display order alone cannot prove traversal order. Flag uncertain ordering or rounded bars as inconclusive for the boundary. Report less precise critical incidents separately.

**Controller.** During recovery `needs_cure` narrows eligibility to Exotaru at or below 40%. `rest_tick` (779–842) can request standing and revalidate before healing. It never ranks two patients.

**Matrix.** `trust.kupipi` and `spell.cure`. Both priorities use the same spell family. The matrix has no emergency-priority entry.

## Action execution confirmation

### A1 · Reconstruct one Cure from start to effect

**Procedure.** Reuse an H1 recording with one healer, one wounded target and no concurrent recovery. Mark each cast separately from 5 s before start through 10 s after the last result. Compare a completed cast with a naturally interrupted attempt if available. As a scoring control, review only the opening frames of a completed cast, hide its ending, then reveal it.

**Expected Trust behavior.** Selecting a gambit or starting the animation need not produce healing. Magic state checks costs, eligibility, target and interruption again. A successful resolution on an injured target can restore HP. A confirmed interruption yields no healing from that attempt. G 534–542, TC 601–674, `src/map/ai/states/magic_state.cpp:151–351,363–514` and `src/map/entities/trust_entity.cpp:218–228`.

**Observable evidence.** Assign an attempt ID and match caster, named spell, recipient and chronological result. Record start, finish or explicit failure, recovery message with amount, HP before/after and concurrent damage or healing. Confirm resolution and measured HP gain separately. Without other changes the reported recovery should explain the HP increase up to cap. A zero-effect finish differs from an interruption. A cropped start, MP drop, animation, unrelated heal or ambiguous overlap leaves success unknown. Retain late results against their original attempt.

**Controller.** `Controls.cast_result` (1185–1237) correlates own actor, spell and target. A matching MagicFinish message 7 confirms Cure. Interrupts, rejections and timeouts have separate paths. In an existing [shadow trace](whm-shadow.md), compare `prepared`, `sent`, `server`, `casting_complete`, `hold_expired` and `follow_released`. A send or expired timer alone is insufficient. See `tests/control/test_cast_timing.py:74–174` and `tests/control/test_companion_gameplay.py:204–274`.

**Matrix.** `trust.kupipi`, `spell.cure` (base 2 s cast, 5 s recast). The timing metadata cannot supply a result or a Trust acknowledgement.

## MP recovery

### R1 · Identify both recovery phases and a reset

**Procedure.** Track one Kupipi continuously from summon S, including the initial full MP value. Find a fight ending at E with at least 30% MP missing. Exclude Refresh, Moogle, outside restores, MP skills, level changes and rest inhibitors. Log last damage taken, last attack, disengagement and every MP change for 70 s of safe roaming or until full. Use a second encounter on the same summon after fast recovery begins, with fresh MP deficit at E2. Observe the next 30 s.

**Expected Trust behavior.** TC 61–76, 151, 446–468 requires roaming, rest eligibility, missing resources and over 15 s since last attacked. With E approximating the last combat tick, use this source prediction for uninterrupted eligibility.

| Phase | Earliest qualifying point on the summon clock | Per-point MP before cap |
|---|---|---|
| Slow | First S + 10n at or after E + 15 s, while elapsed combat-free time is below 45 s | floor(max MP / 33) |
| Fast | First S + 3n at or after E + 45 s | floor(max MP / 20) |

For E at S + 12 s, predicted slow points are S + 30, 40 and 50 s, then fast at S + 57 and 60 s. E2 restarts the delays while S stays fixed. Delayed updates can skip points. Compare `scripts/tests/systems/trusts/recovery.lua:83–132` as source only.

**Observable evidence.** For each gain tabulate elapsed time from S and E, previous and new MP, delta, predicted point, uncertainty and remaining deficit. Test two uncapped increments per phase when available. With normal timing the first slow point falls 15 to under 25 s after E and first fast point 45 to under 48 s after E. Use the last combat and spawn observation ranges, including UI latency. A capped bar ends that phase's useful sample. Percentage-only views can establish cadence. The exact divisor needs numeric MP. Check for a renewed quiet interval after E2.

**Controller.** `rest_tick` (779–842) with autorest enabled enters recovery under 8 MP with a current party target, holds follow, waits for 10 quiet seconds and requests rest. Emergency standing requires revalidation. Ordinary release checks confirmed posture, full HP and MP percentages and at least 8 actual MP. See `tests/control/test_companion_gameplay.py:286–390`. The research branch has a [known assertion mismatch](ffxi-trust-evidence.md) at line 297. It expects silence where the controller requests a position refresh. Count an actual follow step separately from that refresh.

**Matrix.** `trust.kupipi`, `spell.cure` and `spell.protectra` identify expenditure. `trust.moogle`, `weapon_skill.starlight` (163) and `weapon_skill.moonlight` (164) flag alternate MP sources. No row implements the roaming timer or PC rest posture.

## Party cooperation

### P1 · Overlapping healers on one recipient

**Procedure.** Use level 10 to isolate Cure I. Compare Kupipi alone, Mihli Aliapoh alone, both in that order, then both reversed. Keep one injured PC in range of both. Match windows at 51% and 50% HP if available, otherwise report only the bands 51–74 and 25–50. Record both casters' MP, TP, recasts, effects and other actions. Include single-healer controls at each band. Exclude changes in HP before a second start or classify the window using the new HP with a separate record.

**Expected Trust behavior.** Both scripts can choose Cure. TC 601–674 checks other Trusts currently casting. For a requested Cure, a cast already targeting that same recipient above 50% blocks it, even if the ongoing spell is different. At 50% or below that particular veto drops. Other checks and unsynchronized decisions still apply. See `kupipi.lua:31–40`, `mihli_aliapoh.lua:28–38`, G 106–145, `src/map/spell.cpp:148–210`.

**Observable evidence.** Draw two timelines of start, target, finish or interruption. Count eligible first casts, then second starts strictly inside each first interval on that recipient. Count uncertain ties separately. Compare overlapping starts per eligible first cast by band and order. A clear overlap above 50% is a discrepancy to investigate. An overlap below supports permissive behavior. An absence of overlap cannot prove rejection or coordination. Two sequential heals or a teamwork greeting give no overlap evidence.

**Controller.** `Controls.tick` (1358–1448) serializes its own work and checks local pending Cure state. It has no peer cast reservation or access to another actor's AI state.

**Matrix.** `trust.kupipi`, `trust.mihli_aliapoh` (909), `spell.cure`. `ability.afflatus_solace` (245, WHM 40) is a competing Mihli rule in higher-level comparisons. No coordination row.

## Zone transitions

### Z1 · Separate party persistence from Trust lifetime

**Procedure.** Form M+B before summoning Naji. Record both views on the West Ronfaure side of the Southern San d'Oria gate. In one run B crosses first while M stays with Naji. In the other M crosses first while B watches the origin. After the first destination roster settles, record both sides for 10 s, then let the other PC cross. Check both rosters again, return normally to the field and observe before any new summon. Use `data/zones/west_ronfaure/zone.yaml:3–17` and `data/zones/southern_san_doria/zone.yaml:25–29`. No forced transition or invalid boundary request.

**Expected Trust behavior.** The crossing character clears its owned Trusts on the ordinary zone request. B crossing alone should leave M's Naji with M. M crossing should remove Naji, with no automatic restoration on return. PC membership can survive while the destination reloads the character and party. See `src/map/packets/c2s/0x05e_maprect.cpp:155–165` and `src/map/utils/charutils.cpp:6497–6620,6792–6851,7525–7644`.

**Observable evidence.** Record last origin sighting, who owns Naji, loading interval, zone names, origin and destination roster changes, first usable destination position, leadership, party continuity without reinvite and any explicit new summon. Use stable PC aliases across the crossing. Check origin removal independently of the traveler's loss of view. Temporary blank rosters during loading are inconclusive. A city-only absence leaves the field-return check open.

**Controller.** `receive` (843–898) invalidates stale party observations. `step` pauses without fresh same-zone data. `visit` (1777–1801) stops on an unexpected map transition. The current controller cannot follow the group through a handoff. See `tests/control/test_companion_gameplay.py:82–158`.

**Matrix.** `trust.naji` marks a potential new summon. `spell.cure` depends on a valid current recipient. There is no zone traversal, party restoration or identity binding row.

## KO and resurrection

All three trials are **incident only**. Index from the first confirmed zero HP or death message through recovery, a location change or the end of available evidence. Record who died, who owned each Trust, other deaths, prior Reraise, intervening player actions and whether engagement continued. Do not confuse manual release, zoning or fading with KO.

### K1 · Trust KO while the owner survives

**Procedure.** Find Naji reaching zero HP while M lives and stays in zone. Compare an ordinary living release recording. Observe the next stable roster and any later legal resummon.

**Expected Trust behavior.** Death breaks ownership and removes the Trust. A later summon creates a new entity. A living release has its own delayed removal path. `src/map/entities/trust_entity.cpp:135–166,207–216`, `src/map/packets/c2s/0x01a_action.cpp:208–245`.

**Observable evidence.** Match death message or HP zero to disappearance and roster removal. Record release evidence, time to removal and a separate new summon, including initial resources. Similar fade animations or a reused local index cannot establish revival.

**Controller.** A player at zero HP enters `death_state` (676–705), clears movement and pending actions and waits for recovery. There is no player despawn-and-resummon operation.

**Matrix.** `trust.naji` is the fresh summon. `spell.raise` applies to the ordinary player comparison. No Trust revival capability is implied.

### K2 · Owner KO with a healer present

**Procedure.** Find M dying with Ferreous Coffin present and B alive in the same zone. Compare K3. Capture B's view of the party, any offer to M, acceptance and return to life or home point.

**Expected Trust behavior.** Owner death clears owned Trusts before recovery. Ferreous Coffin cannot remain as M's autonomous rescuer. Reraise or help from a surviving player can independently restore M. `src/map/entities/char_entity.cpp:2548–2606` and `src/map/ai/states/death_state.cpp:92–136`.

**Observable evidence.** Establish that the healer was alive before M's KO. Record removal of all owned Trusts, the attributed source of any offer, returned HP, status and location. Check for earlier in-flight actions. An unattributed menu leaves the source unknown.

**Controller.** Own KO locks movement and clears queued casting. If Exotaru alone dies, `cure_blocker` rejects zero HP. The companion account has no owner-linked dismissal or automatic Raise casting.

**Matrix.** `trust.ferreous_coffin` (944), `spell.reraise` (135, WHM 25) and `spell.raise` (12, WHM 25). A pre-existing effect and an external cast are separate explanations.

### K3 · Another PC dies while the owner keeps fighting

**Procedure.** Find M alive with Ferreous Coffin engaged, B dead in close casting range, no pending offer or Reraise, and at least 150 MP available. Prefer level 25–39 for the first tier, then separate 56–69 and 70+ samples. Log higher-priority cures, debuffs, Haste, other casters and target loss. Compare an idle interval with B already dead and no cast in flight. Never defer player assistance.

**Expected Trust behavior.** A combat gambit can target a dead ordinary member and request the highest available Raise after earlier rules. The spell list permits three tiers despite the script comment. No roaming Raise search is predicted. A successful offer still requires player acceptance. `ferreous_coffin.lua:29–48`, `data/mob_spell_lists.yaml:1914–1934`, G 184–202, `src/map/packets/c2s/0x01a_action.cpp:396–412` and `src/map/entities/char_entity.cpp:2228–2324`.

**Observable evidence.** Record enemy presence, caster, tier, recipient, start, interruption or finish, B's menu, acceptance or decline, first positive HP, Weakness and restored control. Score targeting, offer and revival independently. An observed Raise I at an eligible low level tests the script comment directly. A missed opportunity with an unknown cooldown is inconclusive.

**Controller.** `death_state`, `accept_raise` and `tick` (676–713, 1358–1448) allow one acceptance per pending offer when enabled, then wait for positive HP. Follow stays off after revival. `tests/control/test_companion_gameplay.py:331–361` covers KO and a reduced MP cap.

**Matrix.** `trust.ferreous_coffin`, `spell.raise`, `spell.raise_ii` (13, WHM 56) and `spell.raise_iii` (140, WHM 70). Each Raise costs 150 base MP. `spell.haste` (57, WHM 40) can compete. `spell.reraise` is a confounder. Accepting an offer has no spell row.

## Resume and report

Start with the first missing condition in the [results sheet](ffxi-trust-live-results.md). Reuse a recording across questions by referencing the same run and attempt IDs. Count each opportunity only once per comparison. For each cohort report qualifying trials, exclusions, outcomes, timing range, conflicts, unresolved internal gates and the smallest remaining observation needed. Keep source predictions separate from deployment findings. This checkpoint changes no controller logic.
