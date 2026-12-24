# S033 exact episode boundary and raw fidelity audit

Status: **verified** for the complete Markdown export and selected raw ancestry.

## Source identity

- Markdown: `extracted_chats/blainesmith.33/FFXI Architecture Context (7)_6b2787b1-c918-83e8-b81a-236c283d019a.md`
- Markdown blob SHA: `7366f9dbf44186b85b168b606b114fca036b921a`
- Paired raw JSON: `extracted_chats/blainesmith.33/FFXI Architecture Context (7)_6b2787b1-c918-83e8-b81a-236c283d019a.raw.json`
- Raw JSON blob SHA: `4ea52bfca044b6e7594d84b5b8dcad948f3d8dc7`
- Conversation ID: `6b2787b1-c918-83e8-b81a-236c283d019a` (matches filename UUID)
- Conversation create/update: `2026-12-20T07:45:54.304Z` / `2026-12-20T08:07:24.300Z`
- Markdown: 1,175 lines; reviewed through EOF.
- Raw mapping and selected ancestry: 40 nodes each, including one root; no missing parent or cycle.
- Selected ancestry contains 39 message nodes: 18 user and 21 assistant.
- Two empty assistant nodes are not rendered: `655b975c-0462-47fa-833b-c0d4d0304c56` (2026-12-20T07:54:33.461Z) and `deb4fe6d-f9af-429d-8a5e-ca170747b700` (2026-12-20T08:03:15.958Z).
- The 37 visible Markdown sections (18 user, 19 assistant) match the corresponding raw messages by role, complete body and order: **37/37 exact matches**. One annotation-bearing user message differs only by the Markdown export omitting the leading separator newline after the section heading; after normalizing that formatting newline, its full body matches exactly.
- No adjacent timestamp inversions in the selected ancestry.
- First visible node is shared assistant message `006392f4-deec-44f5-ab49-c5665070a308` at `2026-12-20T07:45:29.709Z`; first independent user node is `a2fec8ff-2aea-4559-bb5d-1fbe1c967520` at `2026-12-20T07:45:54.484Z`. Last visible node is assistant `1804b8d5-6798-4ca6-ba57-91ffd1d61396` at `2026-12-20T08:07:17.108Z`.

## Episode opening anchors

| Episode | Markdown lines | Opening raw user message | Timestamp (UTC) | Scope |
|---|---:|---|---|---|
| E033-001 | 36–65 | `a2fec8ff-2aea-4559-bb5d-1fbe1c967520` | 2026-12-20T07:45:54.484Z | Recent-events argument schema |
| E033-002 | 67–135 | `26410185-a5be-46f9-a3d6-0f6ea703b176` | 2026-12-20T07:46:26.145Z | Follow zone/distance/coordinate prerequisites |
| E033-003 | 136–243 | `fb77c660-62fa-4580-9a6a-0749fd20fe37` | 2026-12-20T07:47:08.320Z | Schema/freshness/setter tests and 20-test pass |
| E033-004 | 245–437 | `aac5a447-50ec-4d77-85f2-987278b5f4dc` | 2026-12-20T07:48:19.262Z | Coordinate cases and deterministic clocks |
| E033-005 | 438–600 | `e362430c-dcb9-46b5-a506-91a0a40f2c9e` | 2026-12-20T07:52:47.226Z | Parser/shutdown hardening and tests |
| E033-006 | 601–737 | `4746e7f0-9fe6-44f0-bfae-e00058f18bb6` | 2026-12-20T07:54:30.769Z | Coordinate robustness and capability/setter agreement |
| E033-007 | 739–924 | `b84481ad-eda2-41ac-a97d-e3c0d386fe68` | 2026-12-20T07:58:18.351Z | First milestone report and offline validation |
| E033-008 | 926–1077 | `f31fe89c-2a82-4264-b0cf-ea32b12ef2fe` | 2026-12-20T08:03:14.127Z | Control Contract Validation authorization and Phase 1 assignment |
| E033-009 | 1079–1111 | `544ca80e-9d1c-4c1a-bd43-d80f9e6f68fe` | 2026-12-20T08:03:52.443Z | Inspection-only audit begins |
| E033-010 | 1113–1175 | `39d3e855-a9a1-4ebe-9e62-6079909a9efa` | 2026-12-20T08:07:15.757Z | PSMS server command console concept |

## All visible message anchors

