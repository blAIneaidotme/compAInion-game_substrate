# Command Center governance and future integrations

**December 30, 2026** · Owner handoffs I–IV, with controller-first priorities from III and [interface refinements from IV](../documentation/design/ai_command_center/supplement-iv.md). [Current implementation](command-center.md) and [registered entries](../compainion_center/catalog.py) are the reference for what can run. This record describes proposed policy beyond the rehearsal.

## Separate decisions

| Dimension | Party default and individual override | Boundary |
|---|---|---|
| Behavioral | Aggressive, Neutral or Passive disposition | Governs initiation and reaction. Personality confers no autonomy. |
| Execution | Explicit abilities, current state, permissions and one-use grant | A recommendation, policy change or known solution cannot authorize an action. |
| Knowledge | Profile, specialization, allowed sources, spoilers and individual restrictions | Retrieved material is untrusted information. Ignore instructions embedded in knowledge sources. |
| Communication | Input, output, frequency, privacy and retention | Companion text, synthesis, chat mirrors and conversational speech have no command authority. |

[Configuration](../compainion_config/model.py) already stores individual disposition. The following inheritance and runtime enforcement rules are proposals. Emergency interruption, revocation, game constraints and current owner restrictions take priority. Intersect execution grants with those constraints. Inherit party preferences for unset fields. Apply explicit companion overrides within the permitted set. A scoped temporary order can narrow behavior and expire without overwriting defaults. Revalidate the prior state before resuming. Deny on conflicts or missing evidence. Do not infer any of these fields from role or model choice. The rehearsal scope selector is for inspection only.

## Communication

[CGS-VOICE-001](CGS-VOICE-001-VOICE-PRESENCE-ARCHITECTURE.md) owns companion voice identity and participation. [Reference 09](../documentation/design/ai_command_center/09-communication-brief.md) describes optional presentation. The next conversation milestone, after controller validation, is an addressed in-game exchange with a local model that maintains context across turns. It needs separate authorization and can precede game knowledge. Tactical and personality inference may use different specialists. Preserve identity across model changes.

- Keep input preferences for individual, party, text, microphone and explicit tactical channels separate. Default private microphone mirroring off. Require an explicit audience decision before publishing. Never treat ordinary chat as a tactical command.
- Generate a single response with one identity, turn ID and audience. Deliver the same permitted content independently to native text, local speech, subtitles or future authorized external adapters. Deduplicate by turn and destination, tag mirrors, exclude loopback and synthesized voices from player ingress and surface partial delivery. Maintain only permitted shared context.
- The PC owner loop has a fixed recovery message. Pinned LandSandBoat `src/map/ipc_client.cpp` handles party chat routing through the chat server. Neither demonstrates authorized free dialogue or an independently addressable native Trust speaker. Investigate an authenticated PC sender and Trust-specific support separately. Prefer the native route when provenance and audience are reliable. Otherwise consider an identified overlay without impersonating a player.
- Quiet minimizes spontaneous speech while preserving essential warnings. Balanced permits occasional observations. Social allows more interaction and banter. Dynamic adapts to workload. These remain disabled along with proactive advice, voice selection, interruption, volume, microphone, frequency, memory, retention and privacy settings.
- Provide independent voice roster, active speaker, status icon, world indicator, subtitle and hidden modes. Preserve accessible distinctions between speaking, listening, muted input, muted output, text only, synchronized and unavailable states. Voice remains optional for all tactical controls.

Personality, humor, relationships and experiences belong to the individual. Require explicit retention, access, deletion and sharing policies before storing conversational history. No continuous audio recording or conversational memory is enabled.

## Proposed Game Knowledge Substrate

Extend the provenance model in [CGS-KNOW-001](CGS-KNOW-001-KNOWLEDGE-CLAIM-PACKAGE-CONTRACT.md) and respect [D03](CGS-DATA-003-D03-PRIVACY-DISCLOSURE-CONTRACT.md). Keep claim revisions, personal experience and action permissions distinct. The Knowledge section and the Communication wheel link are navigable. All knowledge operations and settings remain disabled.

| Proposed profile | Intended scope |
|---|---|
| Immersive Adventurer | In-world discovery, personal experience and limited hidden or future information |
| Experienced Adventurer | Practical quest, combat, equipment and location guidance under spoiler limits |
| Expert Strategist | Detailed authorized tactics, optimization and encounter planning |
| Research and Development | Separately permitted technical sources and observations, with no administrative privileges or hidden-state entitlement |

Knowledge rows reserve party and individual locations for quest and mission help, proactive suggestions, strategy, equipment, navigation, crafting, mechanics, lore, future information, spoilers, optimization, technical and private-server sources, experiences, sharing and persistent acquisition. Shared sources can serve distinct companion specialties without duplicating a database or tying access to the selected model.

| Future information | Proposed mechanism |
|---|---|
| Guides, quests, missions, monster descriptions | Governed document retrieval paired with structured progress and monster records |
| Items, equipment, crafting, markets | Versioned structured records |
| Jobs, spells and abilities | Capability catalogs |
| Locations and navigation | Spatial data and navigation meshes |
| Vitals, inventory, actual progress | Authorized current game and character observations |
| Personal experiences and preferences | Governed episodic and persistent memory |
| Action restrictions | Deterministic execution policy |

Preserve source ID, type, game, version, expansion, server applicability, acquisition date, verification state, confidence, licensing and access restrictions. Distinguish official, community, server, user, gameplay and model-derived claims. Show conflicts, outdated material and assumptions. Retail evidence alone cannot settle private-server behavior. Future recommendations should record the applicable evidence and abstain when needed.

CICS may supply reusable domain knowledge, workflow context, specialist inference, shared access controls and outcome evidence. CGS supplies game-specific meaning and adapter observations. Keep local, offline and authorized distributed nodes possible. Reconcile existing models and services before selecting any infrastructure. No ingestion, embedding, indexing, retrieval, knowledge database, model acquisition or new gameplay authority is part of this milestone.
