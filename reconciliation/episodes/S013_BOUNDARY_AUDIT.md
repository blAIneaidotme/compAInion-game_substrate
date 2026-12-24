# S013 exact episode boundary and raw fidelity audit

Status: **verified** for the complete Markdown export and selected raw ancestry, including the visually hidden duplicate final assistant response.

## Source identity

- Markdown: `extracted_chats/blaineaidotme/Extract and Review Chats_6b26ec33-d690-83e8-aa71-6410f80157b5.md`
- Markdown blob SHA: `8c5e84ba8c6b7ac38c9137d1aa14b61b9e7abbeb`
- Paired raw JSON: `extracted_chats/blaineaidotme/Extract and Review Chats_6b26ec33-d690-83e8-aa71-6410f80157b5.raw.json`
- Raw JSON blob SHA: `ea34195b686805187223ca713f54e94d46fea793`
- Conversation ID: `6b26ec33-d690-83e8-aa71-6410f80157b5` (matches filename UUID)
- Conversation create/update: `2026-12-19T20:42:28.304Z` / `2026-12-19T21:22:27.728Z`
- Markdown: 1,046 lines; reviewed through EOF.
- Raw mapping and selected ancestry: 64 nodes each, including one root; no missing parent or cycle.
- Raw ancestry role counts: 11 user, 34 assistant and 18 tool nodes.
- Twenty-two assistant nodes are empty/non-rendered.
- One additional nonempty assistant node `bdae76b1-7af6-48dd-b47a-da46a1aeccc2` at 21:22:08.724Z is marked `is_visually_hidden_from_conversation=true` and duplicates visible assistant final node `3ef92712-1865-47a9-91c7-539a1ecc0410` exactly.
- The 22 visible Markdown sections (11 user, 11 assistant) match selected rendered raw messages by role, complete body and order: **22/22 exact matches**.
- Three adjacent timestamp inversions occur in assistant/tool activity:
  - `08f8acd3-e16f-42f5-8e6d-8b37beb96b48` (20:43:49.238Z) is followed by `0acbbe83-9d9a-4f8a-82f5-fa61a73454cc` (20:43:40.303Z).
  - `dbb9f214-608d-44bb-ac08-191dfa3cbb60` (21:14:25.278Z) is followed by `0dc80868-baea-48ce-a03e-2c2ab1a7c695` (21:14:19.485Z).
  - `b8f3d912-29f7-489a-a10c-46df514ace99` (21:16:22.346Z) is followed by `fc4a04fe-9b54-4525-9eeb-87058a778377` (21:16:15.549Z).
- First visible node is user message `a9a52dcd-b8e1-414f-a2c1-8f0aa2ea8188` at `2026-12-19T20:43:39.036Z`; last visible node is assistant `3ef92712-1865-47a9-91c7-539a1ecc0410` at `2026-12-19T21:22:06.661Z`. The visually hidden duplicate follows at 21:22:08.724Z.
- No context-truncation continuation or cross-source shared node is declared.

## Episode opening anchors

| Episode | Markdown lines | Opening raw user message | Timestamp (UTC) | Scope |
|---|---:|---|---|---|
| E013-001 | 10–60 | `a9a52dcd-b8e1-414f-a2c1-8f0aa2ea8188` | 2026-12-19T20:43:39.036Z | Source acquisition and original-project-only scope |
| E013-002 | 64–88 | `34f6fd78-8251-4d94-b8b6-21e7fcfd06d4` | 2026-12-19T21:11:13.309Z | Clone repository |
| E013-003 | 89–116 | `cc08d141-4428-4a67-890b-20199b8417d7` | 2026-12-19T21:12:04.670Z | Push already-present chats |
| E013-004 | 118–173 | `4ee28b0b-2e66-49ff-8ef5-e9e625d99846` | 2026-12-19T21:12:46.953Z | Wrong SSH identity and failed push |
| E013-005 | 174–257 | `4dc0608d-1c1f-49b1-be21-34bc0e0f2380` | 2026-12-19T21:14:18.257Z | Dedicated SSH identity and successful upload |
| E013-006 | 259–664 | `c3b60705-e0e3-4eb0-a59a-1877d168eb70` | 2026-12-19T21:16:04.300Z | Conceptual-only status and preliminary review |
| E013-007 | 665–872 | `ecfffab0-0c2b-446f-a009-3fc06cef536b` | 2026-12-19T21:17:36.180Z | Original vision versus contemporary expansion |
| E013-008 | 872–1046 | `ca8e6325-3912-4897-9116-0e49f6565458` | 2026-12-19T21:22:05.356Z | Complete reconciliation methodology request |

