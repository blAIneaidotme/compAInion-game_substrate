# S022 exact episode boundary and raw fidelity audit

Status: **verified** for the complete Markdown export and selected raw ancestry.

## Source identity

- Markdown: `extracted_chats/blainesmith.33/FFXI Architecture Context (13)_6b282451-b3a4-83e8-b28a-9b451f523afb.md`
- Markdown blob SHA: `37c76b5b5d7e8e12c69839ad62de3fedd9c3b3a9`
- Paired raw JSON: `extracted_chats/blainesmith.33/FFXI Architecture Context (13)_6b282451-b3a4-83e8-b28a-9b451f523afb.raw.json`
- Raw JSON blob SHA: `55df196b3fb587d8a77d3776d6b7e607ea0ecbb5`
- Conversation ID: `6b282451-b3a4-83e8-b28a-9b451f523afb` (matches filename UUID)
- Conversation create/update: `2026-12-20T18:54:10.291Z` / `2026-12-20T19:08:40.700Z`
- Markdown: 523 lines; reviewed through EOF.
- Raw mapping and selected ancestry: 39 nodes each, including one root; no missing parent or cycle.
- Raw ancestry contains 38 message nodes: 10 user and 28 assistant.
- Sixteen assistant nodes are empty/non-rendered.
- One additional nonempty assistant node `68274fe3-80b7-4bcd-8d65-fb8aa9cbdb78` at 19:08:24.798Z is marked `is_visually_hidden_from_conversation=true` and duplicates the preceding assistant final response `b3d318b2-778b-4889-a974-3dd0a16032ff` exactly. It is not a missing visible Markdown turn.
- The 21 visible Markdown sections (10 user, 11 assistant) match the corresponding rendered raw messages by role, complete body and order: **21/21 exact matches**.
- No tool nodes, missing parents or cycles.
- One adjacent timestamp inversion: empty assistant node `c0f60808-b9bd-48f8-bc2c-67acb768982a` at 19:08:24.794Z is followed in ancestry by assistant node `b3d318b2-778b-4889-a974-3dd0a16032ff` at 19:08:21.928Z.
- First visible node is shared assistant message `d04ffd47-8424-45e4-8c12-dc78c05340b0` at `2026-12-20T18:52:41.003Z`; first independent user node is `c8fd2d3b-e423-4bf1-8c2f-160acdec8136` at `2026-12-20T18:54:35.110Z`. Last visible node is assistant `b3d318b2-778b-4889-a974-3dd0a16032ff` at `2026-12-20T19:08:21.928Z`.

## Episode opening anchors

| Episode | Markdown lines | Opening raw user message | Timestamp (UTC) | Scope |
|---|---:|---|---|---|
| E022-001 | 29–100 | `c8fd2d3b-e423-4bf1-8c2f-160acdec8136` | 2026-12-20T18:54:35.110Z | Tkinter report versus overlay investigation |
| E022-002 | 102–156 | `2b41a166-ceb4-44a6-a2a1-30efb7e67de3` | 2026-12-20T18:54:53.679Z | Continue overlay investigation |
| E022-003 | 158–184 | `2975c7ff-5580-414c-bc12-9bec2565ebd9` | 2026-12-20T18:56:00.361Z | Headless second-account and Steam fallback |
| E022-004 | 186–235 | `6fe5d12f-d17f-4e21-b30b-2b9bc0e0a927` | 2026-12-20T18:56:45.689Z | Wayland environment report |
| E022-005 | 237–312 | `4fa8441e-aadd-4b70-8d91-7e98f7360d97` | 2026-12-20T19:04:58.986Z | Overlay proof-of-concept task |
| E022-006 | 314–392 | `4fa8441e-aadd-4b70-8d91-7e98f7360d97` | 2026-12-20T19:04:58.986Z | Party-leave issue and headless correction |
| E022-007 | 394–444 | `72e11bcf-204d-4a44-82b0-6549ea9e807d` | 2026-12-20T19:07:13.414Z | Overlay source report and pivot to party leave |
| E022-008 | 446–523 | `523e7ffe-db27-490f-b0e8-f62ba83402d1` | 2026-12-20T19:08:11.507Z | Offline party_leave task authorization |

Note: E022-005 and E022-006 are consecutive parts of one user message; the same raw message opens both analytical segments, not two separate user turns.

## All visible message anchors

