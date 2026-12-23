# FFXI Architecture Context (1)

- Conversation ID: `6b277aa9-22a0-83e8-bd67-7ef6c0c241d4`
- Exported: 2026-12-23T16:55:21.360Z
- Scope: human-visible user/assistant messages on the active conversation branch
- Raw source: matching .raw.json archive containing the complete ChatGPT conversation endpoint response

---

## Assistant

I can't directly access your Steam Deck's `/run/media` mount from this chat, but Codex can access the local repository. We'll have it commit and push the actual files rather than trying to recreate them through GitHub.

Give Codex this instruction:

<WritingBlock id="72914" variant="standard">We need to synchronize the current local CompAInion — Game Substrate repository with GitHub.

Local repository:
`/run/media/deck/WD5T/data_archive/blaineaidotme@gmail.com_repositories/compAInion-game_substrate`

The objective is to commit and push the project files and documentation I've added so far, making them available to Codex through the GitHub repository.

Perform these steps:

1. Verify that the specified directory is a Git repository.
2. Run `git status` and identify the current branch and configured remote.
3. Inspect all modified, added, deleted, and untracked files.
4. Review the changes sufficiently to distinguish project files from temporary files, caches, virtual environments, credentials, local configuration, and generated runtime data.
5. Preserve all existing work. Do not discard, reset, overwrite, or revert anything.
6. Do not stage secrets, tokens, credentials, `.env` files, private account data, or unrelated local files.
7. Stage the legitimate CompAInion project additions and modifications.
8. Show me the proposed staged file list and a summary of the changes.
9. Commit the staged changes with a descriptive commit message.
10. Push the current branch to its configured GitHub remote.
11. Verify that the push succeeded and report the resulting commit SHA.

Do not modify file contents as part of this synchronization. If you encounter an ambiguous file, a remote/branch mismatch, or a conflict, stop and report it rather than guessing.</WritingBlock>

This gives us a clean synchronization without accidentally uploading private data or losing local work.

Once the push succeeds, Codex will have the repository's committed project history and files available for inspection.

## User

We need to synchronize the current local CompAInion — Game Substrate repository with GitHub.



Local repository: `/run/media/deck/WD5T/data_archive/blaineaidotme@gmail.com_repositories/compAInion-game_substrate`



The objective is to commit and push the project files and documentation I've added so far, making them available to Codex through the GitHub repository.



Perform these steps:

1. Verify that the specified directory is a Git repository.
2. Run `git status` and identify the current branch and configured remote.
3. Inspect all modified, added, deleted, and untracked files.
4. Review the changes sufficiently to distinguish project files from temporary files, caches, virtual environments, credentials, local configuration, and generated runtime data.
5. Preserve all existing work. Do not discard, reset, overwrite, or revert anything.
6. Do not stage secrets, tokens, credentials, `.env` files, private account data, or unrelated local files.
7. Stage the legitimate CompAInion project additions and modifications.
8. Show me the proposed staged file list and a summary of the changes.
9. Commit the staged changes with a descriptive commit message.
10. Push the current branch to its configured GitHub remote.
11. Verify that the push succeeded and report the resulting commit SHA.

Do not modify file contents as part of this synchronization. If you encounter an ambiguous file, a remote/branch mismatch, or a conflict, stop and report it rather than guessing.



I’ll inspect the repo state and every changed or untracked path first. If the additions are clearly project files and the branch/remote are as expected, I’ll stage only those, report the staged list and summary, then commit and push as requested.
```
      Ran git rev-parse --show-toplevel && git status --short --branch && git remote -v && git branch --show-curren…
      Ran find psms_ffxi*.py -maxdepth 0 -type f -printf '%f\t%s bytes\n' | sort && rg -n -i --no-heading "(api[_-]…

```

The branch is `main`, tracking `origin/main`, and the only changes are 15 untracked `.py` files; no tracked file edits or deletions are present. They appear to be successive FFXI client/controller iterations, but I’m checking embedded configuration

## Assistant

The initial inspection looks straightforward:

- **Branch:** `main`
- **Remote tracking:** `origin/main`
- **Tracked-file changes:** None reported.
- **Untracked files:** 15 Python files, apparently successive FFXI client/controller implementations.
- **Current action:** Codex is checking embedded configuration and potential credentials.

The important point: **nothing has been committed or pushed yet**, based on the output you've provided.

Let Codex finish its inspection. I want to see the complete 15-file list and its security/configuration findings before authorizing the commit. We should preserve all implementation iterations, not accidentally upload credentials or temporary test files.

Paste the remainder of Codex's report when it finishes.

## User

I’ll inspect the repo state and every changed or untracked path first. If the additions are clearly project files and the branch/remote are as expected, I’ll stage only those, report the staged list and summary, then commit and push as requested.
```
      Ran git rev-parse --show-toplevel && git status --short --branch && git remote -v && git branch --show-curren…
      Ran find psms_ffxi*.py -maxdepth 0 -type f -printf '%f\t%s bytes\n' | sort && rg -n -i --no-heading "(api[_-]…

```

The branch is `main`, tracking `origin/main`, and the only changes are 15 untracked `.py` files; no tracked file edits or deletions are present. They appear to be successive FFXI client/controller iterations, but I’m checking embedded configuration and file roles before deciding whether any should be excluded as local material.
```
      Ran rg -n --no-heading "^(HOST|PORT|SOURCE|ROOT|USER|USERNAME|ACCOUNT|CHARACTER|CERT|KEY|PASSWORD|OTP|[A-Z][A…

```

