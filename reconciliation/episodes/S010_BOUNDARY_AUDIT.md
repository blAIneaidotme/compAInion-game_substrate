# S010 exact episode boundary and raw fidelity audit

Status: **verified for all text-bearing visible messages**; 11 attachment-only user turns are present in raw metadata but omitted from the Markdown message bodies. Two off-branch nodes and 16 raw timestamp inversions are preserved as source facts.

## Source identity

- Markdown: `extracted_chats/blaineaidotme/CGS Architecture Assessment_6b2add21-6578-83e8-aa53-c15ad02a807c.md`
- Markdown blob SHA: `ef54a40cafd7d00082c62bc2e07d8048a0b239c5`
- Markdown size/lines: 650,072 UTF-8 characters; 15,251 lines.
- Paired raw JSON: `extracted_chats/blaineaidotme/CGS Architecture Assessment_6b2add21-6578-83e8-aa53-c15ad02a807c.raw.json`
- Raw JSON blob SHA: `4e60c29561d4489d5578dd3d88a4915a0b72664d`
- Conversation ID: `6b2add21-6578-83e8-aa53-c15ad02a807c`
- Conversation create/update: `2026-12-22T20:27:13.945Z` / `2026-12-23T06:45:49.299Z`
- Raw mapping: 514 nodes; selected current ancestry: 512 nodes including one root.
- Selected ancestry roles: 118 user, 271 assistant, 122 tool.
- Assistant channels: 117 final, 47 commentary, 107 channel-null/other.
- Visible transcript selection: 235 messages — 118 user and 117 assistant final.
- 11 user turns are attachment-only with empty text bodies; the remaining 224 text-bearing messages match the Markdown sequentially in ancestry order after normalizing export line endings and the final trailing space on one user message.
- The Markdown export has 0 role headings, but nested Markdown headings within messages make heading counts unsuitable as message counts. Sequential raw-body matching is the fidelity test.
- Off-branch nodes: 2; missing parents/cycles: 0.
- Timestamp inversions: 16; ancestry order, not timestamp sorting, governs source chronology.
- No image attachments in the selected ancestry.

## Attachment-only user turns omitted from Markdown body text

Raw JSON records 13 attachments across 12 user turns. The Markdown export does not include the attachment payloads as message bodies. The attachments are listed here because their content cannot be verified from this paired export alone:

| Attachment | Bytes | MIME |
|---|---:|---|
| `Pasted text(10).txt` | 24727 | text/plain |
| `Pasted text(20261222-203254).txt` | 10987 | text/plain |
| `Pasted text(20261222-203406).txt` | 34811 | text/plain |
| `Pasted text(20261222-203507).txt` | 24727 | text/plain |
| `REPOSITORY-ARCHITECTURE-RECONCILIATION.md` | 20465 | text/markdown |
| `CGS-ARCH-001.md` | 14264 | text/markdown |
| `COMPANION-DATA-LIFECYCLE-POLICY.md` | 29748 | text/markdown |
| `COMPANION-DATA-LIFECYCLE-POLICY(1).md` | 45281 | text/markdown |
| `COMPANION-DATA-LIFECYCLE-POLICY(2).md` | 45281 | text/markdown |
| `COMPANION-DATA-LIFECYCLE-POLICY(3).md` | 60871 | text/markdown |
| `CGS-DATA-002-SYNTHETIC-VALIDATION.md` | 11678 | text/markdown |
| `CGS-DATA-003-D03-PRIVACY-DISCLOSURE-CONTRACT.md` | 30574 | text/markdown |
| `CGS-KNOW-001-KNOWLEDGE-CLAIM-PACKAGE-CONTRACT.md` | 41108 | text/markdown |

These include the pasted second-engineering-pass material, uploaded architecture/reconciliation documents, multiple lifecycle-policy revisions, the synthetic validation report, the D03 privacy contract, and the CGS-KNOW-001 contract. Some contents are described or summarized later in the conversation, but those summaries are not substitutes for the original attachment bytes. A Library search for the first pasted attachment by its exact name returned no result; no attachment payload was found in the paired Markdown/raw files or repository path inspected. Treat the original attachments as an explicit evidence gap unless recovered from the user's source archive.

## Raw branch and timestamp anomalies

The two off-branch nodes form an alternate continuation after assistant node `99c628d8-e43e-4350-9178-fc412e43ef85`:

- Off-branch user `bbb2156b-0125-4cc4-8a42-3acf484fc475` at `2026-12-23T06:45:18.464Z`.
- Its alternate assistant final `13ad10f4-6f7d-40c7-866f-88846f6e0948` at `2026-12-23T06:45:19.968Z`.

The active branch instead proceeds from the same preceding assistant node to user `bbb21164-5a1f-4e35-ad6b-0be208c0298d` and assistant final `4cf12ddf-249c-4644-8182-bf5db1bf169e`. The alternate branch is not part of the current Markdown transcript and is excluded from visible-message counts.

The 16 ancestry timestamp inversions are:

| Previous node | Next node | Previous time (UTC) | Next time (UTC) |
|---|---|---|---|
| `3f3dca9e-c39f-495d-9a0b-f52020e4414f` | `e6632291-fc33-4b24-a7a5-6832fba94d1a` | 2026-12-22T20:36:03.647Z | 2026-12-22T20:35:25.433Z |
| `2af8e5cc-0780-4648-9235-b330ab6f8e2e` | `943ece6e-8608-43e6-b9d4-62092a69529b` | 2026-12-22T20:38:38.996Z | 2026-12-22T20:37:55.155Z |
| `29218dfc-2e04-42b4-88c9-b220327a34aa` | `b51de067-db51-4fb3-b830-5ec3253e46e5` | 2026-12-22T21:41:03.511Z | 2026-12-22T21:40:46.684Z |
| `2d1181e8-0f09-4eb0-8552-77224eade13c` | `5b7bba1e-9a3d-488c-ba5a-c29307b9f51e` | 2026-12-22T22:54:10.346Z | 2026-12-22T22:54:07.173Z |
| `4c16f4e7-786c-4c5a-91e4-b3771885cba0` | `ddca0753-0b24-440c-92bb-52baa044ce39` | 2026-12-22T23:18:33.260Z | 2026-12-22T23:18:26.064Z |
| `fb51501b-2772-463e-85bd-e70b7dc028ff` | `3acbd4e5-ebff-43da-b319-68df62d679ea` | 2026-12-23T00:13:25.626Z | 2026-12-23T00:13:24.064Z |
| `1d83247f-7c9a-4da8-bf52-41923aade63f` | `794f52f3-20c8-440a-90fd-bd534db53ca7` | 2026-12-23T00:31:47.999Z | 2026-12-23T00:31:46.414Z |
| `70f895d8-2483-4822-b4f1-c9f648753c58` | `96ebc573-e627-4633-8e0a-49d8e37dd6e1` | 2026-12-23T00:44:47.396Z | 2026-12-23T00:44:44.084Z |
| `0a866032-00bc-4e6f-b58e-a431782beab5` | `04fcc482-e5b3-41cb-a32a-7602f39140e1` | 2026-12-23T03:19:31.572Z | 2026-12-23T03:19:21.903Z |
| `057261dc-ff29-412a-a19b-69ff450cca89` | `115f9544-76fb-4baf-8eb2-2c516849cbde` | 2026-12-23T03:21:02.067Z | 2026-12-23T03:20:54.975Z |
| `4081557d-8b27-48ca-be91-4a039f339854` | `b2dfc777-565c-40ea-8da1-326d365611ef` | 2026-12-23T03:21:58.440Z | 2026-12-23T03:21:50.632Z |
| `0b4b7999-ea05-4347-bd7f-83ebbdaeb0f3` | `18d8f983-5c38-45e6-8506-0f49ecdae2c6` | 2026-12-23T03:22:44.292Z | 2026-12-23T03:22:43.349Z |
| `bfcada17-0768-4b83-8705-17831f75f076` | `b65451c3-e64f-4af4-bb7e-fea954b9ecb5` | 2026-12-23T03:23:25.804Z | 2026-12-23T03:23:19.316Z |
| `d2afbf32-c16d-4ec8-974d-023d4d896041` | `1082ffb6-ee6d-40ed-a2fc-f6095f158e20` | 2026-12-23T03:25:55.803Z | 2026-12-23T03:25:35.342Z |
| `5857acab-3b01-4946-946a-35edc18eafa1` | `36ec8f0a-bf6b-465e-83bd-36f4ea54ea02` | 2026-12-23T03:59:36.875Z | 2026-12-23T03:59:25.120Z |
| `55a45745-8a59-46bb-a03b-89389b440393` | `99c628d8-e43e-4350-9178-fc412e43ef85` | 2026-12-23T06:39:12.317Z | 2026-12-23T06:39:03.106Z |

These are source timestamp anomalies, not graph corruption.

## Episode boundaries

| Episode | Markdown lines | Scope |
|---|---:|---|
| E010-001 | 10–3,532 | Architecture review, CGS-ARCH-001 v1.0/v1.1 and initial authorization |
| E010-002 | 3,533–5,081 | Persistence proof and experience provenance/integrity |
| E010-003 | 5,082–6,570 | Data lifecycle policy, transfer continuity and synthetic validation |
| E010-004 | 6,571–10,412 | D03 privacy, AI governance, knowledge/experience economy and extensions |
| E010-005 | 10,413–11,365 | CGS-KNOW-001 knowledge claim/package decisions |
| E010-006 | 11,366–12,530 | Voice presence, independent social life and playstyles |
| E010-007 | 12,531–14,603 | Activity Impedance, CRG, subscriptions and creator economy |
| E010-008 | 14,604–15,251 | AI Advisory Board method, blAIne orientation and CICS project-ingestion strategy |

## Boundary checks against adjacent sources

The selected ancestry shares only the standard `client-created-root` with S009 and S011. No actual message node is shared with either adjacent source; no preceding or following boundary audit amendment is required.

## Markdown/raw fidelity

There are 235 visible messages on the selected raw ancestry: 118 user and 117 assistant-final. Eleven user turns contain attachment metadata but no text body in raw JSON; those are omitted from the Markdown message bodies. All 224 text-bearing visible messages match Markdown in order after normalizing line endings and the trailing space at the end of one user message. The raw graph has 512 selected nodes including root, 2 off-branch nodes, no missing parents or cycles, and 16 timestamp inversions.