| # | Role | Raw message ID | Raw timestamp (UTC) |
|---:|---|---|---|
| 1 | Assistant (shared with S021) | `d04ffd47-8424-45e4-8c12-dc78c05340b0` | 2026-12-20T18:52:41.003Z |
| 2 | User | `c8fd2d3b-e423-4bf1-8c2f-160acdec8136` | 2026-12-20T18:54:35.110Z |
| 3 | Assistant | `f291c7f4-c28a-439e-bfdc-b4b2b6e8e9ed` | 2026-12-20T18:54:38.426Z |
| 4 | User | `2b41a166-ceb4-44a6-a2a1-30efb7e67de3` | 2026-12-20T18:54:53.679Z |
| 5 | Assistant | `7c6368c7-bdd5-4c89-9b01-9960ae8d0d4e` | 2026-12-20T18:54:55.531Z |
| 6 | User | `2975c7ff-5580-414c-bc12-9bec2565ebd9` | 2026-12-20T18:56:00.361Z |
| 7 | Assistant | `6458b298-c714-4eca-b15d-4cbf6c17a164` | 2026-12-20T18:56:10.102Z |
| 8 | User | `c024bf38-87d2-42bd-90ec-1702b35551a5` | 2026-12-20T18:56:45.689Z |
| 9 | Assistant | `c13ae079-2e51-46d5-8608-bddf03e2e8a3` | 2026-12-20T18:56:46.496Z |
| 10 | User | `6fe5d12f-d17f-4e21-b30b-2b9bc0e0a927` | 2026-12-20T18:59:39.314Z |
| 11 | Assistant | `ff6a77a0-8fba-4ef9-b4e7-19a789edc80e` | 2026-12-20T18:59:41.431Z |
| 12 | User | `4fa8441e-aadd-4b70-8d91-7e98f7360d97` | 2026-12-20T19:04:58.986Z |
| 13 | Assistant | `acfbbdbd-9b79-475f-9440-e682d0ab7e05` | 2026-12-20T19:05:04.635Z |
| 14 | User | `7c9f6e91-9c3e-41f1-bdd6-951be8327baa` | 2026-12-20T19:05:33.951Z |
| 15 | Assistant | `2785722a-72df-41ea-b5d9-fec4a4a11016` | 2026-12-20T19:05:39.345Z |
| 16 | User | `f353cbb6-5f7d-4f19-afd8-99b66cb1e30c` | 2026-12-20T19:06:32.281Z |
| 17 | Assistant | `7398e508-66a4-493e-aa36-fad03241f6e2` | 2026-12-20T19:06:36.326Z |
| 18 | User | `72e11bcf-204d-4a44-82b0-6549ea9e807d` | 2026-12-20T19:07:13.414Z |
| 19 | Assistant | `09ee18bb-ae7d-4b88-bd80-48a53a25d67c` | 2026-12-20T19:07:16.634Z |
| 20 | User | `523e7ffe-db27-490f-b0e8-f62ba83402d1` | 2026-12-20T19:08:11.507Z |
| 21 | Assistant | `b3d318b2-778b-4889-a974-3dd0a16032ff` | 2026-12-20T19:08:21.928Z |

## Markdown/raw fidelity

All 21 Markdown sections match the selected rendered raw ancestry by role and complete body, in exact order. Sixteen empty assistant nodes and one hidden nonempty duplicate assistant node are present in raw ancestry but not rendered as visible Markdown sections. The hidden node duplicates the preceding assistant final message exactly and is not an omitted independent turn.

## Cross-source shared-node overlap with S021

Raw assistant message `d04ffd47-8424-45e4-8c12-dc78c05340b0`, timestamped `2026-12-20T18:52:41.003Z`, is the exact same response as S021's final assistant node. In S021 it is parented to user node `a1a0dd05-78e1-4cec-a04d-7ab2e351cc34`; in S022 it is parented directly to root `232afd78-930b-4ac5-8a30-10fce0c49015`. S022's raw `context_truncation_continuation` explicitly names S021 and this boundary. Count the shared assistant response once, not as two independent turns. S022's first independent user turn is `c8fd2d3b-e423-4bf1-8c2f-160acdec8136` at 18:54:35.110Z.

## Timestamp qualifications

Conversation create_time is 2026-12-20T18:54:10.291Z; the first independent user message is 18:54:35.110Z. The shared assistant continuation predates conversation create_time by about 89 seconds. One adjacent timestamp inversion occurs among internal assistant nodes; parent ancestry, not timestamp sorting, governs order.
