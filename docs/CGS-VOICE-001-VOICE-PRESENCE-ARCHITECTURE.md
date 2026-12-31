# CGS-VOICE-001 — Voice, Presence & Communication Architecture

**Date:** December 22, 2026
**Repository baseline:** `integration/cgs-unified` at `e952208c51feb8f343a84324306d7076231ec066`
**Architecture baseline:** CGS-ARCH-001 v1.1
**Knowledge reference:** CGS-KNOW-001 (proposed)
**Status:** Research and proposed architecture; not implementation authorization

## December 30 implementation update

The [voice evidence record](voice-f1.md) supersedes the December 22 source inventory for local speech and transport. The prototype has two loopback Mumble peers, explicit push-to-talk, local recognition and synthesis, one Guard and a limited intent vocabulary. The standalone desktop previews formations. The opt-in F1 host requires independent confirmation and a fresh one-shot grant. One Spread outcome was verified. The owner authorized direct execution of clear formation requests. [Live implementation and verification](voice-f1.md#session-recovery) remain open. The [Communication section](command-center-governance.md) reserves independent inputs, single-response delivery, identity, privacy and frequency profiles. Persistent voice personas, multi-speaker arbitration, synchronized native party chat and broad conversational capabilities remain open.

## Executive assessment

CGS should own a companion's persistent voice persona, communication intent, conversational policy, and relationship-aware participation. A provider adapter should translate authorized speech and room-presence requests into a specific platform's transport. Speech recognition and synthesis should be shared services with per-companion profiles and isolated context, not one loaded speech model per companion. Raw audio should be transient by default; neither presence nor conversation should automatically become memory.

The December 22 checkout had no audio, speech, voice identity, voice provider adapter, or conversational turn-taking implementation. Existing companion identity/persistence, deterministic game-controller boundaries, and CGS-KNOW-001's separation of experience from knowledge inform a future design but do not implement voice.

Platform findings:

- **Ventrilo:** the current client is available for Linux and has its own speech/TTS UI, voice activation, and phantom-channel listening. A phantom is a listening presence for the same user, not another companion account. Official materials reviewed expose no public supported API/SDK for external raw audio send/receive or independent automated participants. Built-in TTS does not establish programmatic control. Ventrilo is a weak integration target unless its vendor documents and licenses the needed interface.
- **TeamSpeak 3:** the standard client plugin SDK has hooks for client control and audio processing; TS3 ClientLib can capture/play audio, use custom devices, and expose 3D positioning. The TeamSpeak 3 SDK is a separate embedded client/server technology and cannot be combined with the standard TS3 Client/Server. Commercial use needs a separate license discussion. TeamSpeak currently targets the TS3 end-of-life process for completion by December 31, 2027, making it a possible bounded experiment, not a sound long-term dependency.
- **Discord:** supported integration is through bot/application identities, not automation of ordinary user accounts. Official voice protocol documentation describes sending and receiving voice packets and requires DAVE E2EE support for voice calls from March 1, 2026. Current bot libraries must be specifically checked for DAVE and receive-path reliability. One bot can speak with distinct TTS voices but remains one visible Discord participant; multiple bot identities are technically distinct accounts and require explicit policy/product review, particularly around artificial membership and bot limits.

Recommended direction: define a provider-neutral **Voice Presence** contract, test it first with local audio and one Discord bot identity, and retain a future native CGS room service as an optional independent transport. Do not anchor CGS voice identity to any platform user ID or require a third-party platform for companion-to-human or companion-to-companion presence.

## 1. Repository reconciliation

The table records the December 22 source snapshot.

| Existing area | Verified state in inspected source/docs | Voice relevance and limit |
|---|---|---|
| Companion identity | `compainion_config/model.py` defines game-neutral `CompanionIdentity`; local SQLite persistence in `compainion_config/persistence.py` stores profile/configuration, experience and directional relationships. Schema v2 has no voice profile. | Stable companion ID is a suitable owner/reference for a future voice persona. No voice continuity or provider identity exists. |
| Cognition and governance | CGS-ARCH-001 v1.1 is the directional target. Autonomy, cognition, memory and permission systems are not established production voice systems. | Speech generation and receiving audio must be permission-gated outputs of future individual contexts; platform presence cannot substitute for companion autonomy. |
| Knowledge and provenance | CGS-KNOW-001 proposes claims, evidence, strategies and packages; current persistence stores experience records, not voice transcripts or claims. | Conversation-derived claims need explicit provenance and privacy filtering. Captured audio/transcription does not automatically become experience or memory. |
| Controller and adapters | FFXI controller and `compainion_control/` are game-specific deterministic action paths with an allowlisted protocol. No voice integration or FFXIV adapter was located in the inspected source tree. | Voice must be an independent communication adapter family, not an extension of game action dispatch. |
| Resource and runtime | No ASR/TTS model, audio service, inference scheduler or per-companion runtime budget is implemented in the inspected source. | Resource claims must be measured on the target Steam Deck; this document gives design hypotheses only. |
| PSMS and PCM | PSMS owns game environment infrastructure; PCM remains developer/project continuity. | Neither is a dependency or owner for companion voice, audio, transcripts or voice identity. |

**Conclusion:** voice identity, audio transport, ASR/TTS, conversation orchestration, and communication history are new abstractions. Reuse companion IDs and provenance concepts; do not reuse `ExperienceRecord` as an audio transcript store or FFXI controller protocol as a voice protocol.

## 2. Platform comparison

### 2.1 Ventrilo

Official Ventrilo materials currently describe a Linux-capable client, push-to-talk and speech activation, in-client “Speak” text-to-speech, and chat/event speech. Its server supports channels, permissions and phantom users. Official support describes a phantom as keeping the same user listed in a second channel; legacy phantom documentation describes listening into a second channel. This is not evidence for an independent companion identity or independent audio participant.

The Ventrilo changelog mentions `.VTSCRIPT` automation, including recording and file-upload commands in older client scripting. That is not a documented API for streaming generated audio, capturing decoded participant audio, creating participants, changing caller identity, or joining/controlling channels as CGS companions. No public official client SDK, plugin SDK, or server media API was located in the official materials reviewed. Treat community protocol implementations and reverse engineering as unsupported, potentially license-restricted, and unsuitable as the baseline.

**Feasibility:** a human can use the supported client with its own TTS. CGS could only consider a supported UI-triggered integration if Ventrilo documents an automation interface and its terms permit commercial use. No public Ventrilo integration license terms for an external CGS voice product were located. Otherwise virtual audio devices or UI automation are fragile, do not provide clean participant identities, and should not be presented as a supported adapter. The Linux client is useful for human participation but does not establish CGS integration support.

### 2.2 TeamSpeak 3

Keep the products distinct:

| TS3 component | Appropriate use | Important boundary |
|---|---|---|
| Standard TS3 Client + TS3 Server | Human voice rooms; the server routes clients. | ServerQuery is a server administration/control interface, not a raw media interface. It does not turn a query connection into a speaking/listening user. |
| ClientQuery / client plugin | Local control/monitoring of a running client via a plugin/interface; native plugins can observe client events. | Client control is not itself a complete independent companion media identity. Validate exact available operations and security on the selected client version. |
| TS3 Client Plugin SDK | Native extensions to the standard client. Plugin API documentation exposes playback/capture voice callbacks and custom capture/playback devices, including raw sample access. | Requires the installed client and native plugin lifecycle/compatibility. Audio callbacks are powerful and privacy-sensitive. They are not a standalone CGS transport by default. |
| TeamSpeak 3 SDK (ClientLib + ServerLib) | Embedded voice client/server in an application; supports audio device initialization, connection, custom audio paths, and client 3D audio positioning. | TeamSpeak states this SDK cannot be combined with the standard TeamSpeak 3 Client and Server. It is a separate integration/deployment and licensing path. |

The official TeamSpeak SDK distinguishes the embeddable SDK from the Client Plugin SDK. Current downloads list TS3 SDK 3.5.2 and Client Plugin SDK API 26. The SDK's C API and callbacks can support audio integration, but commercial terms and redistribution rights must be obtained from TeamSpeak; do not infer them from the free standard client/server license. ServerQuery can manage server resources; it does not carry arbitrary audio. 3D sound positioning is available in TS3 client-library documentation, but is a provider-specific capability and does not supply game-world acoustic semantics automatically.

TeamSpeak's SDK example says each connected user has a unique client identity. Distinct SDK client sessions can therefore represent separate participants in principle; practical concurrency, identity storage, server slots and license scope need vendor confirmation. Do not infer that one installed standard client can safely spawn an arbitrary number of independently managed users. The current TeamSpeak terms target completion of the TS3 end-of-life process by **December 31, 2027** and do not promise indefinite maintenance. A new long-lived CGS architecture must not rely on TS3-only APIs. If chosen, TS3 should be a time-bounded adapter prototype used to validate the provider-neutral boundary and migratable identity mapping.

### 2.3 Discord

Use only Discord application/bot identities for automation. Discord explicitly prohibits automation of ordinary user accounts (“self-bots”). A bot application can join voice subject to channel and bot permissions, send voice audio through Discord's voice protocol, and receive participant voice packets according to the official protocol. It needs current Opus handling and current DAVE implementation for E2EE voice. Discord's documentation says it will only support E2EE calls beginning March 1, 2026. DAVE means an adapter must implement the protocol and library compatibility; it must not assume it can inspect plaintext server-side.

The official protocol exposes speaker IDs/SSRC association, Opus-oriented voice transport and received encrypted audio packets. This is lower-level protocol capability, not a guarantee that every official/high-level bot SDK provides a stable supported transcription receive API. Current libraries vary; pin and test versions, DAVE handshake, decryption, packet-loss behavior and receive stream correctness before product claims. Third-party receive extensions are not Discord endorsement. Do not ship a receive path whose DAVE status is unknown or that silently falls back to ordinary user-account automation.

One bot identity can present one Discord member while CGS internally selects among multiple companion voice profiles. It can clearly announce the active companion by configured voice and optional speech prefix, but the platform's participant list, mute state, permissions, and moderation actions apply to the single bot. Separate bot identities could give platform-visible names/mute controls per companion but multiply invitations, permissions, tokens and membership. Obtain policy review; Discord prohibits artificial membership inflation and bot use must be transparent. Do not represent one bot as several visible Discord users.

Discord's voice protocol is transport, not a CGS voice-persona or TTS service. CGS supplies audio frames; the adapter encodes/sends them. For input, a permitted bot receives frames and an ASR service transcribes them. Discord text `/tts` features are unrelated to voice-channel audio identity and should not be treated as a companion voice API.

## 3. Target voice and presence architecture

```text
Companion identity ── references ──► Persistent Voice Persona
        │                                  │
        ├── individual cognition ─► Communication Intent
        │                                  │
        │                     Consent / policy / relevance gate
        │                                  │
        └── social context ◄── Conversation State & Turn Arbiter
                                           │
                              Voice Presence Runtime (provider-neutral)
                          ┌────────────────┴────────────────┐
                          ▼                                 ▼
                    TTS / audio render                ASR input pipeline
                          │                                 ▲
                 Provider voice adapter ─── platform audio ingress
                   Discord / TS3 / future native rooms
```

The transport adapter carries audio and platform presence. It does not own identity, memory, personality, cognition, transcription retention, or turn-selection policy. A shared voice runtime may serve many companions with strict per-companion request contexts. Provider transport identity and audible voice identity are separate fields: changing an external platform account must not change a companion's voice persona.

### 3.1 Persistent voice persona

Propose a versioned CGS-owned `VoicePersona` referenced by stable `companion_id`. A provider-neutral profile may contain:

- stable voice-persona ID and profile revision;
- intended recognizable qualities: pitch range, timbre descriptors, cadence/speaking-rate range, prosodic style, pronunciation lexicon and supported languages/accents;
- expression policy/style cues linked to personality configuration, without making voice timbre itself equal to personality;
- one or more provider render bindings: provider/model/voice ID/version, locale, required assets, license/consent provenance, availability and fallback mapping;
- portability class: descriptor portable, provider-specific, or model asset transferable only under explicit license;
- migration history and approval/source of changes.

Use semantic descriptors for intent and stable provider IDs for realizations. A provider voice may disappear or change; preserve the companion's recognizable profile and map to an approved replacement, while recording that acoustic identity may change. Store no cloned voice or human biometric template without explicit consent, legal review and provider rights. Purchasing a voice does not automatically grant training, cloning, redistribution, sublicensing, or cross-platform use. Human voice likeness consent and model/data licensing are separate from ordinary TTS usage.

Stable companion voice is a product objective, not a guarantee that different synthesis engines can produce acoustically identical output. Version changes should be tested with a pronunciation/style regression corpus and human approval where appropriate. Do not silently switch identity on provider fallback.

### 3.2 Speech output

Pipeline: `authorized utterance` → companion style/text normalization → voice selection → shared TTS renderer → audio frames → adapter encode/transport. Keep a structured utterance record with companion ID, persona revision, conversation/room, recipient scope, policy decision and generated audio expiry. Output audio is not stored by default. Avoid text/audio cross-contamination between companions; TTS request context includes only the selected companion and permitted conversation context.

Shared TTS instances can render multiple profiles sequentially or batch requests if engine supports it. Voice embeddings/assets are per-profile references or cached conditioning; model weights need not be duplicated. Cache only under license and with privacy/security controls. Queue by urgency and conversational turn; defer non-urgent lines when hardware is busy. If voice rendering fails, report capability unavailable and use an explicitly approved text fallback or remain silent; do not switch to a different companion's voice.

### 3.3 Speech input

```text
Provider audio + platform participant/event IDs
  → decrypt/transport decode (provider adapter)
  → consent and room policy gate
  → VAD / noise suppression / echo cancellation
  → per-speaker stream separation and timestamped chunks
  → ASR (shared streaming engine or provider service)
  → transcript confidence + source/speaker attribution
  → addressed-to / conversation relevance decision
  → individual companion context, only if permitted
```

Prefer provider participant IDs and explicit room roster for attribution. Use diarization only when one human microphone mixes multiple speakers; do not silently infer a real-world identity from voice biometrics. Speaker identification by voiceprint requires separate consent and policy review. Distinguish direct addressing, channel-wide discussion, companion speech, game/system audio, and uncertain audio. Maintain confidence and “unknown speaker” states.

Support push-to-talk and explicit activation first. Voice activation, background listening, and multi-speaker capture require per-room visible state and user consent. Echo cancellation should use the local playback reference so companion TTS is not transcribed as a human. During overlap, preserve separate tracks when available; otherwise mark attribution uncertain rather than merging turns as fact.

## 4. Conversational orchestration

Each companion's cognition remains independent. A shared **Conversation Arbiter** coordinates channel use without generating one merged “party personality.” It maintains room roster, platform capabilities, speaker/turn events, who was addressed, pending intents, last utterances, quiet schedule, and explicit permissions.

Proposed send gate:

1. Companion emits an internal communication intent with target/room, purpose, urgency, expiration and evidence/context references.
2. Governance and room permissions determine whether it may speak/listen here.
3. Relevance/direct-address and conversational state determine whether response is useful now.
4. Arbiter selects one candidate, allowing interruption only for owner-approved urgent cases; other responses expire, wait or become text suggestions.
5. Voice runtime renders and transmits; adapter confirms accepted/failed state.
6. The decision/outcome can be retained as operational evidence; it is not automatically an experience or memory.

Use per-companion quiet/mute/schedule controls, per-room presence, human “address this companion” controls, and a global stop switch. Mute must block generation/transmission at the CGS boundary, not only lower output locally. Background listening and explicit recording should be separate switches. Conversation context given to companion A must not expose private context for companion B or another human. Companion-to-companion messages are individually attributable and governed like communication, not a hidden collective model prompt.

Turn-taking can be deterministic initially: single speaker lease, short cooldown, channel occupancy, direct-address priority, urgent/emergency tiers, and relevance score threshold. Measure interruptions and missed responses before adding model-based social timing. Do not let every generated response queue indefinitely.

## 5. Privacy, memory, and CGS-KNOW-001

Audio has multiple data types and lifetimes:

| Data | Proposed default | Governance issue |
|---|---|---|
| Raw incoming audio | Transient ring buffer, discard after ASR/transport window. No default recording. | Consent, platform terms, local processing, incident/debug exception. |
| Raw outgoing audio | Stream and discard after send. | Voice license and provider cache terms. |
| Live transcript | Ephemeral working context, with participant/platform source and confidence. | Explicit recording/retention control; participants need visible notice where applicable. |
| User-requested transcript/export | Separately scoped export with speaker labels and timestamps. | Human-readable personal-data export and mixed-person content policy. |
| Derived experience/claim | Only created through an explicit policy/consent path; preserve observation/report/inference provenance and D03 claim-level privacy. | One conversation must not automatically become permanent memory or collective knowledge. |

The latest D03 Checkpoint 03 model remains applicable: human personal information, shared events, AI-generated observations/decisions, and collective intelligence are distinct. Human participation is not blanket ownership/veto of AI-generated experience, but protected personal information must be handled under approved policy. A voice event can support a knowledge claim only with attribution, confidence, privacy classification and evidence dependencies per CGS-KNOW-001. Summarized or paraphrased transcript content inherits source restrictions; no conversation-derived claim is automatically commercially eligible. Recording laws, consent rules, platform-specific terms and jurisdiction remain unresolved/legal-review matters.

## 6. Resource architecture

Do not load one ASR or TTS model per companion. One room/channel audio ingress should feed shared VAD/ASR, with per-speaker streams or attribution metadata. One shared TTS model process can render multiple companion voice bindings; cache provider voice assets only as permitted. For concurrent speech, use a scheduler and short bounded queues, not concurrent unbounded model sessions.

Resource controls should include:

- adaptive ASR rate/VAD gating; no inference during silence;
- one shared model per model/version, lazy load/unload and quantization after output-quality tests;
- bounded per-room buffers, bounded queue depth, cancellation on expiry/mute/disconnect;
- TTS concurrency cap and turn arbiter; do not synthesize speech that cannot be played in time;
- optional remote ASR/TTS only with explicit privacy and network policy; never silently upload audio;
- per-service p50/p95 latency, real-time factor, CPU/RAM/GPU, bandwidth, dropped frames and queue delay metrics;
- Steam Deck benchmarks for one human + 1, 2, 4 and 8 companions, with output quality and battery/power measurement. No current measurements exist in this review.

Voice identity is data/configuration, not a loaded model. Distinct timbre may have a low per-profile conditioning cost, while a large voice clone/model can be expensive; benchmark actual engines. A shared channel receives one source stream per incoming participant, regardless of how many companions listen; cognition requests and individual TTS outputs are scheduled separately.

## 7. Platform-independent adapter contract

Proposed adapter operations: `connect`, `disconnect`, `join_room`, `leave_room`, `list_rooms/participants` where supported, `receive_audio`, `send_audio`, `set_output_enabled`, `set_input_enabled`, `move_room`, `get_connection_state`, and `reconnect`. Requests use provider-neutral room/participant references and explicit expiration. Adapter events include connection lifecycle, participant changes, audio frame/chunk with source identity, speaking state, permission/error, and sent-audio completion.

Expose a capability declaration before use:

- number and type of platform-visible identities;
- outbound audio and supported encoding/rate/channel formats;
- inbound audio support and DAVE/E2EE state where relevant;
- participant-level audio attribution/diarization availability;
- room enumeration/join/move permissions;
- per-participant mute/speak controls;
- positional audio/spatialization;
- maximum participants/concurrent streams;
- offline/local transport availability;
- recording restrictions and provider terms/version.

Separate `companion_voice_persona_id` from `provider_account_id` and from a per-utterance `speaker_companion_id`. A provider that offers one bot identity may still support multiple voices but must report `visible_identity_count=1`. Do not claim per-companion platform mute/moderation when the platform only sees one bot.

The contract must express unsupported operations explicitly. It cannot turn ServerQuery into a media stream, phantom presence into another Ventrilo account, or one Discord bot into multiple Discord users. Provider-specific positional audio, whisper, priority speaker and channel permissions are optional capabilities with well-defined degraded behavior.

## 8. Native CGS voice service assessment

A native CGS room service is strategically valuable for persistent companion presence, cross-game continuity and independent identity, but it is a large communications product: signaling, room membership, media transport, encryption, permissions, moderation, NAT traversal, clients, abuse prevention, support, and operations. It should not be built now as a monolithic part of CGS cognition.

Recommended eventual shape: an optional **CGS Communication Service** with a documented room/audio contract and local deployment mode, used through the same provider adapter boundary. The CGS runtime can own persona/orchestration while the service owns transport. Start with a local in-process/single-machine proof only after voice persona and turn orchestration contracts have synthetic tests. Split into separately deployed service when multiple devices, remote rooms, or persistent presence establish the need. External platform bridges remain optional.

Native voice should support direct local operation without Discord/TS3/Ventrilo, but a future service must not make online accounts a requirement for companions to exist or maintain identity. Encryption, room retention, discovery, moderation, and cross-installation trust require separate architecture and owner review.

## 9. Synthetic future acceptance scenarios

These are proposed requirements, not implemented or executed tests.

| ID | Scenario | Acceptance invariant |
|---|---|---|
| **VOICE-AC-01** | One companion joins Discord | Supported bot identity joins only an authorized room; adapter reports actual identity/capability and connection state. |
| **VOICE-AC-02** | Multiple companions share one Discord channel | One-bot mode reports one visible platform identity; companion utterances remain attributable and are turn-arbitrated. |
| **VOICE-AC-03** | Distinct companion voices | Two companions render visibly distinct approved voice personas without mixing prompts/context. |
| **VOICE-AC-04** | Human speech recognition | Consent-gated input produces timestamped transcript with platform speaker source, confidence, and no automatic permanent memory. |
| **VOICE-AC-05** | Companion-to-companion discussion | Each speaker retains independent identity/context; conversation is attributable and respects room permissions. |
| **VOICE-AC-06** | Interruptions/turn-taking | Arbiter prevents routine overlapping speech and applies only configured urgency interruption rules. |
| **VOICE-AC-07** | Multiple simultaneous speakers | Separate participant streams remain separate; uncertain overlap is labeled unknown rather than merged. |
| **VOICE-AC-08** | Voice profile across games | Stable companion voice persona follows identity across game embodiments without FFXI-specific voice semantics. |
| **VOICE-AC-09** | Provider failure/fallback | Fallback preserves persona intent, records acoustic/provider change, and never impersonates another companion. |
| **VOICE-AC-10** | Offline speech | Approved local ASR/TTS works without network and reports unavailable features without uploading audio. |
| **VOICE-AC-11** | Channel-specific permissions | Disallowed room/input/output operations are blocked before provider call. |
| **VOICE-AC-12** | Individual mute | Muting one companion prevents its TTS/transport output and cancels queued speech. |
| **VOICE-AC-13** | Conversation privacy | Audio/transcript follows configured retention; no raw audio is stored by default. |
| **VOICE-AC-14** | Knowledge extraction | Explicitly permitted utterance-derived claim preserves speaker/source, observation/report/inference distinction, confidence and privacy dependencies. |
| **VOICE-AC-15** | Shared recognition/synthesis | Several companion profiles use shared ASR/TTS infrastructure with no identity or context leakage and measured resource bounds. |
| **VOICE-AC-16** | Network interruption/reconnect | Adapter reports disconnect/recovery; expired utterances are dropped, not played unexpectedly after reconnection. |
| **VOICE-AC-17** | Provider replacement | Same companion persona maps to a new provider binding while recording mapping/version and tested differences. |
| **VOICE-AC-18** | Discord DAVE-required room | Adapter refuses or reports unavailable when current DAVE-compatible path is absent; no insecure fallback. |
| **VOICE-AC-19** | Ventrilo phantom | Phantom is reported as same user's listening presence, never represented as another companion identity. |
| **VOICE-AC-20** | TeamSpeak 3 licensing/lifecycle | TS3 adapter/package is blocked from production distribution until license and migration plan are explicit; sunset risk is visible. |

## 10. Dependencies and recommended sequence

### Dependencies

- **Identity:** voice persona references stable companion identity; provider identity is separate.
- **Cognition/governance:** utterance intent is independently generated and permission-gated; voice adapter cannot decide personality or autonomy.
- **Knowledge/lifecycle:** transcription and audio may be evidence, but experience/claim creation, privacy, retention, correction and deletion use CGS-DATA/KNOW contracts.
- **Game adapters:** no dependency. Voice can work while no game is running.
- **PSMS:** no dependency; server status is not needed for voice rooms.
- **External platforms and AI providers:** optional adapters only. External TTS/ASR availability or account must not be required for identity persistence.

### Proposed sequence

1. Owner review of the voice-persona, privacy, participant-identity and presence contracts; clarify recording/consent and voice likeness boundaries.
2. Synthetic provider-neutral contract and conversation arbiter tests, including one platform identity for multiple companion voices.
3. Persistent local voice persona record referencing companion identity; no audio model or provider dependence.
4. Shared TTS proof with synthetic text and two voices, measuring target Steam Deck latency/memory/CPU/GPU and voice differentiation.
5. Consent-controlled local input prototype: VAD, echo suppression, streaming ASR, speaker attribution and transient audio handling.
6. One Discord bot adapter experiment using current DAVE-compatible dependencies and explicit permissions; first prove outbound speech, then evaluate receive/transcription with current DAVE and privacy behavior. Do not create accounts in this research task.
7. Investigate TS3 plugin/SDK only if an actual existing user requirement and licensed access justify a time-bounded prototype before sunset. Do not base long-term contracts on TS3-only operations.
8. Request Ventrilo vendor clarification on supported automation/audio APIs and commercial terms before any adapter work; absent a supported interface, defer.
9. Evaluate optional native CGS room service only after local voice personas, orchestration, consent and resource behavior are proven.
10. Integrate voice-derived experience/claims only after D03 and CGS-KNOW-001 governance and provenance rules are owner-reviewed and tested.

This sequence does not interrupt persistence/lifecycle or FFXI work. Voice persona contract can proceed in parallel with knowledge/lifecycle policy. Production recording, external identity provisioning, platform integration and native communication service each require separate authorization.

## 11. Unresolved owner decisions

1. Can companions speak/listen by default, and what per-room, per-human and per-companion consent/visibility controls are mandatory?
2. Are voice likenesses restricted to licensed synthetic voices, or may a creator/participant authorize a voice clone? What consent, revocation, transfer and commercialization rules apply?
3. Which parts of a voice persona must remain perceptually stable across providers, and who approves changes when exact voices are unavailable?
4. Is one platform-visible bot with multiple internal companion voices acceptable, or is distinct platform identity per companion a product requirement? Which platforms permit the latter?
5. What is the default retention for transcripts, speaker attribution, communication intent and derived claims? What explicit recording indicators/consent are required?
6. Is local-only ASR/TTS required for private conversations, or may opt-in remote services process audio? Which providers and data processing terms are acceptable?
7. What user controls govern interruptions, quiet times, schedules, direct addressing, owner priority and emergency speech?
8. What target Steam Deck latency/resource budgets, concurrency, power impact and voice quality are acceptable?
9. Should CGS fund a native voice room service, or should it remain a future optional integration after external adapters are measured?
10. Is TeamSpeak 3 integration worth a short-lived compatibility prototype before its planned sunset, and is a commercial SDK license budget available?
11. Should Ventrilo integration be deferred unless the vendor provides an official supported external media/automation interface and commercial permission?
12. Which jurisdictions/platform terms govern recording, speech processing, retention, voice likeness and human-readable transcript export?

These decisions do not change established CGS ownership boundaries: CGS owns companion voice identity and communication intent; external platforms transport presence/audio; PSMS manages game environments.

## 12. Sources and evidence limits

Official provider materials reviewed on December 22, 2026:

- Ventrilo [client download/platforms](https://www.ventrilo.com/download/), [current changelog](https://www.ventrilo.com/changelog.php), [phantom behavior](https://www.ventrilo.com/support/ventrilo-client-move-users.php), [voice activation](https://www.ventrilo.com/support/ventrilo-client-push-to-talk.php), and [feature overview](https://www.ventrilo.com/about.php). Built-in TTS is documented; no public external raw-audio SDK was located in these official materials. This is a research limitation, not proof that no private/vendor interface exists.
- TeamSpeak [SDK vs Client Plugin SDK](https://support.teamspeak.com/hc/en-us/articles/360002711618-What-is-the-difference-between-the-TeamSpeak-3-SDK-and-the-TeamSpeak-3-Plugin-SDK), [current downloads](https://www.teamspeak.com/en/downloads/), [SDK Hello World client](https://business.teamspeak.com/features/hello-world/), [official TS3 Client Plugin SDK repository](https://github.com/teamspeak/ts3client-pluginsdk), [TS3 terms and planned EOL](https://teamspeak.com/en/terms-and-conditions/). Detailed plugin API references consulted for [raw voice-buffer access](https://teamspeakdocs.github.io/PluginAPI/client_html/ar01s18.html), [custom devices](https://teamspeakdocs.github.io/PluginAPI/client_html/ar01s13s05.html), and [3D sound](https://teamspeakdocs.github.io/PluginAPI/client_html/ar01s20.html); this hosted API reference is not the same as an assurance of current commercial license or future support.
- Discord [voice connections and DAVE](https://docs.discord.com/developers/topics/voice-connections), [self-bot policy](https://support.discord.com/hc/en-us/articles/115002192352-Automated-User-Accounts-Self-Bots), and [Developer Policy](https://support-dev.discord.com/hc/en-us/articles/8563934450327-Discord-Developer-Policy). The Discord.js voice library's current DAVE/receive support was checked in its [repository README](https://github.com/discordjs/discord.js/blob/main/packages/voice/README.md); it is a community library and can change independently of Discord's protocol.

Provider documentation and terms can change. Confirm exact current licensing, SDK availability, DAVE library releases, platform policies and commercial permissions before implementation or distribution. The document does not provide legal advice and does not claim that a voice workflow has been tested.

## 13. Scope and status

During the December 22 design review, no voice subsystem, persistence fields, platform accounts, credentials, models, audio capture, platform registration, or gameplay functionality were created or tested. The platform comparison is research; the adapter, voice persona, orchestration, native service and scenarios are proposals. The README tracks the subsequent bounded prototype separately. This architecture supplements but does not replace CGS-ARCH-001 v1.1 or CGS-KNOW-001.
