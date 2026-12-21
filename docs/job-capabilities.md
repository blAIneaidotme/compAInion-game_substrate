# Job capabilities

The offline evaluator is separate from the protocol-v2 controller and PSMS.
See [source discovery](whm-source-map.md) and [checkpoint](../JOB_CAPABILITY_CHECKPOINT.md).

The game-neutral contracts live in compainion_capabilities/model.py. A
GameCatalog contains capabilities, evidence, reference tables and an upstream
revision. A JobTemplate points to them by stable, namespaced key and expresses
levels and additional gates. A versioned Bundle packages the two. Character
contains persistent observations. Runtime holds a separate momentary snapshot.
Missing facts use null. False means a known negative. Checks accumulate all
reasons, with a known blocker taking precedence over uncertainty.

Potential describes template membership. Eligible tests the job route and
level. Unlocked includes progression gates and any explicit unlock evidence.
Learned concerns possession, independently of progression. Equipped concerns
active gear requirements. An irrelevant dimension is null and does not enter
the checks. Available tests modeled gameplay requirements. Executable also
requires implemented controller support, controller-specific prerequisites
and permission. Neither constitutes server acceptance.

Tactics classifies and ranks possibilities separately. Preferences cannot
change permissions or mechanical facts. Personality remains outside these
contracts. ActionDefinition describes a native operation and optional controller
binding. Observation records correlated evidence at a distinct execution stage.
Only an observed confirmation establishes success. This package has no sender,
scheduler, authentication logic or write path into the controller.

The FFXI adapter owns extraction and resolution. Introducing another job
requires a reviewed selection and gate policy. Introducing another game requires
its own evidence, rules and action bindings. No other job template is generated.

## Inspect the reference implementation

From the repository root, use Python 3.10 or newer. The saved bundle and
CLI use the standard library. Regeneration also uses Git and the already
installed PyYAML SafeLoader. The default source is the checkout named in the
source map. No downloads, SQL execution, network access or services are
needed by these commands.

```bash
python3 -B -m compainion_capabilities.ffxi coverage --catalog generated/whm.json
python3 -B -m compainion_capabilities.ffxi job --catalog generated/whm.json --key spell.cure
python3 -B -m compainion_capabilities.ffxi job --catalog generated/whm.json --kind ability
python3 -B -m compainion_capabilities.ffxi character --catalog generated/whm.json --snapshot generated/hawtsforyou.json --key spell.cure
python3 -B -m compainion_capabilities.ffxi upcoming --catalog generated/whm.json --snapshot generated/hawtsforyou.json --kind spell
python3 -B -m compainion_capabilities.ffxi demo --catalog generated/whm.json
python3 -B -m compainion_capabilities.ffxi methods --catalog generated/whm.json --json
python3 -B -m compainion_capabilities.ffxi example
```

Omit --catalog to rebuild in memory from the default checkout. To save a new
bundle, use an unused output path. The generator refuses to overwrite files.

```bash
python3 -B -m compainion_capabilities.ffxi.extract --output generated/whm-review.json
python3 -B -m unittest tests.capabilities.test_white_mage
python3 -B -m unittest discover
```

An alternate checkout can be supplied with --source to the generator.
It must have the reviewed HEAD and matching input blobs. Git line endings for
modules/init.txt are normalized. The manifest records SHA-256 of consumed
inputs, including the policy sources. Saved bundles are local inputs. Loading
checks schema, revision, job and references, not authenticity. Use trusted
files. Generated files and local character observations are ignored by Git.
Never copy credentials or connection parameters into a snapshot.

| View | Interpretation |
|---|---|
| job | Complete template with mechanics, progression, acquisition, source pointers, flags and proposed roles. JSON includes level tables, JP gifts, merits and skill caps. |
| character | All template entries and separate resolution dimensions. With no snapshot only the reference name is supplied. |
| available, unavailable, unknown | Disjoint sets of active actions by modeled game availability. Unknown means no decisive blocker and insufficient evidence. |
| executable | Available actions also supported and permitted with controller-specific evidence. No dispatch occurs. |
| upcoming | Later WHM level gates with acquisition and additional gates. Skill points and JP thresholds remain separate. The character's current cap may require further limit breaks. |
| missing | Known unlearned spells with satisfied unlock gates and eligible abilities with negative unlock or active-list evidence. Use --kind spell to exclude shared Trusts. |
| methods, unsupported | Controller binding inventory and all remaining native action definitions respectively. |
| demo, example | Six fixed simulated Cure cases or a complete synthetic normal-case JSON input. |
| coverage | Extracted counts, missing acquisition routes and evidence conflicts. |

Use --json for structured output, --key for one entry or --kind for spell,
ability, weapon_skill, trait, skill or trust. Console question marks correspond
to JSON null. A null equipped field for Cure is irrelevant. For Dispelga it
means that active gear is unknown, which also appears in unknowns.

## Input evidence

The example view gives the exact schema envelope. All runtime and progression
facts are observations supplied by the caller. A source label should record
when and how they were sampled. These are fixed snapshots. Ages do not
advance automatically. Evaluate them only for their sample instant. No
deployment, control lease or server acceptance is inferred from a file.

* Character primary/level are active main job and effective level. Use
  secondary "none" for known absence. For WHM as subjob supply secondary_level
  with progression.subjob_ratio or supply progression.effective_sublevel.
  Only the WHM route is evaluated. Omitted job paths remain outside coverage.
