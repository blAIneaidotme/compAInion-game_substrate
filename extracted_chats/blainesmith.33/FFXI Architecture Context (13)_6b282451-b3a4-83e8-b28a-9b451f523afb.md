# FFXI Architecture Context (13)

- Conversation ID: `6b282451-b3a4-83e8-b28a-9b451f523afb`
- Exported: 2026-12-23T16:56:50.570Z
- Scope: human-visible user/assistant messages on the active conversation branch
- Raw source: matching .raw.json archive containing the complete ChatGPT conversation endpoint response

---

## Assistant

Correct. That changes the implementation constraint in a useful way: **we don't necessarily need a game-native addon or a specialized overlay framework.**

A conventional desktop window could work if it supports:

- **Transparency:** The window background is transparent, with only the launcher icon and panel elements visible.
- **Always-on-top:** It remains above the FFXI client.
- **Frameless presentation:** No title bar, borders, or conventional desktop-window appearance.
- **Toggle behavior:** Clicking the icon opens the panel; clicking it again closes the panel without terminating the application.
- **Focus management:** Closing the panel returns normal keyboard and mouse interaction to the game.
- **Positioning:** The launcher can be moved and its position remembered.

That gives us a potentially simpler architecture: retain the Python configuration model, use a desktop GUI framework capable of transparent windows, and build the launcher and panel as two states of the same interface.

The important caveat is that transparency and click-through/focus behavior depend on the Linux display server, compositor, window manager, and how FFXI is running. We need to verify those before choosing the framework.

**I'd keep the architecture investigation open until Codex evaluates this specific launcher-based approach.** It may turn out that a regular transparent window is exactly what we need.

## User

Correct. That changes the implementation constraint in a useful way: **we don't necessarily need a game-native addon or a specialized overlay framework.**



A conventional desktop window could work if it supports:

- **Transparency:** The window background is transparent, with only the launcher icon and panel elements visible.
- **Always-on-top:** It remains above the FFXI client.
- **Frameless presentation:** No title bar, borders, or conventional desktop-window appearance.
- **Toggle behavior:** Clicking the icon opens the panel; clicking it again closes the panel without terminating the application.
- **Focus management:** Closing the panel returns normal keyboard and mouse interaction to the game.
- **Positioning:** The launcher can be moved and its position remembered.

That gives us a potentially simpler architecture: retain the Python configuration model, use a desktop GUI framework capable of transparent windows, and build the launcher and panel as two states of the same interface.



The important caveat is that transparency and click-through/focus behavior depend on the Linux display server, compositor, window manager, and how FFXI is running. We need to verify those before choosing the framework.



**I'd keep the architecture investigation open until Codex evaluates this specific launcher-based approach.** It may turn out that a regular transparent window is exactly what we need.



I'm not sure if codex was running, and if I provided this output yet



Implemented the initial configuration panel.



**Files created:**

- `compainion_config/model.py` — immutable, game-neutral identity and configuration with defaults and validation. It has no AI model assignments or Tkinter dependency.
- `compainion_config/panel.py` — standalone Tkinter/ttk window with the companion name, disposition radio buttons, six 0–100 sliders, numeric values, and a live preview.
- `compainion_config/__init__.py`
- `tests/configuration/test_model.py`
- `tests/configuration/__init__.py`

**Verification:** All 4 focused model tests passed; `git diff --check` reported no issues. The panel could not be opened in this environment: Tkinter failed to connect to display `:0`.



From the repository root, launch it with:
```
python3 -m compainion_config.panel

```

The settings are in-memory only and reset when the window closes. No live companion or game server was contacted. No commit or push was made. The worktree also contains other pre-existing untracked and modified files; I left them untouched.

## Assistant

This is the **initial configuration-panel implementation report**, not the overlay architecture investigation report.

We have already discussed the substance of this implementation:

- The configuration model and initial Tkinter panel were created.
- Four model tests passed.
- The panel itself was **not successfully launched or visually inspected** because Tkinter could not connect to display `:0`.
- The settings are temporary and reset when the window closes.
- No live companion or game server was touched.

