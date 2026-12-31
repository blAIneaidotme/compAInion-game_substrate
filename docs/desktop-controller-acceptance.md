# Desktop controller acceptance · December 30–31, 2026 Phoenix

**Physical rehearsal passed on one Deck and DualSense Edge. Live radial execution remains open.** Start with the [rehearsal design](command-center.md). The owner confirmed seeing the simulated Close panel at 2 yalms and the two markers together. The earlier simulated Spread change is machine evidence only. Neither run sent a command to FFXI.

## Recovery

The canonical WD5T checkout on `integration/ffxi-governed-f1` began clean at `fecd3ff`. GitHub was four commits behind at `47a0f13`. A normal fast-forward published the four existing commits and a remote read verified the exact tip. No main integration. The separate CICS chronology, architecture and implementation notes matched their saved local copies and remain uncommitted there.

The review service exhausted its allowance before committing the first guided run. The process, log and source survived overnight. Read-only inspection verified the same open log and matched all four working files to the original run. The next day the owner clarified that the first run was free exploration. Preserve observed transitions without inferring that an instruction was followed.

| Revision | Scope |
|---|---|
| `31d538b` | Guided controller check, local transition log and test |
| `2ef9b22` | Opt-in Linux gamepad reader, larger prompts, physical replay checks |
| `279858c` | Bluetooth removal handling, return after reconnect, focus checks and practice prompt fix |

## Conditions and evidence

Deck host reported SteamOS 3.9.8, AMD Custom APU 0932, 15,153,352 KiB total memory, KDE Wayland and system Python 3.14.6. FFXI was closed normally. The launcher retained its startup and runtime guards. The game server, client, Steam Input and OS bindings were unchanged. No privileges or new models were required by the rehearsal.

| Check | Recorded result |
|---|---|
| Original SDL session | All eight wheel categories reached. A detach dismissed the wheel. The interface rearmed at neutral. Roles, Spread and Close each produced one simulated operation. HUD settings and a cancellation were observed. |
| Morning reconnect | The same process saw a connected Edge again. Repeated shoulder attempts timed out. Linux reported full analog travel on ABS_Z and ABS_RZ. SDL reported the changing raw axes 2 and 5 as right-stick axes and expected triggers on 3 and 4. The issue was axis assignment. The trigger threshold and native bindings stayed unchanged. |
| Linux input check | The optional [reader](../compainion_center/linux_pad.py) uses standard button codes and axis ranges from the explicitly selected gamepad. The same 65% trigger threshold, 180 ms window and 500 ms hold opened the wheel. The owner reached HUD, switched display profiles, returned, highlighted and canceled Spread, then confirmed Spread and Close. The local downstream counter resumed after dismissal. |
| Display feedback | The owner did not notice the first Spread result. The practice prompt could repeat Spread even after completion. Corrected subsequent prompts to allow free navigation. The owner explicitly confirmed seeing the Close result. |
| Deliberate disconnect | The first Linux power-off exposed a Python evdev SystemError in the active-key query and closed the window. No further action was sent. The corrected run dismissed the wheel, cleared authority and stayed open. Power-on rearmed the same interface at neutral. The wheel reopened. Losing focus dismissed it without execution. |
| Configurable activation | The wheel has no Controller sector. Triangle opens the Center. The owner changed Controller → Hold duration from 500 to 650 ms, backed out and opened the wheel again. About 688 ms elapsed between first pending sample and wheel open. This includes chord recognition. The profile retained Expanded and 650 ms. |
| Automated | 332 pytest tests and 236 subtests passed, six conditional skips. System Python passed all 26 focused tests, including Cairo. The separate nine voice tests and cached offline native C++ probe covered the remaining skips. Expired confirmations, denial, drift and missing outcomes are automated evidence. Five historical F1 checks, source manifests, both original image checksums and protected file comparisons passed. |
| Input isolation preflight | A throwaway read-only bubblewrap process with a private device tree saw zero input event nodes and zero hidraw nodes. Host counts were 28 and 15. This does not establish Steam, Proton, focus, alternate paths or controller passthrough behavior. |

## Reproduce without live gameplay

Use the host desktop with all games closed. The selected device must expose standard independent trigger axes, hats and face controls. Identify the current event number rather than assuming it remains 24.

```bash
grep -l 'DualSense Edge Wireless Controller$' /sys/class/input/event*/device/name
# Example only when the matching node is event24
python3 -B -m compainion_center --check-controller --linux-pad /dev/input/event24
```

The optional reader uses installed Python evdev. The SDL route remains available with `--index`. The Linux path neither grabs devices nor injects events. The check writes state transitions, settings and outcomes to private files, excluding raw input streams and hardware IDs. Reconnection checks identity in memory. A changed device may require intentional reselection. Close the window to release the descriptor. Restore the 500 ms rehearsal preference via Controller → Hold duration if desired. No system rollback is necessary.

```bash
state="${XDG_STATE_HOME:-$HOME/.local/state}/compainion-center/ffxi/rehearsal"
python3 -B -m tests.verify_controller_run "$state"
python3 -B -m unittest tests.test_command_center
.venv/bin/python -B -m pytest -q -p no:cacheprovider
```

The [read-only verifier](../tests/verify_controller_run.py) pins the first 218, 107 and 70 transition lines of three private runs and checks the associated operation rows 1–27 and 28–45. Later append-only events do not change those prefixes. Keep the original logs and SQLite file together. The existing six local PNG renders in Pictures/CGS-2026-12-30-rehearsal are programmatic renders separate from the [two conceptual originals](../documentation/design/ai_command_center/visual_references/README.md). No live gameplay recording was made.

## Next gate

Preserve native controls and demonstrate isolation upstream of the client, including unmodified ordinary events, partial chords, cancellation, focus loss, latency and recovery. Require evidence that the game cannot see the physical device in parallel with any intended input stream. No shared-game chord has been approved. The map 06 trace is at 4,500 rows. Preserve it and use a fresh isolated F1 binding before any live command. Continue with server verification, a human-observed live outcome, then the first research report. Gaming Mode on the internal display follows Desktop acceptance. External Samsung display work is later.

The [original voice trial](voice-f1.md) still requires Apply. The [Deck/XPS comparison](local-cognition-f1.md) remains a synthetic placement result. Direct voice execution is authorized but deferred. No knowledge runtime, synchronized conversation or autonomous authority is added.
