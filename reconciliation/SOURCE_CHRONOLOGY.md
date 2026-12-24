# Cross-source raw metadata chronology and ancestry audit

Status: **all 39 sources have complete Markdown review and per-source visible-message/raw-ancestry fidelity checks; cross-source semantic chronology and final artifact review remain in progress.** All paired raw JSON files were found. Each raw `conversation_id` matches its source filename UUID, and every selected active ancestry was traversed to one root without missing parents or cycles.

## Method and limits

- Conversation-level `create_time` and `update_time` are recorded as UTC ISO-8601 values. The table is sorted by `create_time`; this establishes a metadata-based source order, not proof that every message in one source precedes every message in the next.
- `Mapping nodes` includes the root and every stored node. `Active ancestry nodes` includes the root and the nodes on the selected `current_node` parent chain; differences indicate stored nodes outside that selected chain.
- Every source has exactly one root; every selected chain was traversed without a missing parent or cycle. All 39 sources now have complete Markdown review and per-source visible-message/raw-ancestry fidelity checks. S010 has 224/224 text-bearing visible bodies matched with 11 attachment-only turns accounted for; S015 has 151/151 text-bearing visible messages matched after accounting for nine empty attachment-only user turns and two image-placeholder normalizations.
- Timestamp inversion count is measured while walking backwards from `current_node` toward the root: it counts instances where an earlier parent has a later `create_time` than its child. Ancestry order remains authoritative; raw timestamps are metadata, not a strict total ordering.
- All 39 sources have full Markdown review and message-level fidelity checks. Section counts vary where attachment-only turns or image placeholders are omitted from Markdown; source-specific exceptions and exact counts are recorded in each boundary audit.

## Source chronology

| Source | Conversation create (UTC) | Conversation update (UTC) | Mapping nodes | Active ancestry nodes | Backward timestamp inversions | Raw JSON blob SHA |
|---|---|---|---:|---:|---:|---|
| S039 | 2026-05-08T23:28:44.160Z | 2026-11-26T23:24:43.406Z | 296 | 295 | 5 | `eb97cffbea81718255da42e825748a6401502d2d` |
| S038 | 2026-11-24T20:40:25.938Z | 2026-11-27T00:05:31.224Z | 59 | 59 | 6 | `71b75c317fbdad7adb49f514e14d05d0811c448b` |
| S037 | 2026-11-26T23:53:24.985Z | 2026-11-27T00:04:57.182Z | 25 | 25 | 1 | `d1e6604e54da31413a543ec3cf7fba21c1ced146` |
| S017 | 2026-11-27T00:03:52.401Z | 2026-11-27T00:26:11.465Z | 37 | 37 | 0 | `b3ebb1228433ca79095273f8428e256541344c1e` |
| S016 | 2026-11-27T00:25:48.952Z | 2026-11-27T00:26:06.004Z | 4 | 4 | 0 | `22d6a2287a24075cb1371b910d8c576f1f37d37e` |
| S012 | 2026-12-19T20:07:30.278Z | 2026-12-19T20:41:59.767Z | 27 | 27 | 1 | `daa420493a770d5a7ce2511f13033a545a71698e` |
| S013 | 2026-12-19T20:42:28.304Z | 2026-12-19T21:22:27.728Z | 64 | 64 | 3 | `ea34195b686805187223ca713f54e94d46fea793` |
| S011 | 2026-12-19T21:27:19.697Z | 2026-12-19T23:50:08.299Z | 258 | 255 | 4 | `9a1b11055e87a08852a467360dd8b72add85bd9f` |
| S014 | 2026-12-20T05:56:33.793Z | 2026-12-20T23:00:18.422Z | 256 | 256 | 4 | `c76180ff016d1575d41da42d18bef13679ce4bc7` |
| S036 | 2026-12-20T06:34:29.822Z | 2026-12-20T06:49:43.007Z | 53 | 53 | 2 | `97b8a3dbb96c0c0a09bae6ad4c88bf731f8c64f9` |
| S018 | 2026-12-20T06:50:17.837Z | 2026-12-20T07:01:50.535Z | 31 | 31 | 0 | `5b8f39c81b6a83a41a9cefab3deb89e24341c3fd` |
| S028 | 2026-12-20T07:02:13.863Z | 2026-12-20T07:13:33.494Z | 26 | 26 | 0 | `8aeb06a0da52f8c6db1205b9a87433fd52a25f9c` |
| S029 | 2026-12-20T07:13:39.023Z | 2026-12-20T07:19:40.762Z | 27 | 27 | 0 | `3b3741a4f056df708ac823e3035c3bd11605159e` |
| S030 | 2026-12-20T07:20:19.025Z | 2026-12-20T07:30:00.352Z | 24 | 24 | 1 | `f690181b28caf4c25aec81131a40968c6cc9f61f` |
| S031 | 2026-12-20T07:30:24.191Z | 2026-12-20T07:36:39.574Z | 22 | 22 | 0 | `20d9bfd9c52c31b1b428a04b0c7f126a594c3c2c` |
| S032 | 2026-12-20T07:36:55.748Z | 2026-12-20T07:45:41.902Z | 22 | 22 | 0 | `2d90a879aef1fe8711a9e6e6daa69e97e46401e6` |
| S033 | 2026-12-20T07:45:54.304Z | 2026-12-20T08:07:24.300Z | 40 | 40 | 0 | `4ea52bfca044b6e7594d84b5b8dcad948f3d8dc7` |
| S034 | 2026-12-20T08:10:57.370Z | 2026-12-20T08:27:27.688Z | 49 | 49 | 2 | `bd4962867c255e928e3d74d97812db58d4e42e0e` |
| S035 | 2026-12-20T08:28:29.596Z | 2026-12-20T08:47:16.236Z | 35 | 35 | 1 | `a448e0ab10f05b03b9a46fca21446a0fc1ddb4f6` |
| S019 | 2026-12-20T08:47:31.366Z | 2026-12-20T09:09:46.082Z | 46 | 46 | 0 | `904592639341e97c41742e6accf265db6a337b51` |
| S020 | 2026-12-20T09:12:07.624Z | 2026-12-20T18:25:29.196Z | 47 | 47 | 0 | `a7c87679253b11516d67c5063eabbeefb3676b38` |
| S021 | 2026-12-20T18:25:33.282Z | 2026-12-20T18:54:06.800Z | 41 | 41 | 0 | `56d7eefabe5cf78e19250ea7d05b7adf2c8d09cb` |
| S022 | 2026-12-20T18:54:10.291Z | 2026-12-20T19:08:40.700Z | 39 | 39 | 1 | `55df196b3fb587d8a77d3776d6b7e607ea0ecbb5` |
| S023 | 2026-12-20T19:23:44.800Z | 2026-12-20T19:40:24.239Z | 31 | 31 | 0 | `69d56502a7eba0d2042d302bcea48bb05efd66c3` |
| S024 | 2026-12-20T19:40:43.093Z | 2026-12-20T19:50:24.528Z | 36 | 36 | 0 | `ac584b0698c8c794e13db8297ef9c2da8ebfa75d` |
| S025 | 2026-12-20T19:50:39.108Z | 2026-12-20T20:01:17.744Z | 68 | 68 | 0 | `3bf80611ca9a5df652b203beb69bfdb0698108b3` |
| S026 | 2026-12-20T20:03:39.660Z | 2026-12-20T21:06:07.201Z | 29 | 27 | 0 | `78379e13fda5a179b01e41947b91b849c4b75eb3` |
| S027 | 2026-12-20T21:06:32.554Z | 2026-12-20T21:31:50.899Z | 22 | 22 | 0 | `31131707211233eb01403196b37eda49c4b2f8ae` |
| S009 | 2026-12-21T00:07:53.991Z | 2026-12-21T00:26:45.130Z | 134 | 134 | 6 | `2ab9f8e74fccb038a5fb80847714ca16d56aa029` |
| S001 | 2026-12-21T00:27:38.305Z | 2026-12-21T00:33:30.912Z | 41 | 41 | 5 | `d30582b104afe25e79b7dae383aa06a935a383d1` |
| S002 | 2026-12-21T00:33:42.538Z | 2026-12-21T00:54:10.969Z | 29 | 29 | 3 | `dae35555b171a30d5b8843a32ce78efd68fc9f50` |
| S003 | 2026-12-21T01:06:17.660Z | 2026-12-21T01:24:40.945Z | 47 | 47 | 0 | `3d9b32da1795eb00d8228e885c96cbb4f0c84339` |
| S004 | 2026-12-21T01:25:52.990Z | 2026-12-21T01:33:15.489Z | 33 | 33 | 1 | `f2145152e24a25eda29bfefa1ef8ceee3a50f0d4` |
| S005 | 2026-12-21T01:33:29.224Z | 2026-12-21T02:07:51.634Z | 47 | 47 | 0 | `3e3d73f2b9bf692bcd73c2c590d4ed36d61d14e7` |
| S006 | 2026-12-21T02:21:53.988Z | 2026-12-21T04:12:00.997Z | 54 | 54 | 2 | `c82c2456d92490be36c969cf48488598c5195961` |
| S007 | 2026-12-21T04:12:05.964Z | 2026-12-21T04:49:53.902Z | 33 | 33 | 1 | `53053b7c91bcc44f43c1a27ce7226fa6250a8839` |
| S008 | 2026-12-21T04:51:49.512Z | 2026-12-21T04:59:25.622Z | 16 | 15 | 0 | `52006173eb909b56a60607915a6fdf678b5bd1fd` |
| S015 | 2026-12-22T17:20:57.773Z | 2026-12-22T20:26:34.702Z | 563 | 561 | 8 | `48ba34540701298d2ed0b9fb66678457e74e9f53` |
| S010 | 2026-12-22T20:27:13.945Z | 2026-12-23T06:45:49.299Z | 514 | 512 | 16 | `4e60c29561d4489d5578dd3d88a4915a0b72664d` |