* Character learned and unlocked are sparse maps keyed by capability.
  progression.learned_spell_ids, when supplied, is a **complete** observed
  list. Use sparse learned for partial knowledge. Explicit learned entries
  take precedence. progression also accepts skills (for example club),
  merits (martyr, devotion), jp_spent and whm_level for upcoming levels when
  WHM is not primary. Raw database skill encoding is not an effective skill.
* Runtime facts.abilities and facts.statuses are complete active ability IDs
  and lower-case status keys respectively. Missing lists mean unknown.
  omerta_power and impairment_power resolve conditional restrictions.
  action_ready includes the global action lock, including the player
  controller's more-than-2.5-second wait after a spell. zone_allowed is
  action-specific. content maps expansion names to enabled booleans.
  engaged, prevent_unengaged_ws, tp and target.facing affect weapon skills.
* Runtime equipment maps active slots to item IDs, zero for known empty.
  An observed weapon_skill type may describe a weapon absent from the WHM
  equipment index. The equipment index is a job-mask filter, not permission
  to equip. Runtime cooldowns maps spell keys or ability timer keys such as
  ability.27 to remaining seconds. Only observed zero proves ready.
  facts.mp_costs may supply an effective MP cost by key. Otherwise the model
  evaluates base costs. Effective server modifiers may change the outcome.
* Positions are finite XYZ arrays in yalms. Target relation is self, party,
  alliance, player, npc or enemy. Include same_zone, visible, targetable, HP,
  in_party and, where known, combined_hitboxes. Raise requires a dead player
  without a pending offer or a raisable NPC. Enemy Cure needs valid_cure_enemy.
* Controller execution additionally requires permissions by key. A known
  supported_methods list can narrow compiled support. controller_ready must
  attest current controller state including no conflicting preparation, lock,
  quit, cast hold or retry barrier, post-result observations and valid timing.
  The existing Cure binding limits the target to Exotaru, verifies index and
  party, requires 8 MP and caps range at 19. Age limits in seconds are 60 for
  roster, 10 for each set of vitals and 3 for target position. Retain the
  existing controller as sole decision-maker. No model output enables a mode.
* An aggregate report evaluates the same supplied context for every row.
  For a different target or action-specific zone eligibility, supply a new
  snapshot. Neither personality nor proposed tactical priorities grant access.

## Coverage and open questions

The pinned WHM export contains 114 spells, 9 job abilities, 25 shared weapon
skills, 23 ranks across 7 passive traits, 9 trained skills and 122 shared
Trust rows. The reference index includes 668 status IDs and 5,242 job-mask
equipment candidates. The catalog is scoped to the White Mage route.
Of 270 active rows, only Cure has a controller binding. Shared Trust rows
retain metadata and unknown summoning rules. No Trust automation is provided.

Scroll scripts and sql/item_basic.sql resolve 109 teaching items, including
Addle whose script header omits its ID. Equipment grants and JP gifts account
for four more spells. Diaga II has a data row and action script but no verified
acquisition route. Asylum targeting, Full Cure and the two merit-flagged
scrolls remain explicitly uncertain. Vendor/quest routes, Trust eligibility,
weapon-specific unlock exceptions, all Lua effect formulas, dynamic recast
modifiers and active server overrides are incomplete. A known prerequisite
failure can still be reported in the presence of unresolved mechanics.

The proposed healer profile labels healing, removal, resurrection, protection,
enhancement, enfeebling, offense, travel and resource support. The Cure advice
uses the normal recommendation threshold below 75% and a priority boost at
40% HP or less for a party ally, matching the current `white_mage.advice()`
implementation. This advice ranking is not an automatic emergency-healing
policy and does not itself execute Cure. The controller's separately approved
emergency-Cure trigger is 40% HP or less, inclusive, subject to its own MP,
target, freshness, range and controller-state gates. The older 30% wording was
stale. Other roles are annotated without claiming a situational decision.
Weakness itself does not block Cure. In the demo, simulated MP of 6 prevents
it. An additional regression case verifies that 8 MP and a ready timer permit
Cure under Weakness.

## Character capability matrix

Run the matrix against the [snapshot format](#input-evidence) above. Each
invocation evaluates a single observation instant. Supply a new snapshot to
see changes. An omitted runtime leaves facts unknown.

```bash
python3 -B -m compainion_capabilities.ffxi matrix --catalog generated/whm.json --snapshot generated/hawtsforyou.json --key spell.cure
python3 -B -m compainion_capabilities.ffxi matrix --catalog generated/whm.json --snapshot generated/hawtsforyou.json --kind spell --json
```

Omit the key and kind to inspect all 302 template entries. The table is
followed by per-row evidence and reasons. Game shows modeled availability,
Controller shows binding support and Exec includes controller constraints.
A question mark denotes an unknown observation. A dash means a check did
not apply. Passive rows describe progression and cannot be dispatched.

Each JSON row includes the original resolution, requirement, acquisition,
action, equipment, resource costs and observed balances, status rules, target
details, timing and freshness. Category is a proposed classification. The
resolver optionally records each group of checks with ready, blockers and
unknowns. A passing group only satisfies that part of the decision. For example,
a valid target may still be too far away. Costs use observed overrides when
provided. Timing fields give base seconds and observed timer remainder. Age
limits apply only where the controller has a corresponding requirement.
A missing check or null age limit conveys no evidence of freshness. A position
age of 3 seconds passes the Cure limit. Older observations block execution
even if the mechanical snapshot otherwise permits Cure.

See [WHM shadow validation](whm-shadow.md) for detached replay and capture.
