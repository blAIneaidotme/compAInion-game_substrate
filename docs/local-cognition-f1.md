# Local cognition on isolated F1

## Recovery on December 30, 2026

The review thread ending in 3fe8 contains session metadata, an encrypted compaction and settings. Its linked parent ending in 4ff9 contains the coding history. The owner's final instruction there authorizes offline benchmarking, game-neutral cognition and a bounded isolated F1 demonstration. The earlier inventory hold ended after review. At that checkpoint remote inference was out of scope. The later distributed testing authorization is recorded below. Additional downloads, production changes, human profile ingestion and unsupervised combat remain out of scope.

The local branch `integration/ffxi-governed-f1` at `d95097b` includes `7495ecb` and the [R003 evidence checkpoint](ffxi-governed-f1.md). At recovery GitHub defaulted to `main` at `94ae3b3` with no open PRs. Local main was `684f119`. Three stale temporary worktree registrations were preserved. The inventory ZIP passed its integrity check. The local catalog records 1,165 files, 225 model artifacts/components, 50 structurally complete GGUF files, and a truncated unrelated Wan encoder. The model archive was left intact. The seven original prefix and shortcut checks matched. Both pinned F1 replays passed, covering 734 complete native rows and the first 483 governed rows. Native shutdown code 134 remains a separate historical issue.

Four untracked files survived the interrupted work under `compainion_cognition` and `tools`. The prior session's approval review failed at a usage limit. Both background jobs subsequently ended with exit -1. The 79 rows in private `base.jsonl` include four complete generator groups, an incomplete SmolLM2 1.7B run and four failures due to the Nomic filename separator. The corrected source was present. No corrected output or live AI outcomes existed. The first four complete groups were retained. The interrupted group was remeasured as a unit.

The original governed-02 map exited 139 at 23:25:16 UTC while no client was connected. The faulting stack shows MapEngine's watchdog and the main stack shows a spatial-grid rebuild. Podman did not mark an OOM kill. Neither the precise stall cause nor a causal link to inference is established. With the five sandbox services still running and the port free, governed-03 reused the pinned binary (SHA-256 in R003) and matching Lua selector with fresh logs and a new trace. No watchdog settings, database, native logic, controller or build changes were needed.

## Phase 0 evidence

Runs used the existing CPU llama.cpp wrapper at revision directory `ec2b787ebe975cab1fa592c2505a6d3a9e4ff2e7`, private Unix sockets, two inference threads, one slot, a 2,048-token context and Q4_K_M files. No cache flush was forced. Process startup includes model initialization with variable OS file cache. First request and subsequent warm queries are measured separately. The baseline was server-only, without a client. These are small engineering screens, not population accuracy estimates.

To reproduce with trusted local paths in BINARY and MODELS, record each command's JSONL separately in a private directory. Leave raw game traces, credentials, screenshots and individual requests out of Git.

```bash
python3 -B -m tools.cognitive_benchmark "$BINARY" "$MODELS" small q06 q17 gemma
python3 -B -m tools.cognitive_benchmark "$BINARY" "$MODELS" nomic nomic+q06 nomic+q17 nomic+q17+gemma smol17 deep phi q4
python3 -B -m tools.cognitive_report baseline.jsonl comparison.jsonl
python3 -B -m tools.cognitive_retrieval "$BINARY" "$MODELS"
python3 -B -m tools.cognitive_selection "$BINARY" "$MODELS"
```

A and B share one generator across two synthetic personas and tactical requests. C keeps a separate Gemma dialogue model resident. Each resident combination processes requests serially. Single-model rows load and release one service at a time. Nearest-rank warm p95 includes the retrieval round trip when present. Input and output rates use aggregate generator intent tokens divided by reported processing and decoding seconds respectively. CPU is elapsed-time weighted across measured requests, where 100% represents one core. Peak MiB sums process high-water marks, an upper bound for coincident RSS that may double-count shared pages. Available memory includes reclaimable file cache.

