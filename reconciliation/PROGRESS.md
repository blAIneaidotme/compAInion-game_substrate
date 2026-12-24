# Progress

Baseline: b4a1e59b248c129e2c641921c3db92007fe360c9.

39 transcripts inventoried. Twelve sources have full Markdown review and exact visible-message/raw-ancestry fidelity checks: S016, S017, S018, S028, S029, S030, S031, S032, S036, S037, S038 and S039. The other 27 sources remain pending full content review and episode extraction. All 39 paired raw exports have been inventoried and their selected ancestry graphs structurally checked; cross-source chronology and final artifact review remain in progress. BATCH-001 remains open. README and PROJECT_STATUS unchanged.

## Recovery

Continue on branch docs/historical-reconciliation using the next chronological source S030, cumulative BATCH-001 findings, episode index and evolution threads. Historical approvals are not current implementation authorization. Continue without per-batch approval; commit all records before reporting. GitHub connectivity governance requires same-execution retries for transient failures after five seconds, write-state inspection after ambiguous outcomes, and read-back verification.

## Latest verified checkpoint: S039 Markdown and paired raw source

Markdown S039 lines 1–24335 reviewed and indexed. Raw JSON verified against conversation ID 69fe719e-8888-83e8-b2f3-899eb7f2bb15; raw blob SHA eb97cffbea81718255da42e825748a6401502d2d. The active raw ancestry contains 294 message nodes: 140 user, 150 assistant and 4 tool messages. The 279 human-visible active-branch messages (140 user, 139 assistant) match the Markdown export sections exactly and in order. One additional assistant response is an off-branch alternative, excluded from the active Markdown export. Parent/child graph integrity is clean; five small timestamp inversions mean ancestry order, not raw timestamp sorting, governs source-local chronology.

The reviewed design continuation covers generalized adaptive guidance, canonical compAInion naming, portal/in-game memory scope, player-led developer adoption, bounded offline continuity, optional cross-world campaign orchestration, the rediscovery mission, player-shaped onboarding and unique companion identity, branching continuity profiles, contextual failure/drama, replay-first extensibility, bounded experiential surprise, and game-library testbed research including Final Fantasy and Myst/Uru.

S039 is not complete: exact episode boundaries, cross-source chronology, and final artifact review remain pending. All reconciliation artifacts updated for this raw-source checkpoint have been read back and verified.


## Latest verified checkpoint: S039 exact boundary-anchor extraction

GitHub preflight succeeded on first attempt. Reconstructed the selected active ancestry and compared every visible Markdown section against its corresponding raw message: 279/279 exact matches (140 user, 139 assistant). Created `reconciliation/episodes/S039_BOUNDARY_AUDIT.md`, which records the 53 provisional episode-opening user-turn anchors with exact Markdown line spans, raw message IDs and timestamps. Updated `reconciliation/episodes/S039.md` to point to the audit. Read-back verification succeeded for both files. The audit is deliberately an anchor map, not a declaration that all semantic episode boundaries are final. It corrects late provisional divisions: E039-048/049 at 19091/19544, E039-050/051 at 21034/21897, E039-052/053 at 22532/23732. S039 remains in progress; semantic boundary review, cross-source chronology and final artifact review remain pending. No transient GitHub failure occurred, so retry recovery was not exercised.


## Latest verified checkpoint: paired raw inventory and metadata chronology

GitHub preflight succeeded on first attempt. Paired raw JSON files were located for all 39 sources; each raw `conversation_id` matches its filename UUID. All 39 selected `current_node` parent chains were traversed to one root without missing parents or cycles. Created `reconciliation/SOURCE_CHRONOLOGY.md` with UTC conversation create/update times, raw blob SHAs, mapping/active ancestry counts and per-source timestamp inversion counts. The chronology artifact was read back and verified. Aggregate backward timestamp inversions: 73; ancestry order remains authoritative. This establishes raw metadata chronology only, not full cross-source content chronology. S016, S017, S037, S038 and S039 have complete Markdown/raw visible-message fidelity verification; the other 34 sources remain pending full review. No transient GitHub failure occurred in this continuation, so retry recovery was not exercised.


## Latest verified checkpoint: S038 content and fidelity review

