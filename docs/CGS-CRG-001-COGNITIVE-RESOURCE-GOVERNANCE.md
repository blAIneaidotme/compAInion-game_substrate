# CGS-CRG-001 — Commercial Architecture & Cognitive Resource Governance

**Date:** December 22, 2026
**Repository baseline:** `integration/cgs-unified` at `e952208c51feb8f343a84324306d7076231ec066`
**Architecture baseline:** CGS-ARCH-001 v1.1
**Related proposals:** CGS-KNOW-001, CGS-VOICE-001, CGS-COMMERCIAL-ECOSYSTEM-ARCHITECTURE.md
**Status:** Owner-directed commercial principles recorded; tier allocation and technical policies proposed for review; not implementation authorization

## December 30 experiment

[Engine](../compainion_cognition/runtime.py) serializes model calls within an instance, counts total and per-owner requests, checks available memory, model RSS and swap, and records reservations and measurements locally. [Map 05](local-cognition-f1.md) measured a resident encoder and generator. The [map 06 host](../tools/native_trust/voice_f1.py) creates a new engine per submission and measures the encoder there. Speech processing and preview operate separately. These limits do not provide durable cross-session budgets, full audio accounting, a central CRO, entitlements or billing. The review below describes the December 22 baseline.

## Executive assessment

The owner has reset the commercial direction around three independent mechanisms: a fixed calendar subscription period, capability entitlements for platform functions, and mandatory inference/computational resource governance. Subscription tiers must not sell intelligence quality. Free must be useful across all major customization categories, and every tier must retain a fundamental path to create, publish, list, license, sell, and earn from eligible creator products.

The proposed four-tier model (Free, Foundation, Advanced, Complete) progressively expands configuration breadth, management depth, and authoring convenience. All tiers use the same identity, persistence, personality, and cognitive architecture. Differences in inference allowance affect how much computation can be authorized, not how intelligent a companion is intended to be. When resources run out, CGS states the limitation plainly and degrades transparently; companions do not pretend to be fatigued or ill.

The technical recommendation is a centralized **Capability Entitlement Registry** plus a separate **Cognitive Resource Orchestrator (CRO)**. The registry resolves feature access from a signed/current entitlement snapshot and feature catalog; the CRO authorizes, reserves, schedules, meters and reconciles every inference or speech-processing operation. Neither is implemented in this repository. Do not scatter tier checks across companion cognition, and do not tie resource consumption to game hours or subscription expiry.

## 1. Authority, scope, and current state

### 1.1 Owner-established direction

The following are owner-established for this investigation:

1. Subscriptions sell platform functionality/configuration, not artificially differentiated intelligence.
2. Four cumulative tiers: Free, Foundation, Advanced, Complete.
3. Free provides a useful experience and starter choices across major categories.
4. Paid tiers progressively expand choice and governance depth within categories.
5. All tiers, including Free, can fundamentally participate in the creator economy and marketplace.
6. Subscription time, feature entitlements, and inference/computational allowances are separate mechanisms.
7. Activity impedance and personal schedules are optional; inference governance is mandatory.
8. Downgrade/cancellation must not delete persistent companions, their history, products, or creator financial records.

The former 7-hour, 21–35-hour and 35+-hour proposals are not approved subscription tiers and are superseded by this direction. No hours-based subscription tier is proposed here.

### 1.2 Existing implementation

The December 22 checkout had no subscriptions, account billing, tier catalog, capability entitlement registry, inference meter, inference authorization gateway, CRO, marketplace integration, or provider credential vault. `CompanionIdentity`, configuration and the SQLite persistence proof are local foundations; they are not a production account or subscription architecture. `CGS-KNOW-001` is a proposed knowledge contract and `CGS-VOICE-001` is a proposed voice architecture, not implemented resource consumers. No capability matrix below represents current functionality.

### 1.3 Terms kept distinct

