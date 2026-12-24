# S020 exact episode boundary and raw fidelity audit

Status: **verified** for the complete Markdown export and selected raw ancestry.

## Source identity

- Markdown: `extracted_chats/blainesmith.33/FFXI Architecture Context (11)_6b279be6-f72c-83e8-b7a4-ad0a4fc8a19e.md`
- Markdown blob SHA: `9a43faf616955a2c7fe002947d119127c2aaa484`
- Paired raw JSON: `extracted_chats/blainesmith.33/FFXI Architecture Context (11)_6b279be6-f72c-83e8-b7a4-ad0a4fc8a19e.raw.json`
- Raw JSON blob SHA: `a7c87679253b11516d67c5063eabbeefb3676b38`
- Conversation ID: `6b279be6-f72c-83e8-b7a4-ad0a4fc8a19e` (matches filename UUID)
- Conversation create/update: `2026-12-20T09:12:07.624Z` / `2026-12-20T18:25:29.196Z`
- Markdown: 980 lines; reviewed through EOF.
- Raw mapping and selected ancestry: 47 nodes each, including one root; no missing parent or cycle.
- Raw ancestry contains 46 message nodes: 18 user, 27 assistant, one tool.
- Eight assistant nodes are empty/non-rendered; one tool node is not a visible Markdown message.
- The 37 visible Markdown sections (18 user, 19 assistant) match the corresponding raw visible messages by role, complete body and order: **37/37 exact matches**.
- No adjacent timestamp inversions in the selected ancestry.
- First visible node is shared assistant message `362a3874-f070-434a-8c2b-3da5f4f85725` at `2026-12-20T09:09:43.224Z`; first independent user node is `af0f11f2-41cb-4584-9f55-7be5f56b072a` at `2026-12-20T09:13:04.558Z`. Last visible node is assistant `2c639d79-c567-479b-9075-1b2f51ccd6e6` at `2026-12-20T18:25:11.734Z`.

## Episode opening anchors

| Episode | Markdown lines | Opening raw user message | Timestamp (UTC) | Scope |
|---|---:|---|---|---|
| E020-001 | 26–131 | `af0f11f2-41cb-4584-9f55-7be5f56b072a` | 2026-12-20T09:13:04.558Z | Multi-model architecture versus current deterministic foundation |
| E020-002 | 133–260 | `e47da303-2181-43ee-b295-6df29c3e2f27` | 2026-12-20T09:14:32.380Z | Actual API capabilities and human-facing console |
| E020-003 | 262–325 | `dd71022e-c92e-47d2-854e-549683299c34` | 2026-12-20T09:19:16.545Z | Headless FFXI and Hawtsforyou integration boundary |
| E020-004 | 327–370 | `6e1820ec-a49d-477b-bb88-2dae2c594bee` | 2026-12-20T09:25:02.982Z | Incremental, visible, accepted capability workflow |
| E020-005 | 372–454 | `77a894be-3c00-4ce9-8536-443fcf15f40a` | 2026-12-20T09:25:20.333Z | Phase 2 implementation report and independent review |
| E020-006 | 456–635 | `f8afe415-50a5-4e49-a9e9-ab0d603821f5` | 2026-12-20T09:31:35.905Z | Specialist model architecture and implementation audit |
| E020-007 | 637–720 | `4985df19-371c-4bd4-927b-28c413465a20` | 2026-12-20T09:32:32.557Z | Setter commit correction task |
| E020-008 | 722–795 | `0541ca85-179e-4247-884d-bc126add353d` | 2026-12-20T09:34:06.408Z | Setter fix and terminal-state atomicity task |
| E020-009 | 797–846 | `7203c7c3-6e8e-4647-8b37-0e74bf63287f` | 2026-12-20T18:20:16.762Z | Terminal-state atomicity fix and delivery-history task |
| E020-010 | 850–954 | `bfbd3509-0525-4fe0-99b5-9060e8657da7` | 2026-12-20T18:21:35.542Z | Delivery retention and indeterminate replay task |
| E020-011 | 958–980 | `cf39c0fd-bf41-4fd2-98e4-419dde8cd9e9` | 2026-12-20T18:25:10.750Z | Indeterminate replay test and next shutdown-ordering gap |

## All visible message anchors

