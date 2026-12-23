# FFXI Architecture Context (2)

- Conversation ID: `6b277d74-c438-83e8-9cfb-891f98b7966e`
- Exported: 2026-12-23T16:55:31.879Z
- Scope: human-visible user/assistant messages on the active conversation branch
- Raw source: matching .raw.json archive containing the complete ChatGPT conversation endpoint response

---

## Assistant

Give Codex this next assignment:

<WritingBlock id="58291" variant="standard">Continue development of CompAInion — Game Substrate.

## Assignment: FFXI Controller Traceability Audit

Architecture reference:
`docs/control-interface-architecture.md`

Repository:
`/run/media/deck/WD5T/data_archive/blaineaidotme@gmail.com_repositories/compAInion-game_substrate`

### Objective

Before implementing the local control interface, perform a source-level audit mapping every proposed interface operation to the existing FFXI companion controller.

The purpose is to establish exactly what functionality already exists, what requires an additive controller API, and what cannot yet be supported reliably.

### 1. Inspect the existing implementations

Review the available FFXI Python iterations, prioritizing:

- `psms_ffxi_cast_retry_v3.py`
- `psms_ffxi.py`
- `psms_ffxi_baseline_v1.py`
- Other relevant recovery, follow, party, Raise, and vitals iterations.

Do not assume similarly named files are identical or that the latest version is necessarily the most complete.

Identify:
- The `Controls` class and its state variables.
- Existing methods and command handlers.
- The main event loop.
- Packet observation and event handling.
- Existing action-result and confirmation mechanisms.

### 2. Produce an operation traceability matrix

Map these operations:

**Read operations**
- `status`
- `vitals`
- `party`
- `target`
- `controller_modes`
- `recent_events`
- `capability_discovery`

**Write operations**
- `set_follow`
- `set_party_accept`
- `set_autoheal`
- `set_autorest`
- `set_raise_accept`
- `supported_command`

For each operation document:

1. Existing state variables.
2. Existing methods or event handlers.
3. Required inputs and validation.
4. Whether the operation can be implemented without changing existing decision logic.
5. Whether an additive controller method is needed.
6. How the result can be confirmed.
7. What happens when the requested operation is invalid or unavailable.
8. Proposed unit test.

### 3. Examine independent controller capabilities

Pay particular attention to:

- Follow movement versus party acceptance.
- Autoheal enable/disable behavior.
- Autorest enable/disable behavior.
- Raise acceptance and pending Raise requests.
- Movement interruption during casting.
- Recovery behavior while weakened or dead.
- Interaction between manual terminal commands and external control requests.

Identify state transitions and side effects. Do not assume that changing a Boolean is sufficient.

### 4. Define capability discovery

Propose a game-neutral capability description containing:

- Capability identifier.
- Supported operations.
- Argument schema.
- Read/write classification.
- Current availability.
- Restrictions or prerequisites.
- Protocol version.

Keep FFXI-specific details in the FFXI adapter.

### 5. Examine action confirmation

Identify which existing server events can confirm:

- Cure execution.
- Follow movement.
- Rest/recovery.
- Raise acceptance.
- Party invitation acceptance.

Distinguish controller acceptance, packet transmission, server confirmation, and unknown outcomes.

Do not invent confirmation mechanisms where the existing protocol handling does not provide one.

### 6. Deliverables

Create:

`docs/ffxi-controller-traceability.md`

Include:
- Source files examined and their differences.
- Operation traceability matrix.
- Controller state-transition findings.
- Event-loop integration points.
- Confirmation mechanisms and gaps.
- Capability-discovery proposal.
- Required additive methods.
- Unit-test plan.
- Unresolved implementation decisions.

Update `docs/control-interface-architecture.md` only if the audit reveals a necessary correction. Keep architectural decisions separate from implementation findings.

### Constraints

- Read-only audit.
- Do not modify Python source files.
- Do not overwrite historical implementations.
- Do not start another companion process.
- Do not connect to the FFXI server.
- Do not interrupt, attach to, or send commands to the live Hawtsforyou process.
- Do not claim runtime validation.

At completion, report the files examined, the document created, important findings, and any remaining blockers.</WritingBlock>

This should give us the implementation blueprint before Codex starts changing controller code.

## User

I’ll trace the proposed operations against the actual Python iterations, comparing the controller and event paths rather than treating filenames as a linear version history. I’ll only add the audit document; no Python or live-process interaction.
```
      Ran git status --short --branch && rg -n "^class Controls|^def visit|^def main|^    def (receive|observe|watc

```

## Assistant

That is the correct scope. Proceed with the read-only audit.

One important requirement: **base every finding on the actual source code**, not assumptions from the architecture document or previous conversation summaries.

When the audit is complete, provide the `docs/ffxi-controller-traceability.md` contents or a detailed summary of its findings here.

I'll review the traceability and identify any architectural or implementation gaps before we authorize runtime changes. Do not start implementation yet.

## User

I’ll trace the proposed operations against the actual Python iterations, comparing the controller and event paths rather than treating filenames as a linear version history. I’ll only add the audit document; no Python or live-process interaction.
```
      Ran git status --short --branch && rg -n "^class Controls|^def visit|^def main|^    def (receive|observe|watc…
      Ran sha256sum psms_ffxi*.py && for pair in 'psms_ffxi_console.py psms_ffxi_console_live.py' 'psms_ffxi_baseli…

```

One important requirement: base every finding on the actual source code, not assumptions from the architecture document or previous conversation summaries.



Agreed. I’ll treat the earlier architecture note as requirements only, not evidence. I’m continuing from the Python sources themselves and will mark gaps where the current source does not establish an outcome or API.
```
      Ran sed -n '1,230p' psms_ffxi.py && sed -n '1,245p' psms_ffxi_select.py && sed -n '278,445p' psms_ffxi_consol

```

## Assistant

The audit approach is correct. The key distinction is between **what the source demonstrably implements** and what the proposed control interface would need to add.

Continue the source review, particularly around:

- `Controls` state ownership and event-loop execution.
- Whether follow and party acceptance can be independently changed without side effects.
- Actual server-confirmation events versus local command acceptance.
- Whether `recent_events` can be supported from existing retained state or requires new event recording.
- Whether capability discovery can accurately describe supported operations.

Do not write the audit document until you've completed those comparisons. Preserve the read-only boundary and do not interact with the running Hawtsforyou process.

**When finished, report the audit document path, source files examined, and any findings that remain uncertain.**

## User

I would imagine codex should be able to produce something quite functional much faster than we could the way we were

## Assistant

Yes. That is one of the main advantages of bringing Codex into this workflow.

Previously, we were effectively doing three jobs manually:

1. **Repository investigation:** Finding the relevant code, reconstructing implementation history, and identifying dependencies.
2. **Architecture and engineering:** Designing interfaces, deciding how components should interact, and anticipating failure modes.
3. **Implementation and verification:** Writing code, running tests, debugging, and documenting results.

Codex can substantially accelerate all three because it can inspect the repository, edit multiple files, execute tests, and report actual results.

But I see an even bigger opportunity for CompAInion.

### We should build toward a development loop