- **Subscription period:** paid calendar interval and paid-through time.
- **Feature entitlement:** permission to configure/use a named platform feature.
- **Resource allowance:** amount/shape of compute that the CRO is allowed to schedule.
- **Inference operation:** remote or local model/ASR/TTS/embedding/image call that consumes governed resources.
- **Deterministic operation:** non-inference code such as a formation calculation or controller safety check. It is not model inference, though the runtime may still enforce CPU/memory/concurrency limits.
- **Creator transaction:** product sale/licensing revenue, independent of subscription billing and inference spend.

## 2. Revised commercial philosophy

All subscription levels share one companion foundation: stable identity, persistence model, personality model, knowledge/memory architecture, cognition contract, governance enforcement and game-controller safety. A higher tier may expose more trait dimensions, schedules, management tools or simultaneous configuration breadth. It may not intentionally weaken lower-tier reasoning, add errors, impair personality, or cause an artificial “smarter companion” premium.

An inference plan may authorize more requests, longer contexts, higher service concurrency, additional modalities or greater remote spend. This is a compute availability/allowance difference, not a promise of superior intelligence. Model choice remains a transparent resource-routing decision based on owner settings and availability. If a route changes model, the user should be told when that change materially affects behavior, latency, privacy or cost.

### 2.1 Universal creator economy

At every tier, customers must be able to:

- create eligible knowledge contributions, strategies, formations and companion configuration packages;
- contribute evidence/knowledge under CGS-KNOW-001 provenance and D03 governance;
- create, test, submit, publish and distribute eligible products, including extensions subject to the same platform security gates;
- list products, choose from allowed license/distribution terms, sell, and receive creator proceeds subject to ordinary seller verification, tax and payment requirements;
- access marketplace discovery, purchase and use products they are authorized to use.

Paid tools may provide advanced authoring UX, batch editing, richer diagnostics, local validation reports, collaboration/workspace management or higher convenience. They cannot be the only route to product creation, listing, security submission, sale or payout. A free user can use simpler workflows. Security review, privacy, provenance, compatibility and moderation standards are product requirements for every tier, not premium bypasses.

The same marketplace policy and transaction fee schedule should apply to equivalent products regardless of the seller's subscription tier; this is a recommendation for fairness, not an approved fee decision. Exchange revenue, subscription revenue, third-party payment charges, taxes, refunds/chargebacks and creator proceeds remain separate ledger entries.

## 3. Proposed four-tier feature matrix

This matrix is a proposed capability allocation, not a price sheet or final entitlement schedule. It uses cumulative tiers. Exact numbers of companions, voices, schedules, products, storage, concurrent tasks and resource amounts remain open. Free has at least one complete useful path through every category shown.