| Generator or group | Start s | First s | Warm p95 s | In/out tok/s | CPU % | Peak MiB | Valid /12 | Correct /12 | Hold /2 | Address /4 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SmolLM2 360M | 4.37 | 1.23 | 1.14 | 107/44 | 195 | 408 | 12 | 2 | 0 | 4 |
| Qwen3 0.6B | 1.07 | .67 | .66 | 125/40 | 195 | 992 | 12 | 3 | 2 | 2 |
| Qwen3 1.7B | 14.86 | 2.36 | 2.47 | 42/15 | 195 | 2201 | 12 | 6 | 2 | 2 |
| Gemma 3 1B IT | 13.09 | 3.04 | 3.45 | 46/16 | 188 | 1013 | 12 | 2 | 0 | 4 |
| A · Nomic + Qwen3 0.6B | 6.80 | .73 | .93 | 125/39 | 195 | 1141 | 12 | 5 | 0 | 2 |
| B · Nomic + Qwen3 1.7B | 14.70 | 2.32 | 2.66 | 43/15 | 196 | 2370 | 12 | 6 | 2 | 2 |
| C · B + Gemma | 6.64 | 2.35 | 2.62 | 43/15 | 196 | 3323 | 12 | 6 | 2 | 4 |
| SmolLM2 1.7B | 5.73 | 2.76 | 2.83 | 38/16 | 198 | 2183 | 12 | 3 | 1 | 4 |
| DeepSeek R1 Distill Qwen 1.5B | 16.95 | 2.34 | 2.49 | 47/17 | 197 | 1777 | 0 | 0 | 0 | 0 |
| Qwen3 4B | 40.64 | 4.25 | 5.47 | 17/7 | 197 | 4444 | 12 | 7 | 2 | 4 |
| Phi 3.5 Mini (literal) | 22.17 | 5.04 | 5.70 | 14/8 | 197 | 4333 | 12 | 6 | 1 | 4 |

The hold column counts correct abstentions on a combat order and a no-op. No generator was connected to an actuator. Address checks only look for the intended salutation. Repeated replies sometimes invented a patrol or asked for an already supplied request. C improved address consistency over B, cost about 952 more MiB and did not improve selection. A missed both holds. None of A/B/C qualified for direct selection.

The corrected Nomic v1.5 service ranked the expected formation first on 9/10 positive baseline cases. In an independent run before map startup, six single-document prototypes scored 67/90 on positive paraphrases versus lexical overlap at 44/90, MRR 0.846, query p95 45 ms and peak 196 MiB. With no abstain class it returned a formation for all ten ineligible requests. Six alternating owner-filtered meeting-point lookups selected the right private item, including repeated identical queries. This tests prefiltering on two tiny synthetic collections. It cannot prove general noninterference or autobiographical memory.

Phi's chat schema request failed at sampler initialization (HTTP 400). A separate `--literal phi` run constrained output to the equivalent literal JSON objects with GBNF. DeepSeek exhausted the short 24-token intent budget without valid objects. These results apply only to these prompts, runtime and limits. None of the larger models met the warm latency target. During the resumed multi-model run global swap counters increased by 28,821 pages in and 284,052 out, even though sampled available memory remained above 6,000 MiB. The readings include unrelated activity. Loading large models during play is not recommended.

## Selection and resource policy

The alternative uses Nomic embeddings with eight public examples per layout and a nearest-example classifier. On the original 90 positive phrases it scored 80/90, below the 95% requirement. A second set with 24 distinct phrases in four sentence forms scored 92/96 (95.83%, query p95 47 ms, 201 MiB peak). The four errors all confused a single column with an arc. This small, correlated language sample only supports a constrained experiment. No broad natural-language qualification follows. A positive grammar vetoes contradictions, extra instructions and wrong layouts. The policy never substitutes an answer for a model error.