The separate task was to investigate the appropriate overlay architecture. That investigation should now account for your clarification that a conventional desktop window is acceptable if it can be transparent, frameless, always-on-top, and toggleable through a small launcher icon.

**I would not discard the existing work or ask Codex to implement another GUI yet.** The configuration model may be reusable; the Tkinter presentation layer is what needs evaluation.

I can't determine whether Codex is still running from this conversation. Do you have its current task or status visible?

## User

ok, then lets keep going

## Assistant

Next, let's finish the **overlay architecture investigation** before changing the GUI implementation.

The key question is whether we can retain the Python configuration model and replace the ordinary Tkinter presentation with a transparent, frameless launcher-and-panel interface.

Give Codex this task:

<WritingBlock id="63821" variant="standard">Continue the CompAInion UI architecture investigation. Do not implement anything yet.

## Updated interface requirements

The intended interface is a small, floating CompAInion launcher over the FFXI client—not a conventional desktop application window.

A conventional desktop GUI framework is acceptable if it supports the required behavior:

1. A small, transparent launcher icon remains visible above the game.
2. Clicking the icon opens a compact configuration panel.
3. Clicking the icon again closes the panel without terminating CompAInion.
4. The launcher can be repositioned, preferably by dragging.
5. Its position can eventually persist between sessions.
6. The interface is frameless, with no conventional title bar or window borders.
7. Closing the panel restores normal game interaction.
8. The interface must not unnecessarily steal keyboard focus while closed.
9. The configuration model remains game-neutral and independent of the presentation framework.

## Investigation

- Determine whether the current Linux desktop session uses X11 or Wayland.
- Identify the compositor/window manager and relevant transparency support.
- Evaluate whether the existing Tkinter implementation can meet these requirements.
- Compare it with other Python GUI frameworks if necessary.
- Evaluate always-on-top behavior, transparency, mouse interaction, focus handling, click-through limitations, and compatibility with FFXI running under its current display configuration.
- Determine whether fullscreen versus borderless-windowed game mode affects feasibility.
- Consider whether a single transparent window can implement both launcher and panel states.

## Deliverable

Recommend one implementation approach based on the actual environment.

Explain:
- What can reliably work.
- What limitations or uncertainties remain.
- Whether the existing configuration model can be retained.
- The smallest practical proof of concept to verify the launcher and toggle behavior.

Do not modify files, install dependencies, launch another companion, interact with the running Hawtsforyou process, contact the game server, or commit/push anything.

Keep the investigation focused on this interface. Do not expand into unrelated CompAInion features.</WritingBlock>

When Codex returns its findings, we'll evaluate the recommendation before authorizing implementation.

## User

also, I can delete the FFXI server 2 from steam since we know we can use another account without a second client window correct?

## Assistant

**Yes, with one important distinction:** we have established that an FFXI client can run headlessly, without rendering a second visible game window.

That means:

- You do not need a second visible FFXI window to run another account.
- You still need a separate client process for that account.
- The second account can operate without displaying its own game interface.

If **FFXI Server 2** in Steam is simply a shortcut used to launch that second instance, you can remove the Steam shortcut without uninstalling FFXI or deleting the actual server files.

I would first confirm that the headless launch method is documented and reproducible. I wouldn't remove anything that might still be serving as the launch mechanism until then.

**So the second visible client window is unnecessary; the second client process is not.** <MemoryCite />

## User

I see, I'll leave it just in case.

## Assistant

That's the safer choice. Keep it as a fallback until the headless second-account launch path is fully documented and reproducible.

## User

## Environment

The session variables identify **KDE Plasma on Wayland**: `XDG_SESSION_TYPE=wayland`, with `WAYLAND_DISPLAY=wayland-0` and `DISPLAY=:0`. KWin 6.7.3 is installed, so KWin is the expected compositor. I could not query the active compositor directly: `wayland-info` was denied access, and X11 queries could not open `:0`. Treat the live compositor details as **environment-reported, not runtime-verified**.