| Category | Free — useful starter | Foundation — broader choices | Advanced — detailed control | Complete — widest orchestration |
|---|---|---|---|---|
| Companion creation | Create and persist a companion with stable identity, purpose and a usable default embodiment. | More creation templates and profile-management convenience. | More advanced multi-companion setup and configuration workflows. | Full creation/roster orchestration and bulk lifecycle controls. |
| Personality | Starter presets plus a small set of meaningful editable traits. | Broader trait/preset selection and basic trait interactions. | Fine-grained trait ranges, context-aware behavior controls and comparison tools. | Full supported personality configuration, versioning and governance UI. Same personality engine as other tiers. |
| Motivations/interests | Starter motivations/interests and user-defined basic goals. | Larger catalog and multiple priorities. | Detailed weights, conditions and goal-management tools. | Full supported motivation/goals configuration and coordination. |
| Formations | A small useful starter selection (for example, two styles) and basic selection. | More declarative styles and simple parameters. | Role/context-specific layouts, preferences and advanced replay/analysis tools. | Full supported formation composition, group profiles and orchestration. No tier grants unverified live movement. |
| Gameplay configuration | Basic supported participation settings for implemented adapters. | Broader presets and supported settings. | Detailed profiles and reusable configuration packages. | Full configuration/version-management tools. No game adapter or capability is implied by subscription. |
| Voice | Starter voice selection and basic speaking/muting controls where a voice adapter exists. | More licensed voice choices and basic style configuration. | Pronunciation, cadence and expression controls; scheduling and room policies. | Full supported persona/provider management and group voice orchestration. Voice availability remains provider/license dependent. |
| Scheduling | Basic availability/sleep/quiet schedule; schedules optional. | Multiple schedules and recurring activity windows. | Context-aware schedules and per-activity availability. | Full supported schedule and multi-companion calendar controls. Scheduling does not alter subscription time or bypass resource limits. |
| Autonomy/governance | Basic permissions, approval/veto, mute/stop and activity limits. | More per-activity settings and permission templates. | Fine-grained policy composition, exceptions and audit views. | Full supported policy management and multi-companion governance tools. Safety authority is common to all tiers. |
| Social relationships | Basic communication/relationship persistence and simple interaction choices. | More relationship configuration and social activities. | Contextual social preferences and group orchestration tools. | Full supported relationship and social-management tools. No tier changes companion identity or intrinsic intelligence. |
| Memory governance | Persistent experience/memory foundation and basic inspect/export/delete controls as implemented under approved policy. | More retrieval/context controls. | Detailed category, context and retention controls. | Full supported memory policy, dependency and audit interfaces. Privacy rights are not tier-gated. |
| Knowledge management | Create, acquire, use, export and publish eligible basic claims/packages. | More package organization and provenance views. | Composition/conflict analysis, dependency tools and advanced authoring. | Full supported knowledge curation, collections and analytics. No purchase grants capability. |
| Progression | Persistent basic history/progression representation. | Additional views and goal tracking. | Advanced history/portfolio and milestones. | Full supported progression management. No erasure on downgrade. |
| Creator tooling | Basic usable tools/CLI/templates to author, validate, publish and distribute eligible knowledge, configuration, formation and extension products. | Usability improvements, reusable templates and quality-of-life tools. | Rich authoring, test/replay, diagnostics, collaboration and package management. | Full supported creator workspace and advanced analytics. Core creation/list/sale/payout is available at Free. |
| Extensions | Create and submit basic eligible extension packages through the common security pipeline. | More authoring templates and test convenience. | Advanced debugging, profiling, test harness and dependency reports. | Full supported developer tooling and release management. No tier skips sandbox, review or permissions. |
| Exchange/creator sales | Full basic discovery, purchase, listing, allowed licensing, selling and payout eligibility for every tier. | Same fundamental access; optional workflow convenience. | Same fundamental access; advanced catalog/portfolio tools. | Same fundamental access; no subscription gate on marketplace participation. |
| Resource management | See allowances, use and spend limits; core inference gate always active. Starter included resource pool, local inference if available. | More included allowance/concurrency and resource controls. | Higher allowance/concurrency and configurable task priority/voice options. | Highest owner-approved allowance/concurrency and detailed group scheduling. Still bounded; not unlimited intelligence. |

“Full supported” means all currently supported configuration choices for that category, not future or unimplemented capabilities. The matrix avoids locking numeric quotas until resource benchmarks, product costs and user value are known.

### 3.1 Free tier acceptance floor

Free should support a persistent companion that can be meaningfully created, customized, scheduled, governed, voiced (when the platform supports it), participate in a supported game, and retain governed history. It should include at least starter options in personality, motivations/interests, formations, voice, schedules, autonomy, relationships and knowledge. It should also have an included inference allowance and a clear exhausted-state experience. Making an entire fundamental category unavailable is not a valid free-tier design when a useful starter option can be offered.

Free must have working creator workflows, not merely read-only marketplace browsing. A free creator may publish and sell eligible products under the same product/security/privacy rules. Higher tiers can improve tooling or throughput, not reserve the right to be a creator.

## 4. Three independent commercial mechanisms

### 4.1 Subscription clock

The subscription clock is an absolute calendar interval, independent of gameplay or model usage. A “30-day” period starts at the effective activation instant and expires at that instant plus 30 elapsed days (unless an approved billing contract defines calendar-month periods instead). Time zones are for presentation; the ledger uses an unambiguous UTC instant.

Proposed lifecycle:

- Payment/authorization establishes a paid-through instant and tier entitlement.
- Inactivity consumes the calendar period normally. No game absence pauses or banks days.
- Renewal establishes the next paid period according to the billing contract; do not confuse renewal with resetting an inference pool unless that pool's separately stated period also rolls.
- Cancellation stops automatic renewal. Access continues until paid-through time under the purchased contract; it does not delete data or creator status.
- Payment failure enters an explicitly disclosed billing grace/retry state. Grace affects future paid feature entitlement only after its published period; it does not freeze the clock unless the contract explicitly says so.
- Account recovery restores the billing/entitlement ledger from authoritative records, not from client clocks.

Exact renewal timing, refunds, grace period, chargebacks, proration, taxes and account-closure retention require owner/business/legal decision. Subscription expiration does not mean inference allowance exhaustion; a customer may have remaining valid inference balance after a tier changes, depending on approved allowance rules.

### 4.2 Capability Entitlement Registry (CER)

Propose a centralized, versioned registry of feature identifiers and requirements. Components declare a feature requirement by stable ID; they do not branch on strings like `tier == Complete` throughout the code.

The CER contains:

- feature ID, version, category, description and configuration/data scope;
- tier grants as cumulative sets (Free ⊆ Foundation ⊆ Advanced ⊆ Complete);
- independent add-on/promotion grants, start/end times, issuer and scope;
- entitlement source/status, expiry and grace semantics;
- create/edit/activate/view/export permissions separately where needed;
- migration and downgrade behavior for existing configurations;
- audit reference and compatibility with local/offline operation.

The billing/Exchange/account service issues entitlement evidence. CGS's registry evaluates it locally and gates the requested feature. The registry is not the billing database and cannot grant game capability, user permission, inference budget or creator rights. Inference resource admission goes through the CRO, even when a feature entitlement allows the user to select it.

Temporary promotions are explicit time-bounded grants, not tier mutation. Feature changes are versioned. If a feature is retired, migration and export behavior must be defined; never silently delete companion data.

### 4.3 Inference and computational resource allowance

The CRO is independent from CER and subscription-clock services. Every local or remote inference operation must pass authorization and accounting, including model reasoning, ASR, TTS, embeddings, image processing and background cognition. A package purchase or premium feature entitlement does not add inference allowance unless a separately displayed resource grant explicitly does so.

Use an operation flow:

1. Request identifies account/owner, companion, purpose, modality, model/provider/version, context class, priority, requested limits and idempotency key.
2. CRO checks consent/governance, per-account and per-companion limits, tier/add-on resource grant, owner spending cap, provider/model policy, concurrency, and whether local processing is permitted.
3. CRO estimates cost/resource, atomically reserves allowance, then schedules or rejects/defer with a clear reason.
4. Provider/local runtime executes under bounded input/output/time/resource caps. Credentials are supplied through a protected provider boundary, never companion prompts or extension processes.
5. CRO records measured usage, releases unused reservation, reconciles provider invoice/response metadata and reports anomalies.
6. Failed, retried, cancelled and partial operations are idempotently reconciled; duplicate requests cannot spend twice.

No model, voice service, background task, or extension gets to call a provider outside the CRO. Owner-configured spending limits and prohibitions override subscription allowance. Companions and game adapters cannot buy credits, raise limits, or switch provider credentials themselves.

## 5. Resource accounting and allowances

### 5.1 No single “intelligence unit” in the initial design

Provider/model token counts, reasoning-token definitions, image/audio rates, cache billing and local compute are not directly comparable. One scalar “Cognitive Credit” can obscure a cost change or imply equivalent intelligence across models. Recommended initial approach: a provider-neutral **usage-event schema**, with raw provider usage and multiple normalized dimensions, plus explicit allowance policy.

For remote calls, show provider-reported usage and the estimated/actual monetary cost in the customer-selected currency where possible. Plan inclusion can be expressed as a clearly described remote inference value/allowance, with provider/model price and modality disclosure. Local compute is separately governed using device resource limits (CPU/GPU time, memory, concurrency, queue duration and optionally energy estimate) rather than charged as if it were API spend. If the owner later selects Cognitive Credits, define a transparent conversion table, version, expiry, modality weights and model-specific deltas; credits must not claim equal intelligence or hide provider price changes.