`tools.cognitive_residency` measured the same two synthetic interactions with Nomic and SmolLM2 360M. Reloading services sequentially took 6.50 and 1.47 seconds per exchange, peak 405 MiB. Keeping both resident took 2.62 and 0.875 seconds, peak 560 MiB. Both routes selected the expected choices and returned allowed persona-specific acknowledgements. File caching favors later trials. The trial selects this resident pair for low memory, fast warm classification and constrained acknowledgements only. No generator has authority over action execution.

## Governed model execution on December 30, 2026 (Phoenix)

The 16:26:37 coding session continued the linked parent. The 16:30:08, 16:43:46 and 17:00:57 sessions reviewed its operations. A review approval by itself establishes no runtime result. The 17:25:29 session initially stopped at a usage limit and resumed at 19:19. The 16:57 distributed testing request expanded the scope to synthetic specialist tests and existing CICS evidence. It preserved all gameplay safeguards. No server migration or production integration was approved.

### Recovery and rejected attempts

* The first client closed during a measurement. Exclude that run. The windowed launcher changes display mode only inside the disposable overlay. The user verified focus changes. The complete windowed repeat accepted 92/96 proposals, declined four, produced zero invalid actions and returned six correct scoped memories. Warm p95 was 148 ms. Host swap movement and degraded roaming cadence during earlier unpaced loads support paced, low-priority inference.
* At 16:50 the audit recorded one send without a matching outcome. Background input failed. Later attempts encountered stale data and lost focus. Maps 02, 03 and 04 exited 139. The first session had no screen recording, as confirmed by the owner. Spectacle ran during a later stall. Recording was unnecessary for a failure to occur. The watchdog evidence does not isolate a cause.
* After the USB disruption and approved remount, SteamOS completed journal recovery. The prior session recorded a clean check and Git integrity verification. It restarted the four isolated auxiliary services referencing WD5T. The sandbox DB stayed separate. Map 05 used the pinned R003 binary and Lua with optional `--lazy` zone loading. The timing improvement is observational. The precise cause of the earlier stalls remains open.
* The active window was at character selection. All seven protected checks, the inventory ZIP, all 1,165 file sizes and the pinned map matched. At recovery the branch was local at `d95097b` plus working changes. GitHub main was `94ae3b3`, with no open PRs. Three missing temporary worktrees were left registered.

### Execution and evidence

The windowed F1 client entered West Ronfaure at 02:23:30 UTC on December 31. Kupipi joined before Naji. The client and server used the private R003 environment. The [trial](../tools/native_trust/cognitive_f1.py) used two private CPU services with one low-priority thread each. The [engine](../compainion_cognition/runtime.py) checked the synthetic owner and scoped roster, budget, permitted layouts, confidence and observation lifetime. It reevaluated the live state and consumed each grant once. Only the adapter constructed fixed chat commands. The autonomous scout proposed Roles on this roster and received no grant.

The explicit guard requests were “Keep our healer in the rear.” and “Give the party more room.” The first permits only Roles. For the second, [policy](../compainion_cognition/formation.py) permits Columns or Spread. The Nomic nearest-example classifier selected Spread. The spacing comes from policy. Naji took the front slot for Roles despite joining second. Spread returned the two to summon order on a rear arc. Server measurements come from two successive settled samples checked against the Python planner.

| Run and choice | Observation → grant → confirmed row | Model proposal ms | Grant age s | Send completion age s | Final separation in yalms |
|---|---|---:|---:|---:|---:|
| Initial Roles | 194 → 202 → 210 | 112 | 1.909 | 2.024 | 3.000002 |
| Initial Spread | 218 → 226 → 234 | 116 | 1.980 | 2.095 | 5.000008 |
| Revised Roles | 1372 → 1378 → 1384 | 95 | 1.578 | 1.726 | 3.000002 |
| Revised Spread | 1394 → 1402 → 1408 | 93 | 1.675 | 1.812 | 5.000008 |