The specified directory is a Git repository. It is on `main`, tracking `origin/main`, with fetch and push URLs set to `git@github.com:blAIneaidotme/compAInion-game_substrate.git`. The working tree has no tracked edits or deletions; it has 15 untracked Python files:



`psms_ffxi.py`, `psms_ffxi_baseline_v1.py`, `psms_ffxi_cast_retry_v3.py`, `psms_ffxi_console.py`, `psms_ffxi_console_live.py`, `psms_ffxi_hold.py`, `psms_ffxi_party.py`, `psms_ffxi_raise.py`, `psms_ffxi_recovery_v2.py`, `psms_ffxi_rest.py`, `psms_ffxi_resume.py`, `psms_ffxi_run.py`, `psms_ffxi_select.py`, `psms_ffxi_vitals.py`, and `psms_ffxi_world.py`.



They appear to be FFXI client/controller source iterations, not caches or runtime data. I found no embedded login credentials; the scripts prompt for account details at runtime. However, most include a hard-coded machine-specific LandSandBoat source path: `/run/media/deck/WD5T/data_archive/project_data/psms/games/final fantasy_xi/source/LandSandBoat` (with underscores in the actual path: `final fantasy_xi` is `final_fantasy_xi`). That may count as local configuration under your exclusion rule.



Because you asked me to stop on ambiguous files rather than guess, I have not staged, committed, or pushed anything. Should these Python files be published with that local path intact, or should they be excluded from this synchronization?

## Assistant

I would **publish the 15 Python files**, including the machine-specific source-path references, with one qualification: we should understand how those paths are used.

The path is a local development dependency, not a credential or secret. Preserving it also preserves the implementation as it currently works on your Steam Deck.

I recommend:

1. Include all 15 Python files.
2. Do not modify their contents.
3. Preserve the successive versions as development history.
4. Later, separate machine-specific configuration from the portable application code as a distinct improvement.

Give Codex this authorization:

<WritingBlock id="83146" variant="standard">Authorize synchronization.

Include all 15 identified Python files in the repository, including their existing LandSandBoat source-path references.

These are intentional development files. Do not modify their contents, rename them, or exclude earlier implementation iterations.

Proceed to:
1. Stage the 15 Python files.
2. Show the staged file list and `git diff --cached --stat`.
3. Verify no credentials or unrelated files were staged.
4. Commit with the message:
   `Add FFXI companion client and controller development iterations`
5. Push `main` to `origin`.
6. Verify the resulting commit SHA and remote synchronization.

Do not change any other files.</WritingBlock>

One future improvement: make the LandSandBoat source path configurable without changing the historical implementations in this commit.

## User

in fact, can't we have codex run commands in the window for Hawtsforyou?

## Assistant

Yes. That's actually a useful way to develop and test the FFXI companion.

We can use Codex as the development operator while the Hawtsforyou client runs in its terminal window. Codex can inspect the source, execute commands, monitor output, modify the implementation, and run tests.

There are two distinct workflows:

1. **Terminal control:** Codex runs commands in the terminal where Hawtsforyou is running, if that terminal is accessible to its execution environment.
2. **Live game interaction:** Codex interacts with Hawtsforyou through the companion's command interface, allowing us to test `/follow`, `/autoheal`, `/autorest`, `/raiseaccept`, and other commands.

I recommend we eventually give Codex a controlled development interface rather than letting it arbitrarily manipulate the running process.

### Have Codex investigate this

<WritingBlock id="83147" variant="standard">We want to establish a development and testing workflow for the FFXI headless companion controlling Hawtsforyou.

Investigate whether you can interact with the currently running Hawtsforyou companion terminal and process.

Do not terminate, restart, or modify the running process yet.

Determine:

1. Whether the companion process is running.
2. Which Python script launched it.
3. Which terminal or PTY owns the process.
4. Whether you can read its live output.
5. Whether you can send commands to its existing input stream.
6. Whether the companion exposes any existing IPC, socket, command queue, or other control interface.
7. Whether we can safely execute diagnostic commands without interrupting the live game session.

Report the available interaction methods and recommend the least disruptive approach.

Our eventual objective is to let Codex develop, test, and troubleshoot the companion while Hawtsforyou is connected to the FFXI server.</WritingBlock>

**The larger opportunity:** This becomes a development loop where Codex can inspect actual game behavior, make a correction, run controlled tests, and compare the resulting telemetry. That is much more useful than repeatedly describing game behavior to an assistant and manually relaying commands.

## User

The Hawtsforyou process is PID `770443`, launched as `/home/deck/Downloads/psms_ffxi_cast_retry_v3.py --enter Hawtsforyou --party`, with stdin/stdout/stderr on `pts/1`. I’ll now inspect the parent terminal process, socket endpoints, and source for an explicit IPC/control path. I will not attach a debugger or read/write the PTY.

## Assistant

Good. That's the right approach. Codex has identified the live process and its terminal without disturbing the session.

The important details are:

- **Character:** Hawtsforyou
- **Process:** PID `770443`
- **Implementation:** `psms_ffxi_cast_retry_v3.py`
- **Launch arguments:** `--enter Hawtsforyou --party`
- **Terminal:** `pts/1`