## All visible message anchors

| # | Role | Raw message ID | Raw timestamp (UTC) |
|---:|---|---|---|
| 1 | User | `a9a52dcd-b8e1-414f-a2c1-8f0aa2ea8188` | 2026-12-19T20:43:39.036Z |
| 2 | Assistant | `0acbbe83-9d9a-4f8a-82f5-fa61a73454cc` | 2026-12-19T20:43:40.303Z |
| 3 | User | `34f6fd78-8251-4d94-b8b6-21e7fcfd06d4` | 2026-12-19T21:11:13.309Z |
| 4 | Assistant | `1fd836ce-88e5-4a9d-9584-9d99b1ed34ec` | 2026-12-19T21:11:15.738Z |
| 5 | User | `cc08d141-4428-4a67-890b-20199b8417d7` | 2026-12-19T21:12:04.670Z |
| 6 | Assistant | `5ee4d4af-ae81-4934-be9c-d64250e54ac0` | 2026-12-19T21:12:06.089Z |
| 7 | User | `4ee28b0b-2e66-49ff-8ef5-e9e625d99846` | 2026-12-19T21:12:46.953Z |
| 8 | Assistant | `0ad7dea1-edeb-4164-b268-87591158e90a` | 2026-12-19T21:12:48.078Z |
| 9 | User | `cb22aa8d-5d66-45f0-ac7b-902a70ac999c` | 2026-12-19T21:13:26.704Z |
| 10 | Assistant | `c09e03b7-9c66-48fb-b612-0852b0ef92c6` | 2026-12-19T21:13:27.993Z |
| 11 | User | `4dc0608d-1c1f-49b1-be21-34bc0e0f2380` | 2026-12-19T21:14:18.257Z |
| 12 | Assistant | `0dc80868-baea-48ce-a03e-2c2ab1a7c695` | 2026-12-19T21:14:19.485Z |
| 13 | User | `de4b441c-0fec-430b-92e5-074acfc329c1` | 2026-12-19T21:15:05.884Z |
| 14 | Assistant | `b0573f52-66e8-48d5-9123-0e50e515cac0` | 2026-12-19T21:15:07.148Z |
| 15 | User | `c3b60705-e0e3-4eb0-a59a-1877d168eb70` | 2026-12-19T21:16:04.300Z |
| 16 | Assistant | `fc4a04fe-9b54-4525-9eeb-87058a778377` | 2026-12-19T21:16:15.549Z |
| 17 | User | `ecfffab0-0c2b-446f-a009-3fc06cef536b` | 2026-12-19T21:17:36.180Z |
| 18 | Assistant | `064ab640-6c1a-428f-9e86-d3d1dafc773b` | 2026-12-19T21:17:37.440Z |
| 19 | User | `7c8d76f7-682f-4f7d-ac49-80ffa9e05e96` | 2026-12-19T21:19:24.488Z |
| 20 | Assistant | `e3105b6a-c5d3-4335-9839-fa293f7fd804` | 2026-12-19T21:19:31.105Z |
| 21 | User | `ca8e6325-3912-4897-9116-0e49f6565458` | 2026-12-19T21:22:05.356Z |
| 22 | Assistant | `3ef92712-1865-47a9-91c7-539a1ecc0410` | 2026-12-19T21:22:06.661Z |

## Markdown/raw fidelity

All 22 Markdown sections match the selected active raw ancestry by role and complete body, in exact order. Eighteen tool nodes and 22 empty assistant nodes are not rendered as visible Markdown sections. One visually hidden nonempty assistant node duplicates the final visible assistant response exactly and is not an omitted independent decision.

## Timestamp qualification

Three adjacent timestamp inversions occur among assistant/tool activity. They do not affect ancestry integrity or visible message order. Parent links and selected current_node ancestry, not timestamp sorting, define source-local chronology.
