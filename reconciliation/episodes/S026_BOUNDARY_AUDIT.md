# S026 exact episode boundary and raw fidelity audit

Status: **verified** for the complete Markdown export and selected raw ancestry.

## Source identity

- Markdown: `extracted_chats/blainesmith.33/FFXI Architecture Context (17)_6b28349a-f384-83e8-adec-e5b2a4ce78b3.md`
- Markdown blob SHA: `63900ec5891d675a7f45602ff70c72aa4d871f26`
- Paired raw JSON: `extracted_chats/blainesmith.33/FFXI Architecture Context (17)_6b28349a-f384-83e8-adec-e5b2a4ce78b3.raw.json`
- Raw JSON blob SHA: `78379e13fda5a179b01e41947b91b849c4b75eb3`
- Conversation ID: `6b28349a-f384-83e8-adec-e5b2a4ce78b3` (matches filename UUID)
- Conversation create/update: `2026-12-20T20:03:39.660Z` / `2026-12-20T21:06:07.201Z`
- Markdown: 654 lines; reviewed through EOF.
- Raw mapping: 29 nodes; selected active ancestry: 27 nodes including one root. No missing parent or cycle.
- Active ancestry role counts: 10 user and 16 assistant nodes.
- Five assistant nodes are empty/non-rendered.
- Two assistant nodes are outside the selected active ancestry and form alternate branch material:
  - `a5db2230-a3e4-4bfc-be7f-843cb4a2c87f` (assistant, channel absent), parent `3aa798e9-e88d-4974-9cf8-645466183a79`.
  - `a59aa846-6e44-44f0-8613-58d4afc8ceaa` (assistant final), parent `a5db2230-a3e4-4bfc-be7f-843cb4a2c87f`.
- The 21 visible Markdown sections (10 user, 11 assistant) match the selected raw visible messages by role, complete body and order: **21/21 exact matches**.
- No tool nodes, missing parents, cycles or adjacent timestamp inversions.
- First visible node is shared assistant message `34745b3c-9f0f-46fb-ae65-36e2b41207c5` at `2026-12-20T20:01:15.034Z`; first independent user node is `3aa798e9-e88d-4974-9cf8-645466183a79` at `2026-12-20T20:03:38.093Z`. Last visible node is assistant `cb4bf66f-d17f-48cf-946d-03259d922d86` at `2026-12-20T21:05:56.059Z`.

## Episode opening anchors

| Episode | Markdown lines | Opening raw user message | Timestamp (UTC) | Scope |
|---|---:|---|---|---|
| E026-001 | 10–64 | `3aa798e9-e88d-4974-9cf8-645466183a79` | 2026-12-20T20:03:38.093Z | Repeated party-leave evidence and launch context |
| E026-002 | 68–110 | `98c7bb0b-e1d9-413f-8373-2229c769e484` | 2026-12-20T20:25:40.650Z | Socket/client distinction |
| E026-003 | 114–130 | `98c7bb0b-e1d9-413f-8373-2229c769e484` | 2026-12-20T20:25:40.650Z | Missing user-facing client status |
| E026-004 | 132–190 | `968f8a99-d8ed-4dca-b443-0a34c5ab8ee4` | 2026-12-20T20:04:30.582Z | CLI task authorization |
| E026-005 | 194–262 | `87bfe7c2-2379-49a1-80a3-489354f9df1a` | 2026-12-20T20:05:50.065Z | Socket architecture and approved syntax |
| E026-006 | 263–349 | `853df1a4-3369-409d-8dc8-cc48da1c4a9d` | 2026-12-20T20:07:31.203Z | Complete Codex implementation prompt |
| E026-007 | 351–363 | `39d0f4a4-3038-49e9-8403-b11e5683b472` | 2026-12-20T20:24:50.509Z | Codex usage constraint |
| E026-008 | 365–430 | `39b1056d-c8ce-4ef1-8974-99c4fe30b8d4` | 2026-12-20T20:25:40.650Z | CLI implementation report |
| E026-009 | 432–462 | `39b1056d-c8ce-4ef1-8974-99c4fe30b8d4` | 2026-12-20T20:25:40.650Z | Live-test instructions |
| E026-010 | 464–502 | `2ac55fca-f1dc-4de6-baee-2a7fb0941d93` | 2026-12-20T21:00:12.369Z | lifecycle_rejected live result |
| E026-011 | 504–531 | `16467293-5dae-4b38-9ce3-93f6119a7bb0` | 2026-12-20T21:05:42.730Z | Follow resumption timing issue |
| E026-012 | 533–589 | `2c3a79d6-03ed-4d4f-8d6f-c0b2a21d9f55` | 2026-12-20T21:05:54.815Z | User-provided cast/follow log |
| E026-013 | 590–654 | `2c3a79d6-03ed-4d4f-8d6f-c0b2a21d9f55` | 2026-12-20T21:05:54.815Z | State-transition hypotheses and inspection request |