<box border radius="lg" padding={3} gap={3}>
  <box background="surface-secondary" radius="md" padding={3} align="center">
    **ChatGPT — Architecture and engineering oversight**

    Requirements, system design, review, risk analysis, acceptance criteria.
  </box>
  <box align="center">
    <icon name="arrow-down-up" color="secondary" size="lg"/>
  </box>
  <box background="surface-secondary" radius="md" padding={3} align="center">
    **Codex — Repository implementation**

    Source inspection, implementation, testing, debugging, documentation.
  </box>
  <box align="center">
    <icon name="arrow-down-up" color="secondary" size="lg"/>
  </box>
  <box background="surface-secondary" radius="md" padding={3} align="center">
    **CompAInion — Game Substrate**

    Reusable runtime, controllers, adapters, world intelligence, persistent state.
  </box>
  <box align="center">
    <icon name="arrow-down-up" color="secondary" size="lg"/>
  </box>
  <box background="surface" border radius="md" padding={3} align="center">
    **Deterministic validation and human authorization**

    Tests, permissions, execution boundaries, evidence, audit trail.
  </box>
</box>

### What I would change about our approach

I don't want us to spend weeks designing every detail before building anything.

Instead:

1. Establish the architecture and safety boundaries.
2. Have Codex inspect the existing implementation.
3. Implement the smallest functional increment.
4. Test it against explicit acceptance criteria.
5. Review the results and expand.

For example, once this audit is finished, I would aim to have Codex implement a working local control socket, expose Hawtsforyou's actual controller state, and support a few safe operations. Then expand capabilities incrementally.

**One important distinction:** We should optimize for verified functionality, not lines of code produced or how quickly Codex reports completion.

The larger objective is to make CompAInion a reusable substrate, not simply finish an FFXI companion. FFXI is our first environment in which to prove that architecture.

## User

Ran rg -n "^class Controls|^def visit|^    def (command|tick|receive|observe|watch_activity|cast_result|reque…
      Ran diff -u psms_ffxi_party.py psms_ffxi_run.py | head -100; diff -u psms_ffxi_run.py psms_ffxi_vitals.py | h…
      Ran nl -ba psms_ffxi_rest.py | sed -n '278,345p;381,495p;496,545p;558,765p' && nl -ba psms_ffxi_resume.py | s…
      Ran rg -n -i "recent_events|event_log|eventlog|capability|AF_UNIX|SOCK_UNIX|deque\(|say\(|^def say|^    def (…
      Ran nl -ba psms_ffxi_cast_retry_v3.py | sed -n '265,278p;390,417p;418,453p;453,535p;535,605p;735,844p;844,910

## Assistant

These are useful audit steps. Codex is now examining the actual controller methods, comparing implementation iterations, and checking whether event history or capability discovery already exists.

One thing I want it to establish before implementation is the **minimum viable control interface**:

- Read live status and vitals.
- Enable and disable follow independently of party acceptance.
- Enable and disable autoheal and autorest.
- Report whether a command was accepted, executed, or confirmed by the server.
- Return meaningful errors for unsupported or invalid operations.

That gives us a functional first milestone without requiring the entire Game Substrate to be finished.

**Continue the audit.** Once Codex produces the document, share its findings here. We can then give it an implementation assignment with concrete acceptance tests rather than another lengthy design exercise.

## User

The comparisons are complete: the iterations are materially different, including files that add vitals, manual Cure, rest, Raise, or range-aware retry behavior, and one branch that drops recovery and Raise features. The current controller also lacks structured event retention and several independent setters. I’m now writing the audit matrix and correcting one overbroad sentence in the architecture note to reflect what the source actually retains.

## Assistant

That is an important finding. The iterations are feature branches, not a simple progression where the newest file necessarily contains everything.

Two implications for implementation:

1. **We need an explicit feature baseline.** Select the most complete compatible controller rather than blindly building on the latest iteration.
2. **The control interface needs additive APIs.** Structured event retention and independent capability setters are missing, so Codex must implement those without changing existing terminal-command behavior.

Correcting the architecture note to reflect source evidence is appropriate.

Once Codex finishes, I want to review three things before authorizing implementation:

- Which source file is the recommended successor baseline, and why?
- Which existing behaviors must be preserved?
- Which changes are strictly additive versus changes to existing controller logic?

Then we should move directly into implementation and testing.

## User

this is pretty cool, even if I can have just ONE ai compainion that would be cool, but once we have it working for one, I suppose we can have as many as we want to fill a party/raid

## Assistant

Exactly. And that's where the project becomes considerably more interesting.

If we can make one AI companion reliably operate as a party member in FFXI, we're proving something much larger than an automated character.

We're proving that **CompAInion can give an AI an operational presence inside an existing game world.**

### From one companion to an entire party

<box gap={3}>
  <box border radius="lg" padding={3} gap={2}>
    <title size="lg">One companion</title>
    <AsyncImage query="Final Fantasy XI adventurers party character gameplay Vana'diel" aspectRatio="16:9" width="100%"/>
    One independently connected character with:
    - Its own identity and memory.
    - Its own job, abilities, and resources.
    - Combat and survival behavior.
    - Awareness of party members.
    - Persistent personality and relationships.
  </box>
  <box align="center">
    <icon name="arrow-down" color="secondary" size="xl"/>
  </box>
  <box border radius="lg" padding={3} gap={2}>
    <title size="lg">A coordinated party</title>
    <AsyncImage query="Final Fantasy XI six player adventuring party combat" aspectRatio="16:9" width="100%"/>
    Multiple companions with distinct roles:
    - Tank: establishes and maintains enmity.
    - Healer: monitors health and manages healing resources.
    - Support: buffs, debuffs, and status management.
    - Damage dealers: coordinate attacks and skillchains.
    - Each companion retains individual decision-making.
  </box>
  <box align="center">
    <icon name="arrow-down" color="secondary" size="xl"/>
  </box>
  <box border radius="lg" padding={3} gap={2}>
    <title size="lg">A raid-scale environment</title>
    <AsyncImage query="Final Fantasy XI large alliance battle multiple adventurers" aspectRatio="16:9" width="100%"/>
    Multiple parties coordinated through higher-level orchestration, with individual agents retaining their own controllers and responsibilities.
  </box>
</box>

### The architectural opportunity

I would avoid creating one enormous AI that controls every character.

Instead, think of three levels:

| Level | Responsibility |
|---|---|
| Individual companion | Character behavior, personality, abilities, survival |
| Party coordinator | Tactical coordination, role assignments, target priorities |
| Alliance coordinator | Multi-party strategy and encounter coordination |

Each companion should remain independently functional if the coordinator becomes unavailable.

That also fits our existing architecture:

- **Cognition:** What should I do?
- **Controller:** Am I allowed and able to do it?
- **Game adapter:** How do I execute it?
- **Server:** Did it actually happen?

### The really interesting possibility

Eventually, companions could develop different personalities rather than simply being interchangeable combat bots.

One might be cautious, another aggressive, another protective. They could develop relationships, remember previous encounters, recognize familiar players, and form reputations.

That connects directly to the broader CompAInion vision of NPC cognition and persistent social worlds.

But first, let's get Hawtsforyou working reliably as one independently controlled companion. Once that architecture is proven, scaling to a full party becomes an engineering problem rather than starting over for every character.

## User

