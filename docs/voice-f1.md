# Voice-driven formation on isolated F1

## December 30, 2026 · Phoenix

**Verified milestone.** The Operator → Guard voice workflow produced one human-reviewed Spread change in West Ronfaure. The isolated map recorded both Trusts moving, then holding their assigned slots. A separate click was required. Direct execution from speech alone remains unimplemented and unverified.

| Path | What the evidence supports |
|---|---|
| [Standalone console](../compainion_voice/desktop.py) | Hold to talk, release to finish, local readback and preview. Gameplay is off. Direct addressing means the button targets Guard, so the speaker may omit the name. |
| [Voice processing](../compainion_voice/guard.py) | Private Mumble Operator and Guard peers, Opus, Silero VAD, Whisper, bounded phrases, Nomic ranking and Piper speech. Low confidence or incompatible intent prompts clarification. A local display of recognized text does not synchronize in-game party chat. |
| [Opt-in map 06 host](../tools/native_trust/voice_f1.py) | A ten-second Apply button precedes [single-use review](../compainion_voice/review.py). The host checks permission, session, observation and the exact choice and gap again. It passes through the same [fixed-command adapter](../tools/native_trust/cognitive_f1.py) as map 05. A confirmed reply requires the recorded outcome. |
| [Map 05](local-cognition-f1.md) | Two fixed text requests, Roles and Spread, succeeded with the revised timing guard. These are separate from the single reviewed voice trial. |

## Evidence and limits

The private map 06 source manifest matched all ten files at reconciliation. Its SHA-256 is `60269688b1cc86c818fb7542a32452d7e575051907f565555373d91bcd2700f6`. The frozen ledger and working ledger show the same event sequence. Count one action. The [read-only replay](../tests/native_trust/verify_voice_run.py) pins the frozen ledger and first 1,758 trace rows. The UTC filename rolls over to December 31.

| Trace rows | Observation |
|---|---|
| 1745–1746 | Native hold. The Guard request was explicit. Nomic validated Spread with a policy gap of 5 yalms. |
| 1753–1754 | Still native. Authorization and send were logged against revision 1754, approximately 1.771 and 1.920 s after the original sample. |
| 1755–1756 | Both followed Spread goals, code 55. |
| 1757–1758 | Both held. Two successive samples met the 0.26-yalm horizontal tolerance. Actual separation was 4.915477 yalms and worst slot error was 0.129133. Roster and player position remained stable. |

The source establishes the review path. The ledger starts with the post-review request. It does not independently prove the words spoken, the physical click, recognition quality or audible playback. The two-second submission window starts with the fresh game sample after review. It excludes speech and user decision time.

A separate private synthetic fixture report records radio check, Roles preview, Spread preview and rejection of a negated instruction, each with a readback. Its Spread wording predates the current label. This is historical transport and speech evidence only. Fixture report SHA-256 is `9952f27b419a7dba85bf055bb74d667c97356c126d7db8b926d23e08f3d3d9e4`.

## Session recovery

The December 30 session starting at 17:25:29 Phoenix (ending in `40e5`) matches the map 05 timing correction, Guard trial, Whisper diagnostic and final owner instruction. Its SHA-256 is `38b6fd8648068ffaf6c6856de0e52e84d207bb5bf58b950f2e75db2127b0936f`. Recovery checked current, archived and backup locations and earlier work around the interrupted external drive. All 1,639 records were parsed, including 202 tool calls with results. No transcript or private runtime configuration is stored here.

- Earlier unclear and repeated attempts prompted clarification. The synthetic comparison at record 1502 found a low-probability timestamp token (0.098). With the same recognized words, disabling timestamp generation raised measured confidence from about 0.67 to 0.90. [Speech processing](../compainion_voice/speech.py) retains that correction. The 0.65 floor was preserved. A negated request was rejected despite approximately 0.939 recognition confidence (record 1527). These figures describe diagnostics, separate from the live trace.
- The operator personally reported hearing Guard say **“Formation confirmed, Captain.”** (record 1592). This is the first reported integrated local AI governance demonstration for CGS and CICS. Human speech passed through local Whisper, confidence checks, Nomic selection, governed review, manual Apply and fresh authorization. The adapter submitted the fixed request. Two server observations established settlement before the host allowed the spoken acknowledgement. The operator report complements the ledger. This is bounded evidence for two Trusts in isolated F1.
- The owner selected **“Execute clear formation requests directly and decline uncertainty”** at record 1636. The session reached its usage limit at 1638. The final event closed an earlier process. There was no subsequent implementation step. The retained source manifest and review path corroborate that boundary. Direct addressing only supplies Guard's name. [Controller rehearsal](command-center.md) later exercised explicit grammar on synthetic inputs only. Live hands-free execution remains authorized for clear formations, unimplemented and unverified. No broader autonomy was approved.

## Offline recovery

Use the private F1 root from [R003](ffxi-governed-f1.md) as `F1` from the repository root.

```bash
python3 -B -m tests.native_trust.verify_voice_run "$F1"
sha256sum -c "$F1/governed-06/evidence/first-source.sha256"
```

The manifest compares against the trial source. Use the checkpoint revision for that comparison. Unit tests in [test_voice](../tests/test_voice.py) and [test_voice_review](../tests/test_voice_review.py) cover peer restrictions, turn boundaries, mute, address, uncertainty, expiry, revocation, mismatches and outcome gating. Adapter tests require the separate [voice environment](../tools/voice/requirements.txt) and generated Mumble protobuf modules.

The trace reached 4,500 rows. Preserve it and the ledgers unchanged. The adapter rejects near-cap traces and the voice host is scoped to map 06. Any future live acceptance needs a separately authorized isolated session, fresh evidence and a reviewed binding. Keep credentials, private room files, raw game data, human audio, transcripts and model files outside Git.
