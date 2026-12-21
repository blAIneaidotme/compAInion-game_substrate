# FFXI Architecture Context (12)

- Conversation ID: `6b281d9c-8c8c-83e8-a080-6364950fd6db`
- Exported: 2026-12-20T21:28:12.887Z
- Scope: human-visible user/assistant messages on the active conversation branch
- Raw source: matching .raw.json archive containing the complete ChatGPT conversation endpoint response

---

## Assistant

Good. This closes another specific gap in the Phase 2 contract.

**Verified:** An indeterminate request is terminal for that process lifetime. Repeating its request ID with the same payload replays the original indeterminate outcome; it does not execute again. Reusing that ID with a different payload is rejected without modifying the original record.

- Focused suite: **46 passed**
- Implementation changes: none
- Live process/game server: untouched
- Commit/push: none

The next remaining gap I recommend addressing is **shutdown admission ordering**: prove that once shutdown closes admission, a competing request cannot slip into the queue.

One focused test task, no implementation changes unless it exposes a confirmed defect.

## User

The next remaining gap I recommend addressing is **shutdown admission ordering**: prove that once shutdown closes admission, a competing request cannot slip into the queue.

## Assistant

Use this as the next single Codex task:

<WritingBlock id="63821" variant="standard">Add a focused test for shutdown admission ordering in the Phase 2 control interface.

Verify that:
1. Shutdown closes request admission while holding the admission lock.
2. A competing enqueue attempted after admission is closed is rejected.
3. The rejected request is not inserted into the queue and cannot execute.
4. Any request admitted before shutdown follows the documented shutdown/drain policy.
5. The resulting lifecycle events and request records accurately reflect the outcome.

Do not change implementation unless a confirmed defect is discovered. If a defect is found, report the exact behavior and affected code before making broader changes.

Run the focused control-interface test suite.

Do not interact with live processes or the game server. Do not commit or push.

Report the test added, the behavior verified, and the test results.</WritingBlock>

This tests the boundary that prevents shutdown from racing with new work admission.

## User

Added `test_shutdown_closes_admission_before_competing_enqueue` in test_control_interface.py.

The test verifies shutdown holds the admission lock while closing admission and draining. A competing enqueue waits, then receives `companion_shutting_down` without creating a record or queue item. The previously admitted request is cancelled once, with matching journal events, and cannot be claimed.

No implementation defect was found; implementation files were unchanged. Focused suite: **47 tests passed**. No live process or game server was contacted; no commit or push was made.

## Assistant

Good. This closes the shutdown/admission race with a concrete concurrency test.

The test establishes the intended ordering:

- Shutdown acquires the admission lock, closes admission, and drains the queue.
- A competing enqueue waits for that boundary, then receives `companion_shutting_down`.
- The rejected request creates neither a record nor a queue item.
- Previously admitted work is cancelled exactly once, journaled consistently, and cannot be claimed.

**Phase 2 focused suite: 47 passed.** No implementation changes or live-process interaction.

The next remaining coverage gap I'd address is **disconnect-before-claim**: verify that a client disconnect does not cancel already admitted work, consistent with the no-cancel-on-disconnect policy. This is one narrow test task before we move toward the human-facing interface.

## User

keep going

## Assistant

Next step: verify the no-cancel-on-disconnect policy with one focused test.

<WritingBlock id="74192" variant="standard">Add a focused test for client disconnect before request claim in the Phase 2 control interface.

Verify that:
1. A valid request is admitted and queued.
2. The client disconnects before the owner loop claims the request.
3. The disconnect does not cancel, remove, or otherwise alter the admitted request.
4. The owner loop can subsequently claim and execute the request normally.
5. The final execution outcome and lifecycle journal events accurately reflect successful completion.

Do not change implementation unless a confirmed defect is discovered. If a defect is found, report the exact behavior and affected code before making broader changes.

Run the focused control-interface test suite.

Do not interact with live processes or the game server. Do not commit or push.

Report the test added, the behavior verified, and the test results.</WritingBlock>

## User

Added `test_client_disconnect_before_claim_does_not_cancel_queued_request` in test_control_interface.py.