Qt 6’s Wayland client libraries and KDE’s `layer-shell-qt` plugin/QML module are present. PySide6 and PyQt are not installed. Tkinter is installed, but it could not connect to the display in this session.

## Recommendation

Use **PySide6 with Qt Quick/QML and KDE’s `layer-shell-qt` integration** for the overlay proof of concept. The layer-shell component is specifically intended to let Qt applications use Wayland layer surfaces. [KDE LayerShellQt](https://github.com/KDE/layer-shell-qt)



A normal Wayland application surface is controlled by the compositor: applications generally cannot set or read their own top-level position. Qt’s always-on-top flag is also a request to the window system, so it does not by itself guarantee that a launcher stays above the game. [Qt window positioning on Wayland](https://doc.qt.io/qt-6/application-windows.html), [Qt window flags](https://doc.qt.io/qt-6/qt.html)



The proposed UI can use **one frameless, transparent surface** in two sizes: a small icon state and an expanded panel state. The panel can toggle without exiting the UI process. Qt supports translucent frameless windows where compositing is available. [Qt translucent windows](https://doc.qt.io/qt-6/qwidget.html)



For closed-state focus behavior, configure the layer surface not to request keyboard interaction; the panel currently needs only pointer controls. Click-through requires extra care: making an entire window transparent to input would also prevent clicking its icon. The proof of concept should verify that the surface input region can be limited to the icon when closed and expanded to the panel when open. Dragging and saving its position also need a Wayland-aware approach; ordinary top-level window coordinates are not portable on Wayland.

## Game-mode limits

**Borderless-windowed mode is the better target for the first test.** Fullscreen behavior cannot be guaranteed: Plasma’s protocol documentation describes always-visible panel behavior as excluding fullscreen windows. [Plasma shell protocol](https://sources.debian.org/src/plasma-wayland-protocols/1.23.0-1/src/protocols/plasma-shell.xml)



I did not inspect the running FFXI window or process, so I cannot establish whether it currently uses fullscreen or borderless mode, or verify overlay stacking against it. The launcher’s placement over that exact configuration remains unverified.

## Smallest useful proof of concept

Build a single Qt Quick window with a transparent icon state and a compact panel state. Test:

- Frameless rendering, stacking, and transparency under this Plasma Wayland session.
- Icon-to-panel toggle while the UI process stays open.
- Dragging and position behavior.
- Input-region behavior outside the icon/panel.
- Keyboard focus while closed.
- Borderless-windowed display first; fullscreen as a separate compatibility check.

Keep the current `compainion_config/model.py` unchanged. It is already Tkinter-free and game-neutral; the Qt panel can read and update that model through a small presentation adapter.



No files were modified, no dependencies were installed, and no game or companion process was contacted.

## Assistant

This is a useful investigation, and the recommendation is technically aligned with the interface we want.

**I agree with the proposed direction: PySide6 + Qt Quick/QML + KDE LayerShellQt.**

There are several important conclusions:

1. **We can retain the configuration model.** `compainion_config/model.py` is already independent of Tkinter, so replacing the presentation layer does not require replacing the underlying configuration architecture.
2. **One window can serve both purposes.** A single transparent surface can present the small launcher and expand into the configuration panel.
3. **Wayland changes how we implement overlays.** We should use the KDE layer-shell integration rather than assume ordinary desktop always-on-top behavior will work.
4. **Borderless-windowed FFXI is our initial compatibility target.** Fullscreen behavior remains uncertain and should be tested separately.
5. **Input handling is a critical acceptance criterion.** The launcher must remain clickable while the rest of the closed overlay does not interfere with gameplay.

One distinction matters: the investigation identifies the recommended architecture, but it has not demonstrated that the overlay actually works over FFXI.

## Next step: minimal proof of concept

I recommend authorizing Codex to build only the launcher proof of concept.

<WritingBlock id="72419" variant="standard">Implement the first CompAInion overlay proof of concept using the architecture established by the investigation.

## Technology
- Python with PySide6.
- Qt Quick/QML.
- KDE LayerShellQt integration for Wayland.
- Retain the existing `compainion_config/model.py` unchanged.

## Scope

Build one transparent, frameless overlay surface with two states:

**Closed state**
- Display a small CompAInion launcher icon.
- Remain above the FFXI client using the appropriate Wayland layer-shell configuration.
- Do not request keyboard focus.
- Restrict pointer interaction to the launcher where supported.

**Open state**
- Clicking the launcher expands the same surface into a compact panel.
- Display a simple placeholder panel identifying it as the CompAInion configuration interface.
- Clicking the launcher again returns to the closed state.
- Do not terminate or restart the application during toggling.

**Interaction**
- Support repositioning the launcher if practical with the chosen Wayland integration.
- Do not compromise game input handling to implement dragging.
- Position persistence is not required for this first proof of concept.

## Verification

Verify and report:
1. Transparent rendering.
2. Frameless appearance.
3. Layer-shell stacking behavior.
4. Launcher-to-panel and panel-to-launcher toggling.
5. Application process remains alive during toggling.
6. Keyboard focus behavior while closed.
7. Pointer input outside the launcher while closed.
8. Any limitations encountered.

Test under the current KDE Plasma Wayland session. If possible, test over FFXI in borderless-windowed mode, but do not change the running game's configuration or interact with the live Hawtsforyou process.

## Constraints
- Do not modify the existing configuration model.
- Do not implement the actual configuration controls yet.
- Do not connect to the game server or companion.
- Do not start another companion.
- Do not install system-wide dependencies.
- If dependencies are missing, report what is needed before installing anything.
- Do not commit or push.
- Keep unrelated worktree changes untouched.

The deliverable is a working, visually inspectable launcher and toggle—not merely a passing test suite.</WritingBlock>

This is the right next milestone: prove that the interface can coexist with the game before investing in its actual controls.

## User

I closed out my personal account last night. and when I logged back in, it won't let me invite Hawtsforyou. I think it's stuck in another party. I need a way to have her leave her party so I can invite her

## Assistant

In FFXI, the command to leave a party is:

```text
/pcmd leave
```

The important distinction is that **Hawtsforyou must execute that command from her own character session**. Issuing it as Exotaru would make Exotaru leave instead.

There are two possible routes:

1. **If you can access Hawtsforyou's client directly:** enter `/pcmd leave` on her character.
2. **If you're the leader of the party she's currently in:** use `/pcmd kick Hawtsforyou` from the leader's character.

For CompAInion, we don't yet have a verified, safe way to send that command to the already-running Hawtsforyou process. I don't want to risk disrupting the live companion just to solve a party-state problem.

**What exact message does FFXI give you when you try to invite her?** That will help distinguish an existing-party restriction from another invitation problem.

## User

/pcmd leave
/raiseaccept retries a pending Raise. Automatic acceptance is enabled.
/sound party uses <scall1>. /sound local uses desktop audio or terminal bell. /sound off sends plain OOM.
/heal rests. /stand gets up. /autorest on sends OOM in party chat below 8 MP and enables automatic recovery. /autorest off disables it.
/cure Exotaru casts once. /autoheal on or /autoheal off controls healing below 75%.
Emotes: bow, salute, laugh, no, yes, wave, goodbye, joy, cheer, clap, smile, dance
/party accepts Exotaru’s next invite. /follow also enables movement. /stop disables both. /vitals shows and watches HP and MP. /vitals off stops the display. /track toggles diagnostics. /logout exits.

## Assistant

That output tells us something important: **`/pcmd leave` is being intercepted by Hawtsforyou's custom command handler.** It is not reaching the FFXI client.

The command handler currently has no party-leave command. Its help output lists `/party`, which accepts Exotaru's next invitation, but nothing that makes Hawtsforyou leave an existing party.

There are two separate things we need to address:

1. **Immediate workaround:** Execute `/pcmd leave` in Hawtsforyou's actual FFXI chat, not through the companion command interface. Alternatively, the current party leader can remove her.
2. **CompAInion improvement:** Add a properly validated party-management capability so Hawtsforyou can leave her current party through the companion's control interface.

One question before we change anything: **Can you currently access Hawtsforyou's FFXI client separately, or is she only running through the existing background companion process?**

I want to avoid disturbing that live process while we solve this.

## User

# Response annotations:
Each item contains text selected from an earlier Codex response and may include a user comment. Treat items as Annotation 1, Annotation 2, and so on in array order. Use every selection as context and address every comment. For every annotation you address, include `:codex-annotation{index="N" id="ID"}`, where N is its one-based array position and ID is its exact id (omit the id attribute if absent). Do not use unstructured annotation labels.
<response-annotations>
[{"id":"a1dfd6c4-931f-48b3-86fc-738c8bf29f52","text":"Hawtsforyou's actual FFXI chat","source":{"bodyOffsets":{"startOffset":433,"endOffset":463},"messageId":"2785722a-72df-41ea-b5d9-fec4a4a11016","startOffset":433,"endOffset":463}}]
</response-annotations>

## My request:
this is a headless connection. now you're scaring me if you don't even know what the fuck we're doing

## Assistant

You're right. I lost track of the architecture we've been building, and my last response was wrong.

Hawtsforyou is connected **headlessly**. There is no separate FFXI chat window for you to access. The existing Python companion process is how she interacts with the game. I should have known that from our previous work.

Here's what your output actually tells us:

- You issued `/pcmd leave` through Hawtsforyou's command interface.
- Her custom command parser did not recognize it as a supported command.
- Instead, it printed its own help text.
- Therefore, **the leave-party command never reached the game server.**

This is a missing capability in the companion's command/control layer, not a problem with you using the wrong interface.

The solution is to give Hawtsforyou a supported, validated way to leave her current party through the existing headless connection. We need to inspect the existing party-management and game-command pathways before implementing that. We must not disturb the running process.

I also haven't forgotten our development standard: one small, verifiable change at a time, with the live companion protected.

I apologize. You shouldn't have to keep re-establishing the basic architecture we've already established. :codex-annotation{index="1" id="a1dfd6c4-931f-48b3-86fc-738c8bf29f52"}

## User

Added the overlay proof-of-concept source:

- overlay.py
- overlay.qml

It uses one frameless Qt Quick window, requests KDE’s top layer with keyboard interaction disabled, toggles between launcher and placeholder panel without exiting, and supports right-button dragging. The Python side sets a circular closed-state input mask and a panel-sized open-state mask. The existing configuration model was left unchanged.



**Visual verification is blocked:** PySide6 is not installed, and this Python has no `pip`. I did not install dependencies. The existing LayerShellQt plugin is for system Qt 6.11.1, so the needed PySide6 runtime must be compatible with it. `python3 -m compainion_config.overlay` exits with a clear missing-PySide6 message before creating a window.



The four existing configuration model tests pass, and `overlay.py` passes Python syntax parsing. No QML linter is available. Transparency, stacking, toggling, focus, click-through, and drag behavior therefore remain unverified in a visible session; the Wayland display is also inaccessible to this execution environment.



Once a compatible PySide6 runtime is provided, launch from the repository root with:
```
python3 -m compainion_config.overlay

```

No game or companion process was contacted, and no commit or push was made.

## Assistant

This is a useful implementation checkpoint, but the overlay is **not yet a working, visually verified feature**.

Here's the actual status:

| Component | Status |
|---|---|
| `overlay.py` and `overlay.qml` | Implemented |
| Frameless, two-state window | Implemented in source |
| KDE top-layer request | Implemented in source |
| Closed/open input masks | Implemented in source |
| Right-button dragging | Implemented in source |
| Configuration model | Unchanged; four tests pass |
| Actual rendering and interaction | Not verified |
| Compatibility with installed Qt runtime | Unresolved |

The important distinction is that the source implements the intended behavior, but we don't yet know whether KDE Plasma actually honors all those requests in the running environment.

**I would not install an arbitrary PySide6 package just to get past this.** Its Qt runtime needs to be compatible with the installed LayerShellQt integration. We should identify a compatible installation route first.

Separately, this overlay work does not solve the immediate Hawtsforyou party problem. That requires inspecting the existing headless command parser and the available party-management packet/API path. We should not conflate the two.

My recommendation is to address Hawtsforyou's ability to leave a party first, without touching the running process, then return to the overlay dependency problem. That gives us an immediate functional objective rather than letting UI infrastructure block companion functionality.

## User

I don't care what we use. as long as it gets done, and done correctly. sure. lets go ahead and fix Hawtsforyou right now, and get back to this

## Assistant

We'll prioritize Hawtsforyou's party-leave capability and put the overlay work aside.

One important operational distinction: the currently running Hawtsforyou process has no established IPC control listener. Its terminal parser does not support party departure, and we have explicitly kept that live process off-limits. The work we can safely do now is add and verify the capability in the **offline successor control system**. That gives us a real implementation without injecting commands, restarting her, or risking her current session. It will not change her live party membership until a safe successor transition is authorized.

Give Codex this single task:

<WritingBlock id="63821" variant="standard"># Add Hawtsforyou's party-leave capability

Implement a safe, deterministic party-leave operation in the existing offline CompAInion FFXI successor control system.

## First: trace the actual execution path

Inspect:
- `psms_ffxi_control_v1.py` and its related controller, adapter, and protocol modules.
- Existing party-state observation and party-invitation acceptance.
- The actual outbound FFXI communication mechanism, if one exists.
- Relevant LandSandBoat party-management packet handling and server-side state transitions.

Establish how a leave-party request can travel from the structured control API through the companion's owner loop to the game server, and how the resulting state can be observed.

Do not assume that accepting an invitation and leaving a party use the same mechanism.

## Implementation

If the existing architecture provides a legitimate outbound action path:

1. Add an explicit, allowlisted `party_leave` operation.
2. Route execution through the existing owner-loop/controller architecture.
3. Validate that Hawtsforyou is currently in a party before attempting departure.
4. Use the correct FFXI protocol mechanism, grounded in the existing implementation and LandSandBoat behavior.
5. Distinguish request acceptance, action transmission, and server-confirmed departure.
6. Record accurate outcomes in the existing journal.
7. Ensure retries with the same request ID cannot execute the departure twice.
8. Reject unsupported or indeterminate operations truthfully. Never report successful departure merely because a request was accepted or transmitted.

If the architecture does NOT yet provide a legitimate outbound action path, do not invent one or create a simulated success. Report the exact missing integration and the smallest necessary implementation step.

## Tests

Add focused offline tests covering:
- Departure when currently in a party.
- Rejection when not in a party.
- Correct action routing and validation.
- Transmission failure.
- Server confirmation and failure to confirm.
- Duplicate request/replay behavior.
- Accurate journal outcomes for every terminal state.

Use fake adapters and server responses. No live game connection.

## Hard constraints

- Do not contact, attach to, inject into, restart, reconnect, signal, or otherwise interact with the currently running Hawtsforyou process.
- Do not interact with its PTY.
- Do not start another companion or connect to the FFXI server.
- Do not modify unrelated overlay or configuration work.
- Do not claim the live character has left her party.
- Do not commit or push.

## Completion report

Report:
1. The actual party-leave protocol/action path discovered.
2. Files changed.
3. Whether the capability is genuinely executable or blocked by missing integration.
4. Tests added and results.
5. What remains necessary before this can safely operate on Hawtsforyou's live session.

One capability, fully traced and verified. No shortcuts.</WritingBlock>

The key acceptance criterion is that we must be able to distinguish **"the companion accepted the request"** from **"the game server actually removed Hawtsforyou from the party."** Those are not interchangeable outcomes. <MemoryCite />
