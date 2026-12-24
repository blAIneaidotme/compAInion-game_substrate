# S031 exact episode boundary and raw fidelity audit

Status: **verified** for the complete Markdown export and selected raw ancestry.

## Source identity

- Markdown: `extracted_chats/blainesmith.33/FFXI Architecture Context (5)_6b27840f-5d58-83e8-9cb7-052a41ac55e6.md`
- Markdown blob SHA: `6beda77f741c950f3dda82ec7692437f063e8bb7`
- Paired raw JSON: `extracted_chats/blainesmith.33/FFXI Architecture Context (5)_6b27840f-5d58-83e8-9cb7-052a41ac55e6.raw.json`
- Raw JSON blob SHA: `20d9bfd9c52c31b1b428a04b0c7f126a594c3c2c`
- Conversation ID: `6b27840f-5d58-83e8-9cb7-052a41ac55e6` (matches filename UUID)
- Conversation create/update: `2026-12-20T07:30:24.191Z` / `2026-12-20T07:36:39.574Z`
- Markdown: 1,326 lines; reviewed through EOF.
- Raw mapping and selected ancestry: 22 nodes each, including one root; no missing parent or cycle.
- Selected ancestry contains 21 message nodes: 10 user and 11 assistant.
- The 21 visible Markdown sections (10 user, 11 assistant) match the corresponding raw messages by role, complete body and order: **21/21 exact matches**.
- No empty user/assistant message nodes.
- No adjacent timestamp inversions in the selected ancestry.
- First visible node is shared assistant message `05af9f00-014b-4693-b095-6cd40e3b3969` at `2026-12-20T07:29:38.089Z`; first independent user node is `3b013853-6ac0-413a-ad7a-79413dd94876` at `2026-12-20T07:30:23.998Z`. Last visible node is assistant `9a3b5ca2-4662-4962-b75e-e0d3b8659686` at `2026-12-20T07:36:22.688Z`.

## Episode opening anchors

| Episode | Markdown lines | Opening raw user message | Timestamp (UTC) | Scope |
|---|---:|---|---|---|
| E031-001 | 82–234 | `3b013853-6ac0-413a-ad7a-79413dd94876` | 2026-12-20T07:30:23.998Z | 60-second freshness policy and setter/capability semantics |
| E031-002 | 235–492 | `9e2ca527-b60f-49db-8210-2f42c6124fbf` | 2026-12-20T07:30:54.431Z | Adapter consistency and shutdown cancellation |
| E031-003 | 493–777 | `a0f5c9f8-5d43-4801-95fa-b484f14bc14d` | 2026-12-20T07:32:04.557Z | Observation age/state and diagnostics |
| E031-004 | 779–1250 | `6561a82c-868c-43db-8d0f-e4a48b49830a` | 2026-12-20T07:33:17.509Z | Offline test suite and review |
| E031-005 | 1252–1326 | `4ff832bc-685b-4af8-a487-a45c25f36369` | 2026-12-20T07:36:21.107Z | Initial failed test run and corrections |

## All visible message anchors

| # | Role | Raw message ID | Raw timestamp (UTC) |
|---:|---|---|---|
| 1 | Assistant (shared with S030) | `05af9f00-014b-4693-b095-6cd40e3b3969` | 2026-12-20T07:29:38.089Z |
| 2 | User | `3b013853-6ac0-413a-ad7a-79413dd94876` | 2026-12-20T07:30:23.998Z |
| 3 | Assistant | `b8e09351-5219-445c-af84-2aa5935094c1` | 2026-12-20T07:30:25.348Z |
| 4 | User | `9e2ca527-b60f-49db-8210-2f42c6124fbf` | 2026-12-20T07:30:54.431Z |
| 5 | Assistant | `41d1a770-8b79-4a7a-b37d-3a305903dbe2` | 2026-12-20T07:30:55.419Z |
| 6 | User | `0df03683-1640-4ca2-ada0-6990a023c189` | 2026-12-20T07:31:53.977Z |
| 7 | Assistant | `25383963-3169-4d90-8d81-c971f4091797` | 2026-12-20T07:31:55.217Z |
| 8 | User | `a0f5c9f8-5d43-4801-95fa-b484f14bc14d` | 2026-12-20T07:32:04.557Z |
| 9 | Assistant | `59310726-8e30-42b8-898d-467f3f18918c` | 2026-12-20T07:32:05.535Z |
| 10 | User | `c1561bec-027d-4a82-9024-fe2b3edef40f` | 2026-12-20T07:32:22.988Z |
| 11 | Assistant | `56b06698-d7e5-43c7-832e-f82e6a9528b8` | 2026-12-20T07:32:24.733Z |
| 12 | User | `59d2a653-f94c-4bce-8b4b-31c956aa1042` | 2026-12-20T07:32:46.319Z |
| 13 | Assistant | `854a0452-4bf0-4fd5-949c-ae9635fd752f` | 2026-12-20T07:32:47.521Z |
| 14 | User | `b32c072d-3740-4e9f-86ec-3526ae0a8155` | 2026-12-20T07:33:08.611Z |
| 15 | Assistant | `5cdbc766-0375-4c7d-a158-09f9e8b4badc` | 2026-12-20T07:33:09.856Z |
| 16 | User | `6561a82c-868c-43db-8d0f-e4a48b49830a` | 2026-12-20T07:33:17.509Z |
| 17 | Assistant | `aaa2877c-0b29-4b63-9e47-6da54b7f734b` | 2026-12-20T07:33:18.787Z |
| 18 | User | `baf00a8d-7065-4f32-b285-ab44d97dc3f4` | 2026-12-20T07:35:27.205Z |
| 19 | Assistant | `f638a60b-5ffe-495b-8980-1269a356628e` | 2026-12-20T07:35:28.417Z |
| 20 | User | `4ff832bc-685b-4af8-a487-a45c25f36369` | 2026-12-20T07:36:21.107Z |
| 21 | Assistant | `9a3b5ca2-4662-4962-b75e-e0d3b8659686` | 2026-12-20T07:36:22.688Z |

## Markdown/raw fidelity

All 21 Markdown sections match the selected raw ancestry by role and complete body, in exact order. No empty message nodes are omitted from the visible transcript.

## Cross-source shared-node overlap with S030

Raw assistant message `05af9f00-014b-4693-b095-6cd40e3b3969`, timestamped `2026-12-20T07:29:38.089Z`, is the exact same response as S030's final assistant node. In S030 it is parented to user node `3eee11a7-5e4f-4302-a237-39ef2304d21d`; in S031 it is parented to root `a7f14b72-26d7-4b20-985d-33d17316bcb8`. S031's raw `context_truncation_continuation` explicitly names S030 as its source conversation and this message as the boundary. Count the shared assistant response once, not as two independent turns. S031's first independent user turn is `3b013853-6ac0-413a-ad7a-79413dd94876` at 07:30:23.998Z.

## Timestamp qualifications

Conversation create_time is 2026-12-20T07:30:24.191Z; the first independent user message precedes it by about 0.193 seconds. The shared assistant continuation predates conversation create_time by about 46 seconds. There are no adjacent timestamp inversions in the selected ancestry.
