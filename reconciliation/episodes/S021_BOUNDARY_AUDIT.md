# S021 exact episode boundary and raw fidelity audit

Status: **verified** for the complete Markdown export and selected raw ancestry.

## Source identity

- Markdown: `extracted_chats/blainesmith.33/FFXI Architecture Context (12)_6b281d9c-8c8c-83e8-a080-6364950fd6db.md`
- Markdown blob SHA: `c47c8dd9539e8e5627a6b2696610b75cad50c1aa`
- Paired raw JSON: `extracted_chats/blainesmith.33/FFXI Architecture Context (12)_6b281d9c-8c8c-83e8-a080-6364950fd6db.raw.json`
- Raw JSON blob SHA: `56d7eefabe5cf78e19250ea7d05b7adf2c8d09cb`
- Conversation ID: `6b281d9c-8c8c-83e8-a080-6364950fd6db` (matches filename UUID)
- Conversation create/update: `2026-12-20T18:25:33.282Z` / `2026-12-20T18:54:06.800Z`
- Markdown: 738 lines; reviewed through EOF.
- Raw mapping and selected ancestry: 41 nodes each, including one root; no missing parent or cycle.
- Raw ancestry contains 40 message nodes: 15 user, 24 assistant, one tool.
- Eight assistant nodes are empty/non-rendered; one tool node is not a visible Markdown message.
- The 31 visible Markdown sections (15 user, 16 assistant) match the corresponding raw visible messages by role, complete body and order: **31/31 exact matches**.
- No adjacent timestamp inversions in the selected ancestry.
- First visible node is shared assistant message `2c639d79-c567-479b-9075-1b2f51ccd6e6` at `2026-12-20T18:25:11.734Z`; first independent user node is `7c9c5a44-79ff-4f14-959f-9ef2b9e121e1` at `2026-12-20T18:25:33.295Z`. Last visible node is assistant `d04ffd47-8424-45e4-8c12-dc78c05340b0` at `2026-12-20T18:52:41.003Z`.

## Episode opening anchors

| Episode | Markdown lines | Opening raw user message | Timestamp (UTC) | Scope |
|---|---:|---|---|---|
| E021-001 | 25–73 | `7c9c5a44-79ff-4f14-959f-9ef2b9e121e1` | 2026-12-20T18:25:33.295Z | Shutdown-admission ordering test |
| E021-002 | 75–139 | `3a71a12e-a0b3-40d0-87a4-1fbeeffd6bc2` | 2026-12-20T18:27:00.447Z | Disconnect-before-claim and heartbeat test |
| E021-003 | 141–187 | `2fa431db-6566-423e-bb7a-6eb2096b55de` | 2026-12-20T18:30:26.569Z | Heartbeat pass and overlay introduction |
| E021-004 | 189–252 | `30f48e13-6c7f-4c0c-87b4-dfbea88523ed` | 2026-12-20T18:31:42.346Z | Command overlay clarification |
| E021-005 | 254–359 | `a59a2f38-f3bf-4aa2-98be-227b52eb21c1` | 2026-12-20T18:33:56.712Z | Autonomous companion configuration |
| E021-006 | 361–435 | `c6c9da18-0ad8-4312-8c08-1079a77fa9fa` | 2026-12-20T18:35:39.510Z | Configuration panel authorization and repository inspection |
| E021-007 | 437–555 | `faf15c06-378f-4b9f-9dcd-70bf5d67b448` | 2026-12-20T18:37:31.951Z | Tkinter recommendation and prototype |
| E021-008 | 557–668 | `f3e70342-e2fc-4184-ac56-4385a718199c` | 2026-12-20T18:48:18.044Z | Transparent overlay correction and research task |
| E021-009 | 670–738 | `79172d19-2470-4faf-9284-fee3b9b6f324` | 2026-12-20T18:50:58.134Z | Small launcher icon and transparent-window possibility |

## All visible message anchors