I would preserve that running session while we investigate.

### What I want Codex to establish

The ideal arrangement is a separate, authenticated local control interface between Codex and the companion.

<box border radius="lg" padding={3} gap={2}>
  **Proposed development architecture**
  <box background="rgba(59,130,246,0.08)" radius="md" padding={3} align="center">
    **Codex**

    <caption>Development, diagnostics, test orchestration</caption>
  </box>
  <box align="center">
    <icon name="arrow-down-up" color="secondary" size="lg"/>
  </box>
  <box background="rgba(16,185,129,0.08)" radius="md" padding={3} align="center">
    **Local control interface**

    <caption>Commands, status, telemetry, diagnostic requests</caption>
  </box>
  <box align="center">
    <icon name="arrow-down-up" color="secondary" size="lg"/>
  </box>
  <box background="rgba(245,158,11,0.08)" radius="md" padding={3} align="center">
    **Hawtsforyou companion**

    <caption>Existing FFXI connection and deterministic controller</caption>
  </box>
  <box align="center">
    <icon name="arrow-down-up" color="secondary" size="lg"/>
  </box>
  <box background="rgba(128,128,128,0.08)" radius="md" padding={3} align="center">
    **LandSandBoat server**

    <caption>Authoritative game state and action results</caption>
  </box>
</box>

This would let Codex inspect live state without taking over the game's terminal or interfering with the network connection.

### One important boundary

I don't want Codex directly injecting arbitrary commands into the running process. We should expose explicit operations with validation, logging, and appropriate approval requirements.

Have Codex finish its investigation first. In particular, determine whether an existing control interface can be reused before creating another one.

That could become our first reusable piece of the CompAInion Game Substrate.

## User

Understood: Codex should use a separate, authenticated, validated control interface for explicit operations, with the companion retaining its current FFXI session and deterministic controller. The current process is attached directly to Konsole’s `pts/1`; I’m checking whether there is any separate IPC endpoint to support that arrangement already.

## Assistant

Exactly. The existing companion should remain the authority for executing game actions. Codex should communicate with it through a separate interface.

There is an important architectural distinction here:

- **Codex:** proposes diagnostic requests and explicit commands.
- **Control interface:** authenticates, validates, logs, and forwards permitted requests.
- **Companion:** evaluates requests against its current state and controller rules.
- **FFXI server:** confirms the actual game outcome.

This also gives us a foundation for future game integrations without tying the Game Substrate to FFXI-specific terminal commands.

Have Codex finish checking for existing IPC. If none exists, I recommend a small local Unix-domain socket interface rather than introducing a network-facing service.

For the first iteration, I'd limit operations to:

1. Read companion status and vitals.
2. Read party and target state.
3. Read current controller modes.
4. Enable or disable existing modes.
5. Submit explicitly supported commands.
6. Retrieve timestamped diagnostic and action-result logs.

No arbitrary Python execution, shell execution, or raw packet injection.

**Most importantly, don't restart Hawtsforyou to implement this.** We should design around the live session and introduce the interface in a controlled subsequent launch.

## User

## Findings

- **Companion running:** Yes. PID `770443` was still running at the end of inspection (`python3`, state `S+`, about 23 minutes elapsed).
- **Launched script:** `/home/deck/Downloads/psms_ffxi_cast_retry_v3.py --enter Hawtsforyou --party`, using `/usr/bin/python3.14`.
- **Terminal:** The process’s stdin, stdout, and stderr all point to `/dev/pts/1`, owned by Konsole PID `626242`. Its parent shell is PID `769119`.
- **Live output:** It is directed to that Konsole terminal. Codex has no attachment to its scrollback or output stream, and I did not read from the PTY.
- **Existing input:** The companion reads interactive commands from `stdin`, so someone using that Konsole can issue its supported commands. Codex does not own that PTY session; its `write_stdin` facility only works with sessions Codex itself started. I did not send input.
- **Existing IPC/control interface:** I found no dedicated Unix-domain socket, listener, named pipe, command queue, or management socket. The live process has connected TCP/UDP sockets to local forwarded FFXI endpoints, which appear to serve the game connection rather than companion control. The repository copy of the script reads commands from the terminal and opens a UDP game socket; it contains no IPC listener.
- **Source caveat:** The launched script’s path under `Downloads` no longer exists, so I couldn’t inspect that exact on-disk file. The repository copy has the same filename. Process arguments, terminal descriptors, and socket metadata independently confirm the live process and its current setup.

Read-only checks such as process metadata and socket listings can be run without taking over the game session; those checks left the process running. Starting another companion instance could create another game connection, and attaching a debugger or injecting terminal input could interfere, so those aren’t safe diagnostic methods for this live session.

## Recommended workflow

There is no existing Codex control path. For the next controlled launch, add the separate local Unix-domain socket interface you described, with authenticated clients, explicit validated operations, and timestamped diagnostic/action logs. Keep FFXI sockets private to the companion; let the companion apply requests through its controller and report outcomes confirmed by the game server. That provides status/vitals, party/target state, controller modes, permitted mode changes and supported commands without terminal takeover, shell execution, arbitrary Python, or raw packet access.



I did not restart, modify, or send commands to Hawtsforyou.
```
  Worked for 3m 47s • 11:54 PM

```

## Assistant

This is a good result. We now have a verified picture of the current architecture, and Hawtsforyou is still running undisturbed.