## Findings

- Paired raw JSON discovery: **39/39** sources.
- Filename UUID / raw `conversation_id` agreement: **39/39**.
- Selected ancestry structural check: **39/39** have one root, no missing parent and no cycle.
- Aggregate backward timestamp inversions across the selected chains: **73**. Per-source counts are shown above; they must not be "fixed" by sorting messages on timestamps.
- The earliest conversation `create_time` is S039 (2026-05-08T23:28:44.160Z). The latest is S010 (2026-12-22T20:27:13.945Z). Conversation `update_time` can be substantially later than creation, notably S039, S038 and S014.
- Source families are interleaved in time. In particular, the FFXI Architecture Context series spans several contiguous clusters on 2026-12-20, while PS3 and earlier project-foundation sources are from November 2026. Source-register numbering is not chronological order.

## Remaining cross-source and artifact validation

Source-level Markdown review, raw-ancestry verification and episode indexing are complete for all 39 sources. The remaining work is synthesis, not further transcript discovery:

1. Compare per-message timestamp ranges, shared-node boundaries and cross-source content references; preserve overlapping/forked conversations rather than forcing a single sequence.
2. Reconcile recurring concepts and decisions across episodes and evolution threads. Distinguish explicit owner decisions, user preferences, assistant proposals, reported implementation, offline verification, live verification, superseded ideas and unresolved questions.
3. Audit each project's actual repository state and relevant local artifacts against the historical claims before treating implementation or test assertions as current facts. S010 explicitly requires project-by-project reconciliation before ecosystem-wide synthesis; CICS local readiness remains unverified.
4. Identify contradictions, unresolved owner decisions, missing attachment payloads and evidence gaps. Do not infer approval from model consensus or assistant summaries.
5. Complete the final artifact review and prepare any README/PROJECT_STATUS changes only after evidence reconciliation; canonical integration remains subject to owner review.


## Message-level chronology anomalies and shared-node overlap

- S038's first visible assistant message has `create_time` 2026-11-22T21:37:15.736Z, earlier than the conversation-level `create_time` 2026-11-24T20:40:25.938Z.
- S037's opening user message has `create_time` 2026-11-26T23:51:23.689Z, earlier than the conversation-level `create_time` 2026-11-26T23:53:24.985Z.
- That S037 opening user message is the same raw node ID and exact body as S038's final user message. The node's parent differs between the two raw graphs (S038 parent is assistant node `1aef36fc-798c-4136-b273-26af575a471b`; S037 parent is root `ab974b9f-0e6c-4c69-a4a7-5c74ecde8c27`). This is an overlapping/forked source boundary, not two independent user statements.
- S009's final assistant message cd14a76c-690a-46b5-8ee6-66c204e91a9c is also S001's first visible assistant message. Its parent differs: S009 parent cd8a10fa-2501-45bd-aaf1-6b0de84d8444; S001 parent c4b948b6-2efe-4e46-8865-ff3d44b1e3b1. This is a shared assistant fork boundary, not two separate responses.
- S001 and S002 also share user node ecc8bf2b-ba61-4bc9-8564-01cce5a1280d (terminal process output). Its parent differs: S001 parent 2565ebdf-4f44-4532-b9b5-1f3496b06a3e; S002 parent 8e86be15-08f9-4f24-bbac-364fca53e533. This is a shared-user fork boundary.
- S002 and S003 share assistant node `6a73c455-3d2f-4de1-a928-358277212a7d` at 2026-12-21T00:53:42.693Z. S002 parent `493e03d2-a708-41d3-a053-c8090452adc0`; S003 parent is root `ec8ae036-eaa9-45fe-b604-7f06941b4d21`. S003 raw continuation metadata names S002 and this boundary.
- S003 and S004 share assistant node `fe4ff19a-0b57-4f6a-8b26-17bde91b60c7` at 2026-12-21T01:24:38.182Z. S003 and S004 use different parent links; S004 raw continuation metadata names S003 and this boundary. Both are continuation/fork boundaries, not duplicate independent responses.
- S003 and S004 share assistant final node fe4ff19a-0b57-4f6a-8b26-17bde91b60c7 at 2026-12-21T01:24:38.182Z. S003 parent 7846b420-2c26-42fd-b3f7-3e696b1902ea; S004 parent eb8a68a1-e934-459e-a8f6-d8e84cd8dcd9. This is a shared assistant continuation/fork boundary.
- These cases demonstrate why conversation-level create_time alone is not a sufficient source-start key. Per-message timestamps, graph ancestry and shared node IDs must be reconciled together.


## S017/S016 shared assistant node

S017's final assistant message and S016's first assistant message are the same raw node ID `67f76b22-6321-4d17-ae99-b7636745bbfb`, with identical timestamp `2026-11-27T00:25:14.227Z` and identical text. Parent differs: S017 parent is user node `d0df6266-f1ae-49c0-befd-227c487d2e8d`; S016 parent is root node `1f208d97-900c-4fbf-8a03-f5b16cb785ec`. This is a fork/overlap, not two separate assistant instructions. S016's user terminal output is the additional event.




## S012 — Design AI Companions

S012 raw metadata create/update: 2026-12-19T20:07:30.278Z / 2026-12-19T20:41:59.767Z. Mapping and selected active ancestry contain 27 nodes including one root: seven user, 14 assistant and five tool nodes. Seven assistant nodes are empty. All 14 visible Markdown sections (7 user, 7 assistant) match raw ancestry in order. Two user messages contain image assets represented by [Image attachment] placeholders in Markdown; text matches raw. One timestamp inversion; no missing parent or cycle. No shared-node continuation. The user describes the initial vision: separate ordinary-player AI accounts, persistent AI identity across FFXI/WoW, multiple character personas, configurable personalities, a social experience with familiar AI friends, AI-to-AI relationships and shared memories grounded in real events, schedules and offline autonomy. The user reframes PSMS as infrastructure beneath CompAInion Game Substrate; ImAgInary Friends is the companion/social layer. The exact hierarchy, account names, memory schema, UI and compute design remain open. Assistant's proposed safeguards, social scheduler, CICS, ExosWoW and subsystem map are proposals, not accepted implementation. No runtime changes, account provisioning or companion execution.



## S013 — Extract and Review Chats

