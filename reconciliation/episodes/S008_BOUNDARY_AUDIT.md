# S008 exact episode boundary and raw fidelity audit

Status: **verified** for the complete Markdown export and selected raw ancestry. One unselected assistant branch node is retained and explicitly distinguished from the active transcript.

## Source identity

- Markdown: `extracted_chats/blaineai.me/Welcome to ChatGPT (8)_6b28b064-ddd4-83e8-a918-d0ea08dda047.md`
- Markdown blob SHA: `d1b4ce9d5df505d63788bd617e3211d42453fb1f`
- Paired raw JSON: `extracted_chats/blaineai.me/Welcome to ChatGPT (8)_6b28b064-ddd4-83e8-a918-d0ea08dda047.raw.json`
- Raw JSON blob SHA: `52006173eb909b56a60607915a6fdf678b5bd1fd`
- Conversation ID: `6b28b064-ddd4-83e8-a918-d0ea08dda047`
- Conversation create/update: `2026-12-21T04:51:49.512Z` / `2026-12-21T04:59:25.622Z`
- Markdown: 830 lines; reviewed through EOF.
- Raw mapping: 16 nodes; selected current ancestry: 15 nodes including one root.
- Selected ancestry roles: 5 user, 9 assistant; no tool nodes.
- Assistant channels: 6 final and 3 channel-null/non-rendered.
- Visible Markdown: 11 sections (5 user, 6 assistant final); all 11 match raw by role, complete body and order.
- Off-branch nodes: 1; missing parents/cycles: 0.
- Timestamp inversions: 0.
- Image attachments: none detected.

## Off-branch node

The raw mapping contains one unselected assistant final node `7eea3fc9-284d-400d-9447-052963da62c8`, parented to user message `3f60e3ed-392b-46e0-96a4-d5acb6c6b1c8`. It is an alternate assistant response continuing the broader multi-game framing. It is not on `current_node` ancestry and does not appear in the visible Markdown export. It is excluded from visible-message fidelity counts, but retained here as a raw branch artifact.

## Shared continuation boundary with S007

S007's final visible assistant response and S008's opening visible assistant response are the same raw message node `e90287f7-6abb-4b08-8192-d05a9a30ef53` at `2026-12-21T04:49:47.498Z`. The body and timestamp are identical; S007 parent is `00653b3f-2cb6-4ee3-aa72-91709c7a6c97`, S008 parent is `eae8e74b-aad2-401f-b79d-0fb8b7709a45`. Count as one continuation response, not two independent messages.

## Episode opening anchors

| Episode | Markdown lines | Opening user message | Scope |
|---|---:|---|---|
| E008-001 | 10–109 | Shared assistant node `e90287f7-6abb-4b08-8192-d05a9a30ef53` | Shared-core portability discussion; continuation from S007 |
| E008-002 | 110–215 | `3f60e3ed-392b-46e0-96a4-d5acb6c6b1c8` | User corrects architecture framing and restores focus to existing FFXI project |
| E008-003 | 216–375 | `389b742e-1157-4813-ae03-12c9dce2d90b` | Annotated Codex prompt to resolve pinned server protocol and implement only evidence-backed safe improvement |
| E008-004 | 376–437 | `89396bd5-6ce0-486a-b64e-e37da63e5ae2` | Server source unavailable; fallback healing path and regression tests |
| E008-005 | 438–722 | `96879210-cad9-47f8-b787-0d9853e00dd1` | Live follow/heal/recovery/emergency Cure capture |
| E008-006 | 723–830 | Shared transcript assistant continuation | Interpretation of live capture and next timing question |

## All visible message anchors

| # | Role | Raw message ID | Timestamp (UTC) | Markdown lines |
|---:|---|---|---|---:|
| 1 | assistant | `e90287f7-6abb-4b08-8192-d05a9a30ef53` | 2026-12-21T04:49:47.498Z | 10–109 |
| 2 | user | `3f60e3ed-392b-46e0-96a4-d5acb6c6b1c8` | 2026-12-21T04:51:51.025Z | 110–160 |
| 3 | assistant | `53202d32-d5ad-43e0-8ffb-ed52db79ca68` | 2026-12-21T04:51:58.800Z | 161–194 |
| 4 | user | `6626b036-8d59-4c09-95e6-3615cbdc2b08` | 2026-12-21T04:52:35.444Z | 195–198 |
| 5 | assistant | `4b34154d-9888-4e94-9410-261d30dac25d` | 2026-12-21T04:52:36.628Z | 199–215 |
| 6 | user | `389b742e-1157-4813-ae03-12c9dce2d90b` | 2026-12-21T04:53:51.153Z | 216–226 |
| 7 | assistant | `52d960e8-d9fc-49d8-b8d1-e21cbbaa1d08` | 2026-12-21T04:53:52.198Z | 227–375 |
| 8 | user | `89396bd5-6ce0-486a-b64e-e37da63e5ae2` | 2026-12-21T04:58:08.996Z | 376–402 |
| 9 | assistant | `968a8231-6d0d-4213-8692-6f215faca4fc` | 2026-12-21T04:58:10.073Z | 403–437 |
| 10 | user | `96879210-cad9-47f8-b787-0d9853e00dd1` | 2026-12-21T04:59:11.692Z | 438–722 |
| 11 | assistant | `9298b6d9-2601-4de1-b8b4-84814b5194fd` | 2026-12-21T04:59:18.745Z | 723–830 |

## Markdown/raw fidelity

All 11 visible Markdown sections match selected raw ancestry by role, complete body and order. The raw mapping has one additional unselected assistant final branch, excluded from the active transcript. No missing parents, cycles or timestamp inversions. No tool nodes or image attachments in selected ancestry.