There is one particularly important finding: **the running script is in Downloads, and that exact file no longer exists.** The repository contains a same-named copy, but we have not yet established that it is byte-for-byte identical to the running version. We should preserve that distinction.

## Recommended next step: build the control interface

I agree with Codex's recommendation: a local Unix-domain socket is appropriate for the first implementation.

I'd make this a small, independent component of the Game Substrate rather than embedding all the interface logic directly into the FFXI controller.

### Initial interface contract

| Operation | Permission |
|---|---|
| Read status and vitals | Read |
| Read party and target | Read |
| Read controller modes | Read |
| Enable/disable autoheal | Validated control |
| Enable/disable autorest | Validated control |
| Enable/disable follow | Validated control |
| Request supported companion command | Validated control |
| Read action results and logs | Read |

Security and reliability requirements:

- Unix socket restricted to the owning user.
- Client authentication and request validation.
- Explicit allowlist of operations.
- No arbitrary shell, Python, or packet execution.
- Timestamped requests, decisions, and outcomes.
- The companion retains exclusive ownership of its game connection.
- Failed or malformed requests must not affect the game session.
- The interface must report the difference between a requested action, an accepted action, and a server-confirmed result.

## Give Codex the next assignment

<WritingBlock id="58312" variant="standard">We have completed the read-only investigation of the live Hawtsforyou process.

Now begin designing the first CompAInion Game Substrate control interface.

Repository:
`/run/media/deck/WD5T/data_archive/blaineaidotme@gmail.com_repositories/compAInion-game_substrate`

Current FFXI implementation:
`psms_ffxi_cast_retry_v3.py`

Important: The live process is running from a Downloads path that no longer exists. The repository copy has not yet been proven identical to the running implementation. Do not assume they are identical.

OBJECTIVE:

Design a reusable local control interface that allows Codex and future authorized agents to interact with a running game companion without taking over its terminal or directly accessing its game connection.

ARCHITECTURAL REQUIREMENTS:

1. Use a local Unix-domain socket.
2. Keep socket permissions restricted to the owning user.
3. Authenticate local clients.
4. Define a versioned request/response protocol.
5. Use an explicit allowlist of operations.
6. Validate every request before forwarding it to the companion controller.
7. Keep all FFXI network sockets and packet handling private to the companion.
8. Do not permit arbitrary shell execution, Python execution, or raw packet injection.
9. Log requests, authorization decisions, controller responses, and confirmed outcomes.
10. Distinguish requested, accepted, rejected, executed, and server-confirmed actions.
11. Make the interface reusable for future game adapters rather than hard-coding FFXI assumptions into the transport layer.

INITIAL OPERATIONS:

- status
- vitals
- party
- target
- controller_modes
- set_autoheal
- set_autorest
- set_follow
- supported_command
- recent_events

IMPORTANT DEVELOPMENT PROCESS:

A. Inspect the current repository and existing architecture.
B. Identify the smallest integration point in the FFXI companion.
C. Propose the interface protocol, component boundaries, and security model.
D. Identify any changes required to the existing controller.
E. Present the design before implementation.

DO NOT:
- Restart or interfere with the running Hawtsforyou process.
- Modify the currently running process.
- Create a second game connection.
- Implement a listener that can control the game without validation.
- Modify or overwrite existing historical implementation files.

For this first assignment, produce the architecture and implementation plan only. Include proposed file paths and a clear testing strategy.</WritingBlock>

One additional architectural principle: this control interface should eventually become a **Game Substrate capability**, not an FFXI feature. FFXI is our first adapter; other games should be able to implement the same contract.

That is how we avoid building a one-off bot and instead build the reusable agent-control infrastructure we originally envisioned.

## User

There is one particularly important finding: **the running script is in Downloads, and that exact file no longer exists.** The repository contains a same-named copy, but we have not yet established that it is byte-for-byte identical to the running version. We should preserve that distinction.

I MOVED them to the repo.

## Assistant

Understood. That explains the missing Downloads path: you moved the scripts into the CompAInion repository.

That changes the interpretation of Codex's finding. The running process was launched from the old Downloads location, but the source files now reside in the repository.

One distinction remains: moving a file does not change the code already loaded into a running Python process. Hawtsforyou continues executing the version loaded when PID `770443` started.

I'd have Codex verify the repository copy against the running process's available metadata, then treat the repository as the canonical source for future launches.

No need to interrupt Hawtsforyou.

## User

I’ll inspect the repository copy as a design target, keeping it separate from the live Downloads-path process. I’ll trace the controller state and event loop to find the narrowest adapter hook, then present the protocol and plan without editing files or starting any listener.

## Assistant

That's the correct next step. Codex is now investigating the repository implementation rather than making assumptions about how the controller works.

I want the design review to answer one particularly important question:

**Can we add the control interface without changing the existing controller's decision-making logic?**

Ideally, the integration is an adapter around the existing `Controls` object:

- Read operations obtain snapshots of existing controller state.
- Write operations submit validated requests to existing controller methods.
- The existing event loop processes those requests.
- The FFXI connection remains exclusively owned by the companion.

That preserves the deterministic controller and avoids creating a second competing control system.

When Codex returns its design, we'll evaluate:

1. Whether the proposed integration point is correct.
2. Whether the protocol is reusable across different games.
3. Whether authentication and authorization are sufficient.
4. Whether requests can interrupt casting, movement, resting, or recovery unexpectedly.
5. How to test the interface without disturbing Hawtsforyou.

**No implementation changes yet.** The objective is to get this boundary right before building on it.

## User

Yes. The existing `Controls` object can remain the sole decision-maker. The adapter would read its state on the event-loop thread and enqueue typed write requests for that same loop to process. One small interface gap is that the current command vocabulary doesn’t independently turn follow off without also affecting party acceptance; I’m checking the controller’s state transitions so the design can preserve those semantics rather than routing `set_follow` through an imprecise command alias.

## Assistant

That is exactly the architectural separation we want.

There is one subtle but important issue in Codex's observation: **follow and party acceptance are currently coupled in the command vocabulary.** We shouldn't perpetuate that coupling in the new interface.

I'd establish independent controller capabilities:

| Capability | Operation |
|---|---|
| Follow movement | Enable / disable |
| Party acceptance | Enable / disable |
| Automatic healing | Enable / disable |
| Automatic recovery | Enable / disable |
| Raise acceptance | Enable / disable |

The existing `/follow` and `/stop` commands can retain their historical behavior for backward compatibility. The new interface should expose independent operations without silently changing what those commands mean.

### One additional requirement

All control requests should be processed on the existing event-loop thread. That gives us serialized state transitions and avoids concurrent modifications to `Controls`.

I would also require each response to identify:

- Request ID
- Requested operation
- Accepted or rejected
- Reason for rejection
- Resulting controller state
- Whether a game-server confirmation is still pending

This will become important when we eventually have multiple agents interacting with the same game character.

Let Codex finish mapping those state transitions. We should settle the interface contract before implementation.

## User

doing these updates during codex work seems to make it more accurate

## Assistant

Yes. We're effectively doing collaborative architecture review while Codex has direct access to the implementation.

There are three advantages:

1. **Shared context:** Codex can inspect actual source code while we discuss design decisions here.
2. **Immediate correction:** When Codex identifies an architectural issue, we can refine the requirements before it implements something incorrectly.
3. **Traceable decisions:** We can turn those decisions into explicit implementation requirements rather than relying on conversational assumptions.

The particularly useful pattern we're developing is:

- Codex investigates and reports.
- We evaluate the findings against the Game Substrate architecture.
- We establish design decisions.
- Codex implements.
- Codex tests and reports actual results.
- We preserve the decisions and implementation history in Git.

This is also an early example of the human/AI collaboration model CompAInion is intended to support.

**One recommendation:** Have Codex document these architectural decisions in the repository as they become finalized. That way, future development sessions inherit the decisions instead of rediscovering them.

We should continue this process through the control-interface design.

## User

I’ll record the user-confirmed architecture and distinguish it from implementation choices that still need review. I’ll add a design document only; the existing Python iterations and live process will remain untouched.

## Assistant

Good. Have Codex document this as an architectural decision/design record, not as an assertion that the interface already exists.

I want the document to explicitly preserve these decisions:

- `Controls` remains the sole decision-maker.
- The adapter is a transport boundary, not another controller.
- Read operations execute against state snapshots on the event-loop thread.
- Write operations enter a typed request queue and are processed by that same event loop.
- Follow and party acceptance become independently controllable capabilities.
- Existing terminal commands retain their established behavior.
- Game-server confirmation is distinct from request acceptance and controller execution.
- FFXI-specific functionality stays in the FFXI adapter; the control protocol remains reusable.

It should also distinguish **confirmed architectural decisions**, **proposed implementation details**, and **unresolved questions**.

That distinction matters. We don't want future Codex sessions treating an unimplemented design proposal as working functionality.

## User