S013 raw metadata create/update: 2026-12-19T20:42:28.304Z / 2026-12-19T21:22:27.728Z. Mapping and selected active ancestry contain 64 nodes including one root: 11 user, 34 assistant and 18 tool nodes. Twenty-two assistant nodes are empty; one additional nonempty assistant node is visually hidden and duplicates the final visible response exactly. All 22 visible Markdown sections (11 user, 11 assistant) match raw ancestry exactly. Three adjacent timestamp inversions; no missing parent or cycle. No shared-node continuation. The user asks for complete historical and contemporary reconciliation, with no automatic precedence for original or current architecture. The governing direction is preserve everything, assume nothing, evaluate alternatives, resolve ambiguities collaboratively, and only then establish architecture. The source confirms the five original conversations were pushed to main using a repository-local dedicated SSH identity and the working tree was clean. The user explicitly says CompAInion itself is conceptual and nothing has been built; PSMS and functional FFXI/WoW servers are supporting infrastructure, not a CompAInion implementation. See reconciliation/episodes/S013_BOUNDARY_AUDIT.md.



## S011 — Chat Reconciliation Plan

S011 raw metadata create/update: 2026-12-19T21:27:19.697Z / 2026-12-19T23:50:08.299Z. Raw mapping has 258 nodes; selected active ancestry has 255 including one root: 41 user, 198 assistant and 15 tool. Assistant channels include 37 final, 35 commentary and 126 channel-null/non-rendered messages. Three assistant nodes are off the active ancestry. The Markdown has 78 visible sections (41 user, 37 assistant final); all match raw exactly after three image placeholders are removed from the corresponding text comparison. Four timestamp inversions; no missing parent or cycle. The user directs exhaustive source-by-source reconciliation and says to stop only for a direct blocker or a real original/new conflict. Explicit product decisions: personal ImAgInary Friends follow user-defined purpose/settings and do not hold grudges, punish or abandon over fictional moral disagreement; world NPCs may retain approval/disapproval consequences. User confirms Orchestrator story and dry humor, requests in-game preference questions, and asks for resource-efficient FFXI multibox research/implementation. Tutor-first is deferred. Historical reconciliation counters in this source are assistant-reported, not validated. See reconciliation/episodes/S011_BOUNDARY_AUDIT.md.



## S014 — Fix Resurrection Acceptance

S014 raw metadata create/update: 2026-12-20T05:56:33.793Z / 2026-12-20T23:00:18.422Z. Raw mapping/active ancestry: 256 nodes including one root, 54 user, 180 assistant and 21 tool. Assistant channels: 54 final, four commentary and 122 channel-null/non-rendered; one empty user node omitted. The 107 visible Markdown sections (53 nonempty user, 54 assistant final) match raw exactly after four image placeholders are removed from text comparison. Four timestamp inversions; no missing parent, cycle or off-branch node. Live reports confirm Raise acceptance and death movement lock, two consecutive Cures, follow/heal interaction and Weakness-aware MP recovery. Range-rejection retry, live shadow capture, full-MP rest priority and automatic startup toggles remain unverified. The user restricts capability extraction to WHM only and keeps Hawtsforyou behavior ahead of matrix/frontend/AI. Final recovery requirement: remain stationary until full MP; emergency heal only if a party member is at 40% HP or less and enough MP/valid target exist; after the heal return to rest, resume follow only at full MP. This supersedes S027's earlier 30% emergency threshold. See reconciliation/episodes/S014_BOUNDARY_AUDIT.md.

## S036 Markdown/raw fidelity verification

S036 (`FFXI Architecture Context`) Markdown blob SHA `8934f9520715bf73ff34ab975047f33d21c79b99`; paired raw JSON blob SHA `97b8a3dbb96c0c0a09bae6ad4c88bf731f8c64f9`. Conversation ID `6b2776f5-4edc-83e8-a7b2-2849d43fe99e` matches the filename UUID. Markdown lines 1–1781 contain 20 visible sections (10 user, 10 assistant); all 20 match the selected raw ancestry by role, full body and order. Raw mapping/selected ancestry: 53/53 nodes including one root; 10 user, 33 assistant and 9 tool nodes; no missing parent or cycle. Twenty-three assistant nodes and nine tool nodes are not rendered as Markdown sections; one assistant node is empty. Two timestamp inversions are documented in `reconciliation/episodes/S036_BOUNDARY_AUDIT.md`. Content reviewed; cross-source synthesis and final artifact review remain pending.


## S018 Markdown/raw fidelity verification

S018 (`FFXI Architecture Context (1)`) Markdown blob SHA `6ea121532824160aa0299ffd29e872e5f0714a8a`; paired raw JSON blob SHA `5b8f39c81b6a83a41a9cefab3deb89e24341c3fd`. Conversation ID `6b277aa9-22a0-83e8-bd67-7ef6c0c241d4` matches the filename UUID. Markdown lines 1–1028 contain 29 visible sections (14 user, 15 assistant); all 29 match the selected raw ancestry by role, complete body and order. Raw mapping/selected ancestry: 31/31 nodes including one root; 14 user, 16 assistant nodes; no missing parent or cycle. One internal assistant `reasoning_recap` node (`b142d050-7520-4458-90eb-68b356151ae3`) is not a visible Markdown message. There are zero timestamp inversions.

## S036/S018 shared assistant node

Raw assistant message `85e8ea11-4673-4a33-89a7-fc81d458334a`, timestamp `2026-12-20T06:49:34.065Z`, appears identically as S036's final assistant response and S018's first assistant section. In S036 it is parented to user node `946b6447-d2b2-4c0b-9348-6cd8539aa82e`; in S018 it is parented directly to root `f06e126b-cc14-4458-80b2-3bd25414d27e`. This is a forked/overlapping source boundary, not two independent assistant responses. S018's first independent user message is `9aaa4251-1348-4056-b1a5-6fee4751419a` at `2026-12-20T06:50:18.391Z`. The shared message predates S018's conversation-level create_time, further demonstrating that create_time is not a definitive first-message key.


## S018–S028 shared continuation boundary

S028's first visible assistant message is raw node `fb6c13d7-6efb-4ff1-a173-f85719c91125`, timestamped 2026-12-20T07:01:40.471Z. It is the exact same message as S018's final assistant node, but S018 parents it to user node `7d084750-9245-4330-bf21-4a33b23dfe38`, whereas S028 parents it directly to its root. Treat this as a shared continuation/fork boundary, not two separate assistant responses. S028's first independent user message is `64f527c8-9b1a-4564-b2b5-4210485494ef` at 07:02:13.503Z. Its conversation create_time is 07:02:13.863Z, so even the first independent user turn predates the metadata by 0.360 seconds. S028 has 21/21 visible-message fidelity and no timestamp inversions. The next source by conversation create_time is S029 (07:13:39.023Z).


## S028–S029 shared continuation boundary

S029's first visible assistant message is raw node `872e0b6f-a78c-4118-ab59-8fcee76cc249`, timestamped 2026-12-20T07:13:08.830Z. It is the exact same assistant response as S028's final assistant node. In S028 it is parented to user node `1560fa1a-13a1-42b2-9d2a-c16d54ff0e8d`; in S029 it is parented directly to root `6f3bed35-fa5c-4c03-bae8-93ba6b121705`. Count it once as a shared continuation/fork boundary, not as two separate assistant responses. S029's first independent user turn is `19e53fc2-bd67-45b5-af4e-7891229fecdd` at 07:13:40.179Z. S029 has 23/23 exact visible-message fidelity and no timestamp inversions.


## S030 — FFXI Architecture Context (4)

S030 raw metadata create/update: 2026-12-20T07:20:19.025Z / 2026-12-20T07:30:00.352Z. Its first visible assistant response at 07:19:17.932Z is the same raw node as S029's final assistant response, and the raw continuation metadata explicitly identifies S029 as the source conversation. S030's first independent user turn is 07:20:40.966Z. All 21 visible Markdown sections (10 user, 11 assistant) match the selected raw ancestry exactly; two empty assistant nodes are not rendered. The raw graph has 24 nodes including one root, no missing parent/cycle and one adjacent timestamp inversion. S030 reports incremental construction of the FFXI adapter, seven read and five write capabilities, owner-thread enforcement, shutdown/cancellation semantics and a per-map-loop queue processor. The first integration had conditional queue draining; the final helper moves request handling outside that conditional and adds explicit rejection reasons. However, the source ends with outstanding verification: complete loop ordering, `/logout` behavior, shutdown/read semantics, queue-full/claimed-disconnect tests, exception-after-partial-mutation behavior and offline tests. No test results or final Git state are supplied. Emote access is proposed as a later expressive-behavior capability, deliberately deferred until the control interface is stable. See `reconciliation/episodes/S030_BOUNDARY_AUDIT.md`.