### 5.2 Canonical usage event

Each operation should record, at minimum: unique/idempotent operation ID; account and companion attribution; task/purpose category; modality; provider/model/version or local engine; start/end and state; input/output token counts or audio seconds/sample rate/image units as applicable; provider-reported reasoning/cache fields when available; local CPU/GPU/memory/concurrency measurements; estimated and settled provider cost; reservation/allowance source; retry/reconciliation links; and privacy-minimized metadata. Avoid storing prompts/audio payloads merely to account for cost. The event record must distinguish estimate from provider settlement and actual device use from customer billable amount.

Keep three monetary/accounting values explicit: **actual provider expense** (invoice/settled amount), **allowance debit** (amount deducted from the plan/add-on budget under its published rules), and **customer-billable charge** (if an overage or pass-through was explicitly authorized). They are not interchangeable. A subscription-included operation can incur provider expense and allowance debit without an extra customer charge. A local call has measured device cost but no remote provider invoice. Marketplace product charges are never inference charges.

### 5.3 Allowance buckets

Recommended separation:

- recurring subscription-included remote inference allowance with an explicit reset period;
- optional prepaid add-on balance/paid extension, separate from subscription and product purchases;
- customer BYOK provider spend, with user-owned provider billing but CGS's own authorization, local caps and usage visibility;
- local inference resource budget (device caps/priority/concurrency), not a zero-cost unbounded escape;
- voice/ASR/TTS and multimodal usage visible by modality; included or add-on rules stated clearly;
- account/group pool shared across companions with per-companion attribution and optional individual caps.

Whether unused allowance expires, rolls over, or is refundable remains unresolved. Paid add-ons must not require upgrading customization tier, and purchasing a knowledge product does not increase the allowance.

## 6. Cognitive Resource Orchestration and graceful degradation

The CRO should be provider-independent and own admission, budget reservations, scheduling, concurrency, routing policy, cancellation, usage reconciliation and customer notices. Provider adapters implement request/response and meter translation; they do not decide user authorization. Local model adapters use the same authorization entry point, with local CPU/GPU policy instead of provider billing.

Proposed resource fallback, subject to owner policy:

1. **Preferred authorized route:** configured model/service and modality within allowance.
2. **Economical route:** a lower-cost configured route when the owner has enabled substitution and the user is told if model/quality/privacy characteristics materially change. Do not silently substitute a substantially different model.
3. **Lightweight local/deterministic work:** only if authorized by local policy and within device budget; deterministic capability/controller safety remains active regardless.
4. **Defer or decline nonessential cognition:** cancel/expire stale background requests, preserve a safe basic interaction, and explain the resource state. Do not simulate sickness, tiredness, sadness or refusal as an explanation for billing exhaustion.

When exhausted, the UX should state what is unavailable, when allowances renew, what a paid extension costs if offered, whether local/BYOK alternatives are configured, and what basic functions remain. No silent debt, automatic top-up or provider call. Tier upgrades do not retroactively cause unapproved spend. Queue fairness prevents a single companion or background job from consuming the entire pool; owner priorities and emergency policy are explicit.

## 7. Shared infrastructure for multiple companions

Five companions do not require five model processes by default. A shared inference process/service can serve independent requests with separate identity, memory, prompt/context boundary, attribution and decision provenance. Sharing infrastructure is not sharing cognition or identity.

Propose account-level pool with per-companion usage attribution, optional per-companion caps, fair queueing and global concurrency limits. Group work can reserve a shared task budget while recording each companion's calls separately. A five-companion customer should not require five copies of model weights or five ASR/TTS model processes, though five independently generated responses can still consume more inference than one response. Speaker recognition or shared ASR can process one room stream and route attributed transcripts to permitted contexts. Shared TTS model weights can render distinct voice profiles; requests remain attributed to their speaker. Cache keys must include identity/context/privacy scope where needed to prevent cross-companion leakage.

Scheduling priorities: interactive human response; authorized live cooperative decision; time-sensitive voice; nonurgent reflection/learning; background maintenance. The owner can configure policy, but no task bypasses resource authorization. Model load/unload, batching, caching and quantization are implementation optimizations validated on target consumer hardware. No resource measurements are established in this review.

