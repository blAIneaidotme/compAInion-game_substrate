# CGS AI Command Center — Visual References

These images are conceptual implementation targets. The [isolated rehearsal](../../../../docs/command-center.md) implements radial controls, the Command Center and a limited HUD. The [supplemental brief](../supplement-iv.md) uses WebP working titles for the two PNGs identified below. [Image 09 guidance](../09-communication-brief.md) describes future synchronized party communication. The [isolated voice trial](../../../../docs/voice-f1.md) used a separate desktop console and required a human click.

The [visual design specification](../CGS_AI_COMMAND_CENTER_VISUAL_DESIGN_SPECIFICATION.md) covers 01–08. Image 09 is a supplemental concept from the same upload. Images 01 and 09 are present as original generated PNGs. Images 02–08 are planned in the specification but were not available in the supplied files.

| Image | Purpose | Status |
| --- | --- | --- |
| [01 — Tactical radial command wheel](01_tactical_radial_command_wheel.png) | Controller-first party commands and category navigation. | Reference present |
| 02 — Formation radial submenu | Formation selection, spacing and anchor. | Not supplied |
| 03 — Behavior governance radial | Companion behavioral modes and governance. | Not supplied |
| 04 — AI Command Center overview | Party-wide management and configuration. | Not supplied |
| 05 — Individual companion configuration | Per-companion controls and settings. | Not supplied |
| 06 — Knowledge governance | Companion knowledge and its governance. | Not supplied |
| 07 — Communication and personality | Communication preferences and personality settings. | Not supplied |
| 08 — In-game companion HUD | Compact gameplay status and tactical context. | Not supplied |
| [09 — Unified voice and in-game chat](09_unified_voice_and_ingame_chat.png) | Synchronized party chat, voice activity, companion status, and independent controller-based tactical commands. | Reference present |

Image 09 illustrates a proposed unified conversation across speech and text, with independent channel controls and a distinction between natural conversation and tactical execution authorization. It does not establish that voice transcription, speech synthesis, native chat synchronization, or external voice adapters exist in CGS.

## Original files and integrity

The December 30 upload at `2796292` and the local Downloads files matched byte for byte. The originals are 1672 × 941 PNGs. No matching WebP files were present. The numbered copies retain the original encoding and metadata.

| Downloads original | Repository filename |
|---|---|
| CGS Tactical Party Commands.png | 01_tactical_radial_command_wheel.png |
| CGS Fantasy Party Voice Interface.png | 09_unified_voice_and_ingame_chat.png |

[SHA256SUMS](SHA256SUMS) records the original hashes under the numbered names. To verify both copies and their originals from this directory, run

```bash
sha256sum -c SHA256SUMS
cmp 01_tactical_radial_command_wheel.png "$HOME/Downloads/CGS Tactical Party Commands.png"
cmp 09_unified_voice_and_ingame_chat.png "$HOME/Downloads/CGS Fantasy Party Voice Interface.png"
```
