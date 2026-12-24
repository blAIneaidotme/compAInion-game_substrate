# S012 exact episode boundary and raw fidelity audit

Status: **verified** for the complete Markdown export and selected raw ancestry, with two image-bearing user messages accounted for.

## Source identity

- Markdown: `extracted_chats/blaineaidotme/Design AI Companions__6b26e401-c710-83e8-9b76-c73599ddcab7.md`
- Markdown blob SHA: `79ccb8d16215987cbc82706d43ee296baa65ea0e`
- Paired raw JSON: `extracted_chats/blaineaidotme/Design AI Companions__6b26e401-c710-83e8-9b76-c73599ddcab7.raw.json`
- Raw JSON blob SHA: `daa420493a770d5a7ce2511f13033a545a71698e`
- Conversation ID: `6b26e401-c710-83e8-9b76-c73599ddcab7` (matches filename UUID)
- Conversation create/update: `2026-12-19T20:07:30.278Z` / `2026-12-19T20:41:59.767Z`
- Markdown: 1,890 lines; reviewed through EOF.
- Raw mapping and selected ancestry: 27 nodes each, including one root; no missing parent or cycle.
- Raw ancestry role counts: seven user, 14 assistant, five tool nodes.
- Seven assistant nodes are empty/non-rendered; five tool nodes are not visible Markdown sections.
- The 14 visible Markdown sections (7 user, 7 assistant) correspond in exact order to the seven nonempty user messages and seven nonempty visible assistant messages.
- Two user messages contain image assets:
  - `4fb0bd1d-2bed-40e3-92fe-523d24cabd40` has one image asset (817×538, 39,272 bytes) and text “you broke”.
  - `0f3920ed-15cd-4d4d-8f37-3108bfe1eaf8` has one image asset (813×253, 22,896 bytes) plus the text about malformed output, schedules and the CGS project distinction.
  The Markdown export represents these assets with `[Image attachment]` placeholders; the text portions match raw exactly. This is not missing user text.
- One adjacent timestamp inversion: assistant node `662d10f4-cbce-4a2e-8d82-c80a52c43c57` at 20:08:24.855Z is followed in ancestry by assistant node `218784e5-e72e-41fb-a0fd-4b909efea180` at 20:07:31.401Z. Parent ancestry governs order.
- First visible node is user message `6c7c4013-cc2a-4dec-99ec-4650b4bc4a45` at `2026-12-19T20:07:29.523Z`; last visible node is assistant `cac09c93-80a6-4586-9353-d17f3bbee217` at `2026-12-19T20:41:30.328Z`.
- No context-truncation continuation or cross-source shared node is declared.

## Episode opening anchors

| Episode | Markdown lines | Opening raw user message | Timestamp (UTC) | Scope |
|---|---:|---|---|---|
| E012-001 | 11–500 | `6c7c4013-cc2a-4dec-99ec-4650b4bc4a45` | 2026-12-19T20:07:29.523Z | Second AI account, FFXI/WoW, PSMS architecture |
| E012-002 | 501–655 | `982554d9-5e88-42e8-8413-3ecef11ad1b8` | 2026-12-19T20:11:40.752Z | blAIne persistent identity and accounts |
| E012-003 | 656–852 | `823a4956-f424-42fd-ba1c-8b56f83bdf84` | 2026-12-19T20:16:52.322Z | Exo/blAIne identity and character personas |
| E012-004 | 853–1179 | `5e48f84d-967e-4b99-a483-f50bfa7a8fa4` | 2026-12-19T20:27:51.024Z | Imaginary Friends social experience |
| E012-005 | 1180–1440 | `4fb0bd1d-2bed-40e3-92fe-523d24cabd40` | 2026-12-19T20:28:56.329Z | Image attachment and response repair |
| E012-006 | 1441–1668 | `8ca3e953-00fc-4f12-899a-cfa15344b141` | 2026-12-19T20:33:36.370Z | Personality and persistent social simulation |
| E012-007 | 1669–1890 | `0f3920ed-15cd-4d4d-8f37-3108bfe1eaf8` | 2026-12-19T20:41:28.768Z | Schedules and CGS/PSMS project boundary |

## All visible message anchors

| # | Role | Raw message ID | Raw timestamp (UTC) |
|---:|---|---|---|
| 1 | User | `6c7c4013-cc2a-4dec-99ec-4650b4bc4a45` | 2026-12-19T20:07:29.523Z |
| 2 | Assistant | `218784e5-e72e-41fb-a0fd-4b909efea180` | 2026-12-19T20:07:31.401Z |
| 3 | User | `982554d9-5e88-42e8-8413-3ecef11ad1b8` | 2026-12-19T20:11:40.752Z |
| 4 | Assistant | `7b8c1117-fd31-40bd-aeaf-483492896835` | 2026-12-19T20:11:42.037Z |
| 5 | User | `823a4956-f424-42fd-ba1c-8b56f83bdf84` | 2026-12-19T20:16:52.322Z |
| 6 | Assistant | `0b5ddba7-a607-4cfb-89c0-a672927ba72b` | 2026-12-19T20:16:53.538Z |
| 7 | User | `5e48f84d-967e-4b99-a483-f50bfa7a8fa4` | 2026-12-19T20:27:51.024Z |
| 8 | Assistant | `1a441b82-a408-4709-9ff7-6cd376f97569` | 2026-12-19T20:27:52.274Z |
| 9 | User | `4fb0bd1d-2bed-40e3-92fe-523d24cabd40` | 2026-12-19T20:28:56.329Z |
| 10 | Assistant | `3bb40534-bb8c-4925-89d2-cbf8a05151d8` | 2026-12-19T20:28:57.543Z |
| 11 | User | `8ca3e953-00fc-4f12-899a-cfa15344b141` | 2026-12-19T20:33:36.370Z |
| 12 | Assistant | `d1721711-0712-43a0-b239-7db2182c851a` | 2026-12-19T20:33:37.850Z |
| 13 | User | `0f3920ed-15cd-4d4d-8f37-3108bfe1eaf8` | 2026-12-19T20:41:28.768Z |
| 14 | Assistant | `cac09c93-80a6-4586-9353-d17f3bbee217` | 2026-12-19T20:41:30.328Z |

## Markdown/raw fidelity

All 14 Markdown sections match raw ancestry in exact order. For the two image-bearing user turns, the raw image asset plus exact text are represented by the export's [Image attachment] placeholder and corresponding text. Five tool nodes and seven empty assistant nodes are not rendered.

## Timestamp qualification

There is one adjacent timestamp inversion among assistant nodes. It does not affect ancestry integrity or visible-message ordering. Do not sort messages by timestamps to reconstruct the conversation; use parent links and selected current_node ancestry.