## 8. Upgrade, downgrade, cancellation and expiration

### 8.1 Preserve accumulated companion state

Cancellation or downgrade must preserve stable identities, personality and purpose versions, motivations, experiences/memories, relationships, progression, knowledge, formations/configurations, products, creator reputation and transaction/payout history. Subscription is not a retention or deletion mechanism. Creator marketplace participation continues at Free.

### 8.2 Feature state after downgrade

Proposed defaults:

- Existing companion and product data remains stored and exportable under applicable policy.
- Advanced configuration values are preserved exactly with provenance/version; no silent reset or destructive conversion.
- Existing active configuration continues where technically and safely possible. Editing options that require a paid entitlement become read-only; the UI clearly identifies locked fields.
- If a premium feature genuinely cannot operate without an expired hosted service, show it as unavailable and preserve settings for later reactivation. Offer a user-approved compatible fallback; do not overwrite the premium configuration.
- Safety, privacy, human governance, mute/stop, account export, and creator payout access are not removed by tier expiration.
- Resource exhaustion is handled by CRO regardless of tier; feature entitlement does not extend compute allowance.

This grandfathering recommendation must be reviewed for cloud cost and product feasibility. If a feature cannot remain active, that restriction should be explicit before purchase and must not destroy configuration. A free-tier active-roster limit, if any, must preserve dormant companions and all their state; exact limits remain open.

### 8.3 Account and payment states

Cancellation, failed renewal, disputed payment, account recovery and account closure are different states. A failed renewal may temporarily restrict paid configuration changes after disclosed grace; it must not delete companions or products. Creator seller verification or payout holds are separate from subscription state and follow marketplace policy. Account closure must not silently delete companion identity or creator financial history; disposition and retention require the existing lifecycle/D03 and legal policy decisions.

## 9. Commercial/service boundaries

| Domain | Authority |
|---|---|
| CGS companion runtime | Identity, personality, memories/knowledge, behavior and communication intent; local feature gate; CRO enforcement; deterministic game capability/permission validation. |
| Future billing/subscription service | Orders, recurring payment state, paid-through time, refunds and payment records. It issues entitlements but does not modify companions. |
| Capability Entitlement Registry | Versioned product feature catalog and local resolution of tier/add-on/promotional grants. Not a billing processor or game capability registry. |
| Cognitive Resource Orchestrator | Resource authorization, reservation, scheduling, metering, provider/local adapter dispatch, reconciliation and notices. Separate from subscriptions and feature entitlements. |
| Future CompAInion Exchange | Listings, product distribution, licenses/entitlements, transactions, creator payouts, refunds/disputes. Available to every subscription tier. |
| Provider/model services | Computation under provider-specific terms and credentials. They do not own companion identity or tier semantics. |
| PSMS | Game server/environment lifecycle only. No subscription, cognition, companion or inference authority. |
| PCM | Developer continuity only; no runtime dependency. |

Optional paid inference add-ons, provider access, voice service or storage may be sold independently from customization tier after owner approval. Service outages must not corrupt local companion state, delete data or convert marketplace creator access into a subscription feature. Online subscription status can be cached with signed/dated evidence for a bounded period; offline validity and revocation semantics need policy decisions.

## 10. Security, financial and abuse controls

- Use authoritative, signed entitlement evidence; validate issuer, audience, account, feature, version, scope, not-before/expiry and revocation state. Client UI hiding is not authorization.
- CER and CRO are separate. Premium feature entitlement cannot authorize inference spend; inference allowance cannot unlock a feature.
- Make reservations atomic under concurrency. Use idempotency keys and reconcile provider receipts to prevent duplicate charge, allowance drift and replay.
- Keep provider credentials server-side or in an OS/user-protected secret store; never place keys in prompts, companion memory, logs, marketplace products or extension processes. BYOK keys remain scoped and owner-controlled.
- Enforce owner spending caps, explicit opt-in top-ups, per-companion limits, rate/concurrency limits, input/output bounds and resource kill/timeout.
- Extensions receive no billing credentials, no authority to raise caps and no direct provider access. Game adapters cannot buy resources or bypass CRO.
- Separate subscription ledger, inference ledger, marketplace transaction ledger, creator payout ledger and refund/chargeback adjustment history. Reconcile each against its source of truth.
- Downgrade/expiry events are signed/audited; stale client snapshots fail according to disclosed policy. Preserve exports and creator records.
- Minimize retained prompt/audio data; accounting needs meter metadata, not raw content.

