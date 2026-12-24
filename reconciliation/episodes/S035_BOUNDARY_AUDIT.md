# S035 exact episode boundary and raw fidelity audit

Status: **verified** for the complete Markdown export and selected raw ancestry.

## Source identity

- Markdown: `extracted_chats/blainesmith.33/FFXI Architecture Context (9)_6b2791ac-eb00-83e8-a4df-7d42b714fc01.md`
- Markdown blob SHA: `feae525a90534b69c5154c72b7f50c7cb7279fa4`
- Paired raw JSON: `extracted_chats/blainesmith.33/FFXI Architecture Context (9)_6b2791ac-eb00-83e8-a4df-7d42b714fc01.raw.json`
- Raw JSON blob SHA: `a448e0ab10f05b03b9a46fca21446a0fc1ddb4f6`
- Conversation ID: `6b2791ac-eb00-83e8-a4df-7d42b714fc01` (matches filename UUID)
- Conversation create/update: `2026-12-20T08:28:29.596Z` / `2026-12-20T08:47:16.236Z`
- Markdown: 678 lines; reviewed through EOF.
- Raw mapping and selected ancestry: 35 nodes each, including one root; no missing parent or cycle.
- Raw ancestry role counts: 10 user, 22 assistant, 2 tool nodes, plus root.
- The 21 visible Markdown sections (10 user, 11 assistant) match the corresponding raw visible messages by role, complete body and order: **21/21 exact matches**.
- Eleven assistant nodes are empty/non-rendered; two tool nodes are not visible Markdown messages.
- One adjacent timestamp inversion: empty assistant node `d28a3a9f-1cd9-44fe-b85a-e988d124d98f` at 08:43:07.765Z is followed by assistant node `667aea83-a09c-44e3-a2ca-1333c0285394` at 08:43:06.327Z.
- First visible node is shared assistant message `4eeb575b-33f6-4ebc-abef-324b2db2d118` at `2026-12-20T08:27:18.878Z`; first independent user node is `f8fbf363-221a-440f-8053-4b40f8ae0004` at `2026-12-20T08:28:29.798Z`. Last visible node is assistant `fa0ba21e-3e08-471b-b9d6-082dbc1a642e` at `2026-12-20T08:47:10.590Z`.

## Episode opening anchors

| Episode | Markdown lines | Opening raw user message | Timestamp (UTC) | Scope |
|---|---:|---|---|---|
| E035-001 | 42–143 | `f8fbf363-221a-440f-8053-4b40f8ae0004` | 2026-12-20T08:28:29.798Z | Remote plan push and review |
| E035-002 | 145–220 | `56fe9ed1-8e0f-4b3d-ae24-cbd8963d76d3` | 2026-12-20T08:33:44.391Z | Plan-only local revision |
| E035-003 | 221–308 | `1cbed96e-b808-42e6-baa9-72734a7a904d` | 2026-12-20T08:40:39.360Z | Partial diff and fatal-exception admission gap |
| E035-004 | 310–496 | `d1e27ea6-ee89-4da4-8b02-404564b98f40` | 2026-12-20T08:44:47.949Z | Setter/journal/test design and output limitation |
| E035-005 | 498–527 | `bdd43c10-b79e-4d48-8004-32e78792c58e` | 2026-12-20T08:46:31.507Z | One-command-at-a-time workflow |
| E035-006 | 529–678 | `7f8d0163-7c05-452d-81b5-5d1066a3970e` | 2026-12-20T08:47:06.757Z | Audit-health/heartbeat output and unresolved issues |

## All visible message anchors