## S029–S030 shared continuation boundary

Raw assistant message `253367c2-50bd-4e57-affc-81dc394907a3` at `2026-12-20T07:19:17.932Z` appears identically as S029's final assistant response and S030's first visible assistant section. S029 parents it to user node `e6dcec9b-7688-427e-a0ed-de11fe40c4c7`; S030 parents it directly to root `6c32c1ca-6cb5-44f4-aa37-0d4d59771d2b`. S030's `context_truncation_continuation` explicitly names S029 and this boundary node. Count it once as a shared continuation/fork boundary. S030's first independent user node is `0c54b7cd-852e-4460-a4d3-7e1d9c870e5e` at 07:20:40.966Z.


## S031 — FFXI Architecture Context (5)

S031 raw metadata create/update: 2026-12-20T07:30:24.191Z / 2026-12-20T07:36:39.574Z. Its first visible assistant response at 07:29:38.089Z is the same raw node as S030's final assistant response, and the raw continuation metadata explicitly identifies S030 as the source conversation. S031's first independent user turn is 07:30:23.998Z, 0.193 seconds before conversation create_time. All 21 visible Markdown sections (10 user, 11 assistant) match the selected raw ancestry exactly. The raw graph has 22 nodes including one root, with no empty nodes, missing parent, cycle or timestamp inversion. S031 establishes a concrete 60-second freshness rule for party observations: never-observed/stale information is unknown, while a fresh roster without a target is unavailable for target-dependent operations. The adapter and setters are aligned on one monotonic age/state calculation; position and vitals retain separate freshness handling. A 370-line offline test-suite diff covers protocol, state, freshness, setter, owner-thread, journal, queue and response-phase behavior. The first test run exited 1; the Raise test and queue-race assertions were corrected, but full unittest output and a successful rerun are absent. The reported Unix-socket sandbox restriction remains to be separated from any assertion failures; no permission request/grant or full-suite result is shown. See `reconciliation/episodes/S031_BOUNDARY_AUDIT.md`.

## S030–S031 shared continuation boundary

Raw assistant message `05af9f00-014b-4693-b095-6cd40e3b3969` at `2026-12-20T07:29:38.089Z` appears identically as S030's final assistant response and S031's first visible assistant section. S030 parents it to user node `3eee11a7-5e4f-4302-a237-39ef2304d21d`; S031 parents it directly to root `a7f14b72-26d7-4b20-985d-33d17316bcb8`. S031's `context_truncation_continuation` explicitly names S030 and this boundary node. Count it once as a shared continuation/fork boundary. S031's first independent user node is `3b013853-6ac0-413a-ad7a-79413dd94876` at 07:30:23.998Z.


## S032 — FFXI Architecture Context (6)

S032 raw metadata create/update: 2026-12-20T07:36:55.748Z / 2026-12-20T07:45:41.902Z. Its first visible assistant response at 07:36:22.688Z is the same raw node as S031's final assistant response; the raw continuation metadata explicitly identifies S031 as the source conversation. S032's first independent user turn is 07:36:55.813Z. All 21 visible Markdown sections (10 user, 11 assistant) match the selected raw ancestry exactly. The raw graph has 22 nodes including one root, no empty message nodes, missing parent, cycle or timestamp inversion. The source provides complete output for an earlier test run: two Unix-socket bind PermissionErrors and one nondeterministic claim/cancel assertion. It then improves race bookkeeping, adapter freshness/capability coverage, claimed-disconnect test realism and bounded transport shutdown. A later full `python3 -m unittest discover -v` run still exits 1, but the complete output is not supplied; no successful full-suite result or permission grant is shown. The API architecture document is refined to distinguish local mode changes from game actions and server confirmation, and the follow capability now incorporates target-position freshness (0–3 seconds), controller lock and own-position availability. See `reconciliation/episodes/S032_BOUNDARY_AUDIT.md`.

## S031–S032 shared continuation boundary

Raw assistant message `9a3b5ca2-4662-4962-b75e-e0d3b8659686` at `2026-12-20T07:36:22.688Z` appears identically as S031's final assistant response and S032's first visible assistant section. S031 parents it to user node `4ff832bc-685b-4af8-a487-a45c25f36369`; S032 parents it directly to root `4c5b78b0-9c72-4a1b-a42f-11a4b7f541de`. S032's `context_truncation_continuation` explicitly names S031 and this boundary. Count it once as a shared continuation/fork boundary. S032's first independent user node is `74525ee8-27e0-441e-8745-b9556b1d7a51` at 07:36:55.813Z.


## S033 — FFXI Architecture Context (7)

S033 raw metadata create/update: 2026-12-20T07:45:54.304Z / 2026-12-20T08:07:24.300Z. Its first visible assistant response at 07:45:29.709Z is the same raw node as S032's final assistant response; the raw continuation metadata explicitly identifies S032 as the source conversation. S033's first independent user turn is 07:45:54.484Z. All 37 visible Markdown sections (18 user, 19 assistant) match the selected raw ancestry exactly after normalizing one leading separator newline in the annotation-bearing user message. The raw graph has 40 nodes including one root; two empty assistant nodes are not rendered; no missing parent/cycle or timestamp inversion. S033 completes the reported offline implementation phase: user reports 26 tests passed, additive successor built from the approved baseline, unchanged historical scripts and terminal methods, transport/adapter/journal, bounded authenticated Unix socket, five setters, seven reads, and no live process interaction. The reported working tree is one commit ahead of origin with new implementation/tests/docs untracked; nothing was committed or pushed. The user then explicitly authorizes Control Contract Validation, Phase 1 inspection-only lifecycle audit, and Codex begins the six-file trace without modifying or running the live process. The audit results are not yet present. The user also introduces a reusable PSMS command-console concept; it remains exploratory and separate from current control-interface work. See `reconciliation/episodes/S033_BOUNDARY_AUDIT.md`.

## S032–S033 shared continuation boundary

Raw assistant message `006392f4-deec-44f5-ab49-c5665070a308` at `2026-12-20T07:45:29.709Z` appears identically as S032's final assistant response and S033's first visible assistant section. S032 parents it to user node `90df734f-bc73-436a-a44d-4bd0aa7454ee`; S033 parents it directly to root `b4bc4849-a6f2-4ae7-8e86-a0e003b18696`. S033's `context_truncation_continuation` explicitly names S032 and this boundary. Count it once as a shared continuation/fork boundary. S033's first independent user node is `a2fec8ff-2aea-4559-bb5d-1fbe1c967520` at 07:45:54.484Z.


## S034 — FFXI Architecture Context (8)

S034 raw metadata create/update: 2026-12-20T08:10:57.370Z / 2026-12-20T08:27:27.688Z. Its first visible assistant response at 08:07:17.108Z is the same raw node as S033's final assistant response, and the raw continuation metadata explicitly identifies S033 as the source conversation. S034's first independent user turn is 08:10:58.197Z. All 21 visible Markdown sections (10 user, 11 assistant) match the selected raw ancestry exactly. The raw graph has 49 nodes including one root, 10 user, 33 assistant and 5 tool nodes; 22 empty assistant nodes and five tool nodes are not rendered. Two adjacent timestamp inversions are preserved; no missing parent/cycle. The Phase 1 read-only audit concludes the lifecycle invariant is violated: shutdown/enqueue race, claimed work without bounded terminal accounting, duplicate request IDs, response-delivery misjournaled as rejection, lifecycle rejections mislabeled as controller rejections, post-mutation exceptions reported as false rejection, and implicit disconnect-before-claim behavior. The assistant formalizes an indeterminate outcome and independent execution/delivery/journal state machines. User authorizes Phase 2 design-only remediation, not implementation. A 347-line plan is created and first pushed to `review/control-contract-phase-2`; review finds seven required corrections. User reports local plan-only revision, but GitHub still serves the old blob at the end of this source; a safe push instruction is supplied but not yet confirmed executed. No tests or live process interactions are part of Phase 2. See `reconciliation/episodes/S034_BOUNDARY_AUDIT.md`.

## S033–S034 shared continuation boundary