## All visible message anchors

| # | Role | Raw message ID | Raw timestamp (UTC) |
|---:|---|---|---|
| 1 | Assistant (shared with S025) | `34745b3c-9f0f-46fb-ae65-36e2b41207c5` | 2026-12-20T20:01:15.034Z |
| 2 | User | `3aa798e9-e88d-4974-9cf8-645466183a79` | 2026-12-20T20:03:38.093Z |
| 3 | Assistant | `3e13a2ce-e98d-41ff-ae62-39ca60df6dce` | 2026-12-20T20:03:46.513Z |
| 4 | User | `968f8a99-d8ed-4dca-b443-0a34c5ab8ee4` | 2026-12-20T20:04:30.582Z |
| 5 | Assistant | `a66a8fd3-0689-4a22-bc5b-eebb9fcdfee4` | 2026-12-20T20:04:31.624Z |
| 6 | User | `11da716a-4b2c-4ed5-bb37-4ec3adbc972c` | 2026-12-20T20:05:30.068Z |
| 7 | Assistant | `65286225-01a7-4521-b128-1d48e0fc6d98` | 2026-12-20T20:05:31.255Z |
| 8 | User | `87bfe7c2-2379-49a1-80a3-489354f9df1a` | 2026-12-20T20:05:50.065Z |
| 9 | Assistant | `eb9e4141-85e6-4761-a524-f9ff3b854347` | 2026-12-20T20:05:52.217Z |
| 10 | User | `853df1a4-3369-409d-8dc8-cc48da1c4a9d` | 2026-12-20T20:07:31.203Z |
| 11 | Assistant | `1e54a1d9-e21d-4391-a53c-62baabd9e137` | 2026-12-20T20:07:32.264Z |
| 12 | User | `39d0f4a4-3038-49e9-8403-b11e5683b472` | 2026-12-20T20:24:50.509Z |
| 13 | Assistant | `412921c0-4f65-4b63-8e94-a83271efc8fc` | 2026-12-20T20:24:51.673Z |
| 14 | User | `39b1056d-c8ce-4ef1-8974-99c4fe30b8d4` | 2026-12-20T20:25:40.650Z |
| 15 | Assistant | `7062d2fd-4d67-4a0a-a0a6-c9c281cc3a5a` | 2026-12-20T20:25:41.771Z |
| 16 | User | `2ac55fca-f1dc-4de6-baee-2a7fb0941d93` | 2026-12-20T21:00:12.369Z |
| 17 | Assistant | `cf606bf0-6789-4393-a97e-6f99a52e492e` | 2026-12-20T21:00:13.448Z |
| 18 | User | `16467293-5dae-4b38-9ce3-93f6119a7bb0` | 2026-12-20T21:05:42.730Z |
| 19 | Assistant | `1a39463c-195b-4984-8bc8-de8affb99603` | 2026-12-20T21:05:51.256Z |
| 20 | User | `2c3a79d6-03ed-4d4f-8d6f-c0b2a21d9f55` | 2026-12-20T21:05:54.815Z |
| 21 | Assistant | `cb4bf66f-d17f-48cf-946d-03259d922d86` | 2026-12-20T21:05:56.059Z |

## Markdown/raw fidelity

All 21 Markdown sections match the selected raw ancestry by role and complete body, in exact order. Five empty assistant nodes are present in the active ancestry but not rendered. Two additional assistant nodes are off-branch and excluded from the selected current_node ancestry.

## Cross-source shared-node overlap with S025

Raw assistant message `34745b3c-9f0f-46fb-ae65-36e2b41207c5`, timestamped `2026-12-20T20:01:15.034Z`, is the exact same response as S025's final assistant node. In S025 it is parented to user node `80460f6c-cbd7-48b4-a125-94dc76aca7ae`; in S026 it is parented to `66d7abbd-17ef-47d6-8469-f2ae2d7fcd71`. S026's raw `context_truncation_continuation` explicitly names S025 and this boundary. Count the shared assistant response once, not as two independent turns. S026's first independent user turn is `3aa798e9-e88d-4974-9cf8-645466183a79` at 20:03:38.093Z.

## Timestamp qualifications

Conversation create_time is 2026-12-20T20:03:39.660Z; the first independent user message at 20:03:38.093Z predates it by about 1.567 seconds. The shared assistant continuation predates metadata create_time by about 2 minutes 24 seconds. No adjacent timestamp inversions occur in selected ancestry.