| # | Role | Raw message ID | Raw timestamp (UTC) |
|---:|---|---|---|
| 1 | Assistant (shared with S032) | `006392f4-deec-44f5-ab49-c5665070a308` | 2026-12-20T07:45:29.709Z |
| 2 | User | `a2fec8ff-2aea-4559-bb5d-1fbe1c967520` | 2026-12-20T07:45:54.484Z |
| 3 | Assistant | `5352f2ae-3872-4a13-90f0-cc718dc56378` | 2026-12-20T07:45:55.402Z |
| 4 | User | `26410185-a5be-46f9-a3d6-0f6ea703b176` | 2026-12-20T07:46:26.145Z |
| 5 | Assistant | `e6589d13-b5c2-4b18-9fae-f857c012d784` | 2026-12-20T07:46:27.275Z |
| 6 | User | `fb77c660-62fa-4580-9a6a-0749fd20fe37` | 2026-12-20T07:47:08.320Z |
| 7 | Assistant | `3c314f73-0a18-4eac-b88b-157c5d0ba3aa` | 2026-12-20T07:47:09.364Z |
| 8 | User | `13314337-277d-426c-b60b-ee634846621d` | 2026-12-20T07:47:36.231Z |
| 9 | Assistant | `8ac48f4d-db41-4f8f-abea-0d76e596f477` | 2026-12-20T07:47:37.156Z |
| 10 | User | `aac5a447-50ec-4d77-85f2-987278b5f4dc` | 2026-12-20T07:48:19.262Z |
| 11 | Assistant | `2695975f-a70d-4ade-8129-a65b3bf808da` | 2026-12-20T07:48:20.192Z |
| 12 | User | `98f3d37d-02da-49d6-98f3-f9a558be33b7` | 2026-12-20T07:49:11.641Z |
| 13 | Assistant | `80a8a269-5bc2-4751-a452-8c3d5037a9ea` | 2026-12-20T07:49:12.677Z |
| 14 | User | `84cdc0cb-d16e-4ce8-b043-80c1c25ecd1b` | 2026-12-20T07:50:11.639Z |
| 15 | Assistant | `0662c597-880b-4b35-99a5-52ecd0bd4f30` | 2026-12-20T07:50:12.736Z |
| 16 | User | `95d63dd0-d2d5-4e78-afe0-d80ba264e5d8` | 2026-12-20T07:50:52.703Z |
| 17 | Assistant | `697baad9-b94a-4c72-a82f-38a7768ee054` | 2026-12-20T07:50:53.765Z |
| 18 | User | `4dee1ee9-d886-432d-ab2b-26f624f3f456` | 2026-12-20T07:51:22.336Z |
| 19 | Assistant | `8f87d90c-6a07-403f-9ad6-9383d0e8c495` | 2026-12-20T07:51:23.237Z |
| 20 | User | `e362430c-dcb9-46b5-a506-91a0a40f2c9e` | 2026-12-20T07:52:47.226Z |
| 21 | Assistant | `5c502d39-eff8-4349-a5c8-cef2fcd8e1ab` | 2026-12-20T07:52:48.048Z |
| 22 | User | `058e783d-8349-45df-9faa-d5b3cfa3f5c7` | 2026-12-20T07:53:30.920Z |
| 23 | Assistant | `ab63a1fb-1a3a-4ee8-96e2-332623ffa4fd` | 2026-12-20T07:53:32.067Z |
| 24 | User | `4746e7f0-9fe6-44f0-bfae-e00058f18bb6` | 2026-12-20T07:54:30.769Z |
| 25 | Assistant | `bee12e4b-5874-4c18-a340-12e9b1b565ea` | 2026-12-20T07:54:33.468Z |
| 26 | User | `794d7698-b7de-47c6-8fcf-d0e6d8727dda` | 2026-12-20T07:54:58.781Z |
| 27 | Assistant | `1beb3243-df57-45d1-b153-63375e1e8572` | 2026-12-20T07:54:59.948Z |
| 28 | User | `b84481ad-eda2-41ac-a97d-e3c0d386fe68` | 2026-12-20T07:58:18.351Z |
| 29 | Assistant | `806f52ee-d518-43ea-be94-98b5bdeb0bcc` | 2026-12-20T07:58:22.655Z |
| 30 | User | `357462cc-2fef-441a-a6df-eff487213d35` | 2026-12-20T08:01:22.041Z |
| 31 | Assistant | `e7325cb2-3080-4622-9222-4ac14316a957` | 2026-12-20T08:01:23.087Z |
| 32 | User | `f31fe89c-2a82-4264-b0cf-ea32b12ef2fe` | 2026-12-20T08:03:14.127Z |
| 33 | Assistant | `b7ea3a49-a1dc-4d27-bfa3-a6957349e4b3` | 2026-12-20T08:03:15.963Z |
| 34 | User | `544ca80e-9d1c-4c1a-bd43-d80f9e6f68fe` | 2026-12-20T08:03:52.443Z |
| 35 | Assistant | `3996b94d-d8cd-4e09-9763-ef62712a389d` | 2026-12-20T08:03:53.313Z |
| 36 | User | `39d3e855-a9a1-4ebe-9e62-6079909a9efa` | 2026-12-20T08:07:15.757Z |
| 37 | Assistant | `1804b8d5-6798-4ca6-ba57-91ffd1d61396` | 2026-12-20T08:07:17.108Z |

## Markdown/raw fidelity

All 37 Markdown sections match the selected raw ancestry by role and complete body, in exact order after normalizing one leading separator newline in the annotation-bearing user message. Two empty assistant nodes are present in raw ancestry but not rendered as visible Markdown sections; they are not missing visible turns.

## Cross-source shared-node overlap with S032

Raw assistant message `006392f4-deec-44f5-ab49-c5665070a308`, timestamped `2026-12-20T07:45:29.709Z`, is the exact same response as S032's final assistant node. In S032 it is parented to user node `90df734f-bc73-436a-a44d-4bd0aa7454ee`; in S033 it is parented directly to root `b4bc4849-a6f2-4ae7-8e86-a0e003b18696`. S033's raw `context_truncation_continuation` explicitly names S032 and this boundary. Count the shared assistant response once, not as two independent turns. S033's first independent user turn is `a2fec8ff-2aea-4559-bb5d-1fbe1c967520` at 07:45:54.484Z.

## Timestamp qualifications

Conversation create_time is 2026-12-20T07:45:54.304Z; the first independent user message follows 0.180 seconds later. The shared assistant continuation predates conversation create_time by about 25 seconds. There are no adjacent timestamp inversions in the selected ancestry.