| # | Role | Raw message ID | Raw timestamp (UTC) |
|---:|---|---|---|
| 1 | Assistant (shared with S020) | `2c639d79-c567-479b-9075-1b2f51ccd6e6` | 2026-12-20T18:25:11.734Z |
| 2 | User | `7c9c5a44-79ff-4f14-959f-9ef2b9e121e1` | 2026-12-20T18:25:33.295Z |
| 3 | Assistant | `90537e51-fdf0-4c8b-a57f-a4cfce03a8e0` | 2026-12-20T18:25:34.489Z |
| 4 | User | `efdbdb61-4c2a-4bdb-8537-3a649172c926` | 2026-12-20T18:26:51.006Z |
| 5 | Assistant | `ab5aa8e7-7bb3-4dc8-ba7e-52c9fbd1ad99` | 2026-12-20T18:26:51.858Z |
| 6 | User | `3a71a12e-a0b3-40d0-87a4-1fbeeffd6bc2` | 2026-12-20T18:27:00.447Z |
| 7 | Assistant | `f4da21ee-aede-4559-b759-aa3e827baca9` | 2026-12-20T18:27:01.263Z |
| 8 | User | `8234e518-d32b-4d21-a134-bd157e302111` | 2026-12-20T18:28:15.513Z |
| 9 | Assistant | `51f0dd7b-cf54-49a9-b916-09ebb27bc37a` | 2026-12-20T18:28:16.375Z |
| 10 | User | `2fa431db-6566-423e-bb7a-6eb2096b55de` | 2026-12-20T18:30:26.569Z |
| 11 | Assistant | `352f25b7-2a26-49fc-a322-4f94a67dcbff` | 2026-12-20T18:30:29.686Z |
| 12 | User | `30f48e13-6c7f-4c0c-87b4-dfbea88523ed` | 2026-12-20T18:31:42.346Z |
| 13 | Assistant | `ba5ca85a-eca8-44d6-bcc7-3697e276a6c7` | 2026-12-20T18:31:43.404Z |
| 14 | User | `a59a2f38-f3bf-4aa2-98be-227b52eb21c1` | 2026-12-20T18:33:56.712Z |
| 15 | Assistant | `71efd362-add4-49ee-9f54-6f100bc704cc` | 2026-12-20T18:33:57.752Z |
| 16 | User | `c6c9da18-0ad8-4312-8c08-1079a77fa9fa` | 2026-12-20T18:35:39.510Z |
| 17 | Assistant | `aa6f6b35-0b88-4b07-b94f-8631c6b18dd7` | 2026-12-20T18:35:40.406Z |
| 18 | User | `63b55670-25de-4f06-b915-b5a9c7b71621` | 2026-12-20T18:36:08.619Z |
| 19 | Assistant | `50f75589-7046-4d85-aa0c-6139579ed84c` | 2026-12-20T18:36:11.625Z |
| 20 | User | `faf15c06-378f-4b9f-9dcd-70bf5d67b448` | 2026-12-20T18:37:31.951Z |
| 21 | Assistant | `d89b7a50-147f-492e-84f5-d6fea9e34011` | 2026-12-20T18:37:33.568Z |
| 22 | User | `aaf67169-b314-4362-9c7a-2bce0605d597` | 2026-12-20T18:39:46.326Z |
| 23 | Assistant | `8499d570-6ab8-4030-89ce-bdf5b37ec87b` | 2026-12-20T18:39:49.743Z |
| 24 | User | `136584ad-99f9-4f68-8f4e-3500035eb09a` | 2026-12-20T18:40:21.123Z |
| 25 | Assistant | `ecb51363-d790-436d-8a3f-7b695b469443` | 2026-12-20T18:40:23.539Z |
| 26 | User | `f3e70342-e2fc-4184-ac56-4385a718199c` | 2026-12-20T18:48:18.044Z |
| 27 | Assistant | `75fa514a-eedf-4fa7-b3d4-f0ec37fda80a` | 2026-12-20T18:48:24.413Z |
| 28 | User | `79172d19-2470-4faf-9284-fee3b9b6f324` | 2026-12-20T18:50:58.134Z |
| 29 | Assistant | `667284ff-a684-4546-a957-e3dcc7309fd4` | 2026-12-20T18:50:59.082Z |
| 30 | User | `a1a0dd05-78e1-4cec-a04d-7ab2e351cc34` | 2026-12-20T18:52:39.384Z |
| 31 | Assistant | `d04ffd47-8424-45e4-8c12-dc78c05340b0` | 2026-12-20T18:52:41.003Z |

## Markdown/raw fidelity

All 31 Markdown sections match the selected raw ancestry by role and complete body, in exact order. Eight empty assistant nodes and one tool node are present in raw ancestry but not rendered as visible Markdown sections.

## Cross-source shared-node overlap with S020

Raw assistant message `2c639d79-c567-479b-9075-1b2f51ccd6e6`, timestamped `2026-12-20T18:25:11.734Z`, is the exact same response as S020's final assistant node. In S020 it is parented to user node `cf39c0fd-bf41-4fd2-98e4-419dde8cd9e9`; in S021 it is parented directly to root `9daabaa2-4703-4b00-8b02-dbeda1414331`. S021's raw `context_truncation_continuation` explicitly names S020 and this boundary. Count the shared assistant response once, not as two independent turns. S021's first independent user turn is `7c9c5a44-79ff-4f14-959f-9ef2b9e121e1` at 18:25:33.295Z.

## Timestamp qualifications

Conversation create_time is 2026-12-20T18:25:33.282Z; the first independent user message follows 0.013 seconds later. The shared assistant continuation predates conversation create_time by about 21 seconds. There are no adjacent timestamp inversions in the selected ancestry.