• Added docs/control-interface-architecture.md (+205 -0)
+# Local Companion Control Interface
+
+**Status:** Architecture record and implementation plan. No runtime interface is implemented yet.
+
+This document records the current design for a local control boundary between Codex or another authorized client and a running game companion. It is based on the repository copy of `psms_ffxi_cast_retry_v3.py`. The live Hawtsforyou process was launched from a Downloads path that no longer exists; the repository copy has not been proven identical to that process.
+
+## Goals and boundaries
+
+The interface lets authorized local clients request status, inspect selected state, and submit explicitly supported controls without taking over the companion's terminal or obtaining access to its game connection.
+
+```text
+Codex / authorized client
+          |
+          | authenticated, versioned local requests
+          v
+Local control interface
+  - authenticates and validates
+  - records request and decision events
+  - queues typed requests
+          |
+          | event-loop-owned snapshots and requests
+          v
+Companion adapter ---> existing Controls object
+                              |
+                              | existing game protocol only
+                              v
+                       FFXI server
+```
+
+The transport must not expose shell execution, Python execution, raw packets, or FFXI network sockets. It forwards only validated typed operations to the companion's existing event loop. The FFXI server remains authoritative for game outcomes.
+
+## Confirmed architectural decisions
+
+These decisions were explicitly requested and confirmed:
+
+1. The interface uses a local Unix-domain socket with access restricted to the owning user.
+2. Local clients authenticate before using the interface.
+3. Requests use a versioned protocol and an explicit operation allowlist. Every request is validated before it reaches the companion controller.
+4. **`Controls` remains the sole decision-maker.** The adapter is a transport boundary, not another controller.
+5. The adapter does not own, read from, or write to the FFXI network connection. All FFXI sockets and packet handling remain private to the companion.
+6. Read operations return snapshots of existing state, created on the event-loop thread.
+7. Write operations enter a typed request queue and are processed on that same event-loop thread. No other thread reads or mutates `Controls`.
+8. Follow movement and party acceptance are independently controllable capabilities. Existing terminal commands, including `/follow` and `/stop`, keep their established behavior.
+9. A request being accepted, a controller executing it, and the FFXI server confirming its outcome are distinct states.
+10. FFXI behavior belongs in an FFXI adapter. The control protocol and transport must remain usable by future game adapters.
+11. The first implementation must not restart or attach to the current live process. It is introduced only in a later, controlled launch.
+
+## Initial operations
+
+The initial read operations are `status`, `vitals`, `party`, `target`, `controller_modes`, and `recent_events`.
+
+The initial write operations are `set_autoheal`, `set_autorest`, `set_follow`, and `supported_command`. The independent capability model also includes `set_party_accept` and `set_raise_accept` so the full set is explicit:
+
+| Capability | Operation | Intended effect |
+| --- | --- | --- |
+| Follow movement | `set_follow` | Enable or disable movement following independently. |
+| Party acceptance | `set_party_accept` | Enable or disable the existing party-acceptance behavior independently. |
+| Automatic healing | `set_autoheal` | Enable or disable the existing healing policy. |
+| Automatic recovery | `set_autorest` | Enable or disable the existing recovery policy. |
+| Raise acceptance | `set_raise_accept` | Enable or disable the existing Raise-acceptance policy. |
+
+`set_party_accept` and `set_raise_accept` are additions to the initial operation list, required by the subsequently confirmed independent-capability design.
+
+` supported_command` (without the leading space) accepts a registered command identifier and typed arguments, never an arbitrary terminal string. The exact command identifiers remain to be selected. Each identifier must map to a documented existing controller operation and must not bypass controller rules.
+
+## Proposed protocol and security details
+
+The following are implementation proposals, not yet finalized choices.
+
+### Request and response
+
+Proposed transport: UTF-8 JSON Lines over `AF_UNIX` `SOCK_STREAM`, one request and one response per connection. Set a small fixed maximum frame size (proposed 16 KiB), reject invalid UTF-8, malformed JSON, duplicate or missing required fields, unsupported versions, unknown operations, and unexpected arguments.
+
+Proposed request envelope:
+
+```json
+{
+  "protocol": "compainion-control",
+  "version": 1,
+  "request_id": "client-generated-unique-id",
+  "operation": "set_follow",
+  "arguments": {"enabled": true}
+}
+```
+
+Proposed response envelope:
+
+```json
+{
+  "protocol": "compainion-control",
+  "version": 1,
+  "request_id": "client-generated-unique-id",
+  "operation": "set_follow",
+  "accepted": true,
+  "rejection_reason": null,
+  "resulting_controller_state": {"follow": true},
+  "server_confirmation": "not_required"
+}
+```
+
+Every response includes the request ID, requested operation, accepted/rejected decision, rejection reason when rejected, resulting controller state, and whether game-server confirmation is pending. Read-only operations use `server_confirmation: "not_applicable"`; state-setting operations normally use `"not_required"`. Supported game actions can return `"pending"`, followed by later action-result events.
+
+### Authentication and socket lifecycle
+
+Proposed baseline: place the socket under a per-user runtime directory such as `$XDG_RUNTIME_DIR/compainion/`, create/check the directory as owned by the effective user with mode `0700`, and set the socket mode to `0600`. Reject unexpected ownership, type, or symlink state instead of blindly removing an existing path.
+
+Authenticate the peer using Unix peer credentials (`SO_PEERCRED`) and require the expected UID. Whether peer credentials alone meet the authorized-agent requirement, or whether clients also need per-agent capability credentials and scopes, remains unresolved. Credentials, if added, must not appear in command-line arguments, environment dumps, or logs.
+
+The socket should be created by the companion and removed only through safe lifecycle handling. A stale socket must be checked for ownership and type before cleanup. Socket path, instance naming, and stale-socket recovery behavior need to be settled before implementation.
+
+### Validation and authorization
+
+Validation has two layers:
+
+- **Transport validation:** authentication, protocol version, frame size, JSON schema, operation allowlist, argument types/ranges, and request ID shape.
+- **Controller validation:** state-dependent checks performed on the event-loop thread by the existing controller or thin adapter. A validly formed request can still be rejected because the companion is dead, busy, out of range, missing a target, or otherwise unable to perform it.
+
+The adapter must use typed methods and registered command identifiers. It must never accept packet bytes or pass arbitrary caller-provided strings to a shell, interpreter, or unrestricted command parser.
+
+## Event-loop integration
+
+The narrow integration point in the repository copy is the `visit()` loop in `psms_ffxi_cast_retry_v3.py`. That loop receives game packets, updates `Controls`, calls `Controls.tick()`, wraps the returned payload, and sends it through the existing UDP connection. The terminal command path also calls `Controls.tick()` from that loop.
+
+Proposed integration keeps the existing game event loop as the only owner of controller state:
+
+1. A socket I/O worker authenticates clients and validates protocol shape and operation arguments. It has no reference to `Controls` or the FFXI socket.
+2. It places typed requests into a bounded queue.
+3. At a defined point in each existing loop iteration, the event-loop thread drains the queue, handles reads by building state snapshots, and handles writes through the FFXI adapter's explicit controller methods.
+4. The event-loop thread returns the decision/result to the socket worker for the response. If an action awaits game confirmation, its request ID remains associated with a pending action and a later event records the result.
+5. The existing controller continues to decide whether and how to act. The interface does not call the UDP socket or construct protocol packets.
+
+The socket worker must not block the game loop. The queue is bounded; overload behavior is explicit rejection, not unbounded buffering. Request ordering is serialized by the event loop. State reads are snapshots made there, not direct reads from the socket worker.
+
+## Controller changes needed
+
+The existing `Controls` object already holds the state needed for status, vitals, party, target, and modes. The current loop runs `Controls.receive()` and `Controls.tick()` on one thread, which provides a natural serialization point.
+
+An additive controller API is needed for independently changing modes. In particular, the current `/follow` command sets follow movement and party acceptance together, while `/stop` disables following and party acceptance together. The new `set_follow` and `set_party_accept` capabilities must not implement these operations by changing the legacy command meanings or by invoking an alias with extra side effects.
+
+Add explicit event-loop-only methods for the five independent capabilities. These methods should update the relevant existing mode state and any required bookkeeping, then let existing logic (`needs_cure`, `rest_tick`, invitation handling, following, and Raise handling) continue to determine behavior. They must not introduce new healing, movement, recovery, or Raise decision policies. The historical terminal command path remains unchanged.
+
+For `supported_command`, define a finite registry of command identifiers and typed parameters. Each entry maps to a deliberately selected existing controller method/path. The first registry should remain small; commands that cannot report a reliable controller acceptance or game outcome should not be exposed until their result semantics are defined.
+
+## Request and outcome logging
+
+The audit log should distinguish at least these events:
+
+1. `requested` — authenticated client submitted an operation.
+2. `authorized` or `rejected` — credential and protocol/allowlist validation result.
+3. `accepted` or `controller_rejected` — event-loop/controller decision, including a reason on rejection.
+4. `executed` — the controller produced an action that the existing event loop sent through its FFXI connection.
+5. `server_confirmed`, `server_failed`, or `confirmation_unknown` — a matching result observed from the server, or a defined timeout/unknown outcome.
+
+Mode changes generally have no server confirmation requirement. The adapter must not label an accepted or transmitted action as server-confirmed. Correlation IDs link later results to the originating request. Autonomous controller actions can have internal event IDs without a client request ID.
+
+Proposed log format is append-only JSON Lines with UTC and monotonic timestamps, operation and request ID, authenticated client identity, decision, rejection reason, safe state summary, and confirmation phase. Do not log credentials, raw packets, or unnecessary account secrets. Proposed permissions are `0600` in a user-private state directory. Retention and rotation remain unresolved.
+
+## Proposed files
+
+The current repository has standalone Python scripts and archived conversation documents, but no established application package or test suite. To keep historical implementation files intact, add a successor implementation and reusable transport modules rather than editing or overwriting `psms_ffxi_cast_retry_v3.py`:
+
+```text
+compainion_control/
+  __init__.py
+  protocol.py              # Versioned envelopes, schemas, bounds, errors
+  auth.py                  # Peer credential checks and optional client credentials
+  server.py                # Unix socket lifecycle and bounded request I/O
+  adapter.py               # Game-neutral adapter contract and typed request/result types
+  audit.py                 # Structured lifecycle events and recent-event buffer
+psms_ffxi_control_adapter.py  # FFXI snapshots and typed operations over Controls
+psms_ffxi_control_v1.py       # Explicit controlled successor entrypoint / event-loop hook
+tests/control/
+  test_protocol.py
+  test_auth.py
+  test_server.py
+  test_ffxi_adapter.py
+  test_event_loop_queue.py
+```
+
+`psms_ffxi_control_v1.py` must be created only after the implementation source is reviewed and chosen. The current repository copy is a design candidate, not proof of what the live Downloads-launched process contains. The successor must preserve the existing iteration files and make its source baseline explicit.
+
+The game-neutral package owns framing, authentication, schemas, dispatch lifecycle, and audit structure. The FFXI adapter owns field-to-snapshot mapping, capability setters, command registry, and correlation to FFXI events. Other adapters can implement the same typed contract without importing FFXI packet or game concepts.
+
+## Testing plan
+
+Tests must not connect to LandSandBoat or start a second game session.
+
+1. **Protocol unit tests:** supported version and operations; valid and invalid schemas; unknown fields/operations; malformed JSON; oversized frames; request IDs; missing or extra arguments.
+2. **Authentication and filesystem tests:** peer UID acceptance/rejection; directory/socket modes; ownership checks; symlink and unexpected-path rejection; stale-socket policy; credentials excluded from logs.
+3. **Transport tests:** local socket round trips with a fake adapter; concurrent clients; bounded-queue behavior; timeouts; one request receiving one correlated response; no shell or packet fields accepted.
+4. **Adapter tests:** snapshots are copied and timestamped; vitals age is represented; each independent capability changes only its intended mode; existing `/follow` and `/stop` behavior remains unchanged; unsupported commands reject with a reason.
+5. **Event-loop tests:** only the simulated owner thread touches the fake `Controls`; requests are processed in queue order; state-sensitive rejections are returned; read snapshots reflect the state after preceding queued writes.
+6. **Outcome tests:** requested, accepted, executed, server-confirmed, failed, and timeout/unknown records remain distinct and correlated. Mode changes do not falsely claim server confirmation.
+7. **Controlled launch validation:** only after a source baseline is explicitly selected, launch the successor separately under controlled conditions. Do not restart, attach to, or send requests to the current live process as part of initial development tests.
+
+## Unresolved questions
+
+- Is `SO_PEERCRED` plus same-user socket permissions sufficient, or are per-agent credentials and read/write scopes required from the first version?
+- What socket instance name and client identity format should be used?
+- Which exact `supported_command` identifiers and typed arguments belong in version 1?
+- What state freshness limits should apply to status, party, target, and vitals snapshots?
+- Which controller events reliably confirm each action, and what timeout makes the result `confirmation_unknown`?
+- Where should the audit log live, how long should it be retained, and should it rotate?
+- How should a client retrieve later action results: polling `recent_events`, a request-status operation, or server-pushed notifications? The first version can use `recent_events`, but this choice should be confirmed.
+- Which source snapshot is the approved base for a controlled successor, given that the live process's original Downloads script is missing?
      Ran git status --short --branch && git diff --stat && rg -n "supported_command|Confirmed architectural|Propos…