The test verifies that disconnect leaves the admitted request queued, the owner loop later claims and completes it as `read_completed`, and the journal records insertion, claim, and completion without cancellation or lifecycle rejection. No implementation defect was found, so implementation files were unchanged.

Focused suite: **48 tests passed**. No live process or game server was contacted; no commit or push was made.

## Assistant

Good. The no-cancel-on-disconnect policy now has direct test coverage.

**Verified:**
- A request is admitted and queued.
- Client disconnect does not cancel or remove it.
- The owner loop subsequently claims and completes it as `read_completed`.
- Journal history records insertion, claim, and completion without cancellation or lifecycle rejection.

**Focused suite: 48 passed.** No implementation changes; live process untouched.

The remaining review gap I'd address next is the **heartbeat observation path**: verify that the server detects and exposes owner-loop heartbeat progress, and that a subsequent owner-loop `status` request reports the resumed state correctly.

<WritingBlock id="58316" variant="standard">Add a focused test for owner-loop heartbeat observation through the Phase 2 control server.

Verify that:
1. Normal owner-loop iterations update the heartbeat timestamp and progress counter.
2. The server can observe the heartbeat and correctly distinguish a progressing loop from a stalled loop.
3. A simulated stall is detected using the configured threshold, without contacting or blocking a live process.
4. After the owner loop resumes, a subsequent owner-loop `status` request reports the updated heartbeat state.
5. Heartbeat diagnostics do not alter request execution outcomes or controller state.

Use deterministic clocks or controlled test synchronization rather than timing-sensitive sleeps wherever practical.

Do not change implementation unless a confirmed defect is discovered. If a defect is found, report the exact behavior and affected code before making broader changes.

Run the focused control-interface test suite.

Do not interact with live processes or the game server. Do not commit or push.

Report the test added, the behavior verified, and the test results.</WritingBlock>

## User

again, thinking while codex runs. but what would be nice is an overlay screen over my client that allows me to control my compAInions

Added `test_server_observes_heartbeat_stall_and_status_reports_resumed_progress` in test_control_interface.py.

Using a fake monotonic clock, it verifies heartbeat progress and counters, server stall detection past the configured threshold, recovery after owner-loop progress resumes, and a subsequent `status` result reporting the recovered heartbeat. The status request completes as `read_completed`, and controller modes remain unchanged. No implementation defect was found.

Focused suite: **49 tests passed**. No live process or game server was contacted; no commit or push was made.

## Assistant

That's a good direction for the human-facing interface. Rather than switching between the game and a separate PSMS window, you'd have a **CompAInion control overlay sitting above the FFXI client**.

And the heartbeat test just reported another clean result: **49 focused tests passed**. That closes the current heartbeat coverage gap without implementation changes.

## CompAInion overlay concept

<AsyncImage query="MMORPG game transparent floating companion control overlay HUD interface dark translucent panels" aspectRatio="16:9" width="100%"/>

I'd envision something along these lines:

- **Companion roster:** Hawtsforyou and other CompAInions, with online/active state.
- **Companion status:** HP, MP, TP, current target, party status, current activity.
- **Behavior controls:** Follow, auto-heal, auto-rest, party acceptance, Raise acceptance.
- **Specialist activity:** What combat, personality, social, perception, and planning systems are doing.
- **Event feed:** Important observations, decisions, actions, errors, and requests for human intervention.
- **Interaction panel:** Select a companion and issue commands or instructions.

The important architectural decision is that this should be a **separate overlay application communicating with the CompAInion control interface**, not code injected into the game client.

That separation matters:
- The game remains authoritative.
- The overlay doesn't need to understand game packets.
- The same interface can work with different games.
- We can eventually display several CompAInions in one overlay.
- The overlay can be replaced without rebuilding the companion itself.

On Linux, we'd investigate a transparent, always-on-top window. Windowed or borderless game mode would likely be the easiest starting point; exclusive fullscreen can complicate overlays.

## One distinction I'd preserve

I don't want the first overlay to become just five toggle buttons. It should eventually let you see what your companions are doing and *why*, as well as control them.

That is where the multi-specialist architecture becomes tangible: you can see the companion as one persistent entity, while inspecting the work of its specialized cognitive systems.

