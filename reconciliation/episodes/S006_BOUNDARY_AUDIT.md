# S006 exact episode boundary and raw fidelity audit

Status: **verified** for the complete Markdown export and selected raw ancestry, including the shared S005 assistant continuation node.

## Source identity

- Markdown: `extracted_chats/blaineai.me/Welcome to ChatGPT (6)_6b288d40-f734-83e8-89b9-4a7721fad24a.md`
- Markdown blob SHA: `16cdbd3c7ed0d9cf9eb0d662830204be20b8760c`
- Paired raw JSON: `extracted_chats/blaineai.me/Welcome to ChatGPT (6)_6b288d40-f734-83e8-89b9-4a7721fad24a.raw.json`
- Raw JSON blob SHA: `c82c2456d92490be36c969cf48488598c5195961`
- Conversation ID: `6b288d40-f734-83e8-89b9-4a7721fad24a`
- Conversation create/update: `2026-12-21T02:21:53.988Z` / `2026-12-21T04:12:00.997Z`
- Markdown: 1326 lines; reviewed through EOF.
- Raw mapping and selected ancestry: 54 nodes; 54 ancestry nodes including one root.
- Raw ancestry roles: 21 user, 32 assistant; 0 tool.
- Assistant channels: 22 final and 10 channel-null/non-rendered.
- Visible Markdown: 43 sections (21 user, 22 assistant final); all 43 match raw by role, complete body and order.
- Off-branch nodes: 0; missing parents/cycles: 0.
- Timestamp inversions: 2.
- Image attachments: none detected.
- First visible node: shared assistant final `21bfaf22-9f92-48db-aec1-bca3dee3d1c5` at `2026-12-21T02:07:49.396Z`.
- Last visible assistant: `faad3067-102b-4855-bb1d-1b9d6930b90b` at `2026-12-21T04:11:28.454Z`.

## Shared-node continuation boundary with S005

S005's final visible assistant response and S006's opening visible assistant response are the same raw message node `21bfaf22-9f92-48db-aec1-bca3dee3d1c5` at `2026-12-21T02:07:49.396Z`. The message body and timestamp are identical. S006 retains the raw ancestry's distinct parent path. Count this as one continuation response, not two independent responses.

## Episode opening anchors

| Episode | Markdown lines | Opening user message | Scope |
|---|---:|---|---|
| E006-001 | 10–294 | `5c2adc1f-ca5a-447a-b621-e46ee4944d5f` | Emergency Cure live test, recovery interruption/resumption and aggro concern |
| E006-002 | 295–529 | `4ac75e8d-b35c-4864-8b15-b14f77d4ccb1` | HP/MP and position observation latency; packet-based data-path diagnosis |
| E006-003 | 530–650 | `c9456e20-6b56-4e03-bf7e-45ffcc20af22` | Three-second position freshness objection and Codex optimization task |
| E006-004 | 651–776 | `5dcaf5e7-06eb-49d0-a952-bc2881060afa` | One-second position retry implementation, test results and live command reminder |
| E006-005 | 777–890 | `0b87a065-1631-4894-b40d-c19f9f14a8be` | Six-second MP recognition complaint; zone-transition issue and movement-command question |
| E006-006 | 891–1056 | `26a4abf5-1730-4054-9bfb-8109a9936e2b` | Vitals-path diagnosis and recovery-entry fix; 170 tests; restart and GUI desire |
| E006-007 | 1057–1233 | `296842d2-fe68-49d9-9eef-c545b3783f8b` | Live retest; apparent follow failure and stale observation messages |
| E006-008 | 1234–1326 | `dfd10892-5f56-4b56-bda5-5db6a3b355b5` | Diagnostic capture proves cast holds released; KO disabled follow; stale position/vitals gates |

## All visible message anchors