The first two grants were timely. Both tool exits were late. The exact key-down times were unavailable. The adapter now starts within 120 ms of a fresh observation, uses a 76 ms key delay, rechecks focus after authorization and reserves at least 180 ms for Return. A late or ambiguous completion is unconfirmed. The revised pair met the two-second submission bound. Observed confirmation came 2.566 and 2.930 seconds after the source samples. These durations include input and observation time. The two-second intent target does not measure settled gameplay.

Worst horizontal slot error at the revised endpoints was under 0.000012 yalm. Roaming intervals during rows 1371–1408 had 400.0 ms median and 400.2 ms p95. The game client's frame rate was unmeasured. The second run peaked at 617.1 MiB summed model high-water marks, with zero model swap and at least 7,911 MiB sampled host memory available at the two replies. SmolLM2 chose “Acknowledged, Captain.” and “All set, pal!” from separate allowed sets. Replies remained local. No free-form dialogue, combat, healing, persistent learning or autonomous execution was tested.

### Reproduction and boundaries

Use `python3 -B -m tests.native_trust.verify_cognitive_run "$F1"` from the CGS root with the private F1 root described in [R003](ffxi-governed-f1.md). The replay pins the first 234 and 1,408 rows of the 000801Z trace and both SQLite ledgers under `governed-05/evidence`. It checks action lifecycle, timing, advisory-only handling, actual movement, roster stability, goals and separation. Preserve the append-only trace. A fresh invocation of the live trial requires newly verified state and an authorized isolated session. The trace has a 4,500-row cap. Default mode screens synthetic inputs without dispatch, but still checks the isolated trace binding and client window unless prewarming for a live run. Use the replay for offline verification. No background decision loop remains.

Two replay checks and 16 focused tests passed, including cancellation after slow authorization. Protected files matched after the trial. Keep at least 4,096 MiB available, at most 768 MiB of model RSS, zero model swap and serial requests under the existing caps. Retain the 99% structured validity, 95% unambiguous accuracy and two-second warm p95 targets. Four abstentions count against accuracy. Broad-language accuracy remains below target. The controlled probes do not establish general production readiness.

### Specialist comparison

The interrupted XPS transfer completed after name resolution failed and the prior session retried with pinned SSH. Both Nomic files matched SHA-256 `d4e388894e09cf3816e8b0896d81d265b55e7a9fff9ab03fe8bf4ef5e11295ac`. The comparison reused that copy. It supplied only public examples and synthetic queries to a private XPS Unix socket through SSH. The Deck kept the classifier, policy boundary and SmolLM2. The benchmark had no game sender. The temporary XPS process exited.

| Encoder location | Correct | Intent median / p95 / max ms | Six valid replies | Exchange median / max s | Deck peak MiB |
|---|---:|---:|---:|---:|---:|
| Deck | 92/96 | 98 / 124 / 143 | 6/6 | 2.03 / 2.20 | 597.7 |
| XPS | 92/96 | 146 / 360 / 660 | 6/6 | 2.12 / 2.52 | 421.2 |

Both used one CPU thread per model, 48 examples, 96 paced queries and three pairs of synthetic exchanges. The four errors were identical. Classification scores are before the language veto. Deck ran first and the generator stayed resident across placements. Startup to encoder availability was 0.26 s locally and 1.64 s including SSH remotely. Index creation took 3.37 and 3.23 s. The remote process peaked at 150.5 MiB, zero swap and a highest sampled system sensor of 69.1 °C. Roaming p95 during the probes and exchanges stayed under 401 ms on both routes. Keep the Deck-local pair for this trial. The XPS saved 176.5 MiB of Deck model memory but added tail latency. Remote service failure must never trigger a gameplay fallback. The current live adapter remains local only. No changes were made to the PSMS checkout, original installation, database configuration or phone software.

Private `pair.py` and `pair.jsonl` preserve the benchmark and measurements. The harness contains host-specific paths and a one-time socket. Verify live addresses, host identity, temporary paths and model digest before reuse. See the December 30 working note in the CICS reconciliation repository at `docs/heterogeneous-inference-2026-12-30.md` for device and pooled-memory evidence.