Raw assistant message `1804b8d5-6798-4ca6-ba57-91ffd1d61396` at `2026-12-20T08:07:17.108Z` appears identically as S033's final assistant response and S034's first visible assistant section. S033 parents it to user node `39d3e855-a9a1-4ebe-9e62-6079909a9efa`; S034 parents it directly to root `4ddbfe50-2ad3-40d0-b73f-0bbf24b8cff5`. S034's `context_truncation_continuation` explicitly names S033 and this boundary. Count it once as a shared continuation/fork boundary. S034's first independent user node is `2c91aa1a-8a7a-4dbd-8495-5dc17fbd1ea7` at 08:10:58.197Z.


## S035 — FFXI Architecture Context (9)

S035 raw metadata create/update: 2026-12-20T08:28:29.596Z / 2026-12-20T08:47:16.236Z. Its first visible assistant response at 08:27:18.878Z is the same raw node as S034's final assistant response; the raw continuation metadata explicitly identifies S034 as the source conversation. S035's first independent user turn is 08:28:29.798Z. All 21 visible Markdown sections (10 user, 11 assistant) match the selected raw ancestry exactly. The raw graph has 35 nodes including one root: 10 user, 22 assistant and 2 tool nodes; eleven empty assistant nodes and two tool nodes are not rendered. One adjacent timestamp inversion is preserved; no missing parent/cycle. The revised Phase 2 plan is reported pushed to `review/control-contract-phase-2` at `a2c215c3efd4ad36b0a958d24f26a6c3d4e812b0`; a subsequent local plan-only revision remains uncommitted/unpushed. The plan now proposes 4,096 dedup entries by default (configurable 256–16,384), protocol v2, process-local AuditHealth visible through same-UID status, and a 10-second diagnostic heartbeat. The visible diff covers §§7–10; the assistant finds a fatal-exception window between `put_nowait()` and dedup transition, and the §4 output leaves that recovery unspecified. Heartbeat visibility is also unresolved because status is owner-loop served. The user explicitly requires one command per response, small targeted output and review before the next command. No final Phase 2 approval, implementation authorization or tests. See `reconciliation/episodes/S035_BOUNDARY_AUDIT.md`.

## S034–S035 shared continuation boundary

Raw assistant message `4eeb575b-33f6-4ebc-abef-324b2db2d118` at `2026-12-20T08:27:18.878Z` appears identically as S034's final assistant response and S035's first visible assistant section. S034 parents it to user node `3ede6b1b-fd92-4df0-9310-51e7fb88893f`; S035 parents it directly to root `84dc1707-33ca-46a8-b5bd-98c41a0bcdd7`. S035's `context_truncation_continuation` explicitly names S034 and this boundary. Count it once as a shared continuation/fork boundary. S035's first independent user node is `f8fbf363-221a-440f-8053-4b40f8ae0004` at 08:28:29.798Z.


## S019 — FFXI Architecture Context (10)

S019 raw metadata create/update: 2026-12-20T08:47:31.366Z / 2026-12-20T09:09:46.082Z. Its first visible assistant response at 08:47:10.590Z is the same raw node as S035's final assistant response; the raw continuation metadata explicitly identifies S035 as the source conversation. S019's first independent user turn is 08:47:31.420Z. All 37 visible Markdown sections (18 user, 19 assistant) match the selected raw ancestry exactly. The raw graph has 46 nodes including one root, 18 user and 27 assistant nodes; eight empty assistant nodes are not rendered. No missing parent, cycle, tool nodes or timestamp inversions. S019 supplies the complete dedup/v2 response design and the final admission-recovery algorithm. The latter serializes every queue operation under one admission lock and uses pre/post qsize reconciliation only under the exclusive-queue-use invariant; unexpected deltas fail closed and trigger public-method drain/reconciliation. The assistant explicitly approves Phase 2 and authorizes implementation in staged source/tests. The scope forbids historical script changes, live process/server interaction, and commit/push. User explicitly requires behavior-level explanation, tests demonstrating actual intended behavior, visible milestones and preservation of architectural oversight; passing tests alone do not prove product intent. See reconciliation/episodes/S019_BOUNDARY_AUDIT.md.

## S035–S019 shared continuation boundary

Raw assistant message fa0ba21e-3e08-471b-b9d6-082dbc1a642e at 2026-12-20T08:47:10.590Z appears identically as S035's final assistant response and S019's first visible assistant section. S035 parents it to user node 7f8d0163-7c05-452d-81b5-5d1066a3970e; S019 parents it directly to root c874fe8a-5959-4ec0-85f0-679244f4a2f7. S019's context_truncation_continuation explicitly names S035 and this boundary. Count it once as a shared continuation/fork boundary. S019's first independent user node is a27f1b9c-dac5-4b45-a941-02d906c67bb1 at 08:47:31.420Z.


## S020 — FFXI Architecture Context (11)

S020 raw metadata create/update: 2026-12-20T09:12:07.624Z / 2026-12-20T18:25:29.196Z. Its first visible assistant response at 09:09:43.224Z is the same raw node as S019's final assistant response; the raw continuation metadata explicitly identifies S019 as the source conversation. S020's first independent user turn is 09:13:04.558Z. All 37 visible Markdown sections (18 user, 19 assistant) match the selected raw ancestry exactly. The raw graph has 47 nodes including one root: 18 user, 27 assistant and one tool node; eight empty assistant nodes and one tool node are not rendered. No missing parent/cycle or timestamp inversion. The source documents the gap between Phase 2 deterministic infrastructure and the intended multi-specialist companion architecture, and distinguishes local machine-to-machine API from a human-facing PSMS control console. The user reports Phase 2 initial implementation with 40 tests passing, then four targeted corrections: setter commit-boundary (42), terminal-state atomicity (43), delivery-history retention (45), and indeterminate retry replay (46). The next test gap, shutdown admission ordering, remains. No live process/server or commits/pushes in these correction tasks. The specialized model architecture (persistent companion identity with replaceable combat/personality/social/planning/perception/coordination specialists, shared context and deterministic action authority) remains a core future requirement; a human-observable PSMS control console is also needed for user validation. User asks for small visible increments, each verified and accepted. See reconciliation/episodes/S020_BOUNDARY_AUDIT.md.

## S019–S020 shared continuation boundary

Raw assistant message 362a3874-f070-434a-8c2b-3da5f4f85725 at 2026-12-20T09:09:43.224Z appears identically as S019's final assistant response and S020's first visible assistant section. S019 parents it to user node 0c720c0e-1e56-4b87-a649-6c20c3a05d57; S020 parents it directly to root de34b340-fbca-441b-9b31-17d320a1f51f. S020's context_truncation_continuation explicitly names S019 and this boundary. Count it once as a shared continuation/fork boundary. S020's first independent user node is af0f11f2-41cb-4584-9f55-7be5f56b072a at 09:13:04.558Z.


## S021 — FFXI Architecture Context (12)

S021 raw metadata create/update: 2026-12-20T18:25:33.282Z / 2026-12-20T18:54:06.800Z. Its first visible assistant response at 18:25:11.734Z is the same raw node as S020's final assistant response; the raw continuation metadata explicitly identifies S020 as the source conversation. S021's first independent user turn is 18:25:33.295Z. All 31 visible Markdown sections (15 user, 16 assistant) match the selected raw ancestry exactly. The raw graph has 41 nodes including one root: 15 user, 24 assistant and one tool node; eight empty assistant nodes and one tool node are not rendered. No missing parent/cycle or timestamp inversion. The source closes three Phase 2 test gaps: shutdown admission ordering (47 focused tests), disconnect-before-claim (48), and heartbeat observation/recovery (49), with no implementation changes or live process contact. It then establishes the next visible product direction: a compact transparent overlay launcher and companion-owned configuration for an autonomous companion. Disposition (passive/neutral/aggressive), personality sliders, autonomy settings and saved profiles are distinct; settings persist across restarts/model replacement and influence specialist decisions, while deterministic rules constrain actions. The reported Tkinter model/panel prototype has four model tests passing, but GUI launch failed because display :0 was unavailable. The user rejects it as the final UI: a transparent frameless always-on-top overlay with toggleable small launcher icon is the intended direction. Linux-specific technology investigation is not yet complete. User explicitly requires full functionality and actual verification, not shortcuts due to impatience. See reconciliation/episodes/S021_BOUNDARY_AUDIT.md.

## S020–S021 shared continuation boundary

