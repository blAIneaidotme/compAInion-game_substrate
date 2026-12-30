# Governed Trust roaming on F1

## Acceptance checkpoint, 2026-12-30 UTC

The isolated West Ronfaure client demonstrated player-relative positioning with Naji and Kupipi. The selector is a LandSandBoat chat command scoped to the F1 test character in this zone. Use the normal Say channel. The full chat form works even when direct keyboard input is off.

| In-game input | Result |
|---|---|
| `/say !form file` | Summon order, 3 yalms per row behind the player |
| `/say !form columns 4` | Two slots per row, 4 yalms back and 4 apart |
| `/say !form arc` | Rear 60-degree arc, 3-yalm minimum chord |
| `/say !form close` | Columns at 2 yalms |
| `/say !form spread` | Arc at 5 yalms |
| `/say !form roles` | File with Naji first, Kupipi last and other roles stable between them |
| `/say !form native` | Remove the selection and return to the original roaming decision |

Any layout accepts an optional whole number from 2 through 5. Invalid requests leave the selection alone. The message confirms the request only. The next eligible native tick evaluates the current player pose, roster and route. Change between Close and Spread while stationary to compare the two views. A camera pan alone does not rotate the player. Selection is local to the player entity. There is no persistent profile, PC control or combat formation.

## Provenance and isolation

The clean reconciliation checkout at `78a3429` already included planner `db3af11`. The three missing /tmp worktrees were left registered. Work continued locally on `integration/ffxi-governed-f1` with implementation checkpoint `7495ecb`. The December 29 session and private F1 record confirmed the corrected Proton wrapper, sandbox quest and permit fixes, starter Cure and successful summons. No repeat provisioning or database edits were needed. Native spell recast is 240 seconds. A disconnected character can occupy a map session after profile sign-off. Wait for map cleanup before reconnecting.

The private root is `project_data/psms/games/final_fantasy_xi/runtime/cgs-f1-test` under the data archive. The corrected `play-f1` launcher uses an ephemeral overlay with the installed prefix mounted read-only. The original registry files, version, config_info, tracked_files and Steam shortcuts matched their pretrial SHA-256 values. Podman used only cgs-f1-test, cgs-f1-sandbox-db and its sandbox volume with the existing world, connect, profile and search services. Client bindings are on 127.0.0.2. The old cgs-f1-db was left stopped. Game input and captures targeted the verified xiloader window in the F1 overlay.

LandSandBoat `38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc`, preserved F1 map `f1-38d0a402-bcb20c0`, cached server image `fb8699206307`, pinned West Ronfaure meshes and default engagement. The native and governed maps ran successively on the same sandbox port. The separate governed-02 map SHA-256 is `c486fe47847041c089c8d523cf496d8e738c4e29bae93c14a08f513269a07a5e`. Its private evidence directory contains window captures, original file verification and a shutdown stack excerpt. Keep all raw IDs, credentials, game images and traces private.

## Native evidence

The [replay test](../tests/native_trust/verify_f1_run.py) pins private files by SHA-256. R001 and R002 each end in a partial JSON record. The files remain intact. All 734 complete rows matched the expected live predecessor. Counts below refer to decisions, with two dedicated outbound and return trials in R002.

* R001, trace suffix 042135Z, sequences 1-215. Naji first approached from 3.00 to 1.51 yalms. Kupipi started 4.50 from Naji and settled at 3.00. There was no measured initial stack.
* R002, suffix 210905Z, sequences 1-519. Exclude 1-67 from traversal results because the first client disconnected with Kupipi alone. A premature reconnect failed before session cleanup. The subsequent login used a transient desktop unit. Naji then Kupipi occupied 77-282. Release promoted Kupipi at 283. Naji rejoined behind her at 387. The second cohort ends with a single unmatched row at 519.
* At 223/229/235 the player covered 11.90 and 11.91 horizontal yalms with a 90-degree turn. At 411/417/421 the sampled legs were 9.20 and 11.93 yalms with an 89.86-degree turn. Stops before reversal spanned at least 9.44 and 10.53 seconds in sampled positions. Returns approximately retraced the legs with overshoot. Median logic intervals were 1.18 and 1.17 seconds. Client key duration cannot establish exact server distance.
* A view down the line can hide a Trust. Real convergence also occurred on reversal. At 258 and 444 the second Trust started its decision 1.487 and 0.821 yalms from the already updated predecessor. Native separation ended those decisions at 3.503 and 3.500. The final adjacent gaps were about 3.00 in both orders. The samples support transient convergence and camera occlusion. They provide no evidence of persistent stacking or proof of collision avoidance between ticks.
* After normal client shutdown and a zero zone count, stopping the native map returned 134. The stack shows a pure virtual call in spdlog during MapSessionContainer shutdown. Row 520 was truncated. The preserved build remains unchanged. Let the map finish session destruction before future stops. The shutdown issue remains open.