GitHub preflight succeeded on first attempt. S038 (“PS3 CompAInion”) Markdown lines 1–763 were reviewed. Its paired raw JSON was verified; 20/20 visible Markdown sections match the selected raw ancestry exactly after documenting one empty user node and one assistant child that duplicates a suffix of its parent final. Created `reconciliation/episodes/S038.md` and `S038_BOUNDARY_AUDIT.md`; appended F038-001–F038-009 to BATCH-001; extended evolution threads T003/T004/T053 and added T061–T063; updated TIMELINE and SOURCE_REGISTER. All writes were read back and verified. S038's long assistant synthesis of S039 is derivative evidence, not independent user approval. The source is content-reviewed but still pending cross-source synthesis/final artifact review. No transient GitHub failure occurred; retry recovery was not exercised.


## Latest verified checkpoint: S037 content review and S038 overlap reconciliation

S037 (“PS3 CompAInion (1)”) Markdown lines 1–457 reviewed; paired raw JSON verified; 12/12 visible sections match the active ancestry. Its opening user turn is the same raw message node (same ID, timestamp and body) as S038's final user turn, but with a different parent in the two graphs. The overlap/fork is documented; the statement is not double-counted. Created `reconciliation/episodes/S037.md` and `S037_BOUNDARY_AUDIT.md`; appended F037-001–F037-006 to BATCH-001; extended T061–T063 and added T064–T065; updated TIMELINE, SOURCE_REGISTER and SOURCE_CHRONOLOGY. All writes read back and verified. Project naming hierarchy is still an assistant proposal awaiting user acceptance. No transient GitHub failure occurred; retry recovery was not exercised.


## Latest verified checkpoint: S017 project foundation and S016 clone confirmation

S017 Markdown lines 1–576 and S016 lines 1–85 were reviewed. Paired raw fidelity is exact for 20/20 and 3/3 visible sections respectively. S017 records creation of the historical blainesmith33/CompAInion---Game-Substrate repository, selection of its description, PS3/Diablo III as the initial historical target, and confirmation of .md/.json archive formats. S016 contains user-provided terminal output reporting successful SSH clone, main branch, SSH origin and clean working tree. Their boundary shares one assistant raw node ID under different parents; it is documented and not double-counted. Created S017/S016 episode indexes and boundary audits; appended findings to BATCH-001; extended T063 and added T066–T069; updated TIMELINE and SOURCE_REGISTER. Five sources (S016, S017, S037, S038, S039) now have full visible Markdown/raw fidelity verification; 34 remain pending. All writes were read back and verified. No transient GitHub failure occurred; retry recovery was not exercised.


## Latest verified checkpoint: S036 FFXI Architecture Context

GitHub preflight succeeded on the first attempt. S036 Markdown lines 1–1781 were reviewed in full; paired raw JSON was found and verified. The 20 visible Markdown sections (10 user, 10 assistant) match the selected raw ancestry exactly. The raw graph contains 53 nodes including one root; all selected ancestry nodes are reachable with no missing parent or cycle. There are 23 non-rendered assistant nodes, 9 tool nodes, one explicitly empty assistant node, and two small ancestry timestamp inversions; see `reconciliation/episodes/S036_BOUNDARY_AUDIT.md`.

Created `reconciliation/episodes/S036.md` and `S036_BOUNDARY_AUDIT.md`; appended F036-001–F036-011 to BATCH-001; added T070–T074; updated SOURCE_REGISTER, SOURCE_CHRONOLOGY and TIMELINE. All writes were read back and verified. Six sources (S016, S017, S036, S037, S038, S039) now have full visible-message fidelity verification; 33 remain pending full review. The immediate technical finding is a stale-position guard inconsistency between follow and Cure logic; the proposed three-second Cure freshness fix is not yet applied or live-tested. S036 also records Codex login and a proposed safe repo-sync workflow, but no successful push. Next source by raw creation metadata: S018. No transient GitHub failure occurred; retry recovery was not exercised.


## Latest verified checkpoint: S018 FFXI Architecture Context (1)