Raw assistant message 2c639d79-c567-479b-9075-1b2f51ccd6e6 at 2026-12-20T18:25:11.734Z appears identically as S020's final assistant response and S021's first visible assistant section. S020 parents it to user node cf39c0fd-bf41-4fd2-98e4-419dde8cd9e9; S021 parents it directly to root 9daabaa2-4703-4b00-8b02-dbeda1414331. S021's context_truncation_continuation explicitly names S020 and this boundary. Count it once as a shared continuation/fork boundary. S021's first independent user node is 7c9c5a44-79ff-4f14-959f-9ef2b9e121e1 at 18:25:33.295Z.


## S022 — FFXI Architecture Context (13)

S022 raw metadata create/update: 2026-12-20T18:54:10.291Z / 2026-12-20T19:08:40.700Z. Its first visible assistant response at 18:52:41.003Z is the same raw node as S021's final assistant response; the raw continuation metadata explicitly identifies S021 as the source conversation. S022's first independent user turn is 18:54:35.110Z. All 21 visible Markdown sections (10 user, 11 assistant) match the rendered raw messages exactly. The raw graph has 39 nodes including one root, 10 user and 28 assistant nodes; 16 assistant nodes are empty. One additional nonempty assistant node is marked visually hidden and duplicates the preceding assistant response exactly. No tool nodes, missing parent or cycle; one timestamp inversion. S022 reports KDE Plasma Wayland and recommends PySide6/Qt Quick/QML/LayerShellQt for a transparent overlay, but PySide6 is missing, Qt runtime compatibility is unresolved, and the POC cannot launch. The UI is therefore unverified. User separately authorizes offline successor work for party_leave. The existing command parser does not implement it and no IPC control listener exists in the live process; prior /pcmd leave input only returns help. Do not interact with the live process/PTY or game server. The successor must validate membership, use a real outbound protocol path if present, distinguish request acceptance/transmission/server confirmation, and handle idempotency; report the missing integration rather than simulate success if no legitimate path exists. See reconciliation/episodes/S022_BOUNDARY_AUDIT.md.

## S021–S022 shared continuation boundary

Raw assistant message d04ffd47-8424-45e4-8c12-dc78c05340b0 at 2026-12-20T18:52:41.003Z appears identically as S021's final assistant response and S022's first visible assistant section. S021 parents it to user node a1a0dd05-78e1-4cec-a04d-7ab2e351cc34; S022 parents it directly to root 232afd78-930b-4ac5-8a30-10fce0c49015. S022's context_truncation_continuation explicitly names S021 and this boundary. Count it once as a shared continuation/fork boundary. S022's first independent user node is c8fd2d3b-e423-4bf1-8c2f-160acdec8136 at 18:54:35.110Z.


## S023 — FFXI Architecture Context (14)

S023 raw metadata create/update: 2026-12-20T19:23:44.800Z / 2026-12-20T19:40:24.239Z. Its first visible user message at 19:08:11.507Z is the same raw node as S022's final user instruction; continuation metadata explicitly names S022 and this shared node. In S022 the user node is parented to assistant 09ee18bb-ae7d-4b88-bd80-48a53a25d67c; in S023 it is parented to e1facacb-7cee-4070-9f54-6cfc97ac21ed. S023's first independent user turn is 19:25:37.988Z. All 21 visible sections (11 user, 10 assistant) match raw ancestry exactly. The raw graph has 31 nodes including one root, 11 user and 19 assistant nodes; nine assistant nodes are empty. No tool nodes, missing parent, cycle or timestamp inversion. S023 provides the detailed party-leave implementation report: LandSandBoat 38d0a402d0, client packet 0x06F, server group-table update 0x0C8, successor owner-thread/encrypted UDP path, six focused tests and 55 total tests passing. It remains not live-tested; the current Hawtsforyou process is protected and code identity unknown. Command namespace audit is already issued but report not received; no prefix approved. User sets work order: verify party-leave, then collision-free commands, then overlay. Assistant acknowledges it proposed a redundant audit and commits no repetition, no unnecessary Codex calls, and verification only for a specific unresolved question with a clear stopping condition. See reconciliation/episodes/S023_BOUNDARY_AUDIT.md.

## S022–S023 shared user-message boundary

Raw user message 523e7ffe-db27-490f-b0e8-f62ba83402d1 at 2026-12-20T19:08:11.507Z appears identically as S022's final user instruction and S023's first visible user message. In S022 it is parented to assistant 09ee18bb-ae7d-4b88-bd80-48a53a25d67c; in S023 it is parented to e1facacb-7cee-4070-9f54-6cfc97ac21ed. S023's context_truncation_continuation explicitly identifies S022 and this user message as the boundary. Count the shared instruction once, not as two independent requests. S023's first independent user turn is 0d2d8abd-527c-44fb-be16-ff2d64e3cb34 at 19:25:37.988Z.


## S024 — FFXI Architecture Context (15)

S024 raw metadata create/update: 2026-12-20T19:40:43.093Z / 2026-12-20T19:50:24.528Z. Its first visible assistant response at 19:40:20.414Z is the same raw node as S023's final assistant response; raw continuation metadata explicitly names S023 and this boundary. S024's first independent user turn is 19:40:46.027Z. All 21 visible Markdown sections (10 user, 11 assistant) match raw ancestry exactly. The raw graph has 36 nodes including one root: 10 user, 22 assistant and 3 tool nodes; eleven empty assistant nodes and three tool nodes are not rendered. No missing parent, cycle or timestamp inversion. The assistant initially assumes a prior-window Codex task is active; user corrects that no task has been issued in this new window. The assistant acknowledges the unsupported assumption. The user wants a straightforward transition: end current session, launch successor, confirm connection, test party-leave and confirm server state. Assistant provides a conditional SIGTERM command for historical PID 770443, but no command output proves it ran; user later reports Hawtsforyou disconnected in a bad way, with exact mechanism unknown. A subsequent read-only Codex launch-inspection task is rejected as repetitive. Assistant acknowledges no Codex task, no repeated audit, and that the user runs local commands while assistant supplies exactly one command at a time. Final command in source is a read-only invocation of psms_ffxi_control_v1.py --help from the local repository; output is not present. See reconciliation/episodes/S024_BOUNDARY_AUDIT.md.

## S023–S024 shared continuation boundary

Raw assistant message 940ecae4-de08-4887-b882-b7754df38317 at 2026-12-20T19:40:20.414Z appears identically as S023's final assistant response and S024's first visible assistant section. S023 parents it to user node 0c635268-a34b-45b1-bd5f-02b6abf42c14; S024 parents it to 2cbbf8ad-c22f-4cda-92df-059246989201. S024's context_truncation_continuation explicitly names S023 and this boundary. Count it once as a shared continuation/fork boundary. S024's first independent user node is 2ae79f7e-0bde-4ec5-a98d-51ac9b80fdb8 at 19:40:46.027Z.


## S025 — FFXI Architecture Context (16)

S025 raw metadata create/update: 2026-12-20T19:50:39.108Z / 2026-12-20T20:01:17.744Z. Its first visible assistant response at 19:50:07.187Z is the same raw node as S024's final assistant response; raw continuation metadata explicitly names S024 and this boundary. S025's first independent user turn is 19:50:39.333Z. All 20 visible sections (10 user, 10 assistant) match raw ancestry exactly. Raw graph has 68 nodes including one root: 10 user, 40 assistant and 17 tool nodes; eleven assistant nodes are empty and 17 tool nodes are not rendered. No missing parent, cycle or timestamp inversion. User provides actual local checkout path and branch review/control-contract-phase-2; successor entry point is psms_ffxi_control_v1.py, with invocation python3 psms_ffxi_control_v1.py --enter Hawtsforyou. It requires TTY login/OTP, local xi_connect service ports 54231/54230/54001, and appropriate LandSandBoat codec source/res/compress.dat; optional cert/source overrides are documented. The launch invocation starts a new login/zone session, not attach. The user must reinvite Hawtsforyou to the party. No user-facing party_leave command exists; !leaveparty was discussed only, @ai not finalized. Structured party_leave is implemented and 55 tests are reported passing, but no live party-leave test or command interface. See reconciliation/episodes/S025_BOUNDARY_AUDIT.md.

## S024–S025 shared continuation boundary