## Execution boundary

[Layout generation](../tools/native_trust/layouts.py) calls the existing CGS planner for one through five slots at all four supported gaps. It checks linear scaling and emits normalized local offsets. The [server adapter](../tools/native_trust/governed.h) rotates them by the negative native byte angle and translates them from the master every tick. The role mode ranks pinned Trust spell IDs. No other Trust's position is a formation goal.

[The incremental build](../tools/native_trust/build_governed.py) checks the diagnostic controller digest, wraps only the spacing block of DoRoamTick and links the replacement object with cached map objects. Combat dispatch, gambits, recovery, HP/MP, spell and despawn logic remain native. The extension requires the server flag and an eligible [local selection](../tools/native_trust/form.lua). Native selection, engagement, excessive master distance or an existing ordinary route defers to native AI. State, cast, scripted path, patrol and roster guards can hold formation dispatch.

The adapter checks the native mesh with hitbox clearance and rejects incomplete, displaced, excessive or indirect routes. It passes the validated points through PathThrough and FollowPath for one step, then clears a matching remaining path. No goal queue survives the tick. Rejected slots hold and retry on the next eligible tick. A blocked group can therefore be asymmetric. Formation moves never force a step or warp. The original AI can still use its own recovery when control returns. The governed sink line-buffers its mixed trace with the existing 4,500-row cap.

## R003 live comparison

The private trace suffix is 212103Z. Freeze analysis at row 483 while the session continues. The [checker](../tools/native_trust/check_governed.py) recalculates assigned slots and world goals from the Python planner, checks recorded goals within 0.001 yalm, and compares actual post-step XZ with those goals. Settled groups require every member within 0.26 yalm and no deferred decision. Mesh height varies with terrain. No claim is made about matching the player's elevation.

| Sequence | Observation |
|---|---|
| 1-64 | Default native follow, Kupipi then Naji |
| 65-122 | Columns 4. Kupipi held on 11 endpoint rejections near the gate. Both reached their slots after moving onto open ground. |
| 123-156 | File then Roles. Naji moved from row two into row one without a roster change. |
| 157-204 | Close, Arc and Spread settled at 2, 3 and 5 yalms between Trusts. |
| 205-288 | Columns 5. Stationary rotation 126 to 60 settled by 237-238. Movement restarted at 243. After the 11.40-yalm leg both settled by 249-250. The next turn and 8.17-yalm leg settled by 261-262. Peak sampled error on the first leg was 6.23 yalms. |
| 289-316 | Native resumed with no path inherited at 289-290. Both used predecessor rules again. |
| 317-391 | Columns 4. Release at 329 moved Naji into slot zero. The new Kupipi binding at 360 took slot one. Casting temporarily protected movement. |
| 392-461 | Spread selected during rest. Twenty protected decisions held position. Both moved at 412-413 after standing. |
| 462-483 | Same camera and roster. Close and Spread reached 2.00 and 5.00 horizontal yalms. Private captures gov-close.png and gov-spread.png show the switch. |

The prefix contains 92 native decisions and 391 governed decisions, including 56 follows, 289 holds, 35 protected and 11 rejected endpoints. All governed segment ends were within 0.001 horizontal yalm. This measures settled server positions. Movement lag, crossing paths and visual interpolation remain possible. Live verification covers two Trusts, one zone and noncombat roaming. Larger rosters have planner coverage only. Live combat, autonomous healing, resource behavior, KO, zoning and scripted takeover remain unverified. This is an isolated acceptance build.

## Reproduction and recovery

The cached builder `a7c848a185b5` runs offline with the existing /var/tmp/cgs-f1-bcb20c0-38d0a402/server tree mounted read-only at /server and CGS tools read-only at /cgs/tools. From /cgs, `python3 -B -m tools.native_trust.build_governed` writes to a new private /out mount. Put the matching form.lua alongside xi_map. [start-governed](../tools/native_trust/start-governed) runs from the private F1 root with the build directory name, such as governed-02, and reuses settings/services.sh without starting duplicate services. Use a fresh container name and trace on subsequent deployments. Confirm the port is free, the map is ready and the previous player session has closed. For a complete rollback use the preserved diagnostic map with a fresh trace after logout and sandbox map shutdown.

Verification from the CGS root included 286 host tests and 236 subtests. The sandbox denied local socket fixtures, so the suite ran with host approval. The optional C++ probe skipped there because the host lacks features.h. All four native probe and review tests passed separately in the offline builder with the pinned source. `luajit tests/native_trust/form.lua` checked selection, malformed inputs, scope and restoration. `python -m tests.native_trust.verify_f1_run` with the private traces directory passed both evidence tests.