## 11. Synthetic future acceptance scenarios

These scenarios are proposed validation requirements, not implemented or executed tests.

| ID | Scenario | Required invariant |
|---|---|---|
| **CRG-AC-01** | Free-tier companion creation | Free creates a persistent companion with usable purpose/personality and stable identity. |
| **CRG-AC-02** | Starter customization coverage | Free offers meaningful starter choices in personality, motivations, formation, game participation, voice, schedule, memory/persistence and governance categories where capability exists. |
| **CRG-AC-03** | Progressive entitlements | Tier upgrade adds declared configuration/tool features cumulatively without changing identity or cognition architecture. |
| **CRG-AC-04** | Marketplace at every tier | Free, Foundation, Advanced and Complete can create/list/publish eligible product types, set allowed terms, sell and qualify for payout. |
| **CRG-AC-05** | Creator revenue eligibility | Equivalent seller transactions use the same entitlement path and auditable marketplace ledger regardless of subscription tier. |
| **CRG-AC-06** | Fixed subscription duration through inactivity | A paid 30-day period expires on its wall-clock end; days without gameplay do not accrue or pause. |
| **CRG-AC-07** | Subscription/inference independence | Subscription expiry and inference-allowance exhaustion produce different states and notices. |
| **CRG-AC-08** | Paid inference extension | Explicitly purchased add-on updates resource balance without changing customization tier or granting knowledge/capability. |
| **CRG-AC-09** | Upgrade | New feature grants are effective according to the entitlement version and preserve prior configurations. |
| **CRG-AC-10** | Downgrade with five companions | All five identities, history, relationships, knowledge and creator records remain; only explicitly gated edit/hosted features change state. |
| **CRG-AC-11** | Premium configuration after downgrade | Values remain unchanged; read-only/continued-active/unavailable state is disclosed; no destructive reset occurs. |
| **CRG-AC-12** | Creator product preservation | Downgrade/cancel does not delist, revoke, erase, or deny creator proceeds absent an independent marketplace/legal reason. |
| **CRG-AC-13** | Shared inference for five companions | Shared model process serves isolated contexts; request provenance and budgets remain per companion/account. |
| **CRG-AC-14** | Individual resource attribution | Shared account-pool use reconciles to the originating companion/task, including retry and partial failure. |
| **CRG-AC-15** | Inference authorization bypass attempt | Direct provider/model call outside CRO is blocked; extension/controller cannot modify budget or credentials. |
| **CRG-AC-16** | Local inference after remote allowance exhaustion | Local work runs only within local compute policy, reports route, and does not bypass owner authorization. |
| **CRG-AC-17** | Simulated fatigue disabled | Disabling simulated fatigue does not disable CRO limits; exhaustion is reported as a resource state, not role-played illness. |
| **CRG-AC-18** | Cancellation without deletion | Cancel stops renewal but preserves companions, data, marketplace access and paid-through state as contracted. |
| **CRG-AC-19** | Renewal | Renewal period and inference allowance cycle are independently recorded and reconciled. |
| **CRG-AC-20** | Payment failure | Disclosed retry/grace state is applied without deleting companions, histories, products or ledgers. |
| **CRG-AC-21** | Concurrent budget reservation | Parallel requests cannot overspend an allowance or race through a spending cap. |
| **CRG-AC-22** | Provider price/model change | Usage ledger records model/version and settlement; customer is not silently charged for a changed route. |
| **CRG-AC-23** | Voice processing under resource cap | ASR/TTS usage is metered and queued/declined under CRO without automatic audio upload or hidden top-up. |
| **CRG-AC-24** | Promotion expiry | Temporary feature grant expires without erasing configurations/products or changing the subscription clock. |
| **CRG-AC-25** | Offline entitlement/service outage | Cached/local behavior follows explicit expiry policy; local data and creator artifacts remain intact. |
| **CRG-AC-26** | Marketplace purchase vs compute | Acquiring a knowledge package does not increase inference allowance; its knowledge remains separately attributed. |