| # | Role | Raw message ID | Raw timestamp (UTC) |
|---:|---|---|---|
| 1 | Assistant (shared with S019) | `362a3874-f070-434a-8c2b-3da5f4f85725` | 2026-12-20T09:09:43.224Z |
| 2 | User | `af0f11f2-41cb-4584-9f55-7be5f56b072a` | 2026-12-20T09:13:04.558Z |
| 3 | Assistant | `40c00e95-62b0-449d-b221-a9e66200716a` | 2026-12-20T09:13:05.722Z |
| 4 | User | `e47da303-2181-43ee-b295-6df29c3e2f27` | 2026-12-20T09:14:32.380Z |
| 5 | Assistant | `63a3b511-a58b-4fb6-8cb1-fe71358921f7` | 2026-12-20T09:14:33.210Z |
| 6 | User | `bec67dd8-f131-4e8d-8b86-e7726a482c84` | 2026-12-20T09:17:30.433Z |
| 7 | Assistant | `9e5252dd-849a-4fb7-90e9-0bc898ff8191` | 2026-12-20T09:17:31.489Z |
| 8 | User | `dd71022e-c92e-47d2-854e-549683299c34` | 2026-12-20T09:19:16.545Z |
| 9 | Assistant | `4fafbef7-6257-47c5-9fcf-e35e00747866` | 2026-12-20T09:19:17.442Z |
| 10 | User | `f22e7945-03f5-4ff1-9252-265954ae2528` | 2026-12-20T09:21:11.313Z |
| 11 | Assistant | `2bb3bc87-22ae-4cd9-b432-1548b85f7297` | 2026-12-20T09:21:12.217Z |
| 12 | User | `6e1820ec-a49d-477b-bb88-2dae2c594bee` | 2026-12-20T09:25:02.982Z |
| 13 | Assistant | `c339a967-0707-4e21-ab89-eccae13f7479` | 2026-12-20T09:25:06.624Z |
| 14 | User | `77a894be-3c00-4ce9-8536-443fcf15f40a` | 2026-12-20T09:25:20.333Z |
| 15 | Assistant | `2925f4cc-d833-4aac-a5cc-aa18b3343e0a` | 2026-12-20T09:25:24.776Z |
| 16 | User | `fe845390-1280-4d9c-975b-4effbccce2a2` | 2026-12-20T09:26:19.409Z |
| 17 | Assistant | `222e1c29-e09c-4825-8e8c-9558b9623b08` | 2026-12-20T09:26:21.797Z |
| 18 | User | `f8afe415-50a5-4e49-a9e9-ab0d603821f5` | 2026-12-20T09:31:35.905Z |
| 19 | Assistant | `7c59c750-dd5f-48a9-93ab-fd097e264e76` | 2026-12-20T09:31:36.859Z |
| 20 | User | `33a46fc9-4333-44ae-8818-04ba6261e452` | 2026-12-20T09:31:47.968Z |
| 21 | Assistant | `6ea78455-317a-4612-a2cd-8731fb2e333e` | 2026-12-20T09:31:50.285Z |
| 22 | User | `4985df19-371c-4bd4-927b-28c413465a20` | 2026-12-20T09:32:32.557Z |
| 23 | Assistant | `b91e3700-e4b3-4bb6-898b-1bc3a7377697` | 2026-12-20T09:32:37.522Z |
| 24 | User | `0541ca85-179e-4247-884d-bc126add353d` | 2026-12-20T09:34:06.408Z |
| 25 | Assistant | `ab02f90e-4289-46eb-b45f-0b109902ada0` | 2026-12-20T09:34:07.210Z |
| 26 | User | `89507900-a1d4-4a0a-bc38-fc405d79db64` | 2026-12-20T18:13:40.756Z |
| 27 | Assistant | `4fd80b64-a1df-482e-bf8a-a75c87df1427` | 2026-12-20T18:13:42.808Z |
| 28 | User | `7203c7c3-6e8e-4647-8b37-0e74bf63287f` | 2026-12-20T18:20:16.762Z |
| 29 | Assistant | `b644c3a4-d8e3-4285-8d99-2d978cf993f5` | 2026-12-20T18:20:18.244Z |
| 30 | User | `bfbd3509-0525-4fe0-99b5-9060e8657da7` | 2026-12-20T18:21:35.542Z |
| 31 | Assistant | `539dba45-3d78-41f1-9b9a-a7f2705d7a54` | 2026-12-20T18:21:36.660Z |
| 32 | User | `6194b568-ae04-4547-85cb-a14b074c2fd1` | 2026-12-20T18:22:30.357Z |
| 33 | Assistant | `7b0476cd-bdd1-44b0-9085-51a29ce7fe35` | 2026-12-20T18:22:31.338Z |
| 34 | User | `c04bd56f-6928-42ab-b15d-9c9ef43755bd` | 2026-12-20T18:23:48.750Z |
| 35 | Assistant | `e3145656-4635-472a-b973-6325f4f8a9bb` | 2026-12-20T18:23:50.431Z |
| 36 | User | `cf39c0fd-bf41-4fd2-98e4-419dde8cd9e9` | 2026-12-20T18:25:10.750Z |
| 37 | Assistant | `2c639d79-c567-479b-9075-1b2f51ccd6e6` | 2026-12-20T18:25:11.734Z |

## Markdown/raw fidelity

All 37 Markdown sections match the selected raw ancestry by role and complete body, in exact order. Eight empty assistant nodes and one tool node are present in raw ancestry but not rendered as visible Markdown sections.

## Cross-source shared-node overlap with S019

Raw assistant message `362a3874-f070-434a-8c2b-3da5f4f85725`, timestamped `2026-12-20T09:09:43.224Z`, is the exact same response as S019's final assistant node. In S019 it is parented to user node `0c720c0e-1e56-4b87-a649-6c20c3a05d57`; in S020 it is parented directly to root `de34b340-fbca-441b-9b31-17d320a1f51f`. S020's raw `context_truncation_continuation` explicitly names S019 and this boundary. Count the shared assistant response once, not as two independent turns. S020's first independent user turn is `af0f11f2-41cb-4584-9f55-7be5f56b072a` at 09:13:04.558Z.

## Timestamp qualifications

Conversation create_time is 2026-12-20T09:12:07.624Z; the first independent user message is 09:13:04.558Z. The shared assistant continuation predates conversation create_time by about 2 minutes 24 seconds. There are no adjacent timestamp inversions in the selected ancestry.