GitHub preflight succeeded on the first attempt. S018 Markdown lines 1–1028 were reviewed in full; paired raw JSON was found and verified. All 29 visible Markdown sections (14 user, 15 assistant) match the selected raw ancestry exactly by role, complete body and order. The raw graph contains 31 nodes including one root; no missing parent, cycle or timestamp inversion. One assistant `reasoning_recap` node is internal and not rendered. S018's opening assistant message is a shared raw node already present as S036's final assistant response, with different parents in the two source graphs; the overlap is documented in both boundary audits and SOURCE_CHRONOLOGY.

Created `reconciliation/episodes/S018.md` and `S018_BOUNDARY_AUDIT.md`; appended F018-001–F018-012 to BATCH-001; added T075–T080; updated SOURCE_REGISTER, SOURCE_CHRONOLOGY and TIMELINE; amended the S036 boundary audit to record the shared node. All writes were read back and verified. Seven sources (S016, S017, S018, S036, S037, S038, S039) now have full visible-message fidelity verification; 32 remain pending full review. The main architecture decision is a separate local control plane with `Controls` as sole decision-maker and event-loop ownership preserved. The interface and traceability audit remain design/assignment only; no runtime code, tests or live process changes are evidenced. Next source by raw conversation create_time: S028 (2026-12-20T07:02:13.863Z). No transient GitHub failure occurred; retry recovery was not exercised.


## Latest verified checkpoint: S028 FFXI controller traceability audit

GitHub preflight succeeded on the first attempt. S028 Markdown lines 1–838 were reviewed in full; paired raw JSON was verified. All 21 visible sections (10 user, 11 assistant) match the selected raw ancestry exactly. The raw mapping/ancestry contains 26 nodes including one root; four empty assistant nodes are not rendered; no missing parent, cycle or timestamp inversion. S028's opening assistant node is the same raw node as S018's final assistant response, with different parent links; the overlap is documented in both boundary audits and SOURCE_CHRONOLOGY.

Created `reconciliation/episodes/S028.md` and `S028_BOUNDARY_AUDIT.md`; appended F028-001–F028-011 to BATCH-001; added T081–T086; updated SOURCE_REGISTER, SOURCE_CHRONOLOGY and TIMELINE; amended the S018 boundary audit to record the shared node. All writes were read back and verified. Eight sources (S016, S017, S018, S028, S036, S037, S038, S039) now have full visible-message fidelity verification; 31 remain pending full review. The audit identifies `psms_ffxi_cast_retry_v3.py` as the broadest repository feature baseline, but the live process's missing Downloads copy is not byte-verified. The assistant recommends implementation, but S028 contains no user authorization to begin. Next source by raw conversation create_time: S029 (2026-12-20T07:13:39.023Z). No transient GitHub failure occurred; retry recovery was not exercised.


## Latest verified checkpoint: S029 controlled successor authorization and first transport milestone

GitHub preflight succeeded on the first attempt. S029 Markdown lines 1–1015 were reviewed in full; paired raw JSON verified. All 23 visible sections (11 user, 12 assistant) match the selected raw ancestry exactly. Raw mapping/ancestry contains 27 nodes including one root; three empty assistant nodes are not rendered; no missing parent, cycle or timestamp inversion. S029's opening assistant response is shared with S028's final assistant response, and the overlap is recorded in both boundary audits and SOURCE_CHRONOLOGY.

Created `reconciliation/episodes/S029.md` and `S029_BOUNDARY_AUDIT.md`; appended S029 findings to BATCH-001; added T087–T091; updated SOURCE_REGISTER, SOURCE_CHRONOLOGY and TIMELINE; amended the S028 boundary audit. Nine sources (S016, S017, S018, S028, S029, S036, S037, S038, S039) now have full visible-message fidelity verification; 30 remain pending full review. The user explicitly authorized the controlled successor milestone and approved `psms_ffxi_cast_retry_v3.py` as the repository baseline. The source records the copied successor and initial transport implementation/refinements, but event-loop integration, bounded queue ownership, response semantics, shutdown behavior and tests remain unverified. Next source by raw conversation create_time: S030 (2026-12-20T07:20:19.025Z). No transient GitHub failure occurred; retry recovery was not exercised.


## Latest verified checkpoint: S030 FFXI adapter, queue lifecycle and expressive capability

