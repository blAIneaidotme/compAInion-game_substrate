# S034 exact episode boundary and raw fidelity audit

Status: **verified** for the complete Markdown export and selected raw ancestry.

## Source identity

- Markdown: `extracted_chats/blainesmith.33/FFXI Architecture Context (8)_6b278d90-bda8-83e8-8d8f-450fa19121e1.md`
- Markdown blob SHA: `d64950f42d5896cb2d3bce3bcdf3d308693d8ae8`
- Paired raw JSON: `extracted_chats/blainesmith.33/FFXI Architecture Context (8)_6b278d90-bda8-83e8-8d8f-450fa19121e1.raw.json`
- Raw JSON blob SHA: `bd4962867c255e928e3d74d97812db58d4e42e0e`
- Conversation ID: `6b278d90-bda8-83e8-8d8f-450fa19121e1` (matches filename UUID)
- Conversation create/update: `2026-12-20T08:10:57.370Z` / `2026-12-20T08:27:27.688Z`
- Markdown: 825 lines; reviewed through EOF.
- Raw mapping and selected ancestry: 49 nodes each, including one root; no missing parent or cycle.
- Raw ancestry role counts: 10 user, 33 assistant, 5 tool nodes, plus root.
- The 21 visible Markdown sections (10 user, 11 assistant) match the corresponding raw visible messages by role, complete body and order: **21/21 exact matches**.
- Twenty-two assistant nodes are empty/non-rendered; five tool nodes are not visible Markdown messages.
- Two adjacent timestamp inversions:
  - Empty assistant node `312e6ca1-4d3b-4991-b428-53da07a4e53d` at 08:12:06.344Z is followed by assistant node `cb8c9f4a-b21c-49d8-badd-a32731c847e2` at 08:12:05.314Z.
  - Empty assistant node `77c9286d-2021-45b7-b834-950e41afe0aa` at 08:22:39.550Z is followed by assistant node `a078dbbe-f2db-4b6c-bbcb-87fe525c178f` at 08:22:24.699Z.
- First visible node is shared assistant message `1804b8d5-6798-4ca6-ba57-91ffd1d61396` at `2026-12-20T08:07:17.108Z`; first independent user node is `2c91aa1a-8a7a-4dbd-8495-5dc17fbd1ea7` at `2026-12-20T08:10:58.197Z`. Last visible node is assistant `4eeb575b-33f6-4ebc-abef-324b2db2d118` at `2026-12-20T08:27:18.878Z`.

## Episode opening anchors

| Episode | Markdown lines | Opening raw user message | Timestamp (UTC) | Scope |
|---|---:|---|---|---|
| E034-001 | 69–279 | `2c91aa1a-8a7a-4dbd-8495-5dc17fbd1ea7` | 2026-12-20T08:10:58.197Z | Phase 1 audit and invariant-violated review |
| E034-002 | 281–556 | `b785165c-9942-40e6-b8ba-b1b23ad9e228` | 2026-12-20T08:12:04.292Z | Phase 2 remediation design authorization |
| E034-003 | 558–633 | `d0d92764-429c-4901-8591-1da307a62d39` | 2026-12-20T08:13:37.781Z | Mutation boundary and plan file |
| E034-004 | 635–756 | `2e424d0d-4913-4901-ae11-f6d490b279c1` | 2026-12-20T08:20:31.832Z | GitHub review branch and plan review |
| E034-005 | 758–788 | `c9669fab-7c5a-42a1-a296-26dfa8f9ea95` | 2026-12-20T08:26:57.230Z | Local plan revision and remote discrepancy |
| E034-006 | 790–825 | `3ede6b1b-fd92-4df0-9310-51e7fb88893f` | 2026-12-20T08:27:17.724Z | Revised-plan push instruction |

## All visible message anchors