| # | Role | Raw message ID | Timestamp (UTC) | Markdown line |
|---:|---|---|---:|---:|
| 1 | assistant | `21bfaf22-9f92-48db-aec1-bca3dee3d1c5` | 2026-12-21T02:07:49.396Z | 10 |
| 2 | user | `5c2adc1f-ca5a-447a-b621-e46ee4944d5f` | 2026-12-21T02:22:33.997Z | 24 |
| 3 | assistant | `c8b5d74c-d760-4c18-b8aa-aa2f5d84512a` | 2026-12-21T02:22:37.244Z | 28 |
| 4 | user | `d9b13687-776f-41b4-8e23-391234541626` | 2026-12-21T02:31:26.946Z | 45 |
| 5 | assistant | `a2785d4f-dd09-4388-961c-3f7bd07093cb` | 2026-12-21T02:31:27.622Z | 49 |
| 6 | user | `d1c017ce-ec4a-4ddf-a904-9a9f80520a50` | 2026-12-21T02:32:22.826Z | 67 |
| 7 | assistant | `767d804a-d52f-45b0-8558-025a5dd407bc` | 2026-12-21T02:32:23.680Z | 253 |
| 8 | user | `4ac75e8d-b35c-4864-8b15-b14f77d4ccb1` | 2026-12-21T02:33:52.223Z | 295 |
| 9 | assistant | `7a124f6a-54bf-44cc-82b5-96ad84b36738` | 2026-12-21T02:33:55.367Z | 299 |
| 10 | user | `afa547c8-ae55-4396-a405-393ecc1b5783` | 2026-12-21T02:35:06.329Z | 360 |
| 11 | assistant | `94fc1b7c-5ac9-497d-9ac3-91cd262f6661` | 2026-12-21T02:35:06.915Z | 364 |
| 12 | user | `0fd334e4-a05f-4d44-8f45-df3c28df77a1` | 2026-12-21T02:39:32.942Z | 397 |
| 13 | assistant | `75fb8457-6290-472a-ab57-d890b5da3979` | 2026-12-21T02:39:33.750Z | 401 |
| 14 | user | `cade2672-2026-4628-8717-da43dde2b866` | 2026-12-21T02:40:14.793Z | 418 |
| 15 | assistant | `16962eb7-4488-408e-9493-e746bdc87f8b` | 2026-12-21T02:40:15.574Z | 422 |
| 16 | user | `d6abd319-3c0d-4bd3-ac54-ef68beaed95f` | 2026-12-21T02:50:42.884Z | 441 |
| 17 | assistant | `dbffda42-7520-407a-a753-6ccd52624493` | 2026-12-21T02:50:44.272Z | 488 |
| 18 | user | `c9456e20-6b56-4e03-bf7e-45ffcc20af22` | 2026-12-21T02:51:47.978Z | 530 |
| 19 | assistant | `693c08dd-d46c-4e4a-9847-41fee368c46d` | 2026-12-21T02:51:49.061Z | 534 |
| 20 | user | `0ed0bb08-9409-4628-a5e9-875d32aee1be` | 2026-12-21T02:52:17.279Z | 554 |
| 21 | assistant | `f30a0088-deec-4d55-997a-58b44b0e8516` | 2026-12-21T02:52:18.001Z | 558 |
| 22 | user | `5dcaf5e7-06eb-49d0-a952-bc2881060afa` | 2026-12-21T03:07:40.315Z | 651 |
| 23 | assistant | `e78afb69-54df-45b7-9fac-ca5e41966bbe` | 2026-12-21T03:07:41.343Z | 692 |
| 24 | user | `66fb0c6d-545d-4858-b65f-ad5a3c441fef` | 2026-12-21T03:10:53.082Z | 742 |
| 25 | assistant | `fa874886-0a27-49b1-a811-1b293e7d10ba` | 2026-12-21T03:10:58.111Z | 746 |
| 26 | user | `0b87a065-1631-4894-b40d-c19f9f14a8be` | 2026-12-21T03:21:12.807Z | 777 |
| 27 | assistant | `6287bbb1-7836-4289-bed6-cf2529b9adc4` | 2026-12-21T03:21:14.810Z | 781 |
| 28 | user | `7780c613-0f61-400b-a111-3ffaeba5af97` | 2026-12-21T03:29:56.344Z | 827 |
| 29 | assistant | `7e155bd1-a5ed-49fd-8b51-d74ba13d9e08` | 2026-12-21T03:29:57.269Z | 831 |
| 30 | user | `622fb183-b9fa-40fa-ba67-5793daa4b57d` | 2026-12-21T03:31:08.736Z | 860 |
| 31 | assistant | `93888295-41f2-416b-b68f-d4beb0d0642c` | 2026-12-21T03:31:10.180Z | 864 |
| 32 | user | `97edceb3-9bde-44f5-9303-5dcacd5e5b16` | 2026-12-21T03:31:39.141Z | 872 |
| 33 | assistant | `93674a25-dfc2-48ab-9f89-76a559ecff7a` | 2026-12-21T03:31:39.934Z | 876 |
| 34 | user | `26a4abf5-1730-4054-9bfb-8109a9936e2b` | 2026-12-21T03:32:09.228Z | 891 |
| 35 | assistant | `d8d5a614-1dec-4112-99c2-3002f68840e2` | 2026-12-21T03:32:10.248Z | 940 |
| 36 | user | `c718384b-6df8-4798-92a0-609eee27621b` | 2026-12-21T03:34:06.003Z | 995 |
| 37 | assistant | `879b15d6-4d3c-4d95-b05b-f986a50c0aa2` | 2026-12-21T03:34:06.873Z | 999 |
| 38 | user | `86ffde0d-18c8-4f87-896a-6607074a6a10` | 2026-12-21T03:34:57.421Z | 1013 |
| 39 | assistant | `965d0139-2ac7-4511-9cdd-e5ac23fb4d8d` | 2026-12-21T03:34:59.539Z | 1017 |
| 40 | user | `296842d2-fe68-49d9-9eef-c545b3783f8b` | 2026-12-21T03:59:38.660Z | 1057 |
| 41 | assistant | `a19a5741-eacf-48be-94f2-fc257b284956` | 2026-12-21T03:59:42.422Z | 1168 |
| 42 | user | `dfd10892-5f56-4b56-bda5-5db6a3b355b5` | 2026-12-21T04:11:27.643Z | 1234 |
| 43 | assistant | `faad3067-102b-4855-bb1d-1b9d6930b90b` | 2026-12-21T04:11:28.454Z | 1301 |

## Markdown/raw fidelity

All 43 visible Markdown sections match selected raw ancestry by role, complete body and order. Non-final assistant and tool nodes are retained in raw ancestry but not rendered as ordinary Markdown sections. No missing parents, cycles, off-branch nodes or image placeholders. Two raw timestamp inversions are preserved as source metadata anomalies, not treated as graph corruption.


## Shared assistant continuation boundary with S007

S006's final visible assistant response and S007's opening visible assistant response are the same raw message node `faad3067-102b-4855-bb1d-1b9d6930b90b` at `2026-12-21T04:11:28.454Z`. The body and timestamp are identical; S006 parent is `dfd10892-5f56-4b56-bda5-5db6a3b355b5`, S007 parent is `c15ac8db-ef38-4634-867e-2d22402d87f6`. It is one continuation response, not two independent assistant messages. Full paired audit: `reconciliation/episodes/S007_BOUNDARY_AUDIT.md`.