well, I don't know if the conversation I uploaded contained it, but yes, we had already talked about using specialized smaller models to handle different aspects of the determinism

## Assistant

Yes. I found an earlier discussion from November 26 that supports what you're describing. We had already been exploring a distributed, multi-model architecture for CompAInion.

The idea was not simply to use smaller models to make decisions faster. It was to **specialize models around different cognitive responsibilities while keeping execution and safety deterministic.**

### The model architecture we had discussed

The earlier discussion identified several roles:

| Component | Responsibility |
|---|---|
| Small language model | Conversation, routine decisions, basic behavioral choices |
| Vision model | Interpret screenshots and visual game information |
| Larger reasoning model | Complex strategy, tactical reasoning, unfamiliar situations |
| Memory and retrieval | Supply game-specific knowledge, history, and context |
| Deterministic controller | Validate decisions, enforce constraints, manage execution |

There was also a distributed computing concept:

- Cloud AI: language reasoning, vision, strategy, conversation.
- XPS workstation: memory, game knowledge, voice, model routing, agent orchestration.
- Steam Deck: game control and interaction.
- PS3 systems: additional game integration.

The hardware distribution was intended to let us start with cloud assistance and progressively move more capabilities onto local hardware.

### The important distinction: specialized cognition versus determinism

I would refine the architecture into four layers:

<box border radius="lg" padding={3} gap={3}>
  <box background="rgba(59,130,246,0.10)" radius="md" padding={3}>
    **1. Perception models**

    Interpret game state, visual information, chat, combat logs, and environmental context.
  </box>
  <box align="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </box>
  <box background="rgba(59,130,246,0.10)" radius="md" padding={3}>
    **2. Specialized cognitive models**

    Tactical reasoning, social behavior, conversation, role behavior, threat assessment, and planning.
  </box>
  <box align="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </box>
  <box background="rgba(34,197,94,0.10)" radius="md" padding={3}>
    **3. Deterministic controller**

    Validates typed intents against actual state, permissions, cooldowns, range, resources, priorities, and execution constraints.
  </box>
  <box align="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </box>
  <box background="rgba(148,163,184,0.12)" radius="md" padding={3}>
    **4. Game integration**

    Executes permitted actions and observes authoritative server outcomes.
  </box>
</box>

A small model might recommend Cure. Another might evaluate whether the party needs a different tactical approach. A personality model might determine how the companion communicates.

None of them gets to bypass the controller.

### Why this matters for a full party

We could eventually have several specialized models shared across multiple companions, rather than loading a complete collection of models for every character.

For example:

- One tactical model could advise an entire party.
- Each character could have its own smaller personality/conversation model.
- Each character would retain its own deterministic controller.
- A shared encounter model could analyze the battlefield.
- Individual companions could still make independent decisions when disconnected from higher-level coordination.

That creates an important distinction between **shared intelligence and individual agency**.

And it is consistent with the larger CompAInion objective: build a substrate that can support many different agents, not just automate individual game characters.

I would preserve this as a foundational architectural concept when we formalize the Game Substrate documentation. <MemoryCite />

## User

no, in the last couple of hours of creating this, we discussed it... so it was NOT in the conversation I uploaded. it's ok. I can make sure I get the rest of the conversation if this works with codex

## Assistant

Understood. I conflated the earlier November discussion with the architecture you developed over the last few hours. Those are not necessarily the same design.

We should preserve the recent conversation before moving further, especially because it may contain important decisions that aren't represented in the repository yet.

And yes, **this workflow with Codex is a good way to make those decisions durable.**

I'd suggest we establish a process:

1. Complete the current FFXI controller audit.
2. Review and implement the first control interface.
3. Extract the recent architectural discussion into the repository's `extracted_chats/` directory in both Markdown and JSON.
4. Reconcile the README and architecture documents against the extracted conversation.
5. Continue development with Codex using those documents as project context.

One important principle: the repository should become the durable source of truth for CompAInion's architecture and implementation—not our ability to recover decisions from previous ChatGPT conversations.

That will also let us develop across multiple ChatGPT and Codex sessions without repeatedly reconstructing the project.

## User

