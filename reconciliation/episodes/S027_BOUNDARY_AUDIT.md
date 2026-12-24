# S027 exact episode boundary and raw fidelity audit

Status: **verified** for the complete Markdown export and selected raw ancestry.

## Source identity

- Markdown: `extracted_chats/blainesmith.33/FFXI Architecture Context (18)_6b284357-eeac-83e8-9942-64ef28266362.md`
- Markdown blob SHA: `65bd0f4d93944a357b5b0d5cddb83fcb48adba9a`
- Paired raw JSON: `extracted_chats/blainesmith.33/FFXI Architecture Context (18)_6b284357-eeac-83e8-9942-64ef28266362.raw.json`
- Raw JSON blob SHA: `31131707211233eb01403196b37eda49c4b2f8ae`
- Conversation ID: `6b284357-eeac-83e8-9942-64ef28266362` (matches filename UUID)
- Conversation create/update: `2026-12-20T21:06:32.554Z` / `2026-12-20T21:31:50.899Z`
- Markdown: 979 lines; reviewed through EOF.
- Raw mapping and selected ancestry: 22 nodes each, including one root; no missing parent or cycle.
- Raw ancestry role counts: eight user and 13 assistant nodes.
- Four assistant nodes are empty/non-rendered.
- The 17 visible Markdown sections (8 user, 9 assistant) match the selected raw visible messages by role, complete body and order: **17/17 exact matches**.
- No tool nodes, missing parents, cycles or adjacent timestamp inversions.
- First visible node is shared assistant message `cb4bf66f-d17f-48cf-946d-03259d922d86` at `2026-12-20T21:05:56.059Z`; first independent user node is `f7792e7f-f404-4c02-a093-3a182e925ed2` at `2026-12-20T21:07:03.074Z`. Last visible node is assistant `de2daa67-c353-44e3-abaf-eccf18499da4` at `2026-12-20T21:31:31.173Z`.

## Episode opening anchors

| Episode | Markdown lines | Opening raw user message | Timestamp (UTC) | Scope |
|---|---:|---|---|---|
| E027-001 | 10–192 | `f7792e7f-f404-4c02-a093-3a182e925ed2` | 2026-12-20T21:07:03.074Z | Correct follow symptom and spell-specific wait |
| E027-002 | 194–260 | `50f74e9f-8d91-4f8b-bf6e-6468332e9002` | 2026-12-20T21:09:05.557Z | Codex task prompt |
| E027-003 | 262–941 | `cdb5a14a-5366-4d2c-a5be-d30647d662c0` | 2026-12-20T21:24:45.800Z | OOM target, cast-timing implementation and test status |
| E027-004 | 942–979 | `aae108fd-8aba-4788-b2f9-e8279f368a8a` | 2026-12-20T21:30:04.157Z | Extracted-chat push request |

## All visible message anchors

| # | Role | Raw message ID | Raw timestamp (UTC) |
|---:|---|---|---|
| 1 | Assistant (shared with S026) | `cb4bf66f-d17f-48cf-946d-03259d922d86` | 2026-12-20T21:05:56.059Z |
| 2 | User | `f7792e7f-f404-4c02-a093-3a182e925ed2` | 2026-12-20T21:07:03.074Z |
| 3 | Assistant | `0c92720f-b6dc-49fb-87fb-7e47a798746c` | 2026-12-20T21:07:04.037Z |
| 4 | User | `876138c3-fa97-4312-a355-d0f86f99e924` | 2026-12-20T21:08:20.681Z |
| 5 | Assistant | `88dc56a9-6df7-486a-9f15-e3d42e06868d` | 2026-12-20T21:08:21.536Z |
| 6 | User | `50f74e9f-8d91-4f8b-bf6e-6468332e9002` | 2026-12-20T21:09:05.557Z |
| 7 | Assistant | `072e56c0-d086-404c-8b87-e464d2f3ad83` | 2026-12-20T21:09:06.893Z |
| 8 | User | `cdb5a14a-5366-4d2c-a5be-d30647d662c0` | 2026-12-20T21:24:45.800Z |
| 9 | Assistant | `1e71fe8e-d41d-4f7e-9f6b-eb6b16300efe` | 2026-12-20T21:24:47.547Z |
| 10 | User | `aae108fd-8aba-4788-b2f9-e8279f368a8a` | 2026-12-20T21:30:04.157Z |
| 11 | Assistant | `b4ef5372-3af5-417c-834a-9b29311b2ed8` | 2026-12-20T21:30:17.335Z |
| 12 | User | `62ac3b7b-c7e9-41d1-827b-5890b6239c3f` | 2026-12-20T21:30:58.144Z |
| 13 | Assistant | `796f0727-e740-4226-b71d-b8631ea94af1` | 2026-12-20T21:30:58.930Z |
| 14 | User | `11c531db-5ecb-49b3-bd43-f407ff1d191a` | 2026-12-20T21:31:10.793Z |
| 15 | Assistant | `7198832e-831a-430b-8e7b-f3047d2d4259` | 2026-12-20T21:31:11.580Z |
| 16 | User | `7696cbcd-fcec-41ae-8378-50ea75553d7d` | 2026-12-20T21:31:30.207Z |
| 17 | Assistant | `de2daa67-c353-44e3-abaf-eccf18499da4` | 2026-12-20T21:31:31.173Z |

## Markdown/raw fidelity

All 17 Markdown sections match the selected raw ancestry by role and complete body, in exact order. Four empty assistant nodes are present in the raw ancestry but not rendered.

## Cross-source shared-node overlap with S026

Raw assistant message `cb4bf66f-d17f-48cf-946d-03259d922d86`, timestamped `2026-12-20T21:05:56.059Z`, is the exact same response as S026's final assistant node. In S026 it is parented to user node `2c3a79d6-03ed-4d4f-8d6f-c0b2a21d9f55`; in S027 it is parented to `8573d49f-5b08-42da-b504-2a4f5e52c88f`. S027's raw `context_truncation_continuation` explicitly names S026 and this boundary. Count the shared assistant response once, not as two independent turns. S027's first independent user turn is `f7792e7f-f404-4c02-a093-3a182e925ed2` at 21:07:03.074Z.

## Timestamp qualifications

Conversation create_time is 2026-12-20T21:06:32.554Z; the first independent user message is at 21:07:03.074Z. The shared assistant continuation predates conversation create_time by about 36 seconds. No adjacent timestamp inversions occur in selected ancestry.
