# Source-finding to batch-finding coverage map

**Checkpoint:** 2026-12-23
**Branch:** `docs/historical-reconciliation`
**Purpose:** make the relationship between source-local findings, BATCH-001 entries and S039's legacy finding register explicit. Counts are identifiers represented in the source record, not independent facts; many-to-one consolidation is expected.

## 1. Coverage summary

| Source | Episode findings | Batch finding IDs | Disposition |
|---|---:|---:|---|
| S001 | 12 | 12 | One-to-one ID coverage |
| S002 | 14 | 14 | One-to-one ID coverage |
| S003 | 14 | 14 | One-to-one ID coverage |
| S004 | 12 | 12 | One-to-one ID coverage |
| S005 | 19 | 19 | One-to-one ID coverage |
| S006 | 24 | 24 | One-to-one ID coverage |
| S007 | 17 | 17 | One-to-one ID coverage |
| S008 | 13 | 13 | One-to-one ID coverage |
| S009 | 14 | 12 | Consolidated: 2 fewer batch IDs; see §2 |
| S010 | 38 | 38 | One-to-one ID coverage |
| S011 | 23 | 23 | One-to-one ID coverage |
| S012 | 15 | 15 | One-to-one ID coverage |
| S013 | 15 | 15 | One-to-one ID coverage |
| S014 | 25 | 25 | One-to-one ID coverage |
| S015 | 28 | 28 | One-to-one ID coverage |
| S016 | 3 | 3 | One-to-one ID coverage |
| S017 | 8 | 7 | Consolidated: 1 fewer batch IDs; see §2 |
| S018 | 12 | 12 | One-to-one ID coverage |
| S019 | 13 | 13 | One-to-one ID coverage |
| S020 | 15 | 15 | One-to-one ID coverage |
| S021 | 12 | 12 | One-to-one ID coverage |
| S022 | 8 | 8 | One-to-one ID coverage |
| S023 | 11 | 11 | One-to-one ID coverage |
| S024 | 9 | 9 | One-to-one ID coverage |
| S025 | 9 | 9 | One-to-one ID coverage |
| S026 | 13 | 9 | Consolidated: 4 fewer batch IDs; see §2 |
| S027 | 10 | 10 | One-to-one ID coverage |
| S028 | 11 | 11 | One-to-one ID coverage |
| S029 | 14 | 9 | Consolidated: 5 fewer batch IDs; see §2 |
| S030 | 13 | 13 | One-to-one ID coverage |
| S031 | 12 | 12 | One-to-one ID coverage |
| S032 | 9 | 9 | One-to-one ID coverage |
| S033 | 10 | 10 | One-to-one ID coverage |
| S034 | 8 | 8 | One-to-one ID coverage |
| S035 | 8 | 8 | One-to-one ID coverage |
| S036 | 11 | 11 | One-to-one ID coverage |
| S037 | 6 | 6 | One-to-one ID coverage |
| S038 | 9 | 9 | One-to-one ID coverage |
| S039 | 84 legacy B001-F IDs | 84 legacy B001-F IDs | Line-range crosswalk to 53 E039 anchors; see §3 |

**Totals:** S001–S038 contain 517 source-local `Fnnn-nnn` identifiers; BATCH-001 represents 505 distinct `Fnnn-nnn` identifiers after expanding the compact `F010-015–F010-024` range. The 12-ID difference is fully accounted for by many-to-one consolidation in S009, S017, S026 and S029. S039 separately contains 84 legacy `B001-Fnnn` findings. No new identifiers are introduced here.

## 2. Non-identity mappings and consolidation

### S009
- `F009-001`–`F009-011` map by identical ID to the corresponding BATCH-001 entries.
- Source `F009-012` (no handoff/code implementation) maps to batch `F009-011`.
- Source `F009-013` (hidden onboarding ancestry) and `F009-014` (two screenshot placeholders/assets) are consolidated into batch `F009-012`.

### S017
- `F017-001`–`F017-006` map by identical ID.
- Source `F017-007` (SSH clone instruction) and `F017-008` (historical repository identity/migration distinction) are consolidated into batch `F017-007`.

### S026
| Source finding | Batch coverage |
|---|---|
| F026-001 | F026-001 |
| F026-002 | F026-002 |
| F026-003, F026-004 | F026-003 |
| F026-005, F026-006, F026-007 | F026-004 |
| F026-008 | F026-005 |
| F026-009, F026-010 | F026-006 |
| F026-011 | F026-007 |
| F026-012 | F026-008 and F026-009 (reported symptom and follow-up diagnostic request) |
| F026-013 | Resolved forward by S027 F027-002 and F027-003; it records the user's correction that follow resumed too soon, not that it failed to resume. |

### S029
| Source finding | Batch coverage |
|---|---|
| F029-001, F029-002 | F029-001 |
| F029-003 | F029-002 |
| F029-004 | F029-003 |
| F029-005, F029-006 | F029-004 |
| F029-007, F029-008 | F029-005 |
| F029-009 | F029-006 |
| F029-010 | F029-007 |
| F029-011, F029-012, F029-013 | F029-008 |
| F029-014 | F029-009 |

The batch entry F029-008 has been amended to preserve the explicit no-live-session boundary (no launch/restart/signal/PTY interaction/attachment/injection/server connection; fake events and fake send boundary only). The F026-009 batch entry now explicitly points to the S027 correction.