&#x20;Edited 2 files (+186 -1)\
&#x20; └ docs/control-interface-architecture.md (+1 -1)\
&#x20;\
-The existing \`Controls\` object already holds the state needed for status, vitals, party, target, and modes. The current loop runs \`Controls.receive()\` and \`Controls.tick()\` on one thread, which provides a natural serialization point.\
+The repository \`Controls\` object retains source fields for vitals, party, target, and controller modes, and the current loop runs \`Controls.receive()\` and \`Controls.tick()\` on one thread. It does not expose a structured status read API: \`self.state\` is only the most recent deduplicated status string. It also has no retained event journal. Status must be synthesized from the current fields, and recent events require additive recording.\
&#x20;\
\
&#x20; └ docs/ffxi-controller-traceability.md (+185 -0)\
+# FFXI Controller Traceability Audit\
+\
+\*\*Scope:\*\* Source-level audit for the local control interface. No runtime validation was performed. No process was started or contacted.\
+\
+The live Hawtsforyou process was previously observed running from \`/home/deck/Downloads/psms_ffxi_cast_retry_v3.py\`, a path that no longer exists. The repository file of the same name is therefore a source candidate, not evidence of the running process's exact code.\
+\
+## Source files examined\
+\
+All 15 Python iterations in the repository were inspected for controller presence, state, commands, event handling, and loop integration. Relevant implementation differences are:\
+\
+| Source | Source-level contents and differences |\
+| --- | --- |\
+| [\`psms_ffxi.py\`]\(../psms_ffxi.py) | Login and lobby test; no \`Controls\` class or map-control loop. |\
+| [\`psms_ffxi_select.py\`]\(../psms_ffxi_select.py) | Adds character selection and ownership check before map handoff; still no \`Controls\` class or zone controller. |\
+| [\`psms_ffxi_world.py\`]\(../psms_ffxi_world.py) | Has a basic UDP zone \`visit()\` loop but no \`Controls\` class or interactive controller. |\
+| [\`psms_ffxi_console.py\`]\(../psms_ffxi_console.py) | Early controller for emotes, party acceptance, follow, stop, and logout. No vitals, healing, recovery, or Raise controller state. |\
+| [\`psms_ffxi_console_live.py\`]\(../psms_ffxi_console_live.py) | Same basic control surface as \`console.py\`; changes sequence wrap and session duration handling. It does not add independent mode setters. |\
+| [\`psms_ffxi_party.py\`]\(../psms_ffxi_party.py) | Adds explicit party-ready startup and deferred invite response (\`reply_due\`); follow and party acceptance remain coupled in terminal commands. |\
+| [\`psms_ffxi_run.py\`]\(../psms_ffxi_run.py) | Adds a richer movement trail, tracking diagnostics, and movement timing over \`party.py\`; no vitals or healing/recovery. |\
+| [\`psms_ffxi_vitals.py\`]\(../psms_ffxi_vitals.py) | Adds party HP/MP observation and terminal display to the movement controller. It does not add autoheal or rest/recovery. |\
+| [\`psms_ffxi_hold.py\`]\(../psms_ffxi_hold.py) | Adds manual Cure, cast-result parsing, pre-cast positioning, and follow hold/resume. It does not include the later autoheal, rest, and Raise features. |\
+| [\`psms_ffxi_rest.py\`]\(../psms_ffxi_rest.py) | Adds autoheal, autorest, rest state, and recovery behavior to Cure/follow/vitals. It does not include the later death/Raise state machine. |\
+| [\`psms_ffxi_resume.py\`]\(../psms_ffxi_resume.py) | Has Cure/autoheal/follow/vitals, but omits the rest/autorest and death/Raise subsystems found in the recovery line. Its name does not make it a superset. |\
+| [\`psms_ffxi_baseline_v1.py\`]\(../psms_ffxi_baseline_v1.py) | Full recovery and Raise implementation before the later recovery/range refinements. |\
+| [\`psms_ffxi_raise.py\`]\(../psms_ffxi_raise.py) | Byte-for-byte identical to \`baseline_v1.py\`; despite its name, it is not a distinct Raise-only change. |\
+| [\`psms_ffxi_recovery_v2.py\`]\(../psms_ffxi_recovery_v2.py) | Retains recovery and Raise, and changes recovery completion/timeout conditions and adds \`rest\` as a manual rest alias relative to \`baseline_v1.py\`. |\
+| [\`psms_ffxi_cast_retry_v3.py\`]\(../psms_ffxi_cast_retry_v3.py) | Builds on recovery v2's features and adds range-rejection tracking, fresh-position gating after range rejection, and retention of autoheal for selected transient cast errors. Its seven-second unconfirmed-cast path still explicitly says no retry is sent. |\
+\
+### Feature baseline recommendation\
+\
+Among the repository versions reviewed, \`psms_ffxi_cast_retry_v3.py\` is the broadest source-level feature baseline: it contains follow/party, vitals, Cure/autoheal, rest/autorest, Raise/death handling, and the later range-rejection behavior. This is a source comparison only. It does not prove runtime compatibility, and it does not prove equivalence with the missing Downloads copy used by the live process. Implementation should select and identify this repository revision explicitly before making a controlled successor; it must not claim to recover or modify the live process's code.\
+\
+## \`Controls\` state and loop ownership\
+\
+In \`cast_retry_v3.py\`, \`Controls\` is constructed inside \`visit()\` (lines 1008–1015). The same \`visit()\` loop receives map messages and calls \`controls.receive()\` (1032–1034), polls terminal stdin and calls \`controls.tick()\` (1054–1059), frames the resulting payload and sends it through the existing UDP socket (1069–1070). The source therefore gives a single current owner thread for controller state and the FFXI connection.\
+\
+State is split across fields, not a public model:\
+\
+- Party/identity: \`party\`, \`names\`, \`labels\`, \`indices\`, \`target\`, \`accept\`, \`invite\`, \`reply_due\`.\
+- Location/follow: \`pos\`, \`direction\`, \`walk\`, \`visible\`, \`trail\`, \`follow\`, \`lock\`, \`preparing\`, \`hold_for\`.\
+- Vitals/healing: \`vitals\` (value tuple plus monotonic timestamp), \`watch_vitals\`, \`autoheal\`, \`auto_pending\`, \`cure_ready\`, \`last_request\`, \`last_success\`, \`range_rejected\`, \`cure_wait_reason\`, \`low_mp\`, \`casting\`.\
+- Rest/recovery: \`rest\`, \`autorest\`, \`auto_cycle\`, \`wake\`, \`announced\`, \`last_oom\`, \`danger\`, \`quiet_since\`, \`rest_at\`, \`pose\`, \`poses\`, \`logout_after_rest\`.\
+- Death/Raise: \`dead\`, \`raise_offer\`, \`raise_sent\`, \`autoraise\`.\
+- Diagnostics/lifecycle: \`state\`, \`trace\`, \`report_at\`, \`sample\`, \`interval\`, \`speed\`, \`pending_point\`, \`sent\`, \`quit\`.\
+\
+\`state\` is just the last text passed through \`status()\` to suppress repeated terminal messages. \`say()\` prints to stdout. There is no structured status API, event buffer, recent-event query, or capability registry in the source. \`trail\` is movement history, not a controller event journal.\
+\
+## Operation traceability matrix\
+\
+For “can avoid changing decision logic,” \*\*yes\*\* means an adapter/API can expose or call existing state/behavior while leaving controller policies unchanged. New typed setters or result instrumentation may still be necessary. A result that is only a local mode change is not a game-server confirmation.\
+\
+| Operation | Existing state and handling | Inputs and validation | Decision-logic impact / additive API | Confirmation, invalid or unavailable behavior | Proposed unit test |\
+| --- | --- | --- | --- | --- | --- |\
+| \`status\` (read) | No status getter. Relevant fields include \`dead\`, \`rest\`, \`casting\`, \`follow\`, \`target\`, \`lock\`, \`state\`, and position/vitals timestamps. \`status()\` only emits a deduplicated string ([source]\(../psms_ffxi_cast_retry_v3.py#L317), [#L330]\(../psms_ffxi_cast_retry_v3.py#L330)). | No arguments. Build a copied snapshot on the loop thread; identify missing or stale inputs instead of presenting them as current. | \*\*Yes.\*\* Add an FFXI snapshot method; no new controller policy. | Locally report snapshot time and partial/unavailable fields. There is no server-confirmation meaning for a read. Current \`state\` alone is insufficient. | Populate \`Controls\` fields, snapshot, mutate source fields afterward, and assert the returned copy and freshness markers do not change. |\
+| \`vitals\` (read) | \`observe()\` stores \`(hp, mp, hpp, mpp)\` and timestamp after validating party/member IDs and indices; \`show_vitals()\` formats them ([source]\(../psms_ffxi_cast_retry_v3.py#L351), [#L361]\(../psms_ffxi_cast_retry_v3.py#L361)). \`0xdd\`/\`0xdf\` route through \`observe()\` in \`receive()\` (547–548). | No arguments for whole-party read, or a typed member ID if single-member reads are allowed. Never toggle \`watch_vitals\` for a read operation. Preserve timestamps and missing/unavailable distinctions. | \*\*Yes.\*\* Snapshot existing data. No healing policy change. | No game confirmation for the query. Return missing/stale when a member has not been observed or its cache was removed on invalid index/roster change. | Assert observed values/timestamps are returned; invalid index and party removal clear a member; read does not change \`watch_vitals\`. |\
+| \`party\` (read) | \`party\` maps IDs to zone; \`names\`, \`labels\`, \`indices\`, \`target\`, \`accept\`, \`invite\`, and \`reply_due\` are updated by \`receive()\` for \`0xc8\`, \`0xdd\`, \`0xdc\`, and \`membership()\` ([source]\(../psms_ffxi_cast_retry_v3.py#L335), [#L535]\(../psms_ffxi_cast_retry_v3.py#L535)). | No arguments. Return a snapshot, not a raw packet or mutable dictionaries. | \*\*Yes.\*\* Add snapshot projection only. | Roster data is server-observed through \`0xc8\`; there is no dedicated query request. Before roster/name events, report incomplete/empty data rather than inferring party membership. | Feed a roster/name sequence into \`receive()\` and assert snapshot membership and zone; then remove a member and assert stale vitals are absent. |\
+| \`target\` (read) | \`target\` is derived by \`membership()\` from a non-self party member whose lower-case name is exactly \`exotaru\` and whose party zone matches the companion's ([source]\(../psms_ffxi_cast_retry_v3.py#L335)). | No arguments. Return current target ID/name/zone or null and observed freshness. | \*\*Yes.\*\* Read projection only. Source does not provide a target-selection operation. | If roster or name is unavailable, return null/unknown. Do not treat absence as a request failure or invent another target. | Test target appears only after both roster and name data meet \`membership()\` conditions, and clears after roster removal. |\
+| \`controller_modes\` (read) | Existing flags include \`follow\`, \`accept\`, \`autoheal\`, \`autorest\`, \`autoraise\`, plus internal \`invite\`, \`auto_cycle\`, and \`watch_vitals\` ([source]\(../psms_ffxi_cast_retry_v3.py#L292), [#L311]\(../psms_ffxi_cast_retry_v3.py#L311), [#L318]\(../psms_ffxi_cast_retry_v3.py#L318), [#L328]\(../psms_ffxi_cast_retry_v3.py#L328)). Events can change flags independently of client requests. | No arguments. Separate user-facing capabilities from internal transient state in the response. | \*\*Yes.\*\* Snapshot only. | Local controller state is the result; no server confirmation. Report automatic transitions (for example, follow paused on a position update or death) as current state. | Assert mode snapshot and that event handlers changing a mode are reflected in the next loop snapshot. |\
+| \`recent_events\` (read) | No retained event collection. \`say()\` prints; \`state\` retains only the latest deduplicated status string. | Proposed \`limit\` integer with a strict upper bound and optional cursor; validate both. | \*\*No, not from retained state.\*\* Add structured event recording and a bounded ring or cursor store. Logging only at transport ingress is insufficient; controller and server-result transitions must be recorded too. | Until recorder exists, operation is unsupported. Do not reconstruct event history from terminal output. | Record a sequence across requested/rejected/executed/confirmed and verify order, cursor, truncation, and that secret/raw packet data are excluded. |\
+| \`capability_discovery\` (read) | No capability registry, schemas, availability API, or discovery command exists. Some source conditions are encoded in command/controller branches ([source]\(../psms_ffxi_cast_retry_v3.py#L655), [#L738]\(../psms_ffxi_cast_retry_v3.py#L738)). | No arguments or a bounded requested capability-ID list. Response needs protocol version, IDs, operations, schemas, read/write, availability, and restrictions. | \*\*No, not accurately from current source alone.\*\* Add static adapter declarations plus event-loop-produced dynamic availability. Do not duplicate the controller's decision policy in transport. | Only adapter-declared operations can be \`supported\`; availability should include an explicit reason or be \`unknown\`, never guessed from command names. | Assert game-neutral schema validity and adapter metadata; vary target/dead/rest state and check dynamic availability/reason changes from controller-owned checks. |\
+| \`set_follow\` (write) | \`follow\` shares state with \`accept\`. Terminal \`party\`/\`follow\` sets \`accept = not target\`, clears \`preparing\`/\`hold_for\`, sets \`follow\`, and resets trail; \`/stop\` disables \`follow\`, \`accept\`, and \`invite\` ([source]\(../psms_ffxi_cast_retry_v3.py#L802), [#L822]\(../psms_ffxi_cast_retry_v3.py#L822)). Death, zoning/position update, and long trail jump also set follow off (389–408, 581–590, \`step()\` around 975). | Required boolean \`enabled\`; reject extra args and non-booleans. Controller may reject enabling while dead or report accepted-but-not-moving when target/position is unavailable, with a clear reason/state. | \*\*No with existing command paths.\*\* Add independent loop-only setter that updates follow bookkeeping (including trail/hold state) without changing \`accept\`. Keep legacy \`/follow\` and \`/stop\` code behavior. | Local mode change is immediately observable; position packets are sent on ticks, but source has no per-request follow ACK. Server-originated own-position updates (\`kind 10\`) are not correlated to a follow request. | Toggle follow while party acceptance is on/off; assert only follow and its required trail/hold bookkeeping change; test death/zone/jump transitions still disable it. |\
+| \`set_party_accept\` (write) | Current \`accept\` flag is set by \`party_ready\` or jointly in \`command()\` with follow. \`receive(0xdc)\` records an invite and \`tick()\` sends accept/decline; receiving \`0xc8\` roster and \`membership()\` establishes target ([source]\(../psms_ffxi_cast_retry_v3.py#L557), [#L876]\(../psms_ffxi_cast_retry_v3.py#L876)). | Required boolean. If already grouped/targeted, define explicit accepted-but-inactive or reject with reason; don't silently change follow. Disabling while an invite is pending causes current \`tick()\` condition to decline it. | \*\*No.\*\* Add independent setter and explicit pending-invite behavior. Preserve \`/party\`, \`/follow\`, and \`/stop\` semantics. | A roster showing the expected member is evidence of party membership after an acceptance, not an explicit reply ACK. No roster means pending/unknown, not confirmed. | Change acceptance with follow fixed; simulate invite + disable before \`reply_due\`; verify correct decline behavior and no follow changes; simulate accepted roster and verify membership. |\
+| \`set_autoheal\` (write) | \`autoheal\` is enabled by terminal command only with a target; it also turns on \`watch_vitals\`. \`disable_auto()\` turns it off and cancels \`auto_pending\`/\`preparing\`, but does not clear an active \`casting\` ([source]\(../psms_ffxi_cast_retry_v3.py#L611), [#L778]\(../psms_ffxi_cast_retry_v3.py#L778)). \`needs_cure()\`/\`request_cure()\` contain target, health, MP, range, lock, and recast checks (619–686). | Required boolean. Enabling without the configured target currently prints a message and leaves mode off. Avoid transport-side reimplementation of cure prerequisites. | Existing behavior can be called only with a result gap (\`command()\` returns \`b''\` for both rejection and state-only success). Add a typed setter returning accepted/rejected/reason while reusing existing checks/bookkeeping; do not change heal policy. | Mode state is locally observable. Any Cure started later has separate send/result lifecycle. Turning off does not cancel an already active cast. | With fake state, enable with/without target, disable during \`preparing\`, and disable during \`casting\`; assert flags and existing cast state exactly. |\
+| \`set_autorest\` (write) | \`autorest\` on requires a target, sets \`quiet_since\`, and enables \`watch_vitals\`; off clears the mode. \`rest_tick()\` decides OOM alert/rest/stand and uses \`auto_cycle\` to distinguish automatic rest ([source]\(../psms_ffxi_cast_retry_v3.py#L487), [#L753]\(../psms_ffxi_cast_retry_v3.py#L753)). | Required boolean. Enabling without target is rejected by existing command behavior. State-dependent start-rest checks must remain in \`rest_tick()\`/\`camp()\`. | Add typed setter to preserve timestamp/watch bookkeeping and return structured decision. No policy changes. | Mode change itself is local. If automatic rest is already active, setting off makes \`rest_tick()\` request stand; rest end is observed separately. Manual rest is not the same as an auto-cycle. | Toggle on/off with and without target; off during \`auto_cycle\` resting requests stand; off during manual rest does not silently claim a stand occurred. |\
+| \`set_raise_accept\` (write) | \`autoraise\` defaults true. While dead, \`tick()\` calls \`accept_raise()\` if an offer exists; \`receive(0xf9)\` stores offer index. \`raise_sent\` prevents duplicate acceptance. \`raiseaccept\` is a retry command, not a mode setter ([source]\(../psms_ffxi_cast_retry_v3.py#L410), [#L537]\(../psms_ffxi_cast_retry_v3.py#L537), [#L861]\(../psms_ffxi_cast_retry_v3.py#L861)). | Required boolean. Must report no pending offer/dead state separately from changing the mode. Turning off cannot undo an already generated/sent packet. | \*\*No.\*\* Add setter for \`autoraise\` with explicit behavior for an already pending offer; do not change automatic/manual Raise policy beyond the mode gate. | Source has no direct Raise-accept ACK. \`observe()\` seeing own HP become nonzero after dead state causes \`RESURRECTION CONFIRMED\`; this confirms recovery, not packet acceptance itself. No timed unknown outcome is retained. | Verify mode on/off, no-offer/dead preconditions, no duplicate send while \`raise_sent\`, and HP-restored outcome correlation without asserting acceptance before HP changes. |\
+| \`supported_command\` (write) | \`command(line, seq, now)\` parses terminal strings and usually returns only packet bytes or \`b''\`; \`b''\` conflates rejected operations and successful local mode changes. It emits human text rather than structured reasons. Commands include Cure, Raise retry, emotes, rest/stand, toggles, party/follow/stop, vitals display, track, and logout ([source]\(../psms_ffxi_cast_retry_v3.py#L738)). | Use a finite command-ID registry and typed argument schema. Never forward arbitrary strings. Unknown IDs reject at the adapter with an explicit reason before calling \`Controls\`. Controller state preconditions remain evaluated on the loop. | \*\*Not reliably with current return contract.\*\* Add a typed dispatch/result method or refactor behind the legacy command wrapper so existing terminal behavior stays the same. Return \`accepted\`, reason, optional internal action ID/payload availability, and resulting mode state. | Distinguish controller rejection, no-packet local execution, packet sent, matching server result, and timeout/unknown. Existing Cure has result parsing; other commands differ (see confirmation section). | Unknown ID/extra arg rejection; valid and invalid state cases for each registered ID; assert existing CLI parser behavior and outputs remain unchanged. |\
+\
+## Independent capabilities and state transitions\
+\
+### Follow versus party acceptance\
+\
+The source proves these are separate fields but not separate terminal operations. The \`party\`/\`follow\` handler sets both (\`accept = not target\`, \`follow = cmd == 'follow'\`); \`/stop\` disables both plus a pending invite. \`membership()\` clears acceptance/invite after Exotaru becomes target. A positional update for this character disables follow and resets movement state. \`step()\` also disables follow after a detected target trail jump. Therefore setting a Boolean is not a complete setter contract: follow needs trail/hold bookkeeping, while party acceptance needs defined behavior for an already pending invite and for an already joined party.\
+\
+### Autoheal and Cure lifecycle\
+\
+\`autoheal on\` requires \`target\`, enables vitals watch, resets low-MP/wait tracking, and leaves \`needs_cure()\` to decide when to act. \`autoheal off\` uses \`disable_auto()\`, which cancels an automatic preparation but leaves an active cast alone. Cure validation can reject for cast/recast, party/target, zone/lock, spawn/index, range/position, target HP, or MP conditions. \`request_cure()\` can first return a positioning packet and set \`preparing\`; on a later tick it requests the Cure and sets \`casting\` before the outbound payload has actually been sent.\
+\
+\`cast_retry_v3.py\` treats several server messages specially: range-related messages store a rejection time and require a newer visible-position update before the next autoheal attempt; selected transient messages retain autoheal after a five-second cooldown. Other mapped errors disable it. A matching successful \`0x28\` battle result updates \`last_success\`; an unconfirmed seven-second timeout finishes the cast, disables autoheal, and prints “No retry sent.” This timeout is not evidence that the server rejected the cast.\
+\
+### Autorest, death, and Raise\
+\
+\`autorest\` is a policy flag; \`rest\` is a state machine (\`idle\`, \`starting\`, \`resting\`, \`standing\`, \`unknown\`). \`camp()\` sets local pending state and returns the rest/stand payload. A self \`0x37\` activity event with pose 33 sets resting; a subsequent non-33 event while resting/standing/unknown sets idle. Pending start/stand that remains unresolved past six seconds becomes \`unknown\` and disables autorest. When an automatic rest is underway, disabling autorest makes \`rest_tick()\` request stand; it does not mean the character has already stood.\
+\
+Death is derived from self vitals reaching zero. \`death_state()\` turns follow off, clears Cure/preparation and rest-cycle state, and resets movement. The source does not track a “weakened” state or apply a special weakened rule. It sets \`autoraise=True\` initially; an offer is recognized on \`0xf9\`, and acceptance is emitted only when dead, an offer index exists, and \`raise_sent\` is false. Manual \`raiseaccept\` clears \`raise_sent\` before retrying. Becoming alive from vitals clears the offer/sent state and logs resurrection. Notably, the death branch does not set \`autorest=False\` or \`autoheal=False\`; dead-state \`tick()\` suppresses normal actions, but those mode values can remain set.\
+\
+### Terminal and external writes\
+\
+All current \`receive()\` and terminal \`command()\` handling happens on the \`visit()\` loop thread. Terminal input is polled before \`Controls.tick()\` and the current \`tick()\` can return early after a packet-producing command. An external request queue must be drained on that same thread and define arbitration with a simultaneous terminal line. The existing class comment says one command per map tick; the new API must preserve deterministic ordering rather than allowing a socket worker to mutate state concurrently or accidentally process competing writes in the same tick.\
+\
+## Action confirmation evidence\
+\
+| Action | Existing source evidence | What can be reported honestly |\
+| --- | --- | --- |\
+| Cure | \`request_cure()\` marks \`casting\` and returns a cast payload. \`cast_result()\` handles mapped \`0x29\` errors and a matching \`0x28\` battle result. Message 7 logs recovered HP; other matching result messages are logged as healing unconfirmed. \`tick()\` times out after seven seconds with no retry. | \`controller_accepted\` before send; \`executed\` only after the existing event loop's \`udp.send()\` succeeds; \`server_confirmed\` for the matching successful battle result; mapped server failure for a matching \`0x29\`; otherwise \`confirmation_unknown\` on timeout. Do not claim acceptance from “CURE REQUEST” output alone. |\
+| Follow movement | \`tick()\`/\`step()\` creates position payloads; \`visit()\` sends frames. \`receive()\` updates \`pos\` from server map messages, but there is no follow request ID or movement-specific acknowledgement. | Mode accepted locally; packet sent can be recorded at \`udp.send()\`; no per-request server confirmation. A later server-originated position update is observed state, not attributable proof that a given follow request succeeded. |\
+| Rest/recovery | \`camp()\` sets \`starting\`/\`standing\` and returns a payload. Self \`0x37\` pose events confirm resting or end rest. Six-second unresolved state becomes \`unknown\`. Recovery alerts return a party-chat payload but there is no specific chat-delivery confirmation in this controller. | Rest start/end can be server-observed through the pose event; pending rest/stand can become unknown. OOM message submission has no controller-level server confirmation. Autorest mode itself is local. |\
+| Raise acceptance | \`accept_raise()\` sets \`raise_sent\` and returns an action payload. Self HP transitioning from dead to alive is detected by \`observe()\` and logged as resurrection. | Packet transmission is reportable separately. HP restoration confirms recovery, not Raise packet acceptance. No explicit acceptance ACK or timeout/rejection handling exists. |\
+| Party invitation acceptance | \`0xdc\` records an invite and sets \`reply_due\`; \`tick()\` sends accept/decline and clears \`accept\`/\`invite\`. Later \`0xc8\` roster plus name data drives \`membership()\` and \`target\`. | Sent acceptance is not confirmed until roster state shows membership. If that roster does not arrive, current code has no correlated failure reason or request timeout. |\
+| Emote (potential supported command) | \`command()\` stores \`sent\`; \`receive(0x5a)\` with matching actor/emote number logs \`SERVER CONFIRMED\`. After six seconds \`tick()\` logs no confirmation. | This has an explicit result match for that emote, although the existing logging still needs structured request correlation. |\
+\
+\`udp.send()\` success is only local transmission, not proof of server execution. Only the source events above can be mapped to server-observed outcomes. The current implementation does not retain these outcomes as queryable events.\
+\
+## Capability discovery proposal\
+\
+No current source declares capabilities. The generic response should describe adapter-declared operations without encoding FFXI packet names into the transport:\
+\
+\`\`\`json\
+{\
\+  "protocol_version": 1,\
\+  "capabilities": [{\
\+    "id": "movement.follow",\
\+    "operations": [{\
\+      "name": "set_enabled",\
\+      "classification": "write",\
\+      "argument_schema": {"enabled": {"type": "boolean", "required": true}}\
\+    }],\
\+    "available_now": true,\
\+    "restrictions": [],\
\+    "unavailable_reason": null\
\+  }]\
+}\
+\`\`\`\
+\
+\`id\`, operation name, argument schema, classification, availability, restrictions, and protocol version are generic. The FFXI adapter can declare IDs such as \`party.invite_acceptance\`, \`healing.automatic\`, \`recovery.automatic\`, and \`resurrection.offer_acceptance\`, along with FFXI-specific prerequisites. Static support must come from a registry; dynamic availability/reason must be produced from the event-loop-owned state and existing controller checks. If the adapter cannot state availability accurately without duplicating a decision, return \`unknown\` or an explicit restriction rather than inventing certainty.\
+\
+## Minimum viable interface\
+\
+The source audit supports this first functional milestone:\
+\
+1. Read status and vitals as loop-thread snapshots, including timestamps and unknown/stale markers.\
+2. Independently enable/disable follow and party acceptance, and enable/disable autoheal and autorest. Add loop-only setters with explicit results; do not route independent operations through the coupled legacy aliases.\
+3. Provide a small allowlisted \`supported_command\` registry only for commands whose controller decision and result lifecycle can be represented. A Cure request is a plausible first action because \`cast_result()\` handles server results; Raise acceptance needs additional ambiguity handling. Keep arbitrary text unavailable.\
+4. Return controller acceptance/rejection and reason, record packet execution when the existing send succeeds, and report server confirmation only from a matching source event. Add structured event retention so later results can be retrieved by request ID.\
+5. Reject unsupported or malformed operations with a protocol-level error before they enter the controller queue. State-dependent invalidity is decided by the controller on the event-loop thread and returned with the resulting state.\
+\
+\`party\`, \`target\`, and \`controller_modes\` are low-cost snapshot operations from retained fields and fit this milestone. \`capability_discovery\` needs a new registry but is small and can accompany the first protocol version. \`recent_events\` requires the event recorder and is needed if a client must retrieve confirmations after the initial response; it cannot be implemented from current retained state.\
+\
+## Event-loop integration points\
+\
+In the selected source candidate, the only safe controller boundary is \`visit()\`:\
+\
+1. The existing loop receives/decrypts the map packet and calls \`controls.receive()\`.\
+2. The loop handles \`Controls\` and terminal input; the adapter must process read snapshots and typed writes here, not in a socket worker.\
+3. \`Controls.tick()\` remains responsible for decisions and returning any controller payload.\
+4. The existing loop frames and sends that payload; action execution logging can observe successful send without exposing the UDP socket to the adapter.\
+5. Later \`receive()\` events update the same \`Controls\`; a result hook can correlate matching confirmations and append structured events.\
+\
+Exact queue arbitration with stdin and one-command-per-tick behavior must be decided before coding. Socket I/O may be on a worker, but that worker must only authenticate/validate, enqueue typed data, and deliver responses; it must never read controller fields or call action methods.\
+\
+## Additive APIs required\
+\
+1. \*\*Independent capability setters:\*\* \`set_follow(enabled)\`, \`set_party_accept(enabled)\`, \`set_autoheal(enabled)\`, \`set_autorest(enabled)\`, and \`set_raise_accept(enabled)\`, all called only on the event-loop thread. They must perform bookkeeping and report structured acceptance/rejection. Existing terminal handlers remain behaviorally unchanged.\
+2. \*\*Typed command dispatch result:\*\* a finite operation ID to controller handler mapping returning accepted/rejected, reason, resulting state, and whether a controller action payload was produced. Preserve the existing terminal command wrapper and outputs.\
+3. \*\*Snapshot projection:\*\* immutable/copy snapshots for status, vitals, party, target, and modes, with freshness and availability markers.\
+4. \*\*Structured event recorder:\*\* append/ring records for request, authorization, controller decision, outbound-send success, and matched server outcome. Existing \`say()\` output cannot substitute.\
+5. \*\*Capability registry/provider:\*\* game-neutral metadata plus FFXI adapter restrictions and event-loop-derived availability.\
+\
+These additions can leave healing, movement, recovery, and Raise decision policies intact. They cannot be implemented as plain Boolean assignment alone because current handlers maintain trail/preparation, invite, vitals-watch, cooldown, and pending-action state.\
+\
+## Unit-test plan\
+\
+Tests should use a fake controller/event source and fake send boundary; they must not connect to LandSandBoat or start a companion process.\
+\
+- Read snapshots: known/missing/stale vitals, party membership changes, target appearance/removal, status when \`state\` is empty or only a terminal status string, and no mutation from reads.\
+- Independent setters: all combinations of follow and party acceptance; preserve legacy \`/follow\`/\`/stop\`; follow changes while casting; pending invite disabled before \`reply_due\`; target joined; dead/zone/trail-jump forced transitions.\
+- Autoheal: enable with/without target; cancel \`preparing\`; disable during active \`casting\`; all current Cure prerequisites and existing retry gates remain delegated to \`Controls\`.\
+- Autorest: enable prerequisite; manual rest versus \`auto_cycle\`; disabling while automatic rest triggers stand request; pose confirmation and six-second unknown timeout.\
+- Raise: default/on/off mode; no offer; pending offer; no duplicate while \`raise_sent\`; disabling after packet generation; HP-restored result; no invented acceptance ACK.\
+- Supported commands: strict allowlist/schema, unknown command, wrong/extra argument, each controller-state rejection reason, payload/no-payload distinction, legacy terminal behavior.\
+- Action lifecycle: request accepted, controller rejected, payload generated, send success/failure, matching and nonmatching server events, timeouts to unknown, and request-ID correlation. Test packet-send success without falsely marking server-confirmed.\
+- Event/capability surfaces: recent-event ordering/retention/cursors and redaction; capability schema validity and dynamic availability from fake controller states.\
+- Event-loop ownership: assert all \`Controls\` reads/writes occur on the owner thread; simultaneous terminal/socket ingress follows the explicitly chosen arbitration rule.\
+\
+## Unresolved implementation decisions\
+\
+- Whether the repository \`cast_retry_v3.py\` is the approved baseline for a new controlled successor; source completeness favors it, but runtime/source identity with the missing Downloads process is unknown.\
+- Exact structured result contract for no-packet mode changes versus controller-rejected commands.\
+- Whether a Cure command should be in the first allowlist or the first interface should expose only modes until correlation hooks exist.\
+- How event-loop arbitration orders external requests against a terminal line in the same map tick, and whether a tick processes one external write or several safe setters.\
+- Which client credentials/scopes beyond same-UID Unix peer credentials are required.\
+- Exact \`supported_command\` IDs and whether Raise, emotes, rest/stand, or only Cure are exposed first.\
+- Correlation and timeout policy for party roster confirmation and Raise recovery; source has no direct ACK for either.\
+- Which status fields have defined freshness cutoffs, and how “available now” is computed without a duplicate controller policy.\
+- Event-ring size, persistence/rotation, and retrieval cursor semantics.\
+- Whether \`recent_events\` and capability discovery are first-milestone operations or immediate follow-on work. Recent events are required for later confirmation retrieval; discovery can be served from a static/dynamic adapter registry.\
&#x20;     Ran git status --short --branch && rg -n -i "weak|recent.?event|capabilit|raiseaccept|set_follow|set_party_ac

## Assistant

This is a substantial improvement. We now have something we didn't have before: a source-backed implementation blueprint rather than an architecture based primarily on remembered behavior.

I would approve this audit as the basis for implementation, with a few important observations.

## What Codex established

Four findings are particularly significant:

1. **`psms_ffxi_cast_retry_v3.py` is the strongest available baseline.** It combines the broadest set of existing capabilities, including healing, recovery, Raise, and range-aware retry behavior.
2. **The controller already has useful internal state.** We don't need to rebuild the FFXI behavior. We need to expose it through controlled interfaces.
3. **Independent control requires additive methods.** Simply changing Boolean flags would bypass necessary bookkeeping.
4. **Action confirmation is not uniform.** Cure has meaningful server-result handling; follow and Raise have weaker confirmation mechanisms. The interface must represent that honestly.

The absence of an event journal is particularly important. Adding one will give us a foundation for diagnostics, agent memory, and eventually multi-companion coordination.

## My implementation recommendation

I would authorize Codex to begin a controlled successor based on `cast_retry_v3.py`.

The first implementation milestone should be:

| Capability | First milestone |
|---|---|
| Local Unix socket | Functional |
| Authentication | Same-user restriction |
| Status/vitals/party/target reads | Functional |
| Capability discovery | Functional |
| Independent follow control | Functional |
| Independent party acceptance | Functional |
| Autoheal/autorest controls | Functional |
| Structured event journal | Functional |
| Cure execution | After request/result correlation |
| Multi-companion coordination | Later milestone |

Do not delay the basic working interface until every action type has perfect confirmation.

## One additional requirement

Before implementation, have Codex preserve a clean distinction between:

- `controller_accepted`
- `packet_generated`
- `packet_sent`
- `server_confirmed`
- `server_failed`
- `confirmation_unknown`

These are separate lifecycle states. They will become essential when several agents are operating concurrently.

## Next step

I would move into implementation now, rather than commission another round of design documentation.

The live Hawtsforyou process remains untouched. Codex should build and test the successor independently, using fake game events and a fake send boundary until we're ready for controlled live validation.

**We're getting close to having the first genuinely externally controllable CompAInion companion.**

## User

## Audit complete

Created docs/ffxi-controller-traceability.md. It maps the requested operations to source state and handlers, records the capability and action-confirmation gaps, and includes an additive API outline and unit-test plan.



Updated docs/control-interface-architecture.md to reflect the source evidence: status must be synthesized from controller fields, and `recent_events` needs new structured recording.



The recommended source feature baseline is `psms_ffxi_cast_retry_v3.py`: it combines follow and party handling, vitals, Cure/autoheal, recovery/autorest, Raise/death handling, and later range-rejection refinements. This does not establish that it matches the live process’s missing Downloads copy.



The audit confirms independent setters and structured event retention need additive APIs. Follow and party acceptance are separate fields but existing terminal commands couple them. Cure has partial result handling; follow lacks per-request confirmation, Raise has no acceptance ACK, and party acceptance is only indirectly observable through roster updates.



I examined all 15 Python iterations listed in the audit. The remaining uncertainty is whether `cast_retry_v3.py` is the approved implementation baseline and how to correlate pending Raise, party, and action outcomes. No Python files were changed, no tests or runtime validation were performed, and the live process was not contacted. `docs/` remains untracked in the working tree.

## Assistant

The audit is sufficient to move from architecture into implementation. I recommend formally approving `psms_ffxi_cast_retry_v3.py` as the **repository source baseline for a new controlled successor**.

That approval has a deliberately narrow meaning:

- It is the most complete and suitable source iteration identified in the repository.
- It does not establish that it is identical to the code currently loaded by the live Hawtsforyou process.
- It does not authorize modifying historical scripts or interacting with the live process.
- New functionality should be additive and independently testable.

## Recommended implementation sequence

1. **Establish the successor** — preserve the selected baseline and create a separate implementation entry point.
2. **Build the control interface** — authenticated local Unix socket, bounded request queue, typed JSON Lines protocol.
3. **Expose read operations** — status, vitals, party, target, controller modes, and capability discovery.
4. **Add independent controls** — follow, party acceptance, autoheal, autorest, and Raise acceptance.
5. **Add observability** — immutable snapshots, freshness metadata, structured event journal, and request correlation.
6. **Test without the game** — fake events, fake send boundary, deterministic controller tests.
7. **Defer ambiguous actions** — Cure execution, Raise outcome correlation, and party failure correlation until their lifecycle semantics are sufficiently defined.

The existing terminal interface must continue working unchanged. All controller state reads and writes must remain on the event-loop thread.

## One important implementation distinction

Do not make perfect server confirmation a prerequisite for exposing every capability.

The interface should report the strongest evidence actually available:

- `controller_accepted`
- `packet_generated`
- `packet_sent`
- `server_confirmed`
- `server_failed`
- `confirmation_unknown`

For example, changing follow mode can be accepted locally without pretending the server acknowledged that particular request.

## Next step

I would have Codex verify the documentation diff, then implement the first controlled successor milestone. No further architecture document is necessary before beginning that work.

The baseline approval should be explicit in the implementation instructions: **use `psms_ffxi_cast_retry_v3.py` as the repository source baseline, not as a verified copy of the live process.**