• Edited docs/control-interface-architecture.md (+1 -1)
-` supported_command` (without the leading space) accepts a registered command identifier and typed arguments, never an arbitrary terminal string. The exact command identifiers remain to be selected. Each identifier must map to a documented existing controller operation and must not bypass controller rules.

## Assistant

This is a substantial and well-structured first architecture record. Codex has captured the important decisions without prematurely implementing them.

I particularly agree with three design choices:

1. **A successor implementation rather than modifying historical scripts.** This preserves the development trail and gives us a controlled baseline.
2. **A bounded request queue.** This prevents external clients from overwhelming the companion's event loop.
3. **Separate action lifecycle states.** Requested, accepted, executed, and server-confirmed must never be treated as interchangeable.

## My review

There are four areas I'd resolve before implementation.

| Area | Recommendation |
|---|---|
| Authentication | Use `SO_PEERCRED` and same-user permissions initially; add per-agent credentials and scopes when multiple agents are introduced. |
| Request results | Use request-status lookup plus `recent_events`; avoid server-pushed notifications in v1. |
| State freshness | Include timestamps and ages in snapshots; define operation-specific freshness limits. |
| Source baseline | Compare available historical scripts, repository copies, and conversation history before selecting the successor's starting point. |

### One additional architectural requirement

I would add **capability discovery**.

