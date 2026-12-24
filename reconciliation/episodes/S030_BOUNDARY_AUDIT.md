# S030 exact episode boundary and raw fidelity audit

Status: **verified** for the complete Markdown export and selected raw ancestry.

## Source identity

- Markdown: `extracted_chats/blainesmith.33/FFXI Architecture Context (4)_6b2781b2-2790-83e8-88d7-dbb7b13a8e6b.md`
- Markdown blob SHA: `193d13660b20b9a8310deba2eb03262c937e66e4`
- Paired raw JSON: `extracted_chats/blainesmith.33/FFXI Architecture Context (4)_6b2781b2-2790-83e8-88d7-dbb7b13a8e6b.raw.json`
- Raw JSON blob SHA: `f690181b28caf4c25aec81131a40968c6cc9f61f`
- Conversation ID: `6b2781b2-2790-83e8-88d7-dbb7b13a8e6b` (matches filename UUID)
- Conversation create/update: `2026-12-20T07:20:19.025Z` / `2026-12-20T07:30:00.352Z`
- Markdown: 1,494 lines; reviewed through EOF.
- Raw mapping and selected ancestry: 24 nodes each, including one root; no missing parent or cycle.
- Selected ancestry contains 23 message nodes: 10 user and 13 assistant.
- The 21 visible Markdown sections (10 user, 11 assistant) match the corresponding raw messages by role, complete body and order: **21/21 exact matches**.
- Two empty assistant nodes are not rendered: `1ec03f21-f644-4521-8226-7c35f8fcc990` (2026-12-20T07:25:24.501Z) and `c78431c4-f6b0-4c90-9d18-c9c996e6a534` (2026-12-20T07:25:27.040Z).
- One adjacent timestamp inversion: empty assistant node `c78431c4-f6b0-4c90-9d18-c9c996e6a534` (07:25:27.040Z) is followed in ancestry by assistant node `7c33c068-71c0-4238-81a5-dad04ec01902` (07:25:19.235Z). Preserve parent ancestry order.
- First visible node is shared assistant message `253367c2-50bd-4e57-affc-81dc394907a3` at `2026-12-20T07:19:17.932Z`; first independent user node is `0c54b7cd-852e-4460-a4d3-7e1d9c870e5e` at `2026-12-20T07:20:40.966Z`. Last visible node is assistant `05af9f00-014b-4693-b095-6cd40e3b3969` at `2026-12-20T07:29:38.089Z`.

## Episode opening anchors

| Episode | Markdown lines | Opening raw user message | Timestamp (UTC) | Scope |
|---|---:|---|---|---|
| E030-001 | 49–158 | `0c54b7cd-852e-4460-a4d3-7e1d9c870e5e` | 2026-12-20T07:20:40.966Z | Emotes and expressive behavior |
| E030-002 | 160–408 | `a241d493-df78-4068-b66b-2c1f0684bfe3` | 2026-12-20T07:20:54.385Z | Initial FFXI adapter |
| E030-003 | 410–544 | `838f7d3c-5840-4288-be76-8ac28344b83a` | 2026-12-20T07:22:08.451Z | Owner thread and shutdown refinement |
| E030-004 | 545–938 | `a55b4916-4e72-4072-8671-691eba981ee8` | 2026-12-20T07:25:18.037Z | Queue lifecycle and first event-loop integration |
| E030-005 | 940–1038 | `eeb692cb-7461-4ab6-949b-e3d9b34dee04` | 2026-12-20T07:27:09.846Z | Request timeout clarification |
| E030-006 | 1047–1327 | `92eb14d5-2374-4205-b857-77f9f046eea9` | 2026-12-20T07:27:22.041Z | Capability schema and observation semantics |
| E030-007 | 1328–1494 | `3eee11a7-5e4f-4302-a237-39ef2304d21d` | 2026-12-20T07:29:37.018Z | Per-iteration queue processing helper |

## All visible message anchors