**My recommendation:** Once the current heartbeat work is accepted, make the first visible milestone a small working overlay connected to the existing control API. Start with one companion, live status, a few controls, and an event feed. Then expand it incrementally.

## User

no. like, my thought was, maybe I could have enough control through the overlay to change gear, etc.

## Assistant

That changes the concept considerably. You're describing an **in-game companion command interface**, not simply a monitoring dashboard.

You want to be able to interact with Hawtsforyou through an overlay much like you would interact with another player or your own character, including issuing commands that affect actual gameplay.

For example:

- **Equipment:** Inspect gear, change equipment sets, swap individual slots, equip weapons, accessories, armor.
- **Inventory:** Inspect inventory, retrieve items, organize equipment, use permitted items.
- **Combat:** Set targets, change engagement behavior, select abilities, manage skillchains.
- **Positioning:** Follow, hold position, move to a location, maintain distance.
- **Character management:** Change job-related settings, food, buffs, and other supported options.
- **Companion behavior:** Adjust autonomy, priorities, and specialist responsibilities.

## The architecture this implies

The overlay becomes a human control surface for the companion, with a broader command interface behind it.

<box border radius="lg" padding={3} gap={3}>
  <box background="surface-secondary" radius="md" padding={3} align="center">
    **Human control overlay**

    <text color="secondary" size="xs">Equipment · Inventory · Combat · Behavior · Status</text>
  </box>
  <box align="center">
    <icon name="arrow-down-up" color="secondary" size="lg"/>
  </box>
  <box background="surface" border radius="md" padding={3} align="center">
    **CompAInion control interface**

    <text color="secondary" size="xs">Typed commands · Permissions · Validation · Execution tracking</text>
  </box>
  <box align="center">
    <icon name="arrow-down-up" color="secondary" size="lg"/>
  </box>
  <box background="surface-secondary" radius="md" padding={3} align="center">
    **Game-specific adapter**

    <text color="secondary" size="xs">FFXI commands · Equipment operations · Inventory operations · Game state</text>
  </box>
  <box align="center">
    <icon name="arrow-down-up" color="secondary" size="lg"/>
  </box>
  <box border radius="md" padding={3} align="center">
    **Game server**

    <text color="secondary" size="xs">Authoritative game state and validation</text>
  </box>
</box>

The current Phase 2 interface is only the beginning of that middle layer. It does not yet expose equipment or inventory operations.

One important distinction: the overlay should request an equipment change, but the game-specific adapter must verify that the item exists, can be equipped, is available, and that the resulting operation succeeds. We should distinguish a requested change from a confirmed equipment change.

## The bigger implication

This could become a general-purpose interface for controlling a companion in any supported game. FFXI would provide the first implementation, but the overlay wouldn't need to be FFXI-specific.

**One question that affects the design:** Do you envision controlling Hawtsforyou through the overlay while continuing to play Exotaru normally, without switching focus away from the game?

## User

no, I was thinking that the compAInion should act on its own based on deterministic architecture, but there could be seeings in that control panel that allows you to set "aggressive, neutral, and passive. maybe other settings that affect how the AI works. obviously we already talked about sliders with settings for personality, etc.

## Assistant

Right. I was treating the overlay as a remote-control interface for the companion. You're describing something much more interesting: **a configuration interface for an autonomous companion.**

The companion makes its own decisions. You configure its behavioral boundaries, tendencies, preferences, and personality. It then operates independently within those parameters.

That is much closer to the architecture we've been discussing.

## What the overlay should control

I'd separate the settings into several categories.