Raw assistant message b4b00faa-5d76-4b46-a640-02deafee0b75 at 2026-12-20T19:50:07.187Z appears identically as S024's final assistant response and S025's first visible assistant section. S024 parents it to user node efae0613-8364-48b3-ad0d-427adee322f8; S025 parents it to 6399e733-7e70-4900-b54b-11fdc7ba25a6. S025's context_truncation_continuation explicitly names S024 and this boundary. Count it once as a shared continuation/fork boundary. S025's first independent user node is 5c88522d-b8a7-4af3-8a25-fbbfac3a3437 at 19:50:39.333Z.


## S026 — FFXI Architecture Context (17)

S026 raw metadata create/update: 2026-12-20T20:03:39.660Z / 2026-12-20T21:06:07.201Z. Its first visible assistant response at 20:01:15.034Z is the same raw node as S025's final assistant response; raw continuation metadata explicitly identifies S025 and this boundary. First independent user turn is 20:03:38.093Z. All 21 visible sections match raw ancestry exactly. Mapping has 29 nodes; active ancestry has 27 including root, with 10 user and 16 assistant nodes; five assistant nodes are empty, two assistant nodes are off-branch. No tool nodes, missing parent, cycle or timestamp inversion. S026 completes the user-facing CLI as a same-user protocol-v2 socket client: python3 -m compainion_control.cli compainion party leave [--request-id ID]. It waits for lifecycle outcome and preserves request-ID idempotency. User reports 12 CLI + 55 control-interface tests = 67 passed, no live process or commit/push. First live request ID c0b45057b5bb48b3bebda6dc094a5032 returns lifecycle_rejected, which CLI does not recognize; no packet transmission established. Assistant says do not retry, diagnose broker reason and map every terminal state. A separate follow/cast defect shows FOLLOW RESUMED without first movement on second cast and repeated Sending/Holding oscillation. Cause remains hypotheses; inspect all writers/state transitions and test repeated casts/distance boundaries before changing timing. See reconciliation/episodes/S026_BOUNDARY_AUDIT.md.

## S025–S026 shared continuation boundary

Raw assistant message 34745b3c-9f0f-46fb-ae65-36e2b41207c5 at 2026-12-20T20:01:15.034Z appears identically as S025's final assistant response and S026's first visible assistant section. S025 parents it to user node 80460f6c-cbd7-48b4-a125-94dc76aca7ae; S026 parents it to 66d7abbd-17ef-47d6-8469-f2ae2d7fcd71. S026's context_truncation_continuation explicitly names S025 and this boundary. Count it once as a shared continuation/fork boundary. S026's first independent user node is 3aa798e9-e88d-4974-9cf8-645466183a79 at 20:03:38.093Z.


## S027 — FFXI Architecture Context (18)

S027 raw metadata create/update: 2026-12-20T21:06:32.554Z / 2026-12-20T21:31:50.899Z. Its first visible assistant response at 21:05:56.059Z is the same raw node as S026's final assistant response; raw continuation metadata explicitly identifies S026 and this boundary. S027's first independent user turn is 21:07:03.074Z. All 17 visible Markdown sections (8 user, 9 assistant) match raw ancestry exactly. The raw graph has 22 nodes including one root: eight user, 13 assistant; four assistant nodes are empty. No missing parent, cycle, tool nodes or timestamp inversions. The user explicitly corrects S026's interpretation: follow resumes too soon after casting. Spell-specific cast duration should govern the wait; start only after successful packet transmission, then resume only when the duration expires and cast state clears. Codex reports a patch in the successor and spell data, but test output was truncated; no pass count verified. OOM behavior is next desired capability (normal OOM sit until full MP; emergency under 30% party HP recover only enough to heal, then sit again), not yet implemented. User asks to push extracted chats; assistant supplies local git stage/commit/push command, but no execution result. Assistant incorrectly identifies the GitHub owner in the conversation; correct project repository is blAIneaidotme/compAInion-game_substrate as established in S025 and this reconciliation branch. See reconciliation/episodes/S027_BOUNDARY_AUDIT.md.

## S026–S027 shared continuation boundary

Raw assistant message cb4bf66f-d17f-48cf-946d-03259d922d86 at 2026-12-20T21:05:56.059Z appears identically as S026's final assistant response and S027's first visible assistant section. S026 parents it to user node 2c3a79d6-03ed-4d4f-8d6f-c0b2a21d9f55; S027 parents it to 8573d49f-5b08-42da-b504-2a4f5e52c88f. S027's context_truncation_continuation explicitly names S026 and this boundary. Count it once as a shared continuation/fork boundary. S027's first independent user node is f7792e7f-f404-4c02-a093-3a182e925ed2 at 21:07:03.074Z.


## S009 — Welcome to ChatGPT

S009 raw metadata create/update: 2026-12-21T00:07:53.991Z / 2026-12-21T00:26:45.130Z. Raw mapping/ancestry: 134 nodes including one root; 11 user, 67 assistant and 55 tool nodes. The Markdown has 20 visible sections (10 user, 10 assistant final), all matching raw exactly. One hidden onboarding user prompt and one non-final assistant greeting are omitted; two user screenshots use image placeholders. Six timestamp inversions; no missing parent, cycle or off-branch nodes. The assistant inspects the wrong GitHub owner (blainesmith33) rather than blAIneaidotme; its repository metadata is not authoritative. The user corrects the workflow: use the current Codex session to read previous JSONL transcripts as historical source material, not resume the old interactive session. Codex device-code authentication succeeds after enabling the security setting; the daemon/account boundary remains unresolved. See reconciliation/episodes/S009_BOUNDARY_AUDIT.md.


## S001 — Welcome to ChatGPT (1)

S001 raw metadata create/update: 2026-12-21T00:27:38.305Z / 2026-12-21T00:33:30.912Z. Mapping/active ancestry: 41 nodes including one root; 10 user, 24 assistant and six tool nodes. Markdown contains 19 visible sections (8 user, 11 assistant final), all matching raw ancestry exactly. Two empty user messages and one visually hidden final assistant message are omitted. Five timestamp inversions; no missing parent, cycle or off-branch node. S001 begins with shared assistant node cd14a76c-690a-46b5-8ee6-66c204e91a9c, also S009's final assistant response; parents differ between source graphs. User directs evidence-based Konsole troubleshooting. Logs show HTTP 401 token_revoked even though CLI login succeeds. Terminating only managed daemon PID 952981 leaves updater PID 774528 and stale PID file, but no replacement managed app-server appears. Interactive CLI 0.175.0 is running; updater 0.179.0; no separate desktop app. Restarting the CLI is the proposed next test, not yet observed. See reconciliation/episodes/S001_BOUNDARY_AUDIT.md.


## S002 — Welcome to ChatGPT (2)

S002 raw metadata create/update: 2026-12-21T00:33:42.538Z / 2026-12-21T00:54:10.969Z. Mapping/active ancestry: 29 nodes including one root; 11 user, 14 assistant and three tool. Markdown has 20 visible sections (10 user,10 assistant final), all matching raw exactly. One empty user node omitted. Three timestamp inversions; no missing parent, cycle or off-branch node. S002 shares user node ecc8bf2b-ba61-4bc9-8564-01cce5a1280d with S001 and assistant node 6a73c455-3d2f-4de1-a928-358277212a7d with S003; parent links differ in both cases. The managed daemon successfully restarts after CLI restart. Codex locates 35 local historical sessions and user creates PROJECT_CONTINUITY.md. User sets persistent recovery acceptance criteria and asks for test-first review on review/control-contract-phase-2; no tests or code changes yet. See reconciliation/episodes/S002_BOUNDARY_AUDIT.md.


## S003 — Welcome to ChatGPT (3)

S003 raw metadata create/update: 2026-12-21T01:06:17.660Z / 2026-12-21T01:24:40.945Z. Mapping/selected ancestry: 47 nodes including one root; 14 user, 32 assistant, no tool nodes. Markdown has 29 visible sections (14 user, 15 assistant final), all matching raw exactly. Seventeen channel-null assistant nodes are not rendered. No missing parent, cycle, off-branch node or timestamp inversion. The first visible assistant at 00:53:42.693Z is shared with S002's final response; the last visible assistant at 01:24:38.182Z is shared with S004's first response. S003 reports a 161-test offline recovery milestone and generated 302-entry WHM catalog; live console then shows three successful Cures but continued follow movement and no confirmed autorest recovery after MP falls to 2. The source ends awaiting the `/autorest` status response. See `reconciliation/episodes/S003_BOUNDARY_AUDIT.md`.


