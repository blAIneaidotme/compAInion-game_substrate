# CGS development checkpoint · December 30, 2026 · Phoenix

**Resume here.** Recover the previous local Codex transcript separately, then compare it with [continuity](../PROJECT_CONTINUITY.md), the [capability inventory](REPOSITORY-ARCHITECTURE-RECONCILIATION.md#december-30-capability-inventory) and the [roadmap](CGS-ENGINEERING-ROADMAP.md#december-30-development-objectives). The last verified voice-driven formation required a separate click. No Command Center implementation or gameplay server operation occurred during reconciliation.

## Repository and history

- Canonical checkout on WD5T under `data_archive`, in the blAIneaidotme repository collection, directory `compAInion-game_substrate`. Use `git rev-parse --show-toplevel` for the absolute path. The local voice shortcut and repository history point here. The legacy CompAInion checkout is separate.
- [GitHub repository](https://github.com/blAIneaidotme/compAInion-game_substrate) · `origin` · [integration/ffxi-governed-f1](https://github.com/blAIneaidotme/compAInion-game_substrate/tree/integration/ffxi-governed-f1).
- Starting HEAD `d95097b60631057c13e520604726dbbfd4bf9eba`. No upstream, no staged changes, three modified files and 32 untracked files. The four commits absent from the initial remote refs were `684f119`, `78a3429`, `7495ecb` and `d95097b`. They preserve historical reconciliation, transfer boundaries, governed roaming and R003 evidence.
- Remote main advanced from `94ae3b3` to [2796292](https://github.com/blAIneaidotme/compAInion-game_substrate/commit/2796292a87b5784fa2d572f759515a057d9b691f) during review. Its sole new commit supplied two PNGs, a README and a design assignment. All four were reconciled on this branch without a merge. Main retains the original commit. A future integration should preserve the evidence clarifications and checksum mapping in the two Markdown files.
- The development branch was absent on GitHub. The first publication established tracking and GitHub returned `187c489f9e105fd3aae4ef6f98cf63ed51daf247`. The following documentation commit adds this record. Identify that commit by the creation of this file, independently of future branch movement.

| Commit | Scope |
|---|---|
| `095ac8e` | Local cognition, benchmarks, isolated launcher option, map 05 replay and results |
| `bd1b3f7` | Private voice prototype, review gates, tests and map 06 replay |
| `55de227` | Original Downloads bytes and SHA-256 manifest |
| `187c489` | GitHub upload reconciliation, numbered filenames, design assignment and reference inventory |
| This checkpoint | Architecture, status, capability boundaries, roadmap, continuity and verification |

```bash
git log -1 --diff-filter=A --format=%H -- docs/ffxi-governed-checkpoint-2026-12-30.md
git rev-parse HEAD
git ls-remote origin refs/heads/integration/ffxi-governed-f1
git rev-list --left-right --count HEAD...@{upstream}
git status --short --branch --untracked-files=all
```

At publication the expected result is matching hashes, zero commits on either side and no changed paths. Local main at `684f119`, the other branches, the earlier backup stash and three stale temporary worktree registrations were left alone.

## Evidence and limits

| Track | Reconciled result |
|---|---|
| [Native and governed F1](ffxi-governed-f1.md) | Two native traversals, 734 complete native rows, 483-row governed comparison. Six layouts and Native restoration with two Trusts in one zone. |
| [Integrated local AI governance](local-cognition-f1.md) | On map 05 the first two sends returned late. After correction Nomic selected Roles and Spread from fixed text requests. Submission ages were 1.726 and 1.812 seconds. Server positions settled at approximately 3 and 5 yalms. Scout received no grant. SmolLM2 supplied constrained acknowledgements. |
| [Reviewed voice](voice-f1.md) | Map 06 recorded one explicit Guard request, approved Spread, send and confirmation at revisions 1746 → 1754 → 1758. Actual gap 4.915477 yalms. Two settled samples. The trial account reports spoken confirmation. The replay establishes the post-review outcome. The full trace has reached its 4,500-row limit. |
| Local experiments | Selection scored 80/90 on broader development phrases and 92/96 on constrained probes. The broader 95% target remains unmet. Scoped synthetic lookups and the XPS comparison establish neither production RAG nor remote gameplay. |
| [Visual targets](../documentation/design/ai_command_center/visual_references/README.md) | Both requested titles existed as PNGs only. Raw bytes, SHA-256 and decoded RGB matched the uploads. Keep one copy each as 01 and 09. Originals remain in Downloads. References 02–08 remain unsupplied. |

## Verification performed

- Repository suite with local Unix sockets available passed 307 tests and 236 subtests. The five conditional skips were exercised separately. All nine voice and review tests passed in the private environment, including four adapter tests. The optional native C++ probe passed in the cached offline builder with a temporary copy of the pinned controller. Counts overlap.
- Five evidence checks passed across the three replay modules below. The map 05 manifest verified 15 private artifacts. Its SHA-256 was `6ee85ac158cc7e0d4bd75f7e35791705baa8d5d53e8cbe793c2d5c66c2ae4eec`. The revised map 05 and first map 06 source manifests matched 14 and 10 files respectively. The early and revised map 05 attempts remain distinct.
- Lua selector assertions, shell syntax checks for all three launch/setup scripts, Git integrity and image comparisons passed. No new live trial, model benchmark, audio capture or server launch was necessary.

From the repository root, set `F1` to the private root described in [R003](ffxi-governed-f1.md). These checks use saved data.

```bash
.venv/bin/python -B -m pytest -q -rs -p no:cacheprovider
luajit tests/native_trust/form.lua
python3 -B -m tests.native_trust.verify_f1_run "$F1/traces"
python3 -B -m tests.native_trust.verify_cognitive_run "$F1"
python3 -B -m tests.native_trust.verify_voice_run "$F1"
(cd "$F1/governed-05/evidence" && sha256sum -c SHA256SUMS)
sha256sum -c "$F1/governed-05/evidence/margin-source.sha256"
sha256sum -c "$F1/governed-06/evidence/first-source.sha256"
(cd documentation/design/ai_command_center/visual_references && sha256sum -c SHA256SUMS)
```

Private traces, ledgers, credentials, certificates, room state, audio, conversation transcripts, machine configuration, model weights, generated catalogs, caches and build outputs stay outside this change. GitHub contains the source, checksums, replay tests and measured summaries. A checkout alone cannot replay private runs.

## Outstanding objectives

- Direct voice-only execution lacks an implementation and acceptance evidence. The default console previews. Preserve explicit review and the distinction between submission and confirmation.
- The controller-operated radial interface, AI Command Center, HUD, synchronized communication and game-knowledge RAG are planned. The [design assignment](../documentation/design/ai_command_center/CGS_AI_COMMAND_CENTER_VISUAL_DESIGN_SPECIFICATION.md) provides visual direction only.
- Continue offline group-transition checks and investigate the watchdog exits and shutdown fault. Keep the [other eleven native cases](ffxi-trust-live-results.md), broader language qualification, mixed-party movement, combat, larger rosters, persistent profiles and cross-session resource governance open. The deterministic PC and WHM paths retain their prior scope.
