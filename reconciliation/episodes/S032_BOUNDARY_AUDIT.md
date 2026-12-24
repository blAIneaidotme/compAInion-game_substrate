# S032 exact episode boundary and raw fidelity audit

Status: **verified** for the complete Markdown export and selected raw ancestry.

## Source identity

- Markdown: `extracted_chats/blainesmith.33/FFXI Architecture Context (6)_6b278597-3724-83e8-bad3-f28f56a04cc1.md`
- Markdown blob SHA: `a5bc6dba83691600dc1aedbfd651d027d6ae8873`
- Paired raw JSON: `extracted_chats/blainesmith.33/FFXI Architecture Context (6)_6b278597-3724-83e8-bad3-f28f56a04cc1.raw.json`
- Raw JSON blob SHA: `2d90a879aef1fe8711a9e6e6daa69e97e46401e6`
- Conversation ID: `6b278597-3724-83e8-bad3-f28f56a04cc1` (matches filename UUID)
- Conversation create/update: `2026-12-20T07:36:55.748Z` / `2026-12-20T07:45:41.902Z`
- Markdown: 730 lines; reviewed through EOF.
- Raw mapping and selected ancestry: 22 nodes each, including one root; no missing parent or cycle.
- Selected ancestry contains 21 message nodes: 10 user and 11 assistant.
- The 21 visible Markdown sections (10 user, 11 assistant) match the corresponding raw messages by role, complete body and order: **21/21 exact matches**.
- No empty user/assistant message nodes.
- No adjacent timestamp inversions in the selected ancestry.
- First visible node is shared assistant message `9a3b5ca2-4662-4962-b75e-e0d3b8659686` at `2026-12-20T07:36:22.688Z`; first independent user node is `74525ee8-27e0-441e-8745-b9556b1d7a51` at `2026-12-20T07:36:55.813Z`. Last visible node is assistant `006392f4-deec-44f5-ab49-c5665070a308` at `2026-12-20T07:45:29.709Z`.

## Episode opening anchors

| Episode | Markdown lines | Opening raw user message | Timestamp (UTC) | Scope |
|---|---:|---|---|---|
| E032-001 | 56–138 | `74525ee8-27e0-441e-8745-b9556b1d7a51` | 2026-12-20T07:36:55.813Z | Claim/cancel race-test correction and failure triage |
| E032-002 | 139–256 | `b75a6389-e514-4536-bdca-8bd247a68197` | 2026-12-20T07:38:08.473Z | Freshness and claimed-disconnect tests |
| E032-003 | 257–384 | `eb61f091-9a37-424b-aa06-5d87c7973fac` | 2026-12-20T07:39:15.278Z | Party acceptance semantics and shutdown join risk |
| E032-004 | 385–592 | `418e4913-3203-496c-92dd-9c39875b4c0c` | 2026-12-20T07:40:51.382Z | Bounded transport shutdown and request deadline |
| E032-005 | 593–665 | `0ae0644e-4383-4974-a059-c9916017e7d4` | 2026-12-20T07:42:23.094Z | Full test discovery and architecture documentation |
| E032-006 | 667–730 | `90df734f-bc73-436a-a44d-4bd0aa7454ee` | 2026-12-20T07:45:28.737Z | Follow capability effectiveness and position freshness |

The source's first independent user message is timestamped 2026-12-20T07:36:55.813Z, 0.065 seconds after conversation create_time.

## All visible message anchors

| # | Role | Raw message ID | Raw timestamp (UTC) |
|---:|---|---|---|
| 1 | Assistant (shared with S031) | `9a3b5ca2-4662-4962-b75e-e0d3b8659686` | 2026-12-20T07:36:22.688Z |
| 2 | User | `74525ee8-27e0-441e-8745-b9556b1d7a51` | 2026-12-20T07:36:55.813Z |
| 3 | Assistant | `4313ea9c-1a8c-4a4d-8b44-0b8e3fdad1b9` | 2026-12-20T07:36:56.849Z |
| 4 | User | `011c49e1-7bb0-4c97-a924-b30bfe989342` | 2026-12-20T07:37:28.940Z |
| 5 | Assistant | `a8898534-f952-46f5-a3b4-db2b73b2b1fb` | 2026-12-20T07:37:30.210Z |
| 6 | User | `b75a6389-e514-4536-bdca-8bd247a68197` | 2026-12-20T07:38:08.473Z |
| 7 | Assistant | `427d7862-5ddb-463e-8efc-6ad2d136acbc` | 2026-12-20T07:38:09.395Z |
| 8 | User | `eb61f091-9a37-424b-aa06-5d87c7973fac` | 2026-12-20T07:39:15.278Z |
| 9 | Assistant | `e2385fa5-756f-412c-b6d6-54d2202dc3e9` | 2026-12-20T07:39:17.069Z |
| 10 | User | `f9c0ba51-271f-4626-b632-0be4edb1497c` | 2026-12-20T07:39:40.528Z |
| 11 | Assistant | `a32e5881-6a00-47fa-972b-39ac16d626a8` | 2026-12-20T07:39:41.366Z |
| 12 | User | `418e4913-3203-496c-92dd-9c39875b4c0c` | 2026-12-20T07:40:51.382Z |
| 13 | Assistant | `0119ce4e-259d-4ecb-9f84-2ba19bdbc4ba` | 2026-12-20T07:40:52.457Z |
| 14 | User | `0c6cf72b-60ee-4a5b-84c4-1b30ed5bff2c` | 2026-12-20T07:41:20.081Z |
| 15 | Assistant | `9c37aed2-6de5-4865-b94f-a7aac20e5c1e` | 2026-12-20T07:41:20.954Z |
| 16 | User | `0ae0644e-4383-4974-a059-c9916017e7d4` | 2026-12-20T07:42:23.094Z |
| 17 | Assistant | `eb1dc7b5-db2a-4c5f-96f9-0d5c83b6d3c5` | 2026-12-20T07:42:23.911Z |
| 18 | User | `880ce69a-c29d-4015-b016-13d4ba1c4d09` | 2026-12-20T07:45:01.251Z |
| 19 | Assistant | `f9189f7a-6cf6-4271-b5e5-a0673268c6e2` | 2026-12-20T07:45:02.103Z |
| 20 | User | `90df734f-bc73-436a-a44d-4bd0aa7454ee` | 2026-12-20T07:45:28.737Z |
| 21 | Assistant | `006392f4-deec-44f5-ab49-c5665070a308` | 2026-12-20T07:45:29.709Z |

## Markdown/raw fidelity

All 21 Markdown sections match the selected raw ancestry by role and complete body, in exact order. No empty message nodes are omitted from the visible transcript.

## Cross-source shared-node overlap with S031

Raw assistant message `9a3b5ca2-4662-4962-b75e-e0d3b8659686`, timestamped `2026-12-20T07:36:22.688Z`, is the exact same response as S031's final assistant node. In S031 it is parented to user node `4ff832bc-685b-4af8-a487-a45c25f36369`; in S032 it is parented directly to root `4c5b78b0-9c72-4a1b-a42f-11a4b7f541de`. S032's raw `context_truncation_continuation` explicitly names S031 and this boundary node. Count the shared assistant response once, not as two independent turns. S032's first independent user turn is `74525ee8-27e0-441e-8745-b9556b1d7a51` at 07:36:55.813Z.

## Timestamp qualifications

Conversation create_time is 2026-12-20T07:36:55.748Z; the first independent user message follows 0.065 seconds later. The shared assistant continuation predates conversation create_time by about 33 seconds. There are no adjacent timestamp inversions in the selected ancestry.