## 12. Unresolved owner decisions

1. Exact features and numeric limits per tier, including active companion/management slots, persistence/storage, voice options and simultaneous orchestration.
2. Tier prices, subscription period basis (fixed 30 elapsed days vs calendar month), renewal timing, proration, cancellation/refund, payment-failure grace, and account-closure policy.
3. Included inference allowances and reset/rollover/expiry rules, monetary values, modality allocation, and whether model classes have separate pools.
4. Whether an allowance is shown as currency-equivalent value, transparent Cognitive Credits, or both; how conversion updates and provider price changes are disclosed.
5. Local inference policy: included hardware load, user hardware budget, model download rights, GPU/power limits, and BYOK spend/credential handling.
6. How advanced configurations behave after downgrade: grandfather continued activity, read-only retention, user-selected fallback, or disabled hosted feature. Recommendation: preserve current effective behavior when safe; otherwise preserve data and ask before fallback.
7. Whether Free has active companion-count or concurrency limits and how dormant companions remain usable/exportable after downgrade.
8. Marketplace percentage, seller payout thresholds/timing, treatment of processing costs/taxes/refunds/chargebacks, and whether seller rates are tier-independent.
9. Which creator tooling may be premium while preserving a real Free path for extension authoring, security testing, publishing and sale.
10. Offline entitlement-cache duration, signed evidence format, outage policy and revocation behavior.
11. Usage privacy/accounting retention and customer export/correction rights for inference records.
12. Target Steam Deck resource budgets and acceptable p50/p95 latency, power and concurrency for local/shared inference.

The owner's tier philosophy and universal creator participation are established. These unresolved details refine implementation and commercial policy and must not be treated as approved by this research task.

## 13. Recommended implementation sequence

This is a proposal, not authorization.

1. **Owner policy decisions:** settle the decisions that affect data, billing, feature persistence, creator participation and inference authorization. Preserve the established Free/creator/inference principles.
2. **Entitlement and usage contracts:** define stable feature IDs, tier/add-on grants, operation request, allowance reservation, meter and reconciliation contracts. No payment connection.
3. **Synthetic tests:** exercise tier monotonicity, creator access all tiers, clock independence, concurrent budget reservations, direct-call bypass, downgrade retention and status reconciliation with in-memory fixtures.
4. **Local CRO proof:** add a mock provider/local executor behind one mandatory admission interface and an append-only usage ledger. No external keys or charges. Test failure/idempotency/replay.
5. **Resource benchmarks:** measure shared inference/audio workloads on target consumer hardware before selecting included amounts or model routing.
6. **Capability Entitlement Registry proof:** resolve signed fixture entitlements locally; test feature checks and preserve saved premium settings through transitions.
7. **Creator economy/Exchange contracts:** keep creator product authorization/transaction accounting separate from subscriptions and inference. Preserve universal marketplace access in synthetic tier tests.
8. **Provider integrations:** only after separate authorization, secure credentials and publish transparent resource costs/terms.
9. **Subscription/payment service:** only after business/legal decisions, ledger reconciliation, refunds, recovery, security and downgrade paths are validated.

Subscription tiering should not delay companion identity, memory, knowledge provenance or deterministic FFXI work. CRO and CER contracts can be researched in parallel, but any production model call must be routed through resource authorization before multiple inference providers or background cognition are added.

## 14. Scope and claims

Commercial tiers, payments, entitlements, platform-wide inference accounting and the CRO remain proposals. This document proposes architecture and test requirements only. README must remain an accurate implementation description and is not updated to claim these functions. No tests or resource benchmarks were run here. No implementation, billing, external account, provider credential or marketplace operation is authorized.
