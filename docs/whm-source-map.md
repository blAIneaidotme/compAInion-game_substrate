# FFXI White Mage source map

Inspection on 2026-12-20 used the local LandSandBoat checkout at
`/run/media/deck/WD5T/data_archive/project_data/psms/games/final_fantasy_xi/source/LandSandBoat`,
revision `38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc`. Paths below are relative
to that checkout. The scope is WHM, including its shared spell and weapon
skill rows. The installed server's binary, active modules and effective
settings have not been attested against the checkout.

| Evidence | Interpretation and boundaries |
|---|---|
| data/enums/job.yaml, data/experience.yaml, data/grades.yaml, data/skills.yaml, settings/default/main.lua | WHM is job 3. Levels 1–99, initial cap 50, individual cap in char_jobs.genkai. Rank maps to per-level skill cap. Neither cap nor grade proves trained skill. |
| src/map/entities/battle_entity.cpp sublevel switch, settings/default/map.lua SUBJOB_RATIO | Modes 0, 1, 2, 3 disable, halve, use two thirds or match main level, limited by trained sublevel. At level 1 a positive subjob can remain 1. Default mode 1. Effective level after sync takes priority. |
| data/spells.yaml, data/enums/spell_requirement.yaml, src/map/data/datasets/spells/dataset.cpp, src/map/spell.cpp CanUseSpell, entities/char_entity.cpp CanUseSpell under src/map | Job entry gives a level route. Character spell possession is checked separately. Addendum White checks apply to Scholar, including on shared rows, not to WHM. Trust magic has special shared rules and is reported separately. |
| scripts/items/scroll_of_cure.lua and matching scroll scripts, src/map/lua/lua_base_entity.cpp canLearnSpell | Check already known and job eligibility, then addSpell on use. A scroll defines a teaching route. Ownership, vendor stock, quests and drops remain unobserved. Protectra V and Shellra V have both scroll scripts and a merit flag. CanUseSpell lacks an explicit merit test for that flag. Do not invent a merit gate. |
| scripts/items/daybreak.lua and twilight_cloak.lua, sql/item_equipment.sql, src/map/utils/charutils.cpp equip checks | Dispelga requires Daybreak in main, Impact is granted by Twilight Cloak. Both are temporary grants. WHM mask is 1 shifted by job ID minus one. Level, slot, race, superior level, restrictions and equipment locks can still prohibit equipping. |
| data/abilities.yaml, data/enums/ability_add_type.yaml, src/map/data/datasets/abilities/dataset.cpp, src/map/utils/charutils.cpp BuildingCharAbilityTable and CheckAbilityAddtype | Level 0 is the special main-only route. Omitted target defaults to self, range, cast time and timer ID to zero. A merit modifier such as divine_seal_recast does not itself require merit unlock. Inspect add_type. |
| scripts/actions/abilities, scripts/globals/job_utils/white_mage.lua | Devotion and Martyr reject self and HP below 4 and spend floor(current HP / 4). Asylum YAML targets hostile while Lua describes party resistance. Keep unresolved. Afflatus modes replace one another. |
| data/traits.yaml, data/weapon_skills.yaml, src/map/utils/charutils.cpp BuildingCharTraitsTable and BuildingCharWeaponSkills, src/map/utils/battleutils.cpp CanUseWeaponskill | Trait ranks are passive. Weapon skill level means skill points. A zero skill requirement with unlock needs main level 75. Job, main-only, weapon, skill and unlock matter. Weapons can supply additional skills independently. |
| data/merits.yaml, data/job_points.yaml, src/map/job_points.cpp, scripts/globals/canusespell_override.lua | WHM gifts and main job override agree on Reraise IV at 100 spent JP and Full Cure at 1200. Spell possession still needs observation. Full Cure has capture-needed comments and no matching white spell script here. Gift modifier level checks differ from the gift spell loop. |
| data/status_effects.yaml, scripts/effects/weakness.lua, src/map/status_effect_container.cpp HasPreventActionEffect | Weakness reduces maximum HP/MP and adds slow. It does not automatically forbid Cure. Use current MP and actual cooldowns. Impairment and Omerta require power or mask evidence. |
| src/map/ai/states/magic_state.cpp, ability_state.cpp, weaponskill_state.cpp, src/map/ai/controllers/player_controller.cpp, src/map/utils/battleutils.cpp | Cast and recast data in seconds, range in yalms. Spell loader defaults missing MP and range to zero. Server modifiers, hitboxes, end-of-cast movement, visibility, zone, action locks, resources and script checks can change results. Weapon skills normally require 1000 TP. |
| src/map/packets/c2s/0x01a_action.h and .cpp, src/map/packets/s2c/0x028_battle2.cpp and 0x029_battle_message.cpp | Native CastMagic 3, Weaponskill 7, JobAbility 9. RaiseMenu 13 accepts an offer, distinct from casting Raise. Command labels are descriptive. The existing controller only implements Cure among WHM actions, with a 19-yalm limit, current same-zone Exotaru party target and fresh evidence. |
| settings/default/main.lua and map.lua, modules/init.txt, modules/custom, modules/era | Check MAX_LEVEL, INITIAL_LEVEL_CAP, SUBJOB_RATIO, CURE_POWER, USE_OLD_CURE_FORMULA, ABILITY_RECAST_MULTIPLIER, SPELL_RECAST_REDUCTION_CAP, content gates and overrides. Checked-in module list enables a GM home NPC script. Deployment-specific overrides remain unknown. |

## Database evidence

Compared the matching sql/ definitions with information_schema in a read-only
transaction on psms-ffxi-db. char_stats has mjob, mlvl, sjob, slvl, hp and mp.
char_jobs holds job levels, unlocked and genkai. char_spells uses character and
spell IDs. char_skills holds skillid, value and rank. char_equip references
inventory slots and containers. char_effects includes power, duration and
timestamps. char_recast contains timer ID, time and recast. char_merit stores
upgrades. char_job_points includes jobid and job_points_spent. See also
sql/char_inventory.sql and sql/char_unlocks.sql. Persistent records alone
cannot establish live availability.

A character-scoped SELECT found Hawtsforyou at WHM 1, subjob 0, sublevel 0,
WHM level 1, genkai 50, unlocked mask 126 and only spell ID 1. No positive
merit rows or matching WHM JP row were returned. Missing JP data stays unknown.
The database is not required for extraction, diagnostics or tests.

## Distribution

The upstream LICENSE contains GPL v3 and inspected source headers specify
GPL-3.0-or-later. Preserve source references and keep generated catalogs local.
Before redistribution, review the particular data, Lua and SQL notices, third
party material, attribution, corresponding source obligations and project
license compatibility. No upstream dump, generated catalog or credentials are
staged or committed.