| # | Role | Raw message ID | Raw timestamp (UTC) |
|---:|---|---|---|
| 1 | Assistant (shared with S033) | `1804b8d5-6798-4ca6-ba57-91ffd1d61396` | 2026-12-20T08:07:17.108Z |
| 2 | User | `2c91aa1a-8a7a-4dbd-8495-5dc17fbd1ea7` | 2026-12-20T08:10:58.197Z |
| 3 | Assistant | `21e3cead-b26f-47f0-9d6c-f72e751b2363` | 2026-12-20T08:11:01.959Z |
| 4 | User | `b785165c-9942-40e6-b8ba-b1b23ad9e228` | 2026-12-20T08:12:04.292Z |
| 5 | Assistant | `cb8c9f4a-b21c-49d8-badd-a32731c847e2` | 2026-12-20T08:12:05.314Z |
| 6 | User | `be4c2a6c-df1a-4164-a1cb-b074230aa154` | 2026-12-20T08:13:08.620Z |
| 7 | Assistant | `3ced58be-0b81-4474-84a8-f5d93e38ed95` | 2026-12-20T08:13:09.516Z |
| 8 | User | `d0d92764-429c-4901-8591-1da307a62d39` | 2026-12-20T08:13:37.781Z |
| 9 | Assistant | `4c144ebd-415b-424a-aaf9-95178130361b` | 2026-12-20T08:13:38.591Z |
| 10 | User | `56d202d3-2d98-4a50-83d9-4b9faa9073f2` | 2026-12-20T08:16:18.867Z |
| 11 | Assistant | `7eb0814f-83be-4301-946a-b50a11c403ce` | 2026-12-20T08:16:19.833Z |
| 12 | User | `d4804efd-8459-4e04-b428-91d0cb18772d` | 2026-12-20T08:20:00.425Z |
| 13 | Assistant | `af0dec52-ed4e-41b2-9e3c-951110ead8d5` | 2026-12-20T08:20:03.328Z |
| 14 | User | `2e424d0d-4913-4901-ae11-f6d490b279c1` | 2026-12-20T08:20:31.832Z |
| 15 | Assistant | `9406e19a-f0f1-4033-8322-db2b53f742e0` | 2026-12-20T08:20:38.690Z |
| 16 | User | `c54b70f1-4737-44bb-983f-21fd0a61c322` | 2026-12-20T08:22:18.883Z |
| 17 | Assistant | `a078dbbe-f2db-4b6c-bbcb-87fe525c178f` | 2026-12-20T08:22:24.699Z |
| 18 | User | `c9669fab-7c5a-42a1-a296-26dfa8f9ea95` | 2026-12-20T08:26:57.230Z |
| 19 | Assistant | `b0212eea-e814-4542-8c1e-cd053ccff33e` | 2026-12-20T08:27:00.027Z |
| 20 | User | `3ede6b1b-fd92-4df0-9310-51e7fb88893f` | 2026-12-20T08:27:17.724Z |
| 21 | Assistant | `4eeb575b-33f6-4ebc-abef-324b2db2d118` | 2026-12-20T08:27:18.878Z |

## Markdown/raw fidelity

All 21 Markdown sections match the selected raw visible ancestry by role and complete body, in exact order. Twenty-two empty assistant nodes and five tool nodes are present in the raw ancestry but are not rendered as visible Markdown messages.

## Cross-source shared-node overlap with S033

Raw assistant message `1804b8d5-6798-4ca6-ba57-91ffd1d61396`, timestamped `2026-12-20T08:07:17.108Z`, is the exact same response as S033's final assistant node. In S033 it is parented to user node `39d3e855-a9a1-4ebe-9e62-6079909a9efa`; in S034 it is parented directly to root `4ddbfe50-2ad3-40d0-b73f-0bbf24b8cff5`. S034's raw `context_truncation_continuation` explicitly names S033 and this boundary. Count the shared assistant response once, not as two independent turns. S034's first independent user turn is `2c91aa1a-8a7a-4dbd-8495-5dc17fbd1ea7` at 08:10:58.197Z.

## Timestamp qualifications

Conversation create_time is 2026-12-20T08:10:57.370Z; the first independent user message follows about 0.827 seconds later. The shared assistant continuation predates conversation create_time by about 3 minutes 40 seconds. Two adjacent timestamp inversions occur among internal assistant nodes; parent ancestry, not timestamp sorting, governs order.
