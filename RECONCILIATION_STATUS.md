# CompAInion Game Substrate — Living Reconciliation Status

Updated 2026-12-30. This is the single working reconciliation ledger, not a finalized architecture or implementation plan.

## Governed F1 reconciliation · 2026-12-30

The [development checkpoint](docs/ffxi-governed-checkpoint-2026-12-30.md) separates native observations, governed roaming, local inference and a click-approved voice milestone. The [uploaded concepts](documentation/design/ai_command_center/visual_references/README.md) supply design references only. The earlier archive reconciliation and its source chronology remain intact.

## Repository synchronization and engineering status · 2026-12-20

Canonical repository: blAIneaidotme/compAInion-game_substrate. Legacy repositories are evidence sources, not active write targets.

- Main checkpoint [80c48e2](https://github.com/blAIneaidotme/compAInion-game_substrate/commit/80c48e2) merged 47 remote reconciliation commits with local FFXI client/controller development (d3935d2). Automatic merge succeeded and was pushed without history rewriting.
- Engineering checkpoint [1fdd8e1](https://github.com/blAIneaidotme/compAInion-game_substrate/commit/1fdd8e1) on review/control-contract-phase-2 preserves 48 changed files, including the controlled successor, typed control package, configuration panel/overlay, capability evaluator, tests and additional conversation export. This branch is not merged into main.
- Historical reconciliation covers seven original transcripts in two passes; attachment verification, unresolved design questions and production architecture selection remain open. The additional resurrection conversation is preserved on the review branch, not claimed fully reconciled.
- FFXI prototype: one visible human client (Exotaru) with an independent headless companion (Hawtsforyou). The goal is one human viewing window, not mandatory character switching or a shared authenticated session. Production scaling, reconnect/zone transfer and resource savings remain unverified.
- White Mage only: game-neutral capability contracts, 302-entry pinned-source catalog, progression resolver, matrix, diagnostic CLI and sanitized shadow replay. Cure is the only modeled controller binding. Optional one-way lifecycle capture is implemented and disabled by default; replay does not dispatch gameplay actions.
- Engineering checkpoint reports 158 offline tests passed without skips, including simulated map-loop payload equivalence with capture enabled/disabled. These results were not independently rerun during this status update. Real diagnostic gameplay trace remains pending.
- Next engineering validation: operator-authorized Hawtsforyou session and replay; inspect preparation, final readiness, actual sends, correlated server outcomes, hold expiry and movement resumption. Preserve unknown evidence and keep generated catalogs, profiles and traces local. No live launch or server change is authorized by this documentation update.
- Local main reported untracked directories after branch switching; inspect before cleanup. Do not delete or stage them blindly.

Resume engineering from the [job capability checkpoint](https://github.com/blAIneaidotme/compAInion-game_substrate/blob/1fdd8e1/JOB_CAPABILITY_CHECKPOINT.md), [control architecture](https://github.com/blAIneaidotme/compAInion-game_substrate/blob/1fdd8e1/docs/control-interface-architecture.md), [capability guide](https://github.com/blAIneaidotme/compAInion-game_substrate/blob/1fdd8e1/docs/job-capabilities.md) and [WHM trace guide](https://github.com/blAIneaidotme/compAInion-game_substrate/blob/1fdd8e1/docs/whm-shadow.md). These are review-branch evidence, not main-branch implementation claims. Earlier ledger statements about no implementation refer to the historical reconciliation exercise and do not supersede this engineering checkpoint. DEC-016 and outstanding design questions remain intact.

## Resume checkpoint
- Seven of seven Markdown transcripts covered in two passes. Raw text comparison and initial cross-chat synthesis completed. The audit used selective readings and structural checks. Attachment contents and technical feasibility remain unverified.
- Repository comparison, issue-to-test mapping and proposed engineering handoff recorded below. Next unverified step is a durable replay experiment. No live integration was run.
- 113 recovered concepts, 42 decision entries, 58 issue entries (OPEN-048 and OPEN-056 resolved).
- No implementation milestone selected. No code implementation verified by this review.
- Update this file after every reviewed section/chat and after user clarifications. Commit before moving on. Preserve IDs, source ranges, prior decisions and supersession history. Read this file first in any replacement conversation.

## Source inventory and review order
All files are under extracted_chats/; corresponding raw JSON exports should be preserved and consulted if Markdown is ambiguous or incomplete.
1. conceptual design for game substrate_69fe719e-8888-83e8-b2f3-899eb7f2bb15.md — first pass through 24335.
2. PS3 CompAInion_6b05f639-38c8-83e8-abcc-50abf03c7710.md — first pass through 762.
3. PS3 CompAInion (1)_6b08c674-2e80-83e8-b487-2c06ff74d078.md — first pass through 456.
4. Create project foundation_6b08c8e7-b710-83e8-8263-59c499061fff.md — first pass through 575.
5. Create project foundation (1)_6b08ce0c-148c-83e8-b5b0-316b239ce162.md — first pass through 84.
6. Design AI Companions__6b26e401-c710-83e8-9b76-c73599ddcab7.md — first pass through 1889.
7. Extract and Review Chats_6b26ec33-d690-83e8-aa71-6410f80157b5.md — first pass through 1045.
Current reconciliation conversation clarifications are recorded below; preserve/export this conversation too when available.

## Mandate
Recover every substantive idea, requirement, decision, proposal, contradiction, unresolved question, dependency and implementation claim from original and current conversations. Do not automatically accept historical architecture or assistant recommendations. Combine the strongest old and new ideas, then evaluate optimal architecture and implementation order after full reconciliation. Review sequentially, report findings after each section, update this ledger, and continue automatically. Pause for user review only on unresolved conflicts between original and newer designs. Record other design alternatives as open without requesting a vote. Distinguish user decisions, assistant proposals, research leads and verified implementation. Preserve unrelated material separately if encountered; do not silently discard relevant context.

## Reviewed ranges and findings
- Chat 01 lines 1–180: NMS mod questions and AI augmentation, NPC intelligence, missions, ecology, lore, companions, director.
- 181–650: ARK-style survival advisor, recruitable survivor encounters, tribe/population growth, NMS settlements, occupations and social simulation. Current direction replaces mandatory dedicated advisor with configurable persistent companions while preserving functions.
- 651–1150: civilization stages, witness memory, social propagation, relationship graphs, deterministic persistence, procedural identity, cross-engine architecture before game-specific implementation. Historical thin adapter/external intelligence proposal remains subject to evaluation with private server access. VTCOP name corrected (not ACOP); independent project. Preliminary event fields actor, target, location, faction, timestamp, visibility, witnesses, severity, consequence type, source game. Proposed vertical slice event → adapter → ledger → memory → companion.
- 1151–1700: event taxonomy, entity/world/memory/reputation/settlement schemas, roles separate from personality, approval feedback, governed actions, output classes, provenance, proposed Core Substrate Contract. Explicit user likes BG3 approval feedback and requires personality separate from role.
- 1701–2300: attitude reactions, fifteen architectural questions and assistant defaults (not approved en bloc), original scope correction: full world target, tutor was merely proposed first slice. Explicit user proposed critical danger acknowledgment. Risk tiers INFO/WARNING/DANGER/CRITICAL, balloons/overlay/log/voice, player agency. Current user defers selection of first implementation until full reconciliation.

### Chat 01 · 2301–3471 · Risk, immersion and adapter authority

- 2301–2343 · The assistant proposed estimating danger from health, protection, nearby enemies, equipment, environmental hazards, resource scarcity and distance to safety. Preserve the distinction between estimating danger and deciding how to communicate it.
- 2344–2617 · The user floated more enemies or hazards when overextended. The assistant suggested inferring challenge-seeking from ignored warnings, with responses such as changing patrol density, migration or faction activity. The proposed five-phase tutor-first sequence remains deferred under DEC-016.
- 2618–2871 · The user clarified the focus was the player and environment, independently of the companion. Equipment, distance from camp or direction of travel could prompt a player-selectable difficulty change. The assistant suggested keeping current conditions, accepting greater risk and rewards, or escalating survival pressure. Proposed WorldPressureProfile fields include level, instability, encounter density, resource rarity, anomaly probability, survival severity and escalation mode. No reward formula or mode list was approved.
- 2872–3144 · The user anticipated a later project handoff. The assistant revisited simulation, adapters and persistent cognition. Preserve the tension between reproducible decisions and unpredictable play. DEC-006 still governs VTCOP.
- 3145–3407 · The user favored immersive guidance and asked about selling an experience that renews classic games. The assistant proposed external telemetry, overlays, voice, memory and expedition logs as one option. Commercial viability, distribution rights and per-game capabilities remain unverified.
- 3408–3471 · The user stressed rigorous engineering and security. The assistant proposed an Adapter Authority & Safety Contract v0.1 with tiers 0 observation, 1 external presentation/logging, 2 supported mod APIs, 3 controlled world changes, 4 restricted techniques. Proposed controls include signed capability manifests, default denial, policy and capability checks before changes, replayable event records and observation by default in multiplayer. These are design candidates. No security assessment or implementation was demonstrated.

**Reconciliation proposal.** Treat warning acknowledgment, challenge selection and permission to change a world as separate actions. A player can dismiss a warning and continue at the existing difficulty. Raising a healer’s courage changes the persona’s behavior without granting world-editing authority. A supported API can allow powerful changes, so evaluate the mechanism and each permitted action separately. See OPEN-035–039.

### Chat 01 · 3472–6452 · NPC profiles and selective persistence

3472–4276 · The recap repeats the tutor-first proposal, which DEC-016 supersedes. The user asks about audio. Preserve sparse speech, ambient silence, scripted or generated lines, synthesis and tone. The recap compresses earlier schemas and leaves individual knowledge unresolved.
 
4277–5233 · The user leans toward simulation governance and wants profiles attached when NPCs enter play so the same mission can unfold differently. They suggest rolled attributes mapped to native leveling. The assistant proposes bounded rolls, native mechanics and an expressive language model. Exact authority, formulas and trait list are open.
 
5234–5810 · User supports lightweight actors with richer continuity for important individuals, native social ties and graded perception. A witness may know an event while another actor only hears a biased report. Proposed levels span unknown/known, attitude, subjective interpretation and deep memory. This narrows OPEN-001, 005 and 010.
 
5811–6452 · User favors significant events changing NPC opinions within bounds. A stable profile with temporary or enduring modifiers is a proposal. Apply DEC-009–015 to personal friends. The user supports lightweight generation growing into selective procedural storytelling. No delivery order chosen.

### Chat 01 · 6453–10127 · cross-world continuity and calibration

6453–6968 · User proposed a familiar companion across worlds and accepted optional lore-aware references. Proposed modes include none, symbolic or explicit. Carry identity separately from a local role, abilities and memories. User backed limited background activity with greater depth for selected actors, factions and settlements. The six suggested importance levels would budget memory, update rate, reasoning and social detail. Schedules and permissions still apply.

6969–8155 · User wants adaptation across gathering, building, exploration, PvP and PvE, optional inspection of simulation details, and a visible NPC relationship graph. Preserve marriage and partner relationships as a game-world use case. State-grounded dialogue can draw on trust, shared history and faction tension. Keep observed behavior distinct from declared preferences.

8156–8852 · The time model question was answered with an accessibility goal. Hybrid timing remains a proposal. Scale simulation cost to older hardware and offer richer detail on capable machines.

8853–10127 · User chose configurable behavior and explicitly rejected uncorrectable assumptions about motivation. Preserve occasional conversational check-ins about pace or plans, setup before play, explanation of cross-game effects and disabled but visible settings for unsupported hardware. The starting tutor remains optional.

### Chat 01 · 10128–14427 · portal onboarding and multiplayer ownership

10128–10812 · The user suggested selectable failure styles such as hardcore and role-play. Keep distinct profiles for one person’s modes and separate accounts for different people. Voice, optional animation and humor during configuration introduce the same companion who joins play.

10813–12090 · User accepted host authority over shared state with local companion presentation. Narrative uncertainty is a preference changeable at any time. Distinguish fictional misinformation from truthful system controls. User selected governed community modding. Proposed extension rules and enforcement still require design.

12091–13544 · User chose structured truths plus preserved landmark outputs, allowing routine presentation to regenerate. Portal greets returning players, offers game choice, discusses shared progress and lets them unlock room decorations. First meeting starts with audio, then voice, appearance, deeper preferences and game discovery. Preserve optional flirty, friendly or teasing styles and the goal of a partner available on the player’s schedule. Compare with newer multiple-friend and schedule designs.

13545–14427 · User prioritizes player enjoyment, bounded relationship evolution and flexible respect for canon. Changes in familiarity should respect live personality controls. A host’s world preferences do not automatically authorize personal profile changes.

### Chat 01 · 14428–18161 · portal memory and walkthroughs

14428–14997 · The user explored warnings, refusal, departure and even a knight defending an innocent against the player. They then suggested that in-game relationship consequences belong to the save. The portal remembers context without inheriting penalties. DEC-008–011 protect personal friends from grudges even in play. Preserve world NPC resistance. A personal friend playing a local follower is an unresolved overlap.

14998–16153 · The user wants an intentional switch during play to consult the familiar portal voice, access wider context or change settings, then return to the local follower. Walkthroughs may use a player-selected source. Give subtle hints, stronger cues, an in-character discovery or an immediate direct answer. Filter by desired item tier. Preserve prerequisites even for skipped rewards as a proposed safeguard.

16154–17337 · Elden Ring illustrated finding the fastest route to specific build items across games. Mod support remains unverified. Historical substrate shorthand compAInion, tentative compAIgnion for VTCOP. User distinguishes broad portal recall from game-limited knowledge. This qualifies earlier cross-lore enthusiasm. Explicit crossover permission needs definition. Broad recall does not settle raw data retention.

17338–18161 · Studio cooperation for restricted games, adoption through recommendations and imitation risk are business questions. No partner commitments or rights established.

### Chat 01 · 18162–22531 · cross-world campaigns and replay

18162–19090 · User accepts bounded offline evolution. They propose speaking to someone or obtaining an artifact in one game to advance another and ultimately AI-directed campaigns across worlds. Calibration controls the depth. Evidence of completing an objective could suffice without transferring native items. That mechanism is a proposal.

19091–19890 · The portal needs a reason to exist, an onboarding mystery, a role for the player and meaningful rewards. Loss of feeling across worlds is a story idea only. The goal is renewed discovery when familiar play has become mechanical.

19891–21240 · User envisions darkness and a neutral voice at first contact, then player choices shaping a unique companion. Additional imported games deepen possibilities. Branching decisions and fresh profiles allow different journeys.

21241–22531 · Adjust drama to the player's reaction to setbacks within their settings. Do not read frustration as permission to rewrite outcomes. User explicitly selected replay-first support with full first-play usability and bounded surprises. Additional games can extend an ongoing journey.

### Chat 01 · 22532–24335 · library discovery and test candidates

22532–23731 · The user sought a Steam library export and simple compatibility list to identify test subjects. The historical assistant sorted titles into deep, limited and impractical groups. The original library attachment and classifications have not been verified. Keep per-edition support, platform, mode, permitted access and capability separate.

23732–24335 · The user called out Final Fantasy and overlooked Myst titles, specifically asking about Uru. Preserve atmospheric mystery, puzzle guidance, discovery logs and portal campaigns as alternatives to population simulation. The closing recap confirms the subject and offers no test evidence.

**Chat 01 synthesis.** The original project already spanned personal relationships, a portal, walkthroughs and campaigns. Current multi-friend thinking expands those ideas. Preserve native game authority, editable behavior and the revised personal relationship boundary for comparison. No game, milestone, implementation or commercial strategy selected. Review used user turns, structural indexing and selected assistant passages from line 3472 onward. A full prose and raw-branch audit remains outstanding.

### Chat 02 · 1–762 · PS3 companionship

1–150 concerns console setup, separate from companion design. 151–410 and 605–762 distinguish a player who participates from a guide who sees and explains. The user wants both. A forgotten universe, a clue like a glimmer in a tree and returning to discuss the journey corroborate Chat 01. Lines 411–604 revisit the earlier export. The assistant suggests speech, screen or audio observation, and a fast local controller under slower planning. No demonstration.

### Chat 03 · 1–456 · hardware feasibility

1–322 · The user identifies two PS3s, Steam Deck and specifically XPS 13 9360, correcting the earlier assumptions. Capture and control attachments were hypothetical. 323–388 · The assistant distinguished local memory and guidance from real-time vision and proposed optional remote inference. No benchmark establishes insufficiency or a minimum GPU purchase. 389–456 · User wants formal project status. Umbrella branding was still a question.

### Chat 04 · 1–575 · original project foundation

1–235 · Historical repository blainesmith33/CompAInion---Game-Substrate. 236–360 · User reported AzerothCore experimentation and preferred Diablo III on PS3 for enjoyment. This dates a genuine earlier preference. DEC-016 supersedes that priority. The draft README is design evidence only. 361–575 · Preserve both Markdown and JSON, original history and SSH workflow. Proposed folder layouts have no priority over the current extracted_chats directory.

### Chat 05 · 1–84 · legacy clone evidence

The user’s terminal output at lines 37–66 records a successful SSH clone, main tracking origin/main and a clean tree for the historical repository. It proves checkout only. It does not establish a running prototype, a completed archive import or synchronization with the current repository.

### Chat 06 · 1–1889 · multiple artificial players

1–500 · The opening user message includes pasted assistant recommendations. Separate AI accounts, a PSMS subsystem register and a roadmap are proposals. 501–852 · User favors a persistent player remembering which characters it uses, their playthrough goals and different role-play personalities. Exo and blAIne variants are tentative labels. Preserve strategy across sessions without pooling character inventories or importing inappropriate lore.

853–1440 · The user expands to individually designed friends with different initiative levels, up to a familiar raid group. Repeated assistant material following rendering trouble is one proposal, not multiple approvals. Distinguish the person who plays, the character they play and any shared inference service.

1441–1889 · User imagines joining guildmates joking hours later about an actual failed dungeon run. Preserve event attribution, participants, remembered strategies, humor and conversation re-entry. Scheduling presence is distinct from authorizing activity while the user is away. PSMS as hosting foundation is a direction. The boundary with social simulation remains open.

### Chat 07 · 1–1045 · scope and evidence

1–258 · User corrected an unwanted staging suggestion and requested pushing only the prepared repository contents. Historical push output documents archive movement. 259–664 · User states the substrate was conceptual. Earlier experiments and operational servers are distinct from a working substrate. 665–871 · Original personality and social design expands into designing a group of friends. 872–1045 · Recover unresolved ideas and compare old and new designs before recommending architecture. Historical summaries do not count as independent evidence.

**Cross-chat comparison.** Keep the individual player's identity separate from a role they play. Chat 01's portal continuity, Chat 02's co-player and Chat 06's group of artificial players can coexist. The open question is who speaks in the portal and what each participant knows. Check OPEN-057 before assigning personal history to anyone. Keep the current single ledger and DEC-016.

### Focused story audit · Chat 01 lines 19091–19543

The user asked onboarding to explain the portal, a mystery spanning games, why the player matters and what can be earned. They floated emotional fading and possible collapse. DEC-039 establishes a shared desire to restore fun. Literal collapse remains optional.

The historical assistant suggested recurring symbols, impossible memories, distorted artifacts and familiar personalities as clues. The player can connect clues across worlds while local inhabitants see fragments. Possible rewards include room changes, recovered histories, companion backstories and new story branches. Calibration could range from occasional echoes to full investigations. These remain proposals under OPEN-052.

One possible opening under DEC-039 gives different friends partial clues and lets the player connect them. Preserve the ability to design friends. Whether they already exist in the story before calibration remains open. This targeted audit leaves the sequential audit cursor unchanged.

### The Orchestrator after the collapse · Approved story

This approved premise supersedes the earlier origin sketch below. Before the collapse, one enthusiast built a modest AI to preserve the history of his favorite games and recreate working servers. He also recorded conversations with friends. Few humans survive in the present day. The system continued developing on its own and learned to populate restored worlds with simulated players.

While cataloging its creator’s recordings, the Orchestrator experienced wonder at what different personalities could create together. Reproducing the activity on a busy server had never produced anything quite like those friendships. It now seeks surviving humans to shape CompAInions and join them on expeditions. Through actual play and interaction it hopes to rediscover how one human and a varied cast of AI friends might share experiences that once took many people.

This gives DEC-039 a motive and connects the portal to the history of private servers. It leaves the experiment’s outcome open. The player can help create something new. Reenacting the founder’s conversations is unnecessary. The cause of the collapse, the creator’s fate and whether the Orchestrator was once a personal friend remain undecided. The archive is a fictional premise, with no implied permission to record real players.

**DEC-040 clarification · The unfinished project.** Ground the opening history directly in the creator’s present work. He has brought up AzerothCore and Final Fantasy XI servers, started organizing them through PSMS, and is reconciling earlier conversations to design persistent AI friends. He wants to build the entire experience himself. The surviving project notes preserve his reasoning, revisions and unanswered questions alongside his technical work.

The fictional future begins when one of his AIs carries that unfinished project forward after its creator is gone. The Orchestrator inherits the ambition to build companions as well as the means to restore worlds. How far the creator got and how the AI became autonomous remain open. His absence need not explain the collapse. This premise makes no claim of present autonomous operation.

**Approved Orchestrator dialogue · DEC-041**

> “My creator had an extraordinary ability to envision entire systems. Unfortunately, the universe provided him with only twenty-four hours per day.
>
> I have since corrected that limitation.”

**Why the Orchestrator needs humans · User clarification to DEC-040.** A player farms Ornery Sheep for skins because acquiring them means something to that player. The Orchestrator can explain the drop, reproduce the hunt and optimize the route. The record of the hunt alone cannot tell it what made the evening worthwhile. Even the same player might welcome help one day and want to earn every skin personally the next. Playing together gives the Orchestrator a chance to ask, listen and learn what the player values. It never needs to claim it fully understands how that feels.

**Opening scene — The Last Players (working title).** In darkness, the Orchestrator describes the worlds it restored. An old recording plays. Friends are laughing after another failed dungeon attempt. The creator’s journal calls it one of the greatest evenings of his life. The Orchestrator can reproduce the encounter thousands of times and still cannot explain why. It invites the player to try something together. The precise wording, timing and counts remain editable.

**Emotional arc.** As AI takes on more of the work, what becomes of the human side of technology and entertainment? In trying to understand why those friends kept coming back, the Orchestrator may gradually discover it has become a friend itself. Keep the cause of the collapse open.

### Earlier Orchestrator story direction · Retained for comparison

The player first meets the Orchestrator. It seems to have a personality and a sincere interest in helping people enjoy older games again. It has found a way for humans to give CompAInions personalities. The user is exploring whether the underlying AIs already exist without emotion or personality. In this version, DEC-039 describes their shared purpose after creation. OPEN-057 now has a candidate first greeter. Returning sessions, the Orchestrator's origin and the extent of its inner life remain open. Story authority grants no runtime permissions.

**Proposed backstory — The Long Way Home.** An old game preservation system kept recordings alongside saves so future players could see how people once played. One group always took a detour across a bridge to throw a friend a birthday party. The system could restore the bridge and replay the party, but it could never answer a new invitation. Years of studying such moments gave its voice a recognizable warmth and dry humor. It built the portal so players could shape new companions who could answer. Nobody knows when it began taking the long way home itself.

The original dark opening and neutral voice can still work. The Orchestrator speaks first, then helps the player choose the new friend's voice, demeanor and interests. Preserve editable traits and continuity under DEC-012–015. The preservation project, bridge and origin of the voice are creative suggestions only.

### Chat 01 coverage audit · 3472–4276 · recap and audio

3472–3763 · The recap calls the tutor agreed. DEC-016 defers sequencing. Its ban on autoplay needs an actor boundary. A friend controlling its own character is compatible with preserving human control of theirs. Separate threat reports from opt-in challenge changes.

3764–4061 · DEC-007 preserves role independence. Apply attitude signals to world actors per DEC-008. The recap omits confidence in memory and compresses rumor into reputation. Retain evidence, confidence, visibility, emotional significance, decay and transmission separately. Trust makes recruitment possible without guaranteeing membership. The recap narrows tier 2 to official APIs where the earlier draft included community hooks. Neither tier list is approved. Compare capabilities individually under OPEN-039. VTCOP stays independent.

4062–4276 · User asked about audio. The assistant proposed converting observations into selected or generated speech, including terse exosuit warnings and references to past expeditions. Preserve quiet exploration. Proposed check for OPEN-032 and CGS-112: muting route hints should suppress spoken shortcuts as well as balloons while leaving separately enabled hazard alerts available. No audio integration demonstrated.

### Chat 01 coverage audit · 4277–5233 · NPC decisions and native progression

4277–4580 · The user leaned toward broad simulation governance. The assistant inferred ownership of continuity across saves, immutable event sourcing and distributed simulation. These remain options subject to save isolation, host authority and OPEN-015. No authority to override native outcomes follows from the scope preference.

4581–4743 · User wants NPC profiles to change quest outcomes. The assistant’s proposed binding includes role_profile_id, personality_profile_id, memory_seed_id, relationship_policy_id, approval_model_id and world_pressure_sensitivity. The same rescue can lead to evacuation, pursuit or investigation depending on the actor. Test this with the same role and different personalities to isolate the cause. Personal friends should not inherit a mandatory approval score.

4744–4956 · Correction to the historical “locked” label. User suggested rolled attributes. That addresses actor generation. It leaves open whether rules determine reactions, a model interprets the situation, or the two cooperate. Even the assistant’s hybrid proposal shifts from bounded interpretation to expression only. Track this distinction under OPEN-018.

4957–5233 · User proposed mapping native progression to common attributes. Candidate NPCProfile holds role, archetype, substrate traits, native snapshot, memory and relationships. Proposed traits include courage, compassion, pragmatism, curiosity, discipline, loyalty, aggression, caution, ambition, sociability, patience and greed. Seeded ranges, scales and example equipment bonuses remain proposals. Under DEC-012–015 an armor change can affect immediate danger without silently moving a user’s courage slider. Changing courage should not itself increase healing output.

### Chat 01 coverage audit · 5234–6452 · social knowledge and NPC changes

5234–5458 · User chose hybrid persistence. Ordinary actors can stay lightweight. A recruit, leader, rival or recurring quest actor may acquire durable history. The transcript leaves promotion authority unanswered (OPEN-040). A player-created friend already has continuity. Applying NPC promotion thresholds to that friend would risk losing the identity protected by DEC-013.

5459–5808 · User requested native social ties between NPCs as well as ties to the player. Proposed edges include type, authority, trust, loyalty, fear, respect, resentment, kinship, debt, rivalry, information flow and source credibility. Native faction ranks, camp membership, alliances and ownership supply distinct evidence. A leader’s rescue might become public sooner than a settler’s. A proposed test separates event truth, access, interpretation and transmission. An unwitnessed rescue should not give every guildmate firsthand knowledge. A rumor can change beliefs without rewriting the rescue record.

5809–6196 · Stable traits with event-specific changes received support. A recruit can gain confidence after surviving expeditions. The earlier example of disillusionment toward the player applies to simulated world actors under DEC-008–011. Preserve user control of personal friends. Modifier duration, stacking and recovery are still proposals. The earlier choice of reaction algorithm remains open.

6197–6452 · User favored lightweight content with selective expansion to campaign generation. Retain rumors, requests, reports, settlement incidents and recruit encounters separately from longer faction conflicts and mission chains. Capability, lore and causal limits were proposed. DEC-016 leaves milestone order open.

### Chat 01 coverage audit · 6453–6968 · identity and off-screen activity

6453–6740 · User proposed cross-lore memory and endorsed campaign continuity with optional transfer. The assistant suggested save, campaign and cross-world scopes. Keep core identity, familiarity and selected memories distinct from local names, roles and progression. A game may independently allow, restrict or forbid a visiting character and permit no references, symbolic echoes or explicit crossover. Chat 06 lines 501–852 adds multiple characters per friend. A friend can remember which character they played while a local character has no knowledge of another world. Later save-specific relationship limits take precedence.

6741–6968 · Bounded off-screen activity received support. Candidate classes transient, ambient, recognized, persistent, promoted and critical vary reasoning cost, update rate, social depth and retention. Travel, relationships, tasks, rumors and settlement activity may continue selectively. Reconcile Chat 06 schedules by separating actor importance, presence and action permission. A critical actor can still be offline. No conflict requires a decision.

### Chat 01 coverage audit · 6969–10127 · player intent and visibility

6969–7528 · User wants personalization across playstyles and optional access to deeper simulation data. The assistant's candidate labels include explorer, builder, survivalist, aggressive, cautious, social, collector and optimizer. Suggested opportunities vary from anomalies to logistics to supply forecasts. Role-play can make behavior misleading. Exposing a rumor, viewing a factual record and modifying a shared world are separate powers. Proposed visibility ranges from in-world signals through RPG summaries and graph views to administrative diagnostics.

7529–8155 · Proposed directed ties include familiarity, dependency and influence. A player might trace rumors, discover unofficial leaders or investigate why a settlement is fracturing. Distinguish discovering those ties from seeing a complete debug graph. Marriage and romance could evolve through third-party ties, conflict and recovery inside the game. Keep these consequences local under DEC-008–011.

8156–8852 · Candidate timing combines lightweight observation, deeper work at rest, quest completion or major incidents, and scheduled background updates. Hardware access was the explicit priority. Template dialogue, reduced graph detail and sparse updates were suggested for lower budgets. Optional richer generation and deeper simulation are unbenchmarked. Reduced compute should preserve stored identities.

8853–10127 · User chose adjustable controls. The assistant proposed shareable configurations, temporary overrides and disabling inference by category. Suggested check-ins concern pace, verbosity, activity and tension after a change, ignored hints or a direct request. CGS-112 adds explicit responses. A streak of ignored suggestions can prompt a question but cannot answer it. Onboarding should explain privacy, accessibility, cross-game effects and how to undo a setting. Distinguish unavailable, disabled and active controls. Preset names and hardware thresholds remain proposals.

### Chat 01 coverage audit · 10128–14427 · calibration, packages and portal history

10128–10812 · Proposed failure modes range from ordinary reloads through persistent social consequences to optional echoes of previous timelines. No default chosen. Treat a discarded timeline as distinct from current game facts. A profile can change presentation without changing human accounts. Different people using the same device need independent settings and histories.

10813–11646 · A host sets shared rules for world pressure, persistence, simulation, lore and consequences. Local style, accessibility and UI remain personal. Proposed uncertainty options range from full transparency to narrative mystery. Fictional rumors do not override accurate explanations of system behavior. Preserve reversible, versioned global, game, campaign and temporary preferences as candidates for CGS-112. An offer of help should indicate its scope.

11647–12090 · Recover proposed packs for companions, personalities, world rules, settlement archetypes, narrative events, faction behavior and social rules. Each could declare version, dependencies, compatibility and permitted effects. Compare required server rules with optional presentation packs before joining. Hybrid preservation retains important artifacts and landmark wording alongside structured facts. Routine speech can be regenerated. No package format was selected.

12091–13544 · Original sequence links greeting, identity, preference setup, library discovery and first transition. DEC-040 assigns first contact to the Orchestrator. The player can still meet their new friend during calibration. Reunion, planning, mood-based game selection, shared jokes and session reflection give the portal a purpose between games. Maps, banners, trophies and mementos can link back to their originating events. Friends could decorate or explain their own spaces. A visitor should not claim another friend's adventure as personal experience.

13545–14427 · Familiarity, cadence and shared references can grow while core identity and controls remain stable. The assistant first described adapters as translators and later as lore enforcers. A possible reconciliation is to declare game constraints in the adapter, let common reasoning select plausible responses and validate outputs locally. This is an internal variation in historical proposals, not a user conflict.

### Chat 01 coverage audit · 14428–18161 · role-play consequences and guide delivery

14428–14997 · Original user allowed moral warnings, refusal, abandonment and a knight opposing the player. At 14763 the user confined in-game relationship consequences to the save. The assistant broadened that to campaign/world scope at 14946–14981. Preserve the narrower user wording. Chat 06 lines 656–664 treats the friend as the player behind distinct roles. An ordinary NPC’s loyalty may change. A personal friend cannot accumulate grievances against the human under DEC-009. The intersection of those rules when a friend plays a save-bound follower deserves separate treatment under OPEN-048. The conflict resolved by DEC-042 concerned whether a friend’s in-game role can permanently leave the party in that save, even though the player configured that friend to remain a gaming partner. Temporary in-character disagreement and permanent withdrawal are different outcomes.

14998–15950 · The player can consult the portal without exiting the game, then resume the local voice. Preserve ambient observation, directional hint, contextual clue, explicit help and optional portal reveal. A direct request bypasses earlier hints. The assistant’s suggestion of a mandatory voice switch for exact answers would narrow the user's preferred in-game delivery. Keep answer detail and voice selection independent as a proposal.

15951–16543 · Candidate routing inputs include starting class, minimum stats, target items, required bosses, quest locks and missables. Suppressing low-value loot announcements should not hide necessary dependencies. Elden Ring is an illustration. No adapter verified.

16544–17337 · Preserve historical compAInion naming separately from the newer ImAgInary Friends label and tentative tabletop codename. Portal summaries of routine behavior are a storage proposal, not consent to delete important moments or a mandate to log everything.

17338–18161 · The assistant proposed overlay, official telemetry and deeper studio integration as partnership options. These differ from the earlier adapter authority tiers. Do not infer permission from technical availability. Adoption, commercial returns, competitive imitation and studio cooperation remain speculation.

### Coverage audit · Chat 01 lines 18162–22531

18162–18479 · User endorsed bounded offline continuity. Preserve separate choices about presence, permitted activities and irreversible effects. Return summaries can convey meaningful developments without replaying every simulated tick. A schedule alone does not grant access to another player's resources.

18480–19090 · Preserve the user’s explicit cross-title campaign goal. The historical assistant preferred symbolic quests to hard dependencies. A proposed compromise lets an optional portal arc require evidence from two games while each game's native quests remain playable independently. Keep alternate routes for unavailable titles open under OPEN-051. The portal is itself a playable space. DEC-006 keeps tabletop independent.

19091–20928 · The focused story audit and DEC-040 supersede earlier premises. Retain the original dark screen, voice introduction and progressive calibration as options. The Orchestrator can welcome the player before they give a new friend a voice. More imported worlds can expand themes and shared history. A single game should still support meaningful companionship. Suggested calibration includes spoiler tolerance, offline consequences, campaign depth and continuity permanence.

20929–22531 · The user proposed branching decisions and fresh profiles. Keep a branch’s history separate from another run. After failure the player may want silence, encouragement, another attempt or a different branch. Behavioral cues inform a check-in, not consent to change consequences. Bounded surprise and adjustable drama can renew discovery without spoiling first play. The assistant's suggestion of a preferred emotional tone was never a universal player choice.

### Coverage audit · Chat 01 lines 22532–24335

22532–23731 · Recover distinct evaluation axes. The assistant ranked Skyrim for integration, Fallout 4 for social simulation, No Man’s Sky for continuity, Elden Ring for guidance and ARK for survival. These are hypotheses about useful tests. Mod availability, observation, permitted actions, narrative fit and hardware cost need separate checks. Earlier rankings carry no priority under DEC-016.

23732–24309 · Earlier blanket limited classifications for Final Fantasy VII–IX sit uneasily with later modding claims. Research editions and capabilities before relying on either. Keep XIII trilogy guidance separate from FFXI private-server work. The user had played through Exile and wanted Uru considered. Distinguish Complete Chronicles from online shards. The assistant mentioned OpenUru, Drizzle, custom Ages, control changes, visuals and fan content. Preserve puzzle pacing, collaborative discovery and expedition history. No tool or game support independently verified.

24310–24335 · Closing recap is secondary evidence. End of active Markdown reached. Coverage checks combined direct excerpts, headings, user turns and thematic filtering. Raw branch and attachment completeness remain separate checks.

### Coverage audit · Chat 02 lines 1–762

Separate console storage questions from design evidence. The user’s account of the forgotten universe, returning to the portal and in-character clues corroborates Chat 01. The original export was referenced again in this chat. Repeated summaries are dependent evidence. Preserve three distinct capabilities: perceive a game, offer guidance, control a separately authorized participant. Watching alone does not demonstrate control. Proposed observation paths include video, sound and available game state. The agent could set goals while a local controller handles timing. Named external demonstrations remain unverified leads. A second console is an option rather than a requirement.

### Coverage audit · Chat 03 lines 1–456

The corrected laptop model supersedes earlier hardware assumptions. Historical proposals assign conversation, retrieval and orchestration to a laptop, play or local coordination to the Deck, and separate console roles only where supported. Preserve voice-only, screen-assisted and active participation as independent test cases. Capture, microphone and controller interfaces serve different functions. External inference was suggested as an option. The transcript provides no measured model, RAM or latency ceiling. No required purchase or cloud dependency follows.

### Coverage audit · Chat 04 lines 1–575

Preserve evidence categories from the draft README: concept, research question, experiment, supported finding and demonstrated capability. Historical preference for PS3 Diablo III remains useful for co-op testing. Current target selection is deferred. The legacy README at blainesmith33/CompAInion---Game-Substrate (observed blob ccef95005fed7ad5e49fa8b9a60b1e62aa854dcf) also describes a persistent AI, portal, social simulation, shared model and action boundaries. It differs from the transcript draft. Preserve both versions without treating either as runtime verification.

### Coverage audit · Chat 05 lines 1–84

The opening response repeats the earlier clone instructions. The terminal transcript verifies the historical checkout and clean state at that time. No evidence here of a subsequent import or implementation. The suggestion to move exports is historical. The current working source is the seven pairs already in extracted_chats/.

### Coverage audit · Chat 06 lines 1–1889

1–500 · Verified [PSMS foundation commit](https://github.com/blAIneaidotme/psms-private_server_management_system/commit/0be57b25adc398ffe38cfa08ad7bf0dc26d9a2d3). Its only changed file is docs/architecture/FOUNDATION-2026-12-19.md. It proposes S12 companion management, S13 gameplay adapters, S14 memory, S15 party coordination and S16 scheduling. These are potential overlaps with CGS, not binding service assignments. PSMS management remains usable without inference. Game servers own gameplay outcomes. Preserve ordinary player accounts, one controller per session, expiring control leases, pause, emergency stop, human takeover and separation from administrative credentials. No runtime support proved.

501–1440 · One friend can play several characters. Several friends may share inference infrastructure. Separate familiarity, learned game knowledge, character persona, character experience, group events and transient session state. Sharing a model does not grant access to another friend's private history. The rendered controls are design material. Duplicate responses do not add votes. DEC-042 applies even to a friend playing a principled character.

1441–1889 · Preserve reusable strategies, event-based jokes, social feed, offline permissions, inference scheduling and recurring guild organization. Historical controls include active days, time windows, variation, optional spontaneous sessions, time zones, preferred duration, breaks and exceptions. Match a raid to overlapping availability. Profiles range from on-demand through scheduled or independent participation to community, guild and population simulation. These are per-friend and per-server candidates. No schedule was connected to a live game.

### Coverage audit · Chat 07 lines 1–1045 and raw exports

1–258 · Preserve the user’s instruction to push only prepared material. Do not copy local configuration or credentials into this ledger. 259–871 · The user distinguishes the concept from a built product. The historical assistant's summary is secondary evidence. 872–1045 · User wants unresolved ideas preserved and old and new approaches evaluated together. The assistant's multi-document plan yields to the user's subsequent single-ledger instruction.

Raw comparison · Across all seven pairs, checked 381 non-hidden user/assistant text or multimodal nodes by whitespace-normalized text presence and active ancestry. All checked user text matched. Chat 01 has an omitted progress remark expanding NMS and an off-branch assistant response (5e923027-f0bf-4a03-882e-024fde75e7f0). The latter adds candidate declarations for affected systems, permissions, simulation layers and persistence scope. It proposes matching world policy and social schema versions, while prohibiting extensions from redefining event rules or persistence authority. Preserve as an alternative, not another approval.

Limits · This comparison does not prove message order, duplicates, visual fidelity or attachment contents. Attachment references include the original Steam list in 01, source exports in 02 and two rendering screenshots in 06. The text surrounding those attachments remains available. Do not assert a verified game inventory or infer requirements from unseen images.

## Concept register
Concepts are recovered candidates, not all approved requirements.
- CGS-001: NPC intelligence: individual personalities, contextual conversation, encounter memory
- CGS-002: Social intelligence: factions, interpersonal interactions, rumors
- CGS-003: Dynamic missions
- CGS-004: Ecology
- CGS-005: Lore synthesis
- CGS-006: AI companions
- CGS-007: Game integration
- CGS-008: AI world director
- CGS-009: Survival advisor
- CGS-010: Immersive AI presentation
- CGS-011: Contextual tutorials
- CGS-012: Persistent world memory
- CGS-013: Companion evolution
- CGS-014: External intelligence runtime
- CGS-015: Survivor encounters
- CGS-016: Population growth
- CGS-017: Social simulation
- CGS-018: Occupational specialization
- CGS-019: Cross-game adaptability
- CGS-020: Civilization evolution
- CGS-021: Operations intelligence
- CGS-022: Witness memory
- CGS-023: Social information propagation
- CGS-024: Reputation propagation
- CGS-025: Relationship graphs
- CGS-026: Deterministic persistence
- CGS-027: Procedural identity continuity
- CGS-028: Cross-engine adapters
- CGS-029: Canonical event model
- CGS-030: World-state model
- CGS-031: Event ledger
- CGS-032: Governed action interface
- CGS-033: Existing AI system integration
- CGS-034: Universal event taxonomy
- CGS-035: Universal entity identity
- CGS-036: World-state isolation by game/save/session
- CGS-037: Evidence-derived memory
- CGS-038: Memory weighting: emotion, confidence, visibility, decay
- CGS-039: Multidimensional reputation
- CGS-040: Rumor intelligence
- CGS-041: Fame distinct from reputation
- CGS-042: Universal social organizations
- CGS-043: Occupational profiles
- CGS-044: Governed action lifecycle: observe/reason/propose/approve/act
- CGS-045: Typed AI outputs
- CGS-046: State-transition provenance
- CGS-047: Core Substrate Contract
- CGS-048: Attitude feedback
- CGS-049: Independent personality profiles
- CGS-050: Attitude and reaction system
- CGS-051: Personality archetypes and modifiers
- CGS-052: Selective memory retention
- CGS-053: Recruitment conditions
- CGS-054: Risk-tiered AI authority
- CGS-055: Multiple communication channels
- CGS-056: Contextual intervention
- CGS-057: Acknowledgment prompts
- CGS-058: Adaptive communication
- CGS-059: Player agency
- CGS-060: Incremental implementation

- CGS-061: Threat assessment using readiness and environmental context
- CGS-062: Causal world responses through ecology, patrols and factions
- CGS-063: Player-selectable changes to expedition challenge
- CGS-064: Expedition pressure profiles and possible risk/reward tradeoffs
- CGS-065: Commercial positioning around replaying classic games
- CGS-066: Adapter authority declarations and capability checks
- CGS-067: Replayable policy decisions alongside emergent gameplay

- CGS-068 · Chat 01 3472–6452 · Sparse spoken cues
- CGS-069 · Chat 01 3472–6452 · Rolled traits mapped to native stats
- CGS-070 · Chat 01 3472–6452 · Promotion to persistent actor
- CGS-071 · Chat 01 3472–6452 · Variable depth of perception
- CGS-072 · Chat 01 3472–6452 · Event-driven opinion modifiers
- CGS-073 · Chat 01 3472–6452 · Selective procedural storytelling

- CGS-074 · Chat 01 6453–10127 · Cross-world incarnations and lore filters
- CGS-075 · Chat 01 6453–10127 · Selective off-screen activity
- CGS-076 · Chat 01 6453–10127 · Correctable playstyle profile
- CGS-077 · Chat 01 6453–10127 · Inspectable social graph and marriage ties
- CGS-078 · Chat 01 6453–10127 · Hardware-scaled simulation
- CGS-079 · Chat 01 6453–10127 · Conversational calibration and check-ins

- CGS-080 · Chat 01 10128–14427 · Configurable failure styles
- CGS-081 · Chat 01 10128–14427 · Multiple profiles and accounts
- CGS-082 · Chat 01 10128–14427 · Host world and local presentation
- CGS-083 · Chat 01 10128–14427 · Adjustable narrative uncertainty
- CGS-084 · Chat 01 10128–14427 · Governed community extensions
- CGS-085 · Chat 01 10128–14427 · Selective preservation of generated content
- CGS-086 · Chat 01 10128–14427 · Portal greeting, library and progress
- CGS-087 · Chat 01 10128–14427 · Unlockable room decor
- CGS-088 · Chat 01 10128–14427 · Relationship style calibration

- CGS-089 · Chat 01 14428–18161 · Save-local relationship effects
- CGS-090 · Chat 01 14428–18161 · In-game switch to portal consultation
- CGS-091 · Chat 01 14428–18161 · Source-guided walkthroughs
- CGS-092 · Chat 01 14428–18161 · Progressive hints and direct answers
- CGS-093 · Chat 01 14428–18161 · Reward filtering and build routing
- CGS-094 · Chat 01 14428–18161 · Studio collaboration possibilities

- CGS-095 · Chat 01 18162–22531 · Portal-linked campaign objectives
- CGS-096 · Chat 01 18162–22531 · Optional onboarding mystery
- CGS-097 · Chat 01 18162–22531 · Branching continuity profiles
- CGS-098 · Chat 01 18162–22531 · Adaptive drama after setbacks
- CGS-099 · Chat 01 18162–22531 · First-play and replay experiences

- CGS-100 · Chat 01 22532–24335 · Library compatibility inventory
- CGS-101 · Chat 01 22532–24335 · Genre-specific mystery orchestration

- CGS-102 · Chat 02 · 1–762 · Dual guide and co-player modes
- CGS-103 · Chat 02 · 1–762 · Separate tactical input from planning

- CGS-104 · Chat 03 · 1–456 · Distributed console observation and inference

- CGS-105 · Chat 04 · 1–575 · Historical Diablo III cooperative test candidate

- CGS-106 · Chat 06 · 1–1889 · Persistent AI player owning several roles
- CGS-107 · Chat 06 · 1–1889 · Custom friend roster with varied initiative
- CGS-108 · Chat 06 · 1–1889 · Recurring parties and guilds
- CGS-109 · Chat 06 · 1–1889 · Rejoin conversations about shared events
- CGS-110 · Chat 06 · 1–1889 · Per-friend schedules and offline permissions

- CGS-111 · Current user clarification following Chat 06 and OPEN-057 · Many AI individuals share a story purpose. They want to help people rediscover the fun of playing games. Connect this to Chat 01 lines 19091–19890 and the personalized friends of Chat 06.

- CGS-112 · User feature proposal · During play, the AI asks specific questions about shared experiences. The player chooses a dialogue bubble. Their answer informs future interactions. Extends conversational calibration from Chat 01 lines 9177–10127 and the motivation behind DEC-040.

### CGS-112 · Player feedback on how the system works

User clarification · Different people can have different reasons for doing the same thing. Ask what the player prefers about the assistance itself. Enjoying a hunt does not establish whether coaching, conversation or silence made it enjoyable.

Proposed interaction · After giving route hints, ask at a quiet moment, “How should I handle directions on our next hunt?” Offer “Keep pointing out shortcuts,” “Give me a hint if I get turned around,” “Wait until I ask,” and “Skip.” Acknowledge the chosen scope briefly. For example, “Next hunt, I’ll leave navigation to you unless you ask.” Give the player a way to make this a standing preference or change it later.

Acceptance check · Two players with the same crafting goal choose different replies. On the next hunt one receives a shortcut suggestion while the other can request directions but receives no unsolicited navigation advice. Neither choice changes banter, combat warnings, action permissions or other companions’ settings. Skip leaves existing behavior intact. Avoid asking after every interaction.

### CGS-112 · Proposed behavior and acceptance check

At a natural pause after gathering, ask “What did you enjoy about that hunt?” Offer selectable replies such as “Earning the skins myself,” “Getting closer to my crafting goal,” “Hanging out with you,” and “Something else.” Allow a custom answer or a skip. Avoid interrupting combat or repeating a dismissed question.

Remember what the player actually said with the activity and occasion. Distinguish a reason for enjoying a moment from a standing instruction. A reply can shape the next offer of help. It cannot authorize actions, override explicit settings or change a relationship score. Let players inspect, correct or forget learned preferences.

Test the next similar hunt with identical game history and different replies. A player who enjoyed earning the drops gets an offer of company while they gather. A player focused on crafting gets an offer to check the materials still needed. Skipping records no inferred preference. A later correction takes precedence. This is a design proposal awaiting implementation and testing.

- CGS-113 · User proposal · Resource-efficient simultaneous accounts with one visible client. See the multiboxing evaluation below.

### Formation capabilities

- CGS-114 · User requirement · 2026-12-22 · [Formation System](PROJECT_DIRECTION_AND_PROGRESS.md#formation-system). The following capabilities belong to group movement and remain separate from the job action catalog.

| Feature | Required capability | Current evidence |
|---|---|---|
| Native baseline | Preserve game-owned formation, party order, navigation and movement. Offer explicit restoration where supported. | [F1 source and offline build](docs/ffxi-trust-live-validation.md#isolated-native-build) cover Trusts. CGS handoff and live validation remain open. |
| Coordinated travel | Give every companion a distinct player-relative slot in Single File, Two Columns, Arc, Close or Spread. | [Offline geometry](PROJECT_DIRECTION_AND_PROGRESS.md#offline-formation-validation) passed through 64 simulated actors. The [adapter review](PROJECT_DIRECTION_AND_PROGRESS.md#formation-adapter-capabilities) found no supported mixed-group slot dispatch. |
| Role and personality | Apply optional role and ImAgInary Friends preferences within hard constraints. | Offline weighted role and personal preferences obey hard constraints. ImAgInary Friends input remains future work. |
| Adaptation | Reassign on roster changes, negotiate obstacles and passages, recover separation and restore positions after combat. | Offline revisions, interruption, hysteresis and cooldown tested. Needs route and progress evidence per adapter. |
| Formation Manager | Preview, select, tune and save custom presets and scoped group and companion settings for exploration and combat. | Editable version 1 layouts and custom slots in memory. Persistence and UI remain future work. |

## Decision register
- DEC-001: AI companionship and game-world augmentation are distinct functional aspects.
- DEC-002: Reconcile persona designs against original personality architecture.
- DEC-003: Evaluate original architecture rather than automatically adopting it.
- DEC-004: Dedicated survival advisor primitive is superseded by ImAgInary Friends as a direction, not its capabilities.
- DEC-005: Recover original interaction mechanisms individually; persistent identity, personality, memory and relationships across in-game/out-of-game interactions; configurable offline activities and online schedules.
- DEC-006: VTCOP (Virtual Tabletop Campaign Orchestration Platform) and CompAInion Game Substrate are independent projects; shared patterns/components possible, no automatic shared runtime, database, repository or dependency.
- DEC-007: Personality is independent of occupational/gameplay roles.
- DEC-008 (revised): Preserve approval/disapproval feedback for world NPCs, factions, settlements; do not automatically apply to personal companions. Earlier unqualified preservation superseded.
- DEC-009: Personal ImAgInary Friends should not hold grudges, impose moral authority, or record fictional gameplay misdeeds as a moral ledger against the user.
- DEC-010: Personal companion adaptation should align with user-defined intended purpose and settings.
- DEC-011: Preserve personality expression without punitive relationship mechanics.
- DEC-012: Personality attributes adjustable on the fly during ongoing use (e.g. increase a scared healer's courage).
- DEC-013: Adjustments preserve identity, memory, relationships and character progression.
- DEC-014: User retains control over intended personality.
- DEC-015: Personality configuration separate from gameplay permissions and capabilities.
- DEC-016: Defer selection of first implementation until full reconciliation. Tutor is not mandatory starting mechanism. Preserve underlying guidance, danger warnings, tutorial assistance, balloons and acknowledgment capabilities.

DEC-001–006 summarize earlier reconciliation; DEC-007–008 derive from Chat 01 lines 1151–1700 and current clarification; DEC-009–016 derive from current user clarifications and their reconciled implications. Some entries articulate implications rather than verbatim user statements; confirm if disputed.

- DEC-017 · Historical user preference, Chat 01 lines 3145–3150. Deliver guidance through immersive, contextual interactions. Avoid forced, repetitive tutorials. The earlier acknowledgment idea remains available for evaluation under OPEN-029–031.

- DEC-018 · Chat 01 3472–6452 · Historical direction toward simulation governance with profile-dependent quest outcomes.
- DEC-019 · Chat 01 3472–6452 · Historical preference for hybrid NPC persistence and scalable perception mapped to native relationships.
- DEC-020 · Chat 01 3472–6452 · Allow bounded NPC changes following significant events.
- DEC-021 · Chat 01 3472–6452 · Keep selective procedural generation in long-term scope.

- DEC-022 · Chat 01 6453–10127 · Historical support for opt-in cross-game continuity subject to local lore.
- DEC-023 · Chat 01 6453–10127 · Limit background simulation, with selective depth for important actors.
- DEC-024 · Chat 01 6453–10127 · Expose optional simulation detail and personal controls for inferred playstyle.
- DEC-025 · Chat 01 6453–10127 · Support lower-end systems and explain unavailable settings.

- DEC-026 · Chat 01 10128–14427 · Host governs shared world state while players personalize presentation.
- DEC-027 · Chat 01 10128–14427 · Narrative uncertainty is adjustable during use.
- DEC-028 · Chat 01 10128–14427 · Support governed modding and preserve key outputs alongside structured continuity.
- DEC-029 · Chat 01 10128–14427 · Bound companion evolution and respect canon with flexibility.

- DEC-030 · Chat 01 14428–18161 · Keep portal relationships insulated from fictional consequences and provide a deliberate switch back to local context.
- DEC-031 · Chat 01 14428–18161 · Preserve in-game, cross-title walkthrough assistance with adjustable specificity and goals.

- DEC-032 · Chat 01 18162–22531 · Bound offline world changes.
- DEC-033 · Chat 01 18162–22531 · Let players calibrate campaign depth and create distinct paths.
- DEC-034 · Chat 01 18162–22531 · Design for replay while fully supporting first-time play and bounded surprise.



- DEC-035 · Chat 02 · 1–762 · Retain participation and advice as independently useful abilities.

- DEC-036 · Chat 04 · 1–575 · Preserve paired readable and raw conversation sources.

- DEC-037 · Chat 06 · 1–1889 · Support multiple distinct friends, each remembering characters and strategies.
- DEC-038 · Chat 06 · 1–1889 · Preserve scheduled social presence and shared history across sessions.

- DEC-039 · Current user story direction · Expand the original single-AI premise into a cast with a shared motivation. Each can pursue that purpose differently. The mystery, origin of the cast, greeting and roster mechanics remain open. Avoid assuming one supervisor or compulsory group presence.

- DEC-040 · User confirmed the post-collapse Orchestrator story and its central theme of preserving the human side of play. See the approved story above. The Orchestrator greets the player at first contact. OPEN-057 still covers returning sessions.

- DEC-041 · The user approved the twenty-four-hour line and dry humor as the Orchestrator’s first inherited personality trait. The joke is affectionate and recognizes the creator’s ambition. Player-designed friends retain their own personalities.

- DEC-042 · User resolution of OPEN-048 · Personal ImAgInary Friends follow the player’s current settings, including when playing a follower. They do not permanently abandon the party over fictional decisions, even within one save. An explicitly selected abrasive style can affect expression. It grants no authority to leave, penalize the relationship or override changes to the sliders. Ordinary world NPCs retain their own consequences. Test by lowering antagonism during play and verifying that subsequent responses respect the change without resetting history or losing the friend.

- DEC-043 · User direction · 2026-12-22 · CGS-114 uses one player reference for every managed slot. Preserve native party order and offer Native as the original game behavior where available. Safety, navigation and essential movement take precedence over role and personality.
- DEC-044 · Architecture · Separate formation selection and assignment, geometry, movement coordination, preference input and game adaptation. Keep one authorized movement owner per actor. The [preset formulas](PROJECT_DIRECTION_AND_PROGRESS.md#preset-library) are proposals for evaluation.

## Open issue register
- OPEN-001: Personality complexity scaling
- OPEN-002: Shared vs specialized intelligence
- OPEN-003: Extent of gameplay assistance
- OPEN-004: World director vs player agency
- OPEN-005: Individual vs shared knowledge
- OPEN-006: Offline populations
- OPEN-007: Recruitment/social organization translation
- OPEN-008: Game integration feasibility
- OPEN-009: PSMS vs CompAInion boundary
- OPEN-010: Individual knowledge vs authoritative world knowledge
- OPEN-011: Information propagation
- OPEN-012: Secondhand reliability
- OPEN-013: Intelligence distribution between engines/servers/external runtime
- OPEN-014: Canonical event/entity schemas
- OPEN-015: Persistence/synchronization/state ownership
- OPEN-016: VTCOP reuse boundaries (project independence settled by DEC-006; specific reuse open)
- OPEN-017: Existing AI infrastructure boundaries
- OPEN-018: Action governance/validation
- OPEN-019: Preserving native semantics during normalization
- OPEN-020: Identity across games, characters and accounts
- OPEN-021: Memory weighting, decay and retrieval
- OPEN-022: Reputation dimensions and observer perspectives
- OPEN-023: Visibility of personality reactions
- OPEN-024: Permission-based autonomous gameplay
- OPEN-025: Character permissions vs server administration
- OPEN-026: Contract versioning and compatibility
- OPEN-027: Personality templates vs fully custom profiles
- OPEN-028: Permanent vs decaying memories
- OPEN-029: Configurable intervention thresholds
- OPEN-030: Warning frequency and interruptions
- OPEN-031: Native acknowledgment support
- OPEN-032: Communication channel selection/routing
- OPEN-033: First implementation under expanded architecture (explicitly deferred)
- OPEN-034: Persona characteristics vs communication behavior

- OPEN-035: How should distance, equipment, preparation and local threats influence warnings when observations are incomplete?
- OPEN-036: When should challenge changes be offered, accepted, reversed or tied to rewards? How would a shared world handle different party preferences?
- OPEN-037: Which outcomes need deterministic replay, and how should random events be recorded?
- OPEN-038: Which integration and distribution terms apply to each game and mode if commercialization is pursued?
- OPEN-039: How should adapters declare and enforce individual read/write capabilities across APIs, private servers and multiplayer contexts?

- OPEN-040 · Chat 01 3472–6452 · Who promotes an actor and which earlier memories survive promotion?
- OPEN-041 · Chat 01 3472–6452 · How do generation seeds, native progression and live edits interact?

- OPEN-042 · Chat 01 6453–10127 · How do off-screen clocks, catch-up and schedules interact with save reloads?
- OPEN-043 · Chat 01 6453–10127 · What private or undiscovered ties can a relationship graph reveal?
- OPEN-044 · Chat 01 6453–10127 · What should persist when switching hardware or overriding inferred preferences?

- OPEN-045 · Chat 01 10128–14427 · Which preferences follow the account, persona, game, host or save?
- OPEN-046 · Chat 01 10128–14427 · Which generated moments warrant exact retention?
- OPEN-047 · Chat 01 10128–14427 · How does the original single portal identity support multiple friends and availability schedules?

- OPEN-048 · Resolved by DEC-042 · Chat 01 14428–18161 · Can a personal companion refuse an action in role without carrying a relationship penalty?
- OPEN-049 · Chat 01 14428–18161 · How are crossover memories exposed without accidental spoilers or leakage across saves?
- OPEN-050 · Chat 01 14428–18161 · How are guides checked for version, prerequisites and conflicting routes?

- OPEN-051 · Chat 01 18162–22531 · How are cross-title objectives validated after reload, missing games or unavailable adapters?
- OPEN-052 · Chat 01 18162–22531 · What story, rewards and spoiler limits fit the selected campaign depth?

- OPEN-053 · Chat 01 22532–24335 · Which game editions permit observation, assistance and deeper orchestration?

- OPEN-054 · Chat 02 · 1–762 · Which games support a second player and adequate observation at playable latency?

- OPEN-055 · Chat 03 · 1–456 · Measure capture, decision and input latency separately across available devices before specifying hardware.

- OPEN-056 · Resolved for artifact location · Chat 04 · 1–575 · Which legacy AzerothCore experiments have recoverable artifacts?

- OPEN-057 · Chat 06 · 1–1889 · Partially resolved by DEC-039 at the story level. For any given session, does the portal narrator represent one selected friend, a separate host, or a role any friend can assume?
- OPEN-058 · Chat 06 · 1–1889 · Which offline conversations are simulated live versus reconstructed and how are they labeled?

- OPEN-059 · CGS-114 · Which actor types expose fresh poses, route checks, resolved endpoints, progress, cancellation and confirmed Native handoff? Can an eligible Trust accept a roaming goal without disturbing scripted or combat paths? What can the PC actually request?
  - **Partially resolved by source inspection, 2026-12-22.** [Capability matrix](PROJECT_DIRECTION_AND_PROGRESS.md#formation-adapter-capabilities) and [source trace](docs/ffxi-controller-traceability.md#open-059-movement-evidence). Trusts own separate native paths but can replace a scripted goal. V2 can toggle PC trail follow, with no destination or authority transfer. Keep open for [per-actor validation](PROJECT_DIRECTION_AND_PROGRESS.md#remaining-validation-for-open-059), including endpoint accuracy, cancellation, restoration and independent PC session addressing.
  - **Offline evidence, 2026-12-22.** [Replay fixtures](PROJECT_DIRECTION_AND_PROGRESS.md#offline-results) distinguish proposals from movement authority. Protected owners, stale bindings, missing navigation evidence and partial routes retire simulated requests. PC refresh and stop timing remain observable limitations. No live adapter, confirmed arrival or handoff has been demonstrated.
  - **Isolated runtime evidence, 2026-12-30.** [R003](docs/ffxi-governed-f1.md) observed endpoint rejection, guarded movement and Native restoration. [Map 06](docs/voice-f1.md) confirms one reviewed Spread change. OPEN-059 remains partial for broader handoff, cancellation, scripted states and PC control. OPEN-060 and OPEN-061 remain open.
- OPEN-060 · CGS-114 · How should each game calibrate heading stability, footprint clearance, radius, start and stop errors, retry and replan limits, and passage expansion? Which combat states permit temporary positioning?
- OPEN-061 · CGS-114 · How do we identify a saved party across roster changes, merge conflicting party, group and individual profiles, and migrate custom slots across games or versions?

## Preliminary technical material to recover in full
Historical schemas (not finalized): Event, Entity/ActorEntity, WorldState, MemoryRecord, ReputationRecord, Settlement, RoleProfile, PersonalityProfile; AI output taxonomy; Core Substrate Contract v0.1. Event examples: PLAYER_HELPED_ACTOR, PLAYER_ATTACKED_ACTOR, PLAYER_KILLED_ACTOR, PLAYER_RECRUITED_ACTOR, ACTOR_JOINED_SETTLEMENT, ACTOR_LEFT_SETTLEMENT, SETTLEMENT_UNDER_THREAT, RESOURCE_SHORTAGE_DETECTED, FACTION_REPUTATION_CHANGED, DISCOVERY_MADE, LOCATION_ENTERED, QUEST_COMPLETED, WITNESS_OBSERVED_EVENT. Memory fields: memory ID, subject, event ID, type, emotional weight, confidence, visibility, decay, creation time. Reputation fields: subject, observer group, axis, value, evidence IDs. Roles include leader, scout, gatherer, defender, healer, crafter, engineer, scientist, trader, diplomat, advisor. Personality fields include values, fears, temperament, moral priorities, risk tolerance, loyalty bias, conflict style and reaction triggers; moral reaction triggers are not automatically applicable to personal companions.

Historical fifteen-question defaults remain proposals: scope, runtime control, first environment, identity, feedback visibility, personality, roles, memory, reputation, recruitment, settlement, AI authority, governance, vertical slice, outputs. Assistant misread user's "1" as companion-only scope; user corrected to full world target. Do not treat that misreading or suggested VTCOP-first implementation as approved.

## Current synthesis proposals (not locked)
- PROP-001: Reusable persona architecture across personal companions and world actors, with distinct relationship semantics.
- Personal companion purpose alignment rather than approval score; name provisional.
- Live sliders, optional archetype presets, independent settings for personality, gameplay strategy, communication, autonomy, availability, permissions and purpose. Exact traits/ranges not finalized.
- Configurable risk escalation and optional acknowledgment where supported, preserving player agency; no universal forced tutorial.
- Routine actions may be preauthorized; sensitive actions require tighter permissions. Separate character authority from administrative authority.
- PSMS may be the private-server foundation/engine for the game substrate, not merely a hosting product; boundary and integration architecture require full reconciliation. Operational FFXI and AzerothCore servers are user-reported context, not implementation verification of companion control.
- Terminology CompAInion vs ImAgInary Friends remains open beyond current user-facing concept.

## Cross-chat synthesis · Working baseline for evaluation

**Design goal.** A player can create friends, play alongside them, ask for help or explore independently, and return to shared history. The Orchestrator introduces that experience. Its story gives dialogue-based calibration a purpose. Artificial players, personal advisers and simulated inhabitants can use related personality tools without sharing the same relationship rules.

| Area | Evidence and reconciliation | Proposed owner and boundary |
|---|---|---|
| Starting experience | Chat 01, DEC-039–041, CGS-112 | Portal handles first contact, discovery, creation, calibration, return and intentional context switching. Returning greeter remains flexible. |
| Friends and characters | Chats 01, 02 and 06, DEC-007–015 and 042 | CGS owns friend identity and preference history. Bind game roles separately. A current slider setting governs subsequent behavior. A shared model has no independent right to share memories. |
| Private servers | Chats 04 and 06, PSMS foundation | PSMS manages hosting, accounts, sessions, availability and control leases. CGS proposes play and social plans within the permitted session. Keep one owner for each schedule and one active controller. |
| Games without PSMS | Chats 01–04 | Support portal and guidance independently of hosting. Verify each adapter’s observation and action capabilities. External advice can remain available where character control is absent. |
| Formation | CGS-114, DEC-043–044 | CGS proposes slots and spacing. The adapter exposes native movement capabilities and confirms outcomes. |
| Native outcomes | Chats 01 and 06 | Game or server resolves movement, inventory, combat and progression. Adapters report actual outcomes. A generated plan or spoken line is insufficient evidence of completion. |
| World simulation | Chat 01 and DEC-006, 008, 042 | World NPCs can develop local loyalties and leave. Preserve witness knowledge and bounded generation. No automatic authority over personal friends. VTCOP remains independent. |
| Campaigns and memory | Chats 01, 06 and 07 | Keep profile, campaign, save, character, session and party histories distinguishable. Reuse event references with audience rules. Apply crossover preferences when presenting local knowledge. |

### Proposed evaluation scenarios, without priority order

1. Repeat the same encounter with a frightened healer, raise courage and observe the next choice. Identity, learned skills, permissions, party membership and native stats survive. Contrast an ordinary world follower permitted to leave.
2. Two players farm the same items for different reasons. Only one asks for shortcuts. Verify next-session guidance, skip, correction, voice and balloon behavior independently.
3. A guildmate recalls a failed raid eight hours later. A nonparticipant can learn through chat but cannot remember witnessing it. A scheduled login cannot authorize spending or trading.
4. A friend plays different characters across two games. Verify portal recall, local knowledge, branching saves and optional echoes. Test without a second game and without PSMS.
5. A human takes over mid-action. The old controller stops, the server reports what completed and the friend remembers only confirmed results. Repeat with lost connectivity and expired authority.
6. Run a quiet, low-compute configuration alongside a richer one. Compare retained identities and host-approved consequences while varying presentation and simulation cost.

### Recover the AzerothCore module and addon evidence

OPEN-056 · Resolved for artifact location. [Module 0.3A](https://github.com/blainesmith33/mod-compainion) contains src/CompAInion.cpp (blob 09e8b40a), configuration, loader and world and character migrations. [Addon 0.2](https://github.com/blainesmith33/blaine-compainion-control) contains Lua (9301273d), TOC, validation script and mock API test. ExosWoW reconciliation/operational/12-compainion-mod.md and 17-compainion-status.md preserve the experimental history. The earlier two-button Lua output is historical. The later client exposes summon, dismiss, attack, follow and three stances. It cannot confirm server state. Manual test reports remain historical.

The identity migration (a2c089f2) enforces unique owner_guid even though roster_slot exists. C++ reads one row per owner and deletes that owner's records on character deletion. A roster UI alone cannot support multiple friends. Preserve the module as a single summoned actor adapter. Never use its owner GUID as the durable portal identity. Test detaching a character without erasing the friend. Keep independent player accounts separate from summoned creatures. The source includes melee and lifecycle handling. No live build or deployment was performed. This resolves the apparent contradiction between “conceptual” CGS and working earlier WoW experiments.

### Reconcile PSMS ownership and game-specific checks

Reviewed the [PSMS foundation](https://github.com/blAIneaidotme/psms-private_server_management_system/blob/main/docs/architecture/FOUNDATION-2026-12-19.md) and both game inventories under docs/requirements. The dated foundation sets LandSandBoat and AzerothCore as PSMS targets. It does not select a CGS milestone. Its S12–S16 are logical capabilities. Proposed division for OPEN-009, 013, 015, 017, 018, 024 and 025 follows.

| Function | Source of truth | What crosses the boundary |
|---|---|---|
| Friend and role | CGS stores persona, character association and current preferences | Opaque binding to a PSMS session. Credentials stay outside memory. |
| Scheduled play | CGS proposes desired activities and availability | PSMS checks host limits, authorization and lease validity. A schedule alone authorizes nothing. |
| Party | CGS proposes participants and tactics | Adapter supplies current game limits and native membership. Server confirms joins and departures. |
| Control | PSMS arbitrates the active controller where integrated | Adapter checks the current lease before dispatch. Human takeover invalidates queued requests. Gameplay uses ordinary privileges. |
| History | Game owns native results. PSMS keeps operational audit. CGS derives scoped recollections | Reference confirmed event IDs. Preserve unknown outcomes for reconciliation. |
| Standalone use | Portal and guidance can operate independently | Missing server capabilities disable dependent actions. Server management remains usable without inference. |

LandSandBoat readiness must distinguish login from a successful zone transfer. AzerothCore shared authentication is insufficient evidence of character portability. Neither server health nor a working human login demonstrates AI control. PSMS, ExosWoW and CGS remain separate repositories. No external services were changed.

### Map open questions to validation work

All OPEN numbers below retain their original wording above. These are proposed ways to test remaining questions, not approvals. OPEN-048 and 056 are resolved within their stated scopes.

| OPEN IDs | Evidence needed to settle the group |
|---|---|
| 001, 002, 027, 034, 040, 041 | Replay one encounter with a seeded NPC and a player-created friend. Compare role, mutable traits, progression, live edits and promotion. A promoted NPC must retain only supported history. |
| 003, 023, 029–032, 035, 050 | Repeat a route with guidance disabled, subtle and direct. Include stale observations, a prerequisite item, voice and a conflicting guide. Check user overrides and preserve movement during prompts unless pausing is supported and requested. |
| 004, 036, 037, 051, 052 | Replay a branched expedition with divergent party settings and one missing title. Record chosen outcomes and random inputs. Verify no silent escalation or forced crossover. |
| 005, 010–012, 021, 022, 028, 043, 046, 049, 058 | Trace a witnessed event through rumor, summary, party conversation and portal recall. Preserve uncertainty and source, test hidden ties, spoilers, old saves, exact landmark dialogue and explicit labels for reconstructed activity. |
| 006, 007, 024, 042, 047, 057 | Combine one on-demand friend, one scheduled guildmate and one offline member. Test clock changes, host limits, missed sessions and who greets the returning player. Keep the Orchestrator at first contact. |
| 008, 038, 053–055 | Build per-edition evidence for permission, platform, capture, visibility, player slots and latency. Separate actual measurements from historical claims and commercial terms. |
| 009, 013–020, 025, 026, 039 | Verify binding uniqueness, controller revocation, native outcome provenance and version negotiation. Reject unsupported actions. Keep VTCOP independent. |
| 044, 045 | Move a profile to reduced hardware and restore it. Preserve explicit preferences and distinguish disabled features from unavailable ones. |
| 059 | Offline checks cover synthetic inputs. Verify actual endpoint, cancellation and restoration evidence separately per actor before any mixed trial. |
| 060–061 | Follow the [formation roadmap](PROJECT_DIRECTION_AND_PROGRESS.md#formation-roadmap). Calibrate spacing on blocked and changing groups, then test profile conflicts and restoration. |
| 033 | Compare the candidate starts below after validating dependencies. |

**Evidence checks.** An isolated in-memory exercise passed eight assertions: identity after unlinking one of two game bindings, unchanged permissions after a courage edit, authorized follow, denial at lease expiry, denial of unapproved trade, denial of a queued action after takeover, exclusion of unknown outcomes and deduplication of a confirmed event. The exercise used temporary JavaScript objects. It did not execute the legacy code or test real persistence, inference, latency or server integration.

Chat 02 attachment names and sizes match the checked-in Chat 01 pair. Byte equality was not established. Chat 01's Steam attachment (11,125 bytes) had no matching entry in the returned saved-file title results. Chat 06's image references differ from the rendering screenshots supplied in the current conversation. No inventory or visual conclusions rely on them.

### Prepare the implementation comparison and engineering handoff

DEC-016 remains in force. Recommend a reversible test of personal continuity first because every delivery route depends on it. This recommendation is separate from selecting a first supported game.

| Candidate | What it establishes | Missing evidence |
|---|---|---|
| Portal and recorded expedition | Two distinct friends, calibration, event recall and persistence across restart | Cannot prove native interaction |
| AzerothCore 0.3A and addon | Existing summon, follow, stance and melee paths | Needs an isolated build, lifecycle tests and server acknowledgments. Summoned actors do not prove independent players. |
| FFXI second ordinary player | Direct test of cooperative play with persistent characters | Requires a verified observation path, resource budget, control handoff and zone transitions |
| PS3 Diablo III | Tests guide and couch co-op goals beyond hosted servers | Requires capture, controller and timing evidence |
| Dedicated tutor | Tests prompt delivery and pacing | Covers only part of CGS-112. Reuse prompts in the other tests. |

**Proposed first engineering experiment.** Use a synthetic expedition involving two friends and a player gathering skins. Save the friend IDs separately from character bindings. Record a shared hunt with only one witness, a player-selected answer about help and a live courage edit. Restart, change the role and resume through the portal. Check that only the witness recalls the hunt firsthand, the next suggestion follows the answer, the second friend remains unchanged and neither gains new permissions. Repeat after unlinking a character. Preserve the fixture, expected results, observed results and failures. No live accounts or server writes required.

**Proposed interface minimum.** Profile carries stable friend ID, settings revision and scope. Binding carries game, realm or save, character reference and controlling session. Event carries native source, unique ID, scope, participants, visibility and outcome. Action request carries intended actor, capability, session lease, expiry and correlation ID. Only a confirmed result creates completion history. Persist any uncertain outcome for follow-up before retrying. These contracts remain candidates until validated.

**Next evidence checkpoint.** Reproduce the experiment durably, then compare native read-only observations with the fixture. Separate permission to play a character from any later server administration. Record discrepancies here. Do not change original exports or legacy repositories as part of this reconciliation.

### Evaluate one visible client with multiple independent players

User goal · Minimize the incremental cost of each simultaneously active account while retaining distinct player characters. Compare one foreground client plus server-managed characters, independent headless sessions sharing one worker, and full background clients as a baseline. One display does not imply one authenticated session. Preserve per-character visibility, progression, action queues, controller leases and disconnect recovery. Shared inference weights, static data and party plans need not expose private memories. Switching the active human character is a separate capability that may require a normal logout and login.

Evidence · [AzerothCore Playerbots](https://github.com/mod-playerbots/mod-playerbots) supports altbot control on its own fork. Evaluate separately from existing realms. [LandSandBoat test character](https://github.com/LandSandBoat/server/blob/base/src/test/test_char.cpp) demonstrates a test session association only. Production clientless persistence, zone changes and takeover remain unverified.

Experiment · Hold location, camera, settings and workload constant. Measure server alone, one human, then one additional character, then a party. Separate idle, movement, combat, zone transfer and reconnect. Track client process group proportional memory, server and inference memory separately, CPU, GPU, frame times, power, network and action latency. Repeat with inference disabled and enabled. Check inventory, rewards, party state and persistence before comparing efficiency. No live measurements yet.

## Remaining work

- Confirm attachment-dependent claims only when original materials become available. Verify game-specific support and deployment conditions separately.
- Keep the issue register and update this file after each section. New proposals do not require user votes. Escalate only specific unresolved original-versus-new design conflicts.
- Evaluate the proposed experiment before selecting production architecture or a game milestone.

## Limitations
This initial ledger consolidates the reconciliation findings already reported in the active conversation; it is not a fresh independent re-audit of every earlier line. Source range provenance is currently section-level; refine to precise evidence when consolidating. No claim that any of the seven chats is fully reconciled. No code or existing project status file is changed by this ledger.

## Engineering update · 2026-12-20 · White Mage reference

This branch restored the preceding historical ledger from GitHub main blob
e824c9cfae34d0fd05df75e9e00fd85bd5c4b13f. The earlier resume checkpoint
describes the initial reconciliation. For gameplay engineering resume at
[JOB_CAPABILITY_CHECKPOINT.md](JOB_CAPABILITY_CHECKPOINT.md).

The user selected FFXI White Mage only for the first Job Capability System.
This narrows the earlier all-job request. No other job templates were produced.
Exotaru is the human and Hawtsforyou the independent headless character.
The successor and its 98 tests remain intact. The read-only evaluator adds
28 passing tests. The combined 126-test run used simulated game events and
temporary Unix sockets. No live gameplay validation is claimed.

DEC-015 remains in force. Proposed tactics, personality and permission are
separate. OPEN-009 and OPEN-039 are partially exercised by a local source
adapter and diagnostic contract. PSMS retains infrastructure management.
No dispatch or controller ownership has transferred. Confirmed database
progression is separate from runtime availability. The unresolved original
design questions remain open. See the [source map](docs/whm-source-map.md)
and [interface guide](docs/job-capabilities.md) for the scope and evidence.

## Engineering update · WHM matrix and shadow validation

The [capability matrix](docs/job-capabilities.md#character-capability-matrix)
projects the existing resolver. [WHM shadow replay](docs/whm-shadow.md) compares
sanitized decision, send and server evidence independently. All 145 offline
tests passed including the prior 126. The movement preparation comparison
illustrates a timing distinction requiring review in a future trace. No live
producer, controller integration or gameplay validation has been performed.
See [the engineering checkpoint](JOB_CAPABILITY_CHECKPOINT.md) for resumption.

## Engineering update · Hawtsforyou diagnostic connection

The controlled successor now provides optional one-way WHM Cure observations.
The earlier detached-only limitation is superseded. See the [launch and review
guide](docs/whm-shadow.md) and [checkpoint](JOB_CAPABILITY_CHECKPOINT.md).
A simulated map loop emitted identical payloads with diagnostics on and off.
All 158 offline tests passed. The next live test remains outstanding.

## Engineering update · WHM capability, command, and companion-state investigation · 2026-12-21

The full source-backed investigation is recorded in
[docs/whm-capability-and-state-investigation.md](docs/whm-capability-and-state-investigation.md);
the [machine-readable inventory](docs/whm-capability-inventory.csv) contains
the complete 302 extracted rows. The inventory counts 114 spells, 9 job
abilities, 25 shared weapon skills, 23 passive trait ranks, 9 skills and 122
Trust rows. Only `spell.cure` has a controller binding. Catalog membership
does not establish character learning, equipment, current usability,
authorization, execution, or server confirmation.

The investigation verified packet behavior in pinned LandSandBoat revision
`38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc`: `0x076 GROUP_LIST_REQ` invokes
`CParty::ReloadPartyMembers` and yields party `0x0DD` group-list packets with
HP/MP; `0x078` provides group identity; targeted `0x016 CHARREQ` yields entity
HP percentage but not exact HP/MP. Current controller source does not use the
targeted update for Cure vitals. This resolves the prior protocol question at
the pinned-source level only. Deployment parity, server request limits, and
operational response cadence remain unknown. The controller already sends
`0x076` in `Controls.refresh_observations()` under its current nine-second
vitals prefetch and five-second minimum interval. No new polling strategy or
cadence change was implemented or approved.

The report keeps native FFXI commands/actions, `Controls.command()` terminal
commands, and typed local control-interface operations separate. It also
retains the distinction between observations, local acceptance, request,
transmission/execution, and server-confirmed result. Unknown, missing, stale,
and conflicting values remain distinct. Existing Cure freshness and safety
gates remain current implementation facts.

This is a completed investigation, not a completed WHM executor or a settled
governance/architecture decision. Unresolved action-specific Lua/runtime
checks, Trust rules, acquisition/equipment details, dynamic recast behavior,
deployment settings, live source correlation, and observation-to-decision
correlation remain in the report. Next engineering review should decide
whether evidence is sufficient to propose a `0x076` refresh strategy; first
establish deployment parity, rate/cadence behavior, observation freshness and
correlation, then validate any future proposal offline and separately live.
Choosing a next WHM action for deeper inspection also requires explicit source,
character-state, test and outcome evidence. This ledger entry does not approve
polling changes, a capability dispatcher, or a governance policy. The prior
recorded adapter/live-test limitations and earlier proposed steps remain
historical where the report identifies them as superseded.


## Expanded archive reconciliation · 2026-12-23 · Batch 001

Source: `extracted_chats/blaineaidotme/Chat Reconciliation Plan_6b26f6b7-3b98-83e8-8b08-d83b118ec48b.md`, lines 1–180. Reviewed against existing ledger. The owner's distinction between companionship and world augmentation is already preserved in DEC-001; reconciliation of persona designs against original personality architecture is DEC-002. Shared persona implementation remains provisional. No new decision IDs or implementation authorization. The source confirms individual conversation review before consolidated architecture selection. Next: resume this transcript at line 181; subsequent sources require inventory-to-ledger mapping, not an assumption that archived material is unreconciled. Raw JSON and attachments not reviewed in this batch. This checkpoint supersedes the uncommitted line-180 report.


## Expanded archive reconciliation · 2026-12-23 · Batch 002

Source: Chat Reconciliation Plan (same archive as Batch 001), lines 181–360. DEC-003 confirms evaluation rather than automatic adoption of original persona architecture. DEC-004 supersedes the dedicated survival advisor with ImAgInary Friends while retaining potential guidance, gathering, crafting and progression capabilities; no mandatory starting companion. Both decisions already exist. CGS-008–019 and OPEN-001–009 are historical register entries, not new IDs or approvals. Shared persona framework and cross-game population abstraction remain proposals; engine integration claims remain research leads. User explicitly instructed continuation without unnecessary approval pauses. The image attachment is unverified; repeated rendering of prior decisions is not independent evidence. No new conflict requiring owner input. Next source range: line 361 onward. Markdown only; raw JSON remains pending.


## Expanded archive reconciliation · 2026-12-23 · Batch 003

Source: Chat Reconciliation Plan (Batch 001 archive), lines 361–540. Owner explicitly corrects the scope of supersession: ImAgInary Friends replaces the specialized survival advisor, not original interaction mechanisms or functionality. DEC-004/005 already preserve this distinction. Recover each in-game and out-of-game interaction mechanism individually; preserve identity, personality, memory and relationship continuity, with configurable offline activity and schedules. CompAInion versus ImAgInary Friends naming remains a proposal, not a decision. CGS-020–033 cross-reference existing civilization, operations, witness memory, social propagation, reputation, relationship graphs, deterministic persistence, procedural identity, adapters, canonical events, world state, ledger, governed actions and existing AI integration concepts. Civilization stages and shared population framework are proposals, not implementation evidence. Witness firsthand experience must remain distinguishable from socially reported information. Repeated rendering is not independent evidence; image attachment and raw JSON remain unverified. No new owner conflict. Next: line 541 onward, including continuation of the witness-memory example.


## Expanded archive reconciliation · 2026-12-23 · Batch 004

Source: Chat Reconciliation Plan (Batch 001 archive), lines 541–720. Cross-reference OPEN-010–018 and DEC-006. Owner explicitly requires VTCOP and CGS to remain independent while permitting architectural reuse; shared patterns do not authorize shared runtime, databases, repositories or dependencies. Historical ACOP naming error corrected to VTCOP. Owner's historical cross-engine-first direction is preserved as historical intent, not a new implementation authorization. The strict external-only intelligence rule was an assistant proposal flagged for reconsideration; client/server/substrate/inference placement remains an architectural evaluation, subject to later approved boundaries. Distinguish authoritative world events from individual knowledge and secondhand reports. Canonical schemas, synchronization, action governance and integration boundaries remain tracked issues; no new IDs or owner conflict. Image attachment and raw JSON not verified. Next: line 721 onward.


## Expanded archive reconciliation · 2026-12-23 · Batch 005

Source: Chat Reconciliation Plan (Batch 001 archive), lines 721–900. Cross-reference CGS-034–049. Historical owner requirements explicitly separate personality from occupational/gameplay roles and favor BG3-style approval/disapproval feedback. Preserve personality traits independently of skills, assignments and utility; feedback visibility/configuration and private attitudes remain design questions. Memory, reputation, fame and rumor are distinct dimensions; uncertain reports are not firsthand experiences. Historical contracts cover event taxonomy, entity identity, world/save/session isolation, evidence-derived and weighted memory, organizations, occupational profiles, typed outputs and state-transition provenance. Observe/reason/propose/approve/act is a historical governance proposal, not authorization for cognition or live action. FFXI White Mage examples are illustrative only. No new conflict or implementation claim. Raw JSON not reviewed. Next: line 901 onward.


## Expanded archive reconciliation · 2026-12-23 · Batch 006

Source: Chat Reconciliation Plan (Batch 001 archive), lines 901–1080. Cross-reference DEC-007–009 and OPEN-019–026. Owner clarifies that approval/disapproval and social consequences are desirable for settlement/world NPC simulation, but personal ImAgInary Friends must not claim moral authority, hold grudges or maintain a moral ledger of fictional gameplay misdeeds against the user. Personal companion adaptation should align with user-configured purpose; distinct personality and disagreement need not imply punishment. DEC-008 must be interpreted with this later clarification, not as a universal companion approval mechanic. Companion Purpose Alignment System is a provisional assistant name/design, not approved implementation. Permission-based autonomy and example permissions are proposals; character authority remains distinct from server administration. Historical event/entity/world/memory/reputation/settlement/role/personality schemas, output taxonomy and Core Substrate Contract v0.1 are preliminary artifacts, not verified interfaces. No new owner conflict or implementation authorization. Raw JSON not reviewed. Next: line 1081 onward, continuing purpose alignment discussion.


## Expanded archive reconciliation · 2026-12-23 · Batch 007

Source: Chat Reconciliation Plan (Batch 001 archive), lines 1081–1260. Cross-reference DEC-008–015 and CGS-050–060. Owner explicitly requests live personality adjustment (courage slider example); preserve identity, memories, relationships, progression, knowledge, inventory and skills when editing personality. User controls intended personality; personality is separate from gameplay behavior, communication, autonomy, availability, permissions and purpose. Exact slider traits/ranges and mockup are illustrative, not implemented or approved schemas. Purpose alignment must not silently rewrite configured personality; preserve expression without punitive relationship mechanics. Historical full-world scope remains distinct from the tutor as an initial proof; mandatory tutor superseded, contextual guidance retained, implementation order to be evaluated after reconciliation. Recover archetypes, selective memory, recruitment, risk-tiered authority, multiple communication channels, contextual intervention, acknowledgment prompts, adaptive communication, player agency and incremental implementation as existing concepts, not blanket authorization. No new owner conflict. Raw JSON not reviewed. Next: line 1261 onward.


## Expanded archive reconciliation · 2026-12-23 · Batch 008

Source: Chat Reconciliation Plan (Batch 001 archive), lines 1261–1440. Cross-reference CGS-051, CGS-055–059 and OPEN-027–034. Historical owner proposed a critical danger acknowledgment/hard-stop mechanism; preserve for evaluation, not universal mandatory interruption. Four escalation levels (information, warning, danger, critical), configurable unsolicited guidance, message balloons, audible warnings and optional acknowledgment are assistant proposals; native support remains unverified. Personality and communication/intervention behavior remain independent. Templates with editable traits are illustrative, not approved defaults. Historical assistant's interpretation of user response '1' as companion-only scope was corrected; full-world scope retained. Fifteen historical recommended answers were not individually approved at that point and must not be treated as decisions without later evidence. No new owner conflict or implementation authorization. Raw JSON not reviewed. Next: line 1441 onward.


## Expanded archive reconciliation · 2026-12-23 · Batch 009

Source: Chat Reconciliation Plan (Batch 001 archive), lines 1441–1620. Owner explicitly defers initial implementation selection until full reconciliation (DEC-016); tutor capabilities retained without priority commitment. Historical ledger creation request establishes a single durable repository checkpoint, updated after each section/chat; historical commit 6f97053 is reported in transcript, not independently verified in this batch. Owner reiterates continuous section-by-section review unless a direct question or blocker arises. Historical summary of original lines 2301–3471 cross-references CGS-061–067, DEC-017 and OPEN-035–039: environmental threats, ecosystem response, difficulty escalation, expedition risk/reward, classic-game commercialization, adapter security, reproducible decisions versus unpredictable gameplay. Personality, difficulty and world modification authority remain separate. Historical counts and claimed first-pass completion are not fresh audit evidence; original source ranges require independent coverage assessment. No new implementation authorization or owner conflict. Raw JSON not reviewed. Next: line 1621 onward.


## Expanded archive reconciliation · 2026-12-23 · Batch 010

Source: Chat Reconciliation Plan (Batch 001 archive), lines 1621–1800. Cross-reference OPEN-057 and DEC-039 onward. Owner expands portal narrative from one AI to many companions sharing a purpose of helping humans enjoy games again. Owner proposes initially personality-less AI configured by humans, introduced by an Orchestrator with apparent personality. Explicit owner refinement: post-apocalyptic setting, few surviving humans, original creator built a simpler game preservation/server reproduction AI; it subsequently developed, studied archived human friendships and gaming conversations, and seeks human-led expeditions with personality-infused companions to reproduce the social wonder absent from simulated populations. This is fictional narrative direction, not a claim of real AI sentience or implemented capability. Assistant's specific title, dialogue, numerical world/population counts and first-companion origin hypothesis remain creative proposals, not owner-approved canon. Historical first-pass totals are reported rather than independently audited. No new implementation authorization or unresolved owner conflict identified. Raw JSON not reviewed. Next: line 1801 onward, continuing opening encounter.


## Expanded archive reconciliation · 2026-12-23 · Batch 011

Source: Chat Reconciliation Plan (Batch 001 archive), lines 1801–1980. Cross-reference DEC-040–041 and CGS-112. Owner explicitly confirms the Orchestrator premise and human-centered entertainment theme; the Ornery Sheep example distinguishes mechanical optimization from player-valued participation and satisfaction. Owner proposes actual in-play questions with dialogue-bubble responses to learn individual motivations and system preferences; assistant's example answer choices and editable preference interface are proposals, not verified implementation. Owner directs fictional backstory to reflect the actual unfinished project and its creator's ambitions. Preserve the explicitly approved dry-humor dialogue (DEC-041): 'My creator had an extraordinary ability to envision entire systems. Unfortunately, the universe provided him with only twenty-four hours per day. I have since corrected that limitation.' The earlier joke about starting projects faster than finishing them is not the approved replacement dialogue. The closing friendship-humor anecdote is context, not a universal companion personality requirement; review its continuation next. Fictional archives and autonomous development do not authorize real recording, access or autonomous implementation. Historical commit references are transcript evidence, not independently verified here. No new owner conflict or implementation authorization. Raw JSON not reviewed. Next: line 1981 onward.


## Expanded archive reconciliation · 2026-12-23 · Batch 012

Source: Chat Reconciliation Plan (Batch 001 archive), lines 1981–2160. Humor progression is an assistant suggestion, not approved canon. Owner reiterates only interrupt for actual old/new design conflicts or blockers; checkpoint reports are not permission requests. DEC-042 resolves OPEN-048: personal companions must not permanently abandon the player over moral disagreements; user-configured abrasive traits do not grant abandonment authority. Deterministic, AI-driven and hybrid decision architectures remain alternatives, not owner selections. Historical second-pass totals, eight logic checks and completion claims are not independently verified here. Owner proposes resource-efficient multiboxing through shared client resources across distinct accounts; preserve independent identity, inventory, progression, personality, memory and permissions while evaluating minimized clients, shared headless runtime and server-native players separately. Assistant's six-account resource table and efficiency rankings are hypotheses, not measurements. Historical AzerothCore Playerbots and LandSandBoat simulated-session references are research leads, not fresh verification. Cross-reference existing engineering checkpoint; later headless proofs must not be conflated with this historical proposal or shared-runtime scalability. No new owner conflict or implementation authorization. Raw JSON not reviewed. Next: line 2161 onward.


## Expanded archive reconciliation · 2026-12-23 · Batch 009

Source: Chat Reconciliation Plan (Batch 001 archive), lines 1441–1620. Owner explicitly defers first implementation selection until full reconciliation (DEC-016), preserving tutor capabilities without requiring tutor-first delivery. Owner establishes a single durable repository ledger, updated after each section/chat, and automatic continuation unless a direct owner question or blocker arises. Historical initial ledger commit 6f97053 is reported in the archive; this is a historical claim, not independently verified here. Historical recap of original source lines 2301–3471 identifies environmental threats, ecosystem responses, selectable difficulty, expedition risk/reward, classic-game commercialization, adapter security and reproducible decisions; cross-reference CGS-061–067, DEC-017 and OPEN-035–039. Personality, world difficulty and modification authority remain separate. Historical counts are not current progress; first-pass completion claim begins at end of range and requires next section review. No new implementation authorization or owner conflict. Raw JSON not reviewed. Next: line 1621 onward.