| # | Role | Raw message ID | Raw timestamp (UTC) |
|---:|---|---|---|
| 1 | Assistant (shared with S029) | `253367c2-50bd-4e57-affc-81dc394907a3` | 2026-12-20T07:19:17.932Z |
| 2 | User | `0c54b7cd-852e-4460-a4d3-7e1d9c870e5e` | 2026-12-20T07:20:40.966Z |
| 3 | Assistant | `583985aa-0733-4b3b-93bd-04c255350465` | 2026-12-20T07:20:42.182Z |
| 4 | User | `a241d493-df78-4068-b66b-2c1f0684bfe3` | 2026-12-20T07:20:54.385Z |
| 5 | Assistant | `4293cd14-b6e0-430d-868c-07fc2f257549` | 2026-12-20T07:20:55.242Z |
| 6 | User | `838f7d3c-5840-4288-be76-8ac28344b83a` | 2026-12-20T07:22:08.451Z |
| 7 | Assistant | `e64bb250-7b76-436d-82c8-276e514d07ea` | 2026-12-20T07:22:09.402Z |
| 8 | User | `d94f9724-e035-4be2-8f94-ac937650cf42` | 2026-12-20T07:22:56.805Z |
| 9 | Assistant | `479759e8-6d15-4f85-b9ea-a4660b3a04ae` | 2026-12-20T07:22:58.661Z |
| 10 | User | `a55b4916-4e72-4072-8671-691eba981ee8` | 2026-12-20T07:25:18.037Z |
| 11 | Assistant | `7c33c068-71c0-4238-81a5-dad04ec01902` | 2026-12-20T07:25:19.235Z |
| 12 | User | `eeb692cb-7461-4ab6-949b-e3d9b34dee04` | 2026-12-20T07:27:09.846Z |
| 13 | Assistant | `53c26ba7-84ca-4221-8584-f2ba059eeabf` | 2026-12-20T07:27:10.811Z |
| 14 | User | `92eb14d5-2374-4205-b857-77f9f046eea9` | 2026-12-20T07:27:22.041Z |
| 15 | Assistant | `ddf82769-6d95-4158-ad9b-9f175e2cef40` | 2026-12-20T07:27:23.195Z |
| 16 | User | `5090d07c-75f6-42de-90f9-cdc50930110e` | 2026-12-20T07:28:15.379Z |
| 17 | Assistant | `a20722cb-407a-48b2-8577-cb30f0fe248d` | 2026-12-20T07:28:16.453Z |
| 18 | User | `8d2b6e03-f72a-4652-b73f-6019fdca8752` | 2026-12-20T07:29:12.475Z |
| 19 | Assistant | `86901e28-5f51-47a5-96b7-34a0a1a4a1a8` | 2026-12-20T07:29:13.374Z |
| 20 | User | `3eee11a7-5e4f-4302-a237-39ef2304d21d` | 2026-12-20T07:29:37.018Z |
| 21 | Assistant | `05af9f00-014b-4693-b095-6cd40e3b3969` | 2026-12-20T07:29:38.089Z |

## Markdown/raw fidelity

All 21 Markdown sections match the selected raw ancestry by role and complete body, in exact order. The two empty assistant nodes listed above are present in the raw selected ancestry but not rendered in the Markdown; they are not missing visible turns.

## Cross-source shared-node overlap with S029

Raw assistant message `253367c2-50bd-4e57-affc-81dc394907a3`, timestamped `2026-12-20T07:19:17.932Z`, is the exact same response as S029's final assistant message. In S029 it is parented to user node `e6dcec9b-7688-427e-a0ed-de11fe40c4c7`; in S030 it is parented directly to root `6c32c1ca-6cb5-44f4-aa37-0d4d59771d2b`. S030's raw `context_truncation_continuation` explicitly names S029 as its source conversation and this message as the boundary. Count the shared assistant response once, not as two independent turns. S030's first independent user turn is `0c54b7cd-852e-4460-a4d3-7e1d9c870e5e` at 07:20:40.966Z.

## Timestamp qualifications

Conversation create_time is 2026-12-20T07:20:19.025Z; the first independent user message follows at 07:20:40.966Z. The shared assistant continuation predates conversation create_time by about 61 seconds. One adjacent timestamp inversion occurs among an empty assistant node and the next visible assistant node; parent ancestry, not timestamp sorting, governs order.