| # | Role | Raw message ID | Raw timestamp (UTC) |
|---:|---|---|---|
| 1 | Assistant (shared with S034) | `4eeb575b-33f6-4ebc-abef-324b2db2d118` | 2026-12-20T08:27:18.878Z |
| 2 | User | `f8fbf363-221a-440f-8053-4b40f8ae0004` | 2026-12-20T08:28:29.798Z |
| 3 | Assistant | `d073adf1-f260-46cf-b404-a4b78af85a12` | 2026-12-20T08:28:40.397Z |
| 4 | User | `56fe9ed1-8e0f-4b3d-ae24-cbd8963d76d3` | 2026-12-20T08:33:44.391Z |
| 5 | Assistant | `2581651c-b3d1-4b2f-9993-75776a2d1a16` | 2026-12-20T08:33:47.368Z |
| 6 | User | `1432ea22-7da4-43bb-98f8-ead566d9c07e` | 2026-12-20T08:39:17.701Z |
| 7 | Assistant | `c5c30412-ea8c-4daa-9477-f803e1596378` | 2026-12-20T08:39:19.133Z |
| 8 | User | `1cbed96e-b808-42e6-baa9-72734a7a904d` | 2026-12-20T08:40:39.360Z |
| 9 | Assistant | `ebd739ff-6e23-4feb-8581-51cccf2ca303` | 2026-12-20T08:40:40.433Z |
| 10 | User | `797121a0-acb7-42e2-9221-5b168e6b61c7` | 2026-12-20T08:43:00.017Z |
| 11 | Assistant | `667aea83-a09c-44e3-a2ca-1333c0285394` | 2026-12-20T08:43:06.327Z |
| 12 | User | `d1e27ea6-ee89-4da4-8b02-404564b98f40` | 2026-12-20T08:44:47.949Z |
| 13 | Assistant | `475821cc-6675-4c97-8db8-b5fb8317885f` | 2026-12-20T08:44:49.062Z |
| 14 | User | `ab8b7da0-16c2-46eb-ac66-394e8178e83e` | 2026-12-20T08:45:30.108Z |
| 15 | Assistant | `e4caf1b6-d879-4973-bc2c-b7ed594fca72` | 2026-12-20T08:45:31.242Z |
| 16 | User | `bdd43c10-b79e-4d48-8004-32e78792c58e` | 2026-12-20T08:46:31.507Z |
| 17 | Assistant | `5657723e-06d0-4a71-a223-716c19f43551` | 2026-12-20T08:46:32.905Z |
| 18 | User | `68f091e4-75a8-46c9-99f4-7e1ad1e8df54` | 2026-12-20T08:46:44.635Z |
| 19 | Assistant | `f585e4be-bf9a-4cd5-b2b6-6443d85f0491` | 2026-12-20T08:46:47.076Z |
| 20 | User | `7f8d0163-7c05-452d-81b5-5d1066a3970e` | 2026-12-20T08:47:06.757Z |
| 21 | Assistant | `fa0ba21e-3e08-471b-b9d6-082dbc1a642e` | 2026-12-20T08:47:10.590Z |

## Markdown/raw fidelity

All 21 Markdown sections match the selected raw visible ancestry by role and complete body, in exact order. Eleven empty assistant nodes and two tool nodes are present in raw ancestry but not rendered as visible Markdown messages.

## Cross-source shared-node overlap with S034

Raw assistant message `4eeb575b-33f6-4ebc-abef-324b2db2d118`, timestamped `2026-12-20T08:27:18.878Z`, is the exact same response as S034's final assistant node. In S034 it is parented to user node `3ede6b1b-fd92-4df0-9310-51e7fb88893f`; in S035 it is parented directly to root `84dc1707-33ca-46a8-b5bd-98c41a0bcdd7`. S035's raw `context_truncation_continuation` explicitly names S034 and this boundary. Count the shared assistant response once, not as two independent turns. S035's first independent user node is `f8fbf363-221a-440f-8053-4b40f8ae0004` at 08:28:29.798Z.

## Timestamp qualifications

Conversation create_time is 2026-12-20T08:28:29.596Z; the first independent user message follows about 0.202 seconds later. The shared assistant continuation predates conversation create_time by about 71 seconds. One adjacent timestamp inversion occurs among internal assistant nodes; parent ancestry, not timestamp sorting, governs order.