GitHub preflight succeeded on the first attempt. S030 (“FFXI Architecture Context (4)”) Markdown lines 1–1494 were reviewed through EOF; paired raw JSON was verified. All 21 visible sections (10 user, 11 assistant) match the selected raw ancestry exactly by role, complete body and order. Raw mapping/ancestry contains 24 nodes including one root; two empty assistant nodes are not rendered; there is one adjacent timestamp inversion and no missing parent or cycle. S030's opening assistant response is the same raw node as S029's final assistant response; the continuation metadata explicitly names S029 and the shared boundary. The overlap is documented in both boundary audits and SOURCE_CHRONOLOGY.

Created `reconciliation/episodes/S030.md` and `S030_BOUNDARY_AUDIT.md`; appended F030-001–F030-013 to BATCH-001; added T092–T097; updated SOURCE_REGISTER, SOURCE_CHRONOLOGY and TIMELINE. All changes are to be read back and verified before this checkpoint is considered complete. Ten sources (S016, S017, S018, S028, S029, S030, S036, S037, S038, S039) now have full visible-message fidelity verification; 29 remain pending full review. S030 reports a game-neutral transport, FFXI adapter, bounded queue, owner-thread enforcement and an extracted per-loop request processor, but no offline test results or final diff/Git verification. Emote support is a future capability proposal, not current implementation authorization. No transient GitHub failure occurred; retry recovery was not exercised.


## Latest verified checkpoint: S031 party-observation freshness and offline test suite

S031 (“FFXI Architecture Context (5)”) Markdown lines 1–1326 were reviewed through EOF; paired raw JSON was verified. All 21 visible sections (10 user, 11 assistant) match the selected raw ancestry exactly by role, complete body and order. Raw mapping/ancestry contains 22 nodes including one root; no empty message nodes, missing parent, cycle or timestamp inversion. S031's opening assistant response is the same raw node as S030's final assistant response; continuation metadata explicitly names S030 and the shared boundary. The overlap is documented in both boundary audits and SOURCE_CHRONOLOGY.

Created `reconciliation/episodes/S031.md` and `S031_BOUNDARY_AUDIT.md`; appended F031-001–F031-012 to BATCH-001; added T098–T101; updated SOURCE_REGISTER, SOURCE_CHRONOLOGY and TIMELINE. All changes are to be read back and verified before this checkpoint is considered complete. Eleven sources (S016, S017, S018, S028, S029, S030, S031, S036, S037, S038, S039) now have full visible-message fidelity verification; 28 remain pending full review. S031 establishes a concrete 60-second party-observation freshness rule and reports a 370-line offline test suite. The first test run exited 1; two corrections are shown, but the complete output, successful rerun, and permission outcome for local Unix-socket tests are absent. Do not mark the test suite passed. No live process/game interaction is evidenced. No transient GitHub failure occurred; retry recovery was not exercised.


## Latest verified checkpoint: S032 test hardening, bounded transport shutdown and follow capability

S032 (“FFXI Architecture Context (6)”) Markdown lines 1–730 were reviewed through EOF; paired raw JSON was verified. All 21 visible sections (10 user, 11 assistant) match the selected raw ancestry exactly by role, complete body and order. Raw mapping/ancestry contains 22 nodes including one root; no empty nodes, missing parent, cycle or timestamp inversion. S032's opening assistant response is the same raw node as S031's final assistant response; continuation metadata explicitly names S031 and the shared boundary. The overlap is documented in both boundary audits and SOURCE_CHRONOLOGY.

Created `reconciliation/episodes/S032.md` and `S032_BOUNDARY_AUDIT.md`; appended F032-001–F032-009 to BATCH-001; added T102–T106; updated SOURCE_REGISTER, SOURCE_CHRONOLOGY and TIMELINE. All changes are to be read back and verified before this checkpoint is considered complete. Twelve sources (S016, S017, S018, S028, S029, S030, S031, S032, S036, S037, S038, S039) now have full visible-message fidelity verification; 27 remain pending full review. S032 reports a corrected claim/cancel race test, stronger freshness and claimed-disconnect coverage, bounded transport-worker shutdown, explicit timeout/cancel behavior, and architecture documentation. A later full `python3 -m unittest discover -v` run exits 1 without complete output; no successful rerun or full test acceptance is evidenced. The final change refines follow capability effectiveness using target-position freshness (0–3 seconds) and controller/position prerequisites. No transient GitHub failure occurred; retry recovery was not exercised.