<box border radius="lg" gap={3} padding={3}>
  **1. Behavioral disposition**

  <text color="secondary" size="xs">How readily the companion engages with the world.</text>
  {@body const [stance,setStance] = DIL.useState("Neutral")}
  <segmented-control block options={[{"label":"Passive","value":"Passive"},{"label":"Neutral","value":"Neutral"},{"label":"Aggressive","value":"Aggressive"}]} value={stance} onChange={setStance}/>
  <caption>Illustrative setting only. This is not connected to the game.</caption>
  <divider color="subtle"/>
  **2. Personality configuration**

  {@body const [assertiveness,setAssertiveness] = DIL.useState(55)}
  {@body const [sociability,setSociability] = DIL.useState(65)}
  {@body const [curiosity,setCuriosity] = DIL.useState(75)}
  {@body const [independence,setIndependence] = DIL.useState(80)}
  {#each [{label:"Assertiveness",v:assertiveness,set:setAssertiveness},{label:"Sociability",v:sociability,set:setSociability},{label:"Curiosity",v:curiosity,set:setCuriosity},{label:"Independence",v:independence,set:setIndependence}] as item}
    <box gap={1}>
      <row align="center" justify="between">
        **{item.label}**
        <text color="secondary" tabularNums>{item.v}%</text>
      </row>
      <slider min={0} max={100} value={item.v} onChange={item.set}/>
    </box>
  {/each}
  <divider color="subtle"/>
  **3. Tactical preferences**

  - Risk tolerance
  - Resource conservation
  - Engagement distance
  - Healing priorities
  - Preferred combat role
  - Response to unexpected threats

  <divider color="subtle"/>
  **4. Social preferences**

  - Talkativeness
  - Relationship-building preference
  - Party interaction
  - Trust development
  - Social initiative

  <divider color="subtle"/>
  **5. Autonomy**

  - Independent decision-making
  - Initiative
  - Willingness to improvise
  - Goal persistence
  - Human intervention thresholds
</box>

## The architectural distinction I think matters most

These settings should not directly dictate individual actions.

They should influence the decision-making systems.

For example:

- Aggressive disposition changes engagement preferences.
- High curiosity encourages exploration and investigation.
- High independence increases initiative within permitted boundaries.
- High sociability influences interaction frequency and relationship development.
- Low risk tolerance changes tactical planning and retreat preferences.

The deterministic architecture still enforces what the companion is actually allowed to do.

**Personality influences decisions. Deterministic rules constrain execution.**

And there's another important requirement: these settings should become part of the companion's persistent configuration, not properties of whichever AI model happens to be assigned to it.

If we replace the personality model, Hawtsforyou should still be Hawtsforyou.

## One additional idea

I'd support saved behavioral profiles:

- Solo adventuring
- Party support
- Aggressive farming
- Defensive survival
- Social exploration
- Custom profiles

The companion could also have contextual rules for switching profiles, subject to your configuration.

This gives us a much better target for the overlay: **a companion management and personality configuration panel, not a command console.**

And importantly, it gives us something visible that directly represents the architecture we've been building toward.

## User

looks like a good place to start.

Added `test_server_observes_heartbeat_stall_and_status_reports_resumed_progress` in test_control_interface.py.

Using a fake monotonic clock, it verifies heartbeat progress and counters, server stall detection past the configured threshold, recovery after owner-loop progress resumes, and a subsequent `status` result reporting the recovered heartbeat. The status request completes as `read_completed`, and controller modes remain unchanged. No implementation defect was found.

Focused suite: **49 tests passed**. No live process or game server was contacted; no commit or push was made.

## Assistant

Agreed. We have a good direction for the next visible milestone.

And the heartbeat result brings the Phase 2 focused suite to **49 passing tests**. That completes the outstanding coverage gaps we've been working through.

I'd suggest we now shift from repeatedly strengthening the control layer to making CompAInion tangible.

### Proposed next milestone: Companion Configuration

Start with a small, working overlay prototype containing:

1. **Behavior:** Passive / Neutral / Aggressive.
2. **Personality:** Assertiveness, sociability, curiosity, independence sliders.
3. **Autonomy:** Initiative and risk tolerance.
4. **Profiles:** Save and load behavioral configurations.
5. **Persistence:** Settings survive restarts and model replacements.

One architectural requirement should be established before implementation:

**The companion owns its identity and configuration. Models consume that configuration; they do not own it.**

I'd make the first implementation a visual prototype with working local controls, then connect those controls to the deterministic configuration layer. That gives you something to inspect and evaluate before we expand the system.

No need to rush into implementing every specialist. We should get one complete, observable slice working first.

## User

lets do it

## Assistant

Let's start with the first visible slice: a **CompAInion configuration panel prototype**.

First, we'll have Codex identify the best place to build it within the existing repository, so we don't create a disconnected throwaway application or prematurely couple the UI to FFXI.

<WritingBlock id="82519" variant="standard">Inspect the CompAInion repository and identify the smallest practical implementation path for an initial Companion Configuration Panel.

The first prototype should eventually provide:
- Behavioral disposition: Passive, Neutral, Aggressive.
- Personality sliders: Assertiveness, Sociability, Curiosity, Independence.
- Autonomy settings: Initiative and Risk Tolerance.
- A visible companion identity/name.
- Local interactive controls so settings can be changed and observed.

Architectural requirements:
- Companion identity and configuration must be independent of AI model assignments.
- The interface must not directly execute game actions.
- Keep the configuration model separate from FFXI-specific adapters.
- Do not connect to or interact with the running game or companion process.
- Do not implement model routing, persistence, or live control integration yet.

For this task:
1. Inspect the existing repository structure and available UI technologies.
2. Identify whether an existing application or interface can host this panel.
3. Recommend the smallest implementation location and technology.
4. Identify any architectural conflicts with the requirements above.

Do not modify files or implement anything yet.
Do not run against live processes or the game server.
Do not commit or push.

Return a concise recommendation with relevant file paths and the proposed first implementation boundary.</WritingBlock>

Once we see that report, we'll build the first working piece rather than designing the entire system in advance.

## User

## Recommendation

There is no existing application or panel host in this repository. It contains standalone Python FFXI scripts, the `compainion_control` transport/adapter package, tests, documentation, and extracted design conversations. There is no README or dependency manifest, and no existing GUI or web framework usage.



The extracted calibration UI in Extract and Review Chats is explicitly illustrative, not an implemented application. The FFXI scripts provide terminal interaction and a local control server, but neither is an appropriate configuration-panel host.



**Smallest practical prototype:** a standalone Python `tkinter.ttk` panel. Tkinter is available in the current Python environment; the other checked GUI/web frameworks are not. The panel can use radio buttons for disposition, sliders for traits and autonomy, and live labels showing current settings.

## First implementation boundary

Place the prototype in a separate `compainion_config/` package:

- `model.py`: game-neutral companion identity and configuration types.
- `panel.py`: Tkinter controls that edit an in-memory profile and display its current values.

Keep identity and behavior fields separate from any model assignment. Do not import `compainion_control`, call FFXI code, or send game actions. The extracted design conversation supports persistent identity and player calibration as broader concepts, but this prototype should hold values in memory only.



No architectural conflict appears as long as the panel remains a profile editor and preview, rather than a game-control client.

## Assistant

That is a reasonable implementation path. A standalone Tkinter panel keeps the prototype independent of the FFXI control system and avoids introducing a web framework or additional dependencies.

Let's build the first working slice: **a companion profile editor with live settings preview**.

<WritingBlock id="92614" variant="standard">Implement the initial Companion Configuration Panel using the proposed `compainion_config/` package.

Create:

1. `compainion_config/model.py`
   - Game-neutral companion identity.
   - Behavioral disposition: `passive`, `neutral`, `aggressive`.
   - Personality values: assertiveness, sociability, curiosity, independence.
   - Autonomy values: initiative and risk tolerance.
   - Sensible defaults and basic validation.
   - Keep companion identity/configuration independent of AI model assignments.

2. `compainion_config/panel.py`
   - A standalone Python Tkinter/ttk window.
   - Display the companion's name.
   - Radio buttons for behavioral disposition.
   - Sliders from 0–100 for all six personality/autonomy values.
   - Display numeric values beside the sliders.
   - Changes should immediately update the in-memory configuration and visible preview.

Requirements:
- No persistence yet.
- No model routing or AI calls.
- No FFXI imports, game actions, sockets, or control-server integration.
- No additional GUI dependencies.
- Keep the model independent of Tkinter so it can be reused by other interfaces.
- Include a small focused test suite for model defaults, validation, and configuration updates.
- Provide a clear way to launch the panel from the repository root.

Run the focused tests and launch the panel locally if the environment supports it. Report the files changed, test results, and how I can launch and inspect it.

Do not interact with live processes or the game server. Do not commit or push.</WritingBlock>

This gives us something you can actually open and manipulate. We'll evaluate the behavior before adding persistence or connecting it to the larger architecture.

## User

please don't get me wrong. I don't want expedited work at the cost of functionality. I can be very impatient. and I don't want you to cut corners because of my impatience. I want to make sure this ACTUALLY works as intended. if I ever get too impatient. you can always remind me what we're doing and I'll try to be more patient.

but I am glad we're doing something I can see and interact with

## Assistant

That's an important distinction, and I agree with you.

I don't want us confusing **small increments with reduced functionality**. Small increments should make the work easier to inspect, test, and get right. They should not become excuses for incomplete implementations.

I'll hold us to these standards:

1. **Architecture first:** Implement the actual intended design, not a shortcut that we'll have to throw away.
2. **Functional completeness:** Each milestone must do what we say it does.
3. **Independent verification:** Tests matter, but so does actually opening and using the interface when practical.
4. **Clear boundaries:** No pretending a prototype is production-ready or that an unimplemented feature already exists.
5. **No shortcuts under pressure:** If we're moving too quickly, I'll say so and explain what we're risking.

And I want to preserve something about the original vision: we're not just building a GUI with some sliders. We're building a persistent, autonomous companion whose behavior, personality, identity, and experience belong to the companion—not to an interchangeable AI model.

The panel is our first opportunity to make that architecture visible.

**I'll help keep us honest about the destination, even when you're eager to get there.** <MemoryCite />

## User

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

This is a good first implementation, but I want to distinguish what we've verified from what remains unverified.

### What we have established

- The configuration model exists independently of Tkinter.
- Identity and configuration are immutable and game-neutral.
- Defaults and validation pass all four focused tests.
- The panel has the requested controls and live-preview implementation.
- No FFXI or live-companion integration has been introduced.

### What we have NOT established

**The actual graphical interface has not yet been run successfully.**

The four tests validate the model, not the user interface. We still need to verify:
- The window opens and renders correctly.
- All controls respond to interaction.
- Slider values and preview remain synchronized.
- Disposition changes update the configuration correctly.
- The interface behaves correctly when opened and closed.

I don't want to call this milestone complete until we've verified those things.

### Next step: open it on your desktop

Run this from the repository root:

```bash
python3 -m compainion_config.panel
```

Take a look at the actual window and try changing the settings.

Once you've seen it, we'll address anything that doesn't behave correctly before moving on to persistence.

We're building something intended to last. Four passing tests are encouraging, but they're not a substitute for a functioning application.

## User

well, I can't send a screenshot but one thing for sure, if it's going to be a window and NOT an overlay, it needs to be transparent. but I thought we were talking about an overlay in game, or at least an overlay that can run on top of my game, that I can interact with, but again, I was thinking transparent, and NOT a window. also, there is a "passive, neutral, and aggressive" buttons, but they don't change the sliders in any way, so I'm not sure how functional this thing actually is. but yes. I COULD use something like this. but I'd rather it either be some kind of addon FOR the game, or something that has better graphics, closer to the game, that runs as an OVERLAY over my game, that I can still interact with when needed.

## Assistant

I think we need to correct our direction here. You're right: what we built is a conventional desktop configuration window. That's not what we had been discussing as the intended interface.

I don't want us to settle for it just because it's easier to implement.

## The interface we're actually aiming for

A **transparent, interactive overlay that sits over the FFXI client**, with the visual character of an in-game interface rather than a separate desktop application.

<AsyncImageGroup query={["MMORPG transparent floating HUD overlay fantasy game interface minimal dark translucent panels","MMORPG companion management interface fantasy game HUD equipment character status transparent overlay","Final Fantasy XI Windower addon UI custom HUD interface"]} aspectRatio="16:9" layout="bento"/>

I see three important requirements:

1. **Transparency:** The game remains visible behind the interface. No opaque desktop window.
2. **Interaction:** You can bring up the controls, change settings, and dismiss or hide the overlay without leaving the game.
3. **Game-appropriate presentation:** It should look like it belongs in the game, not like a generic Python utility.

There are two possible implementation approaches:

| Approach | Advantages | Limitations |
|---|---|---|
| FFXI addon/plugin | Deep game integration, native game positioning and presentation | FFXI-specific; depends on Windower/Ashita or another supported addon environment |
| External transparent overlay | Independent of the game, reusable across future CompAInion environments | Window manager, rendering, input focus and fullscreen compatibility must be solved |

My initial preference is an external overlay with a reusable CompAInion configuration backend. We should investigate the native addon route before committing, though.

## About those disposition buttons

There's another distinction worth making.

Passive, Neutral, and Aggressive should change the companion's **behavioral disposition**. They don't necessarily need to move the personality sliders.

For example, a highly sociable companion could still be passive in combat. A highly independent companion could be neutral rather than aggressive.

Those are separate dimensions. If we later introduce behavioral presets that adjust multiple values together, those should be explicit presets rather than hidden side effects.

## What I want Codex to investigate next

Let's not implement another UI prematurely. We need to establish what technology can actually deliver the overlay we want on your Linux desktop.

<WritingBlock id="39271" variant="standard">Investigate the appropriate implementation architecture for a transparent, interactive CompAInion overlay running above the FFXI client on the current Linux environment.

The intended interface is NOT a conventional desktop configuration window.

Requirements:
- Transparent background so the game remains visible.
- Frameless, always-on-top presentation.
- Interactive controls when the overlay is active.
- Ability to hide/show the overlay without terminating CompAInion.
- Appropriate input-focus behavior so normal game interaction remains possible when the overlay is hidden or inactive.
- Game-like visual presentation rather than generic desktop widgets.
- Configuration backend remains game-neutral and independent of the overlay frontend.

Investigate and compare:
1. An FFXI-native addon/plugin approach, including relevant available frameworks.
2. An external transparent overlay approach using technologies supported by the current Linux desktop environment.
3. Compatibility concerns involving X11/Wayland, window managers, fullscreen/borderless game windows, input focus, and transparency.
4. Whether the existing Python configuration model can be retained as the backend.

Do not assume Tkinter is suitable for the final interface.
Do not implement anything yet.
Do not modify existing files.
Do not interact with the running companion or game server.
Do not commit or push.

Return a recommendation based on the actual environment, not generic assumptions. Identify the most viable approach, its limitations, and a minimal proof-of-concept milestone.</WritingBlock>

One thing I want to preserve: the configuration model we've built isn't necessarily wasted. It may be the foundation behind the eventual overlay. But the interface itself needs to meet the vision, not force the vision to accommodate the first interface we happened to build.

## User

just a real quick addition to what you are saying. this doesn't have to be something that takes up a lot of space. on my 49" tv my character is about 2 quarters length on my screen. if I had an icon about a quarter size, that I could click on to open my panel, that would work. and then if it's clicked again, it could toggle the interface.

## Assistant

That is a useful refinement. We don't need a permanently visible HUD.

I'd design it around a **small floating CompAInion icon**:

<box border radius="lg" padding={3} gap={3}>
  <row align="center" gap={3}>
    <box size="64px" radius="xl" background="#263747" align="center" justify="center">
      <icon name="paw-print" color="#E5D5AE" size="3xl"/>
    </box>
    <box flex="1" gap={1}>
      **CompAInion launcher**
      <text color="secondary" size="xs">Small, transparent, always-on-top icon.</text>
    </box>
    <badge color="success">Panel closed</badge>
  </row>
  <divider color="subtle"/>
  <row align="center" gap={3}>
    <box size="64px" radius="xl" background="#263747" align="center" justify="center">
      <icon name="paw-print" color="#E5D5AE" size="3xl"/>
    </box>
    <box flex="1" gap={1}>
      **Companion configuration**
      <text color="secondary" size="xs">Click the icon again to hide the panel.</text>
    </box>
    <badge color="info">Panel open</badge>
  </row>
</box>

The interaction would be:

1. Small icon remains visible over the game.
2. Click it to open the configuration panel.
3. Click it again to close the panel.
4. Optionally drag the icon to reposition it.
5. Remember its screen position between sessions.

The panel itself could be compact and expand only when needed. We should also ensure it doesn't steal keyboard focus unnecessarily or interfere with normal gameplay when closed.

**I'll add this to the overlay requirements:** the icon is the persistent launcher; the configuration panel is an optional, toggleable surface. That is a much better fit than a large permanent HUD.

## User

and if it's done this way to toggle the interface. then technically we COULD use the regular window, if we can make it transparent.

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