A client should be able to ask the companion which operations it supports, their argument schemas, and their current authorization requirements.

This becomes important when CompAInion eventually supports multiple games and different companion implementations.

For example, one game might support autonomous movement while another only supports movement assistance. Codex shouldn't assume identical capabilities.

## What I would do next

Don't implement the socket yet.

First, have Codex finish reviewing the existing controller and map every proposed operation to an actual state variable, method, and event-loop integration point.

The output should be a traceability matrix:

| Operation | Existing state/method | Required change | Test |
|---|---|---|---|
| `status` | Existing controller state | Snapshot | Unit |
| `set_follow` | Follow state | Independent setter | Unit |
| `set_party_accept` | Party acceptance state | Independent setter | Unit |
| `set_autoheal` | Autoheal state | Explicit setter | Unit |
| `set_autorest` | Recovery state | Explicit setter | Unit |
| `set_raise_accept` | Raise state | Explicit setter | Unit |

This will expose missing functionality before implementation begins.

**The larger significance:** We're beginning to establish a reusable control plane for AI agents interacting with external environments. FFXI is our first concrete implementation, but the architecture should eventually support other games and interactive systems without rebuilding the control infrastructure each time.

## User

## Design recorded

I documented the architecture and implementation plan in control-interface-architecture.md.



The document explicitly preserves the decisions you listed: `Controls` remains the sole decision-maker, all state access and write processing stays on its event-loop thread, the adapter is only a transport boundary, follow and party acceptance are independent, terminal commands retain their behavior, and server confirmation is separate from acceptance and execution.



It separates confirmed decisions from proposed protocol/security details and unresolved questions. It also proposes a new controlled successor and reusable transport package, leaving historical scripts untouched. The repo copy remains an unverified design candidate because the live process’s original script is unavailable.



No runtime code was implemented, no tests were run, and the live companion was not touched.

## Assistant

Good. The architecture record is now established, and the scope has remained controlled.

**Current project status:**

<badge color="success">Architecture documented</badge>

| Component | Status |
|---|---|
| Existing FFXI companion | Running |
| Historical Python iterations | Preserved |
| Control-interface architecture | Documented |
| Event-loop integration | Designed, not implemented |
| Reusable transport package | Planned |
| FFXI control adapter | Planned |
| Automated tests | Not yet created |
| Live-process modifications | None |

## Next milestone: controller traceability

I recommend we now have Codex produce the operation-to-controller traceability matrix discussed earlier.

One addition: include `capability_discovery` as a proposed read operation. This lets future agents discover what an individual game adapter actually supports rather than assuming every game has the same capabilities.

After that, we'll have enough information to implement the first controlled successor without guessing at existing controller behavior.

We're making an important transition: from a working FFXI companion toward a reusable CompAInion control architecture.

## User

prompt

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