All other S001–S038 finding identifiers map one-to-one by ID. S010's compact range `F010-015–F010-024` represents ten distinct source findings, not one finding; this is expanded in the coverage count above.

## 3. S039 legacy finding to episode-anchor crosswalk

S039 retains the original `B001-F001`–`B001-F084` identifiers. Its 53 `E039-*` episode anchors use source line ranges. The following mapping is by **line-range overlap**, not a claim that each legacy finding belongs exclusively to one episode. Findings spanning episode boundaries appear in more than one row. The ranges marked approximately in the source index remain approximate.

| Episode | Source lines | Overlapping legacy findings |
|---|---:|---|
| E039-001 | 10–49 | B001-F001, B001-F002, B001-F003, B001-F004 |
| E039-002 | 50–270 | B001-F001, B001-F002, B001-F003, B001-F004, B001-F005, B001-F006, B001-F007, B001-F008 |
| E039-003 | 271–519 | B001-F005, B001-F006, B001-F007, B001-F008 |
| E039-004 | 520–835 | B001-F005, B001-F006, B001-F007, B001-F008, B001-F009 |
| E039-005 | 836–974 | B001-F010 |
| E039-006 | 975–1081 | B001-F011 |
| E039-007 | 1082–1607 | B001-F012, B001-F013 |
| E039-008 | 1608–1749 | B001-F014 |
| E039-009 | 1750–2011 | B001-F015, B001-F016 |
| E039-010 | 2012–2126 | B001-F017 |
| E039-011 | 2127–2343 | B001-F018 |
| E039-012 | 2344–2617 | B001-F019, B001-F020 |
| E039-013 | 2618–2871 | B001-F021 |
| E039-014 | 2872–3144 | B001-F022 |
| E039-015 | 3145–3407 | B001-F023, B001-F024 |
| E039-016 | 3408–3471 | B001-F024 |
| E039-017 | 3472–4061 | B001-F025 |
| E039-018 | 4062–4276 | B001-F026, B001-F027 |
| E039-019 | 4277–4580 | B001-F028 |
| E039-020 | 4581–4743 | B001-F029 |
| E039-021 | 4744–4956 | B001-F030 |
| E039-022 | 4957–5233 | B001-F031, B001-F032 |
| E039-023 | 5234–5458 | B001-F033 |
| E039-024 | 5459–5569 | B001-F034 |
| E039-025 | 5570–5812 | B001-F035, B001-F036 |
| E039-026 | 5813–6170 | B001-F037 |
| E039-027 | 6171–6538 | B001-F038 |
| E039-028 | 6539–6645 | B001-F039, B001-F040 |
| E039-029 | 6646–6972 | B001-F041 |
| E039-030 | 6973–7232 | B001-F042 |
| E039-031 | 7233–7528 | B001-F043, B001-F044 |
| E039-032 | 7529–7936 | B001-F045 |
| E039-033 | 7937–8200 | B001-F046 |
| E039-034 | 8201–11400 | B001-F047, B001-F048, B001-F049, B001-F050, B001-F051, B001-F052, B001-F053 |
| E039-035 | 11401–11880 | B001-F054 |
| E039-036 | 11881–12280 | B001-F055 |
| E039-037 | 12281–12600 | B001-F056 |
| E039-038 | 12601–13000 | B001-F057 |
| E039-039 | 13001–14000 | B001-F058, B001-F059, B001-F060, B001-F061 |
| E039-040 | 14001–14400 | B001-F061, B001-F062 |
| E039-041 | 14401–15000 | B001-F062, B001-F063 |
| E039-042 | 15001–15400 | B001-F064, B001-F065 |
| E039-043 | 15401–16100 | B001-F065, B001-F066, B001-F067 |
| E039-044 | 16101–16200 | B001-F067 |
| E039-045 | 16201–17000 | B001-F068, B001-F069 |
| E039-046 | 17001–17800 | B001-F070, B001-F071 |
| E039-047 | 17801–18600 | B001-F072, B001-F073 |
| E039-048 | 18601–19000 | B001-F074 |
| E039-049 | 19001–20200 | B001-F075, B001-F076, B001-F077 |
| E039-050 | 20201–21000 | B001-F078, B001-F079 |
| E039-051 | 21001–21800 | B001-F080, B001-F081 |
| E039-052 | 21801–22600 | B001-F082 |
| E039-053 | 22601–24335 | B001-F083, B001-F084 |

**Crosswalk check:** 53 episode anchors parsed; 84/84 legacy B001 finding ranges assigned to at least one anchor; no legacy finding is left without an episode-range destination. This is a navigational/provenance check only; semantic review may refine boundaries and the episode index itself still marks several later anchors provisional/open.

## 4. Remaining audit limitations

- This map verifies identifier coverage and explicit consolidation, not the correctness of every finding's interpretation or the completeness of the final decision/contradiction registers.
- A source finding may record a later correction or refer forward to a later source, as S026 F026-013 does. Chronology and correction authority take precedence over source-local ID prefix.
- S039's range crosswalk is approximate where the source episode table uses approximate line boundaries. It must not be mistaken for a one-to-one semantic classification.
- No source IDs have been renumbered. BATCH-001 remains a synthesis register, not a replacement for the detailed source episode records.
