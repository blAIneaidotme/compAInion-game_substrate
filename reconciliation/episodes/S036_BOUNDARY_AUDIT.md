# S036 exact episode boundary and raw fidelity audit

Status: **verified** for the complete Markdown export and selected raw ancestry.

## Source identity

- Markdown: `extracted_chats/blainesmith.33/FFXI Architecture Context_6b2776f5-4edc-83e8-a7b2-2849d43fe99e.md`
- Markdown blob SHA: `8934f9520715bf73ff34ab975047f33d21c79b99`
- Paired raw JSON: `extracted_chats/blainesmith.33/FFXI Architecture Context_6b2776f5-4edc-83e8-a7b2-2849d43fe99e.raw.json`
- Raw JSON blob SHA: `97b8a3dbb96c0c0a09bae6ad4c88bf731f8c64f9`
- Conversation ID: `6b2776f5-4edc-83e8-a7b2-2849d43fe99e` (matches filename UUID)
- Conversation create/update: `2026-12-20T06:34:29.822Z` / `2026-12-20T06:49:43.007Z`
- Markdown: 1,781 lines; reviewed through EOF.
- Raw mapping: 53 nodes; selected ancestry: 53 nodes including one root; no missing parent or cycle.
- Active ancestry roles: 10 user, 33 assistant, 9 tool, plus one root.
- Markdown contains 20 visible sections: 10 user and 10 assistant. The 20 visible sections match the 20 corresponding nonempty visible raw messages by role, complete body and order, with zero mismatches.
- The selected ancestry also contains 23 assistant nodes not represented as visible Markdown sections and 9 tool nodes not represented as visible Markdown sections. These are not missing visible user/assistant turns.
- One empty assistant node is explicitly present: `39de3f19-f0db-43f4-a845-84ac371de3f2`; it is not a Markdown section.

## Exact episode opening anchors

| Episode | Markdown lines | Opening role | Raw message ID | Raw timestamp (UTC) | Opening excerpt |
|---|---:|---|---|---|---|
| E036-001 | 10–210 | User | `46b6b375-d8aa-4d3f-aa8b-c59b949368cc` | 2026-12-20T06:35:19.943Z | well, I'm hoping you're not a complete idiot right now. I'm trying to work with FFXI |
| E036-002 | 212–1473 | User | `73d351a0-07ff-49b3-a7d0-6e641a50cfbd` | 2026-12-20T06:37:42.946Z | #!/usr/bin/env python3 — PSMS local FFXI companion console |
| E036-003 | 1475–1546 | User | `1e4cf5fc-08c2-42be-bb88-eba613d0fbce` | 2026-12-20T06:39:34.088Z | can you honestly say you can pick up where we left off. |
| E036-004 | 1548–1596 | User | `a462203b-e337-4a6a-9664-90b4bb63b03c` | 2026-12-20T06:43:20.849Z | how do I log out of codex and back in. |
| E036-005 | 1598–1633 | User | `6bbccb1a-c031-4ce7-a5c3-5a8ec26b4897` | 2026-12-20T06:44:32.670Z | codex is ready, and we're working out of the blaineaidotme repos. |
| E036-006 | 1635–1675 | User | `c779432c-1b2d-4085-a755-f5a37583d0b0` | 2026-12-20T06:45:01.011Z | Your access token could not be refreshed because you have since logged out or signed in to another account. |
| E036-007 | 1677–1713 | User | `43e4f9dd-49bd-4c86-982b-55f79b61a7ac` | 2026-12-20T06:46:08.370Z | codex login — local login server and browser authentication output |
| E036-008 | 1715–1731 | User | `867244d9-6a97-4361-9e5e-e68979aabe17` | 2026-12-20T06:46:23.968Z | Logged in using ChatGPT |
| E036-009 | 1733–1741 | User | `134ae36f-4a33-40b9-887b-79787f9ff473` | 2026-12-20T06:47:27.203Z | ok, it's working |
| E036-010 | 1743–1780 | User | `946b6447-d2b2-4c0b-9348-6cd8539aa82e` | 2026-12-20T06:49:26.553Z | ok, we need to add the files we've created so far to the repo and push them |

## Episode response anchors

| Episode | Assistant raw message ID | Raw timestamp (UTC) |
|---|---|---|
| E036-001 | `79bfa1d4-30a1-4607-afea-97be39020c08` | 2026-12-20T06:35:38.440Z |
| E036-002 | `f2a231ab-a27a-4c6a-9031-6e5be036a40d` | 2026-12-20T06:37:51.639Z |
| E036-003 | `4fd4ddd2-c357-474e-a1af-d7dbb3f905c7` | 2026-12-20T06:39:37.149Z |
| E036-004 | `23f42bd6-9d25-4658-89b9-2313f928bbc8` | 2026-12-20T06:43:21.698Z |
| E036-005 | `289ceef4-2d42-4272-931c-48d7b51c7e9c` | 2026-12-20T06:44:34.886Z |
| E036-006 | `1288a01b-6bc3-436b-b9b0-4ef5ae9f5e98` | 2026-12-20T06:45:02.936Z |
| E036-007 | `ab5b48ff-070b-49fb-b408-a424bc076d91` | 2026-12-20T06:46:09.560Z |
| E036-008 | `4348eaf8-cfb8-4df2-8e91-36c98a0ab804` | 2026-12-20T06:46:24.843Z |
| E036-009 | `a74d8e23-3845-4b32-a10b-e84a554c6627` | 2026-12-20T06:47:28.280Z |
| E036-010 | `85e8ea11-4673-4a33-89a7-fc81d458334a` | 2026-12-20T06:49:34.065Z |

## Markdown/raw fidelity

All 20 Markdown sections match the selected raw ancestry by role and complete body text, in exact order. The Markdown export contains no additional visible suffix or off-branch alternative. The source's assistant/tool activity includes non-rendered nodes, which are recorded in the node counts above rather than treated as missing Markdown messages.

## Timestamp qualifications

Two adjacent ancestry edges have timestamp inversions. Parent-child ancestry remains authoritative:

1. Assistant node `da0a479d-8cbc-4b0e-af5e-ba60e652d5dc` at `2026-12-20T06:37:57.653Z` is followed in ancestry by assistant response node `f2a231ab-a27a-4c6a-9031-6e5be036a40d` at `2026-12-20T06:37:51.639Z`.
2. Assistant node `b79639a0-4c6d-4e34-a46f-e9cda776da00` at `2026-12-20T06:45:05.744Z` is followed in ancestry by assistant response node `1288a01b-6bc3-436b-b9b0-4ef5ae9f5e98` at `2026-12-20T06:45:02.936Z`.

Do not reorder turns by timestamp. These are small internal ordering anomalies, not grounds to alter the selected conversation branch.


## Cross-source shared-node overlap with S018

Raw assistant message `85e8ea11-4673-4a33-89a7-fc81d458334a`, timestamped `2026-12-20T06:49:34.065Z`, is S036's final assistant response and S018's first assistant section. S036 parents it to final user node `946b6447-d2b2-4c0b-9348-6cd8539aa82e`; S018 parents it directly to root `f06e126b-cc14-4458-80b2-3bd25414d27e`. It is one shared fork-boundary message, not two independent assistant responses. S018's first independent user turn is `9aaa4251-1348-4056-b1a5-6fee4751419a` at `2026-12-20T06:50:18.391Z`. Full S018 audit: `reconciliation/episodes/S018_BOUNDARY_AUDIT.md`.