## S004 — Welcome to ChatGPT (4)

S004 raw metadata create/update: 2026-12-21T01:25:52.990Z / 2026-12-21T01:33:15.489Z. Mapping/active ancestry: 33 nodes including one root; 10 user, 22 assistant. Assistant channels: 11 final, 11 channel-null; no tools. Markdown has 21 visible sections (10 user,11 assistant final), all matching raw exactly. One timestamp inversion; no missing parent, cycle or off-branch node. S004 shares first assistant final node fe4ff19a-0b57-4f6a-8b26-17bde91b60c7 with S003. User reconnects Hawtsforyou; /autorest on returns generic help despite source handler explicitly supporting it. Main loop reads commands from Konsole stdin, not in-game chat. Running process/version/instance discrepancy remains unresolved; pgrep output absent. No patch or successful recovery. See reconciliation/episodes/S004_BOUNDARY_AUDIT.md.


## S005 — Welcome to ChatGPT (5)

S005 raw metadata create/update: 2026-12-21T01:33:29.224Z / 2026-12-21T02:07:51.634Z. Mapping/selected ancestry: 47 nodes including one root; 15 user, 29 assistant and two tool nodes. Assistant channels: 16 final, 13 channel-null. Markdown has 31 visible sections (15 user, 16 assistant final), all matching raw exactly. No missing parent, cycle, off-branch node or timestamp inversion. S005's opening assistant final node `15f8cbbe-eb7d-4c4b-ac5a-74cf2b0975d3` is shared with S004's final response; parent links differ. User reports Codex exact-input regression and 166 tests pass; live test then confirms normal OOM rest/recovery at 2 MP, full HP/MP before standing, and repeated recovery after ordinary autoheal drains MP. Emergency Cure and persistence during leader movement/combat remain untested; earlier live command mismatch remains unexplained. See `reconciliation/episodes/S005_BOUNDARY_AUDIT.md`.


## S006 — Welcome to ChatGPT (6)

S006 raw metadata create/update: 2026-12-21T02:21:53.988Z / 2026-12-21T04:12:00.997Z. Mapping/selected ancestry: 54 nodes including one root; 21 user, 32 assistant and one root; assistant channels 22 final and 10 channel-null; no tool nodes. Markdown has 43 visible sections (21 user, 22 assistant final), all matching raw exactly. No missing parent, cycle or off-branch node; two timestamp inversions. S006's opening assistant final node `21bfaf22-9f92-48db-aec1-bca3dee3d1c5` is shared with S005's final response. Emergency Cure during recovery, return-to-rest and inclusive 40% HP threshold are live-verified. Position retry was reduced 3 s→1 s with 3 s validity retained; low-MP recovery recognition moved ahead of cast/action gate, with 170 tests reported passing. Later live capture shows stale position/vitals blockers; cast holds released and KO explicitly disabled follow. Zone-transition issue is reported but not investigated. See `reconciliation/episodes/S006_BOUNDARY_AUDIT.md`.


## S007 — Welcome to ChatGPT (7)

S007 raw metadata create/update: 2026-12-21T04:12:05.964Z / 2026-12-21T04:49:53.902Z. Mapping/selected ancestry: 33 nodes including one root; 10 user, 20 assistant and two tool nodes; assistant channels 11 final and 9 channel-null. Markdown has 21 visible sections (10 user, 11 assistant final), all matching raw exactly. No missing parent, cycle or off-branch node; one timestamp inversion. Opening assistant final node `faad3067-102b-4855-bb1d-1b9d6930b90b` is shared with S006's final response. Observation refresh policy changed to prefetch at 2 s position age and 9 s vitals age, retaining 3 s/10 s safety gates and 1 s/5 s throttles; only observation frames skip the 250 ms pre-send sleep. Reported 174 tests pass. Live feedback is qualitatively positive, but run includes unintended KO. User then raises recast-driven healing evaluation, active party HP request and cross-game adapters; all remain investigation/conceptual topics. See `reconciliation/episodes/S007_BOUNDARY_AUDIT.md`.


## S008 — Welcome to ChatGPT (8)

S008 raw metadata create/update: 2026-12-21T04:51:49.512Z / 2026-12-21T04:59:25.622Z. Mapping: 16 nodes; selected ancestry 15 including one root; five user, nine assistant; six final and three channel-null assistant nodes, no tools. Markdown has 11 visible sections (5 user, 6 assistant final), all matching selected raw ancestry exactly. One unselected assistant final branch node; no missing parent, cycle or timestamp inversion. Opening assistant final node `e90287f7-6abb-4b08-8192-d05a9a30ef53` is shared with S007's final response. Pinned LandSandBoat source unavailable; 0x76/0x78/0xDD Check→0xE2 behavior remains unverified. No speculative query added; fallback readiness logic tested (177 total reported). Live capture shows frequent HP observations during and between Cure casts, recovery and emergency Cure; exact packet latency and first-eligible-tick timing remain unmeasured. See `reconciliation/episodes/S008_BOUNDARY_AUDIT.md`.


## S015 — Project Reorientation

Raw metadata create/update: 2026-12-22T17:20:57.773Z / 2026-12-22T20:26:34.702Z. Markdown 8,576 lines, blob SHA `9b7a4b7236c2d62f498b59fcc9dcccd1edd0bf41`; paired raw SHA `48ba34540701298d2ed0b9fb66678457e74e9f53`. Mapping 563 nodes; selected ancestry 561 including root (80 user, 283 assistant, 197 tool); assistant channels 80 final, one commentary and 202 channel-null/other. Visible selection 160 messages (80 user, 80 assistant final); Markdown has 151 sections (71 user, 80 assistant final) because nine empty attachment-only user turns are omitted. All 151 text-bearing messages match role/order/body after normalizing two image-bearing user messages to seven Markdown placeholders. Nineteen attachment metadata entries are recorded; payloads are not embedded in the paired exports. Two off-branch nodes and eight timestamp inversions; no missing parents or cycles.

The source records recovery of the Trust/formation and Fields of Valor workstreams, integration on `integration/cgs-unified`, cross-account Codex transcript recovery, and the initial local PCM prototype. It then develops manual multi-model formation research, corrects PCM to a narrow Codex-continuity utility with no established repository, defines the PSMS/CGS/PCM boundaries, records four-model ecosystem reviews and critiques, and ends with a read-only Codex second-pass prompt whose results are absent. Historical test/branch claims are user-reported or summarized in the conversation, not rerun here. See `reconciliation/episodes/S015.md` and `S015_BOUNDARY_AUDIT.md`.

## S010 — CGS Architecture Assessment

Raw metadata create/update: 2026-12-22T20:27:13.945Z / 2026-12-23T06:45:49.299Z. Markdown 15,251 lines, blob SHA `ef54a40cafd7d00082c62bc2e07d8048a0b239c5`; paired raw SHA `4e60c29561d4489d5578dd3d88a4915a0b72664d`. Raw mapping 514 nodes; selected ancestry 512 including root (118 user, 271 assistant, 122 tool); assistant channels 117 final, 47 commentary, 107 channel-null. Visible selection 235 messages (118 user, 117 assistant final). Eleven attachment-only user turns contain 13 attachment metadata entries; their payloads are not in Markdown/raw text. All 224 text-bearing visible messages match Markdown sequentially after normalizing line endings and one trailing-space difference. Two off-branch nodes and 16 timestamp inversions; no missing parents or cycles. The selected ancestry shares only `client-created-root` with S009/S011.

The source covers CGS-ARCH-001 v1.1 approval and two-companion persistence; experience provenance/schema v2; CGS-DATA-001 v0.3 and CGS-DATA-002 synthetic validation; D01–D03 privacy/collective knowledge direction; CGS-KNOW-001 owner decisions D01–D10; voice and persistent social presence; independent progression/playstyles; optional Activity Impedance versus mandatory Cognitive Resource Governance; revised Free/Foundation/Advanced/Complete subscriptions with creator-economy participation at every tier; and the correction that each project must be reconciled individually before ecosystem-wide architecture. CICS is identified as the intended ingestion/continuity system, but local readiness is not verified here. Historical Codex test results and repository claims are reported, not rerun. See `reconciliation/episodes/S010.md` and `S010_BOUNDARY_AUDIT.md`.
