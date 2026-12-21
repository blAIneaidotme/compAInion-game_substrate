# Trust behavior catalog · checkpoint 02

[Research findings and limits](ffxi-trust-checkpoint-02.md) · [Original checkpoint](ffxi-trust-reverse-engineering.md)

LandSandBoat `38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc`. All 122 scripts under `scripts/actions/spells/trust/` were checked against their spell, pool, resistance and list records. Each heading is the exact filename stem. Script line numbers below start at 1. Follow the index to the source analysis for each Trust.

## Reading the entries

* **Shared** means the Lua script leaves combat to the common controller. All entries implement the five callbacks named below with the `on` prefix. They call the shared cast check and spawn helper. Unless qualified, spawn, despawn and death provide messages. Additional exclusions apply during the cast check. Teamwork partners select dialogue only. A separate listener or rule is required for mechanical cooperation.
* **Rules** counts uncommented registration sites in source order, including conditional alternatives. Each row gives the line, spawn guard, trigger candidate, predicate, requested action and rule retry in seconds. Defaults are zero. Mix I is the random interval chosen at spawn. LT means strictly below, GTE means at least. HPP/MPP are percentages. MA requests magic, JA an ability, MS a mob skill, WS a weapon skill, RATTACK a shot. SPECIFIC names one ID and HIGHEST on MA names a family. See the findings for redirection, registration failures and unsupported reactions. A row is evidence of a request only.
* **Data** cites `data/spells.yaml`, `sql/mob_pools.sql` and `sql/mob_resistances.sql`, respectively. **Spell list** cites `data/mob_spell_lists.yaml`. Level suffixes show minimum level, omitted at zero, and any explicit maximum. The lists appear in loader order. **TP list** cites `data/mob_skill_lists.yaml` with IDs resolved in `data/mob_skills.yaml`. The index counts raw list entries before C++ filtering and duplicate insertion. A missing active list includes commented placeholders. A spell list alone supplies no cast intent.
* **NPC adjustments** abbreviate modifier calls and identify extra `sql/mob_pool_mods.sql` rows by line, modifier ID and signed value. Shield mastery follows 0/10/20/30/40 at levels 1/25/50/75/96 when the script computes shieldMasteryPower. Growth refers to `scripts/globals/trust.lua` 420–428. Listener ranges include message-only hooks. Behavioral effects beyond messaging are called out in the summaries. TODO lines are source annotations, never inferred behavior.

## Index

| Script | Pool jobs | Combat | Rules | Movement | Auto | TP entries | Listeners |
|---|---|---|---:|---|---|---:|---:|
| [aaev](#aaev) | PLD/WHM | rules | 15 | MELEE | default | 4 | 2 |
| [aagk](#aagk) | SAM/DRG | shared | 0 | MELEE | default | 5 | 0 |
| [aahm](#aahm) | WAR/NIN | rules | 9 | MELEE | default | 3 | 2 |
| [aamr](#aamr) | BST/THF | shared | 0 | MELEE | default | 4 | 0 |
| [aatt](#aatt) | BLM/DRK | shared | 0 | MELEE | default | 2 | 0 |
| [abenzio](#abenzio) | MNK | shared | 0 | MELEE | default | 0 | 0 |
| [abquhbah](#abquhbah) | WAR | rules | 3 | MELEE | default | 3 | 0 |
| [adelheid](#adelheid) | SCH/BLM | rules | 11 | MELEE | default | 4 | 1 |
| [ajido_marujido](#ajido_marujido) | BLM/RDM | rules | 4 | NO_MOVE | default | 0 | 0 |
| [aldo](#aldo) | THF | shared | 0 | MELEE | default | 0 | 0 |
| [aldo_uc](#aldo_uc) | THF | shared | 0 | MELEE | default | 0 | 0 |
| [amchuchu](#amchuchu) | RUN/WAR | rules | 21 | MELEE | default | 3 | 1 |
| [apururu_uc](#apururu_uc) | WHM/RDM | rules | 19 | MID_RANGE | off | 0 | 0 |
| [arciela](#arciela) | RDM | shared | 0 | MELEE | default | 0 | 0 |
| [arciela_ii](#arciela_ii) | RDM | shared | 0 | MELEE | default | 0 | 0 |
| [areuhat](#areuhat) | WAR/PLD | rules | 3 | MELEE | default | 5 | 1 |
| [august](#august) | PLD/WAR | rules | 10 | MELEE | default | 6 | 2 |
| [ayame](#ayame) | SAM | rules | 3 | MELEE | default | 8 | 0 |
| [ayame_uc](#ayame_uc) | SAM | shared | 0 | MELEE | default | 0 | 0 |
| [babban](#babban) | MNK | shared | 0 | MELEE | default | 0 | 0 |
| [balamor](#balamor) | DRK | shared | 0 | MELEE | default | 0 | 0 |
| [brygid](#brygid) | GEO | rules | 1 | NON_COMBAT | off | 0 | 0 |
| [chacharoon](#chacharoon) | THF | shared | 0 | MELEE | default | 0 | 0 |
| [cherukiki](#cherukiki) | WHM | rules | 13 | MID_RANGE | off | 0 | 0 |
| [cid](#cid) | WAR | shared | 0 | MELEE | default | 0 | 0 |
| [cornelia](#cornelia) | GEO/BRD | rules | 1 | NON_COMBAT | off | 0 | 0 |
| [curilla](#curilla) | PLD | rules | 3 | MELEE | default | 4 | 2 |
| [darrcuiln](#darrcuiln) | WAR | shared | 0 | MELEE | default | 0 | 0 |
| [domina_shantotto](#domina_shantotto) | BLM/DRK | shared | 0 | MELEE | default | 0 | 0 |
| [elivira](#elivira) | RNG/WAR | shared | 0 | MELEE | default | 0 | 0 |
| [excenmille](#excenmille) | PLD | rules | 3 | MELEE | default | 3 | 0 |
| [excenmille_s](#excenmille_s) | WAR | shared | 0 | MELEE | default | 0 | 0 |
| [fablinix](#fablinix) | THF/RDM | rules | 10 | MELEE | default | 2 | 0 |
| [ferreous_coffin](#ferreous_coffin) | WHM/WAR | rules | 15 | MELEE | default | 1 | 1 |
| [flaviria_uc](#flaviria_uc) | DRG/WAR | shared | 0 | MELEE | default | 0 | 0 |
| [gadalar](#gadalar) | BLM | shared | 0 | MELEE | default | 0 | 0 |
| [gessho](#gessho) | NIN/WAR | rules | 5 | MELEE | default | 5 | 1 |
| [gilgamesh](#gilgamesh) | SAM | shared | 0 | MELEE | default | 0 | 0 |
| [halver](#halver) | PLD/WAR | shared | 0 | MELEE | default | 0 | 0 |
| [ingrid](#ingrid) | WHM | shared | 0 | MELEE | default | 0 | 0 |
| [ingrid_ii](#ingrid_ii) | WHM | shared | 0 | MELEE | default | 0 | 0 |
| [invincible_shield_uc](#invincible_shield_uc) | WAR/MNK | shared | 0 | MELEE | default | 0 | 0 |
| [iroha](#iroha) | SAM/BLM | shared | 0 | MELEE | default | 0 | 0 |
| [iroha_ii](#iroha_ii) | SAM/WHM | shared | 0 | MELEE | default | 0 | 0 |
| [iron_eater](#iron_eater) | WAR | rules | 1 | MELEE | default | 3 | 0 |
| [jakoh_uc](#jakoh_uc) | THF/WAR | shared | 0 | MELEE | default | 0 | 0 |
| [joachim](#joachim) | BRD/WHM | rules | 11 | MID_RANGE | off | 0 | 0 |
| [karaha_baruha](#karaha_baruha) | WHM/SMN | rules | 12 | MELEE | default | 4 | 2 |
| [kayeel_payeel](#kayeel_payeel) | BLM/SMN | shared | 0 | MELEE | default | 0 | 0 |
| [king_of_hearts](#king_of_hearts) | RDM/WHM | shared | 0 | MELEE | default | 0 | 0 |
| [klara](#klara) | WAR | shared | 0 | MELEE | default | 0 | 0 |
| [koru_moru](#koru_moru) | RDM | rules | 13 | NO_MOVE | off | 0 | 0 |
| [kukki_chebukki](#kukki_chebukki) | BLM | shared | 0 | MELEE | default | 0 | 0 |
| [kupipi](#kupipi) | WHM | rules | 18 | NO_MOVE | default | 2 | 0 |
| [kupofried](#kupofried) | GEO | rules | 1 | NON_COMBAT | off | 0 | 0 |
| [kuyin_hathdenna](#kuyin_hathdenna) | GEO | rules | 1 | NON_COMBAT | off | 0 | 0 |
| [lehko_habhoka](#lehko_habhoka) | THF/BLM | rules | 3 | MELEE | default | 4 | 1 |
| [leonoyne](#leonoyne) | BLM/DRK | shared | 0 | MELEE | default | 0 | 0 |
| [lhe_lhangavo](#lhe_lhangavo) | MNK/WAR | shared | 0 | MELEE | default | 0 | 0 |
| [lhu_mhakaracca](#lhu_mhakaracca) | BST/WAR | shared | 0 | MELEE | default | 0 | 0 |
| [lilisette](#lilisette) | DNC | shared | 0 | MELEE | default | 0 | 0 |
| [lilisette_ii](#lilisette_ii) | DNC | shared | 0 | MELEE | default | 0 | 0 |
| [lion](#lion) | THF/NIN | rules | 4 | MELEE | default | 4 | 0 |
| [lion_ii](#lion_ii) | THF/NIN | rules | 1 | MELEE | default | 4 | 1 |
| [luzaf](#luzaf) | COR/NIN | shared | 0 | MELEE | default | 0 | 0 |
| [maat](#maat) | MNK | rules | 1 | MELEE | default | 6 | 1 |
| [maat_uc](#maat_uc) | MNK/WAR | rules | 3 | MELEE | default | 1 | 0 |
| [makki_chebukki](#makki_chebukki) | RNG | shared | 0 | MELEE | default | 0 | 0 |
| [margret](#margret) | RNG | shared | 0 | MELEE | default | 0 | 0 |
| [matsui_p](#matsui_p) | NIN/BLM | shared | 0 | MELEE | default | 0 | 0 |
| [maximilian](#maximilian) | THF/WAR | shared | 0 | MELEE | default | 0 | 0 |
| [mayakov](#mayakov) | DNC | shared | 0 | MELEE | default | 0 | 0 |
| [mihli_aliapoh](#mihli_aliapoh) | WHM | rules | 18 | MELEE | default | 4 | 1 |
| [mildaurion](#mildaurion) | PLD/WAR | TP policy | 0 | MELEE | default | 4 | 1 |
| [mnejing](#mnejing) | PLD | rules | 5 | MELEE | default | 3 | 1 |
| [monberaux](#monberaux) | PLD/RUN | rules | 28 | NO_MOVE | off | 0 | 3 |
| [moogle](#moogle) | GEO | rules | 1 | NON_COMBAT | off | 0 | 0 |
| [morimar](#morimar) | BST | shared | 0 | MELEE | default | 0 | 0 |
| [mumor](#mumor) | DNC/WAR | rules | 9 | MELEE | default | 1 | 1 |
| [mumor_ii](#mumor_ii) | BLM | shared | 0 | MELEE | default | 0 | 0 |
| [naja_salaheem](#naja_salaheem) | MNK/WAR | rules | 3 | MELEE | default | 4 | 1 |
| [naja_uc](#naja_uc) | THF/WAR | shared | 0 | MELEE | default | 0 | 0 |
| [najelith](#najelith) | RNG | shared | 0 | MELEE | default | 0 | 0 |
| [naji](#naji) | WAR | rules | 1 | MELEE | default | 3 | 0 |
| [nanaa_mihgo](#nanaa_mihgo) | THF | rules | 1 | MELEE | default | 3 | 0 |
| [nashmeira](#nashmeira) | PUP/WHM | shared | 0 | MELEE | default | 1 | 0 |
| [nashmeira_ii](#nashmeira_ii) | WHM/PUP | rules | 11 | MELEE | default | 1 | 1 |
| [noillurie](#noillurie) | SAM/PLD | shared | 0 | MELEE | default | 0 | 0 |
| [ovjang](#ovjang) | RDM | shared | 0 | MELEE | default | 0 | 0 |
| [pieuje_uc](#pieuje_uc) | WHM | shared | 0 | MELEE | default | 0 | 0 |
| [prishe](#prishe) | MNK/WHM | rules | 1 | MELEE | default | 3 | 0 |
| [prishe_ii](#prishe_ii) | WHM/MNK | rules | 4 | MELEE | default | 3 | 2 |
| [qultada](#qultada) | COR | rules | 3 | MELEE | default | 4 | 0 |
| [rahal](#rahal) | PLD/WAR | rules | 9 | MELEE | default | 4 | 0 |
| [rainemard](#rainemard) | RDM | rules | 10 | MELEE | default | 4 | 0 |
| [robel_akbel](#robel_akbel) | BLM/SMN | shared | 0 | MELEE | default | 0 | 0 |
| [romaa_mihgo](#romaa_mihgo) | THF/WAR | shared | 0 | MELEE | default | 0 | 0 |
| [rongelouts](#rongelouts) | WAR | shared | 0 | MELEE | default | 0 | 0 |
| [rosulatia](#rosulatia) | BLM | shared | 0 | MELEE | default | 0 | 0 |
| [rughadjeen](#rughadjeen) | PLD | rules | 9 | MELEE | default | 4 | 2 |
| [sakura](#sakura) | GEO | rules | 1 | NON_COMBAT | off | 0 | 0 |
| [selhteus](#selhteus) | PLD | shared | 0 | MELEE | default | 0 | 0 |
| [semih_lafihna](#semih_lafihna) | RNG/WAR | rules | 4 | LONG_RANGE | off | 4 | 1 |
| [shantotto](#shantotto) | BLM | rules | 2 | NO_MOVE | off | 0 | 0 |
| [shantotto_ii](#shantotto_ii) | BLM | rules | 2 | NO_MOVE | default | 4 | 2 |
| [shikaree_z](#shikaree_z) | DRG/WHM | rules | 18 | MELEE | default | 4 | 0 |
| [star_sibyl](#star_sibyl) | GEO | rules | 1 | NON_COMBAT | off | 0 | 0 |
| [sylvie_uc](#sylvie_uc) | GEO/WHM | rules | 13 | MELEE | off | 0 | 0 |
| [tenzen](#tenzen) | SAM | rules | 2 | MELEE | default | 6 | 0 |
| [tenzen_ii](#tenzen_ii) | SAM/RNG | rules | 1 | LONG_RANGE | off | 1 | 1 |
| [teodor](#teodor) | BLM/THF | shared | 0 | MELEE | default | 0 | 0 |
| [trion](#trion) | PLD/WAR | rules | 5 | MELEE | default | 4 | 1 |
| [uka_totlihn](#uka_totlihn) | DNC/WAR | rules | 11 | MELEE | default | 1 | 1 |
| [ullegore](#ullegore) | BLM | shared | 0 | MELEE | default | 0 | 0 |
| [ulmia](#ulmia) | BRD | rules | 2 | MID_RANGE | off | 0 | 0 |
| [valaineral](#valaineral) | PLD/WAR | rules | 19 | MELEE | default | 4 | 1 |
| [volker](#volker) | WAR | rules | 7 | MELEE | default | 4 | 0 |
| [ygnas](#ygnas) | WHM | shared | 0 | MELEE | default | 0 | 0 |
| [yoran_oran_uc](#yoran_oran_uc) | WHM | rules | 15 | LONG_RANGE | off | 0 | 0 |
| [zazarg](#zazarg) | MNK/WAR | shared | 0 | MELEE | default | 0 | 0 |
| [zeid](#zeid) | DRK | shared | 0 | MELEE | default | 0 | 0 |
| [zeid_ii](#zeid_ii) | DRK/WAR | rules | 6 | MELEE | default | 1 | 1 |

## aaev

**PLD/WHM** · rules · MELEE by default · no Lua auto-attack override

Shield tank with early anti-AoE response, level-gated defenses and self healing before party healing. Checks for the four other Ark Angels each combat tick and adjusts MEVA by 50.

MagicCastingCheck L14 · SpellCast L18 · MobSpawn L22 · MobDespawn L137 · MobDeath L141.

* Data · spell 993 L15303 · pool 5993 L924 · resistance 145 L119
* Spell list · 406 L2553 · 10 entries · cure@5, cure_ii@17, cure_iii@30, flash@37, cure_iv@55, holy@55, reprisal@61, phalanx@77, enlight@85, holy_ii@99
* TP list · 1108 L4162 → arrogance_incarnate_trust (3710), vorpal_blade_3711 (3711), dominion_slash_trust (3712), chant_du_cygne_3713 (3713)
* TP policy · L125 CLOSER_UNTIL_TP, RANDOM, 2000
* Listeners · COMBAT_TICK L52–89 · WEAPONSKILL_USE L127–134
* NPC adjustments · L25 setMobMod(CAN_SHIELD_BLOCK, 1) · L26 setMobMod(CAN_PARRY, 3) · L42 setMod(SHIELD_MASTERY_TP, shieldMasteryPower) · L43 setMod(SHIELDBLOCKRATE, 45) · L44 addMod(FASTCAST, 30) · L45 addMod(CURE_POTENCY, 50) · L46 addMod(ENMITY, 25) · L47 addMod(DMG, -1000) · L48 addMod(HPP, 20) · L49 addMod(ABSORB_PHYSDMG_TO_MP, 5)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 92 | lvl ≥ 15 | TARGET | CASTING_ELE_MA_AOE 0 | MS SPECIFIC SHIELD_STRIKE_TRUST | 0 |
| 96 | lvl ≥ 30 | SELF | NOT_STATUS SENTINEL | JA SPECIFIC SENTINEL | 0 |
| 100 | lvl ≥ 50 | SELF | MPP_LT 50 AND TP_GTE 1000 | JA SPECIFIC CHIVALRY | 0 |
| 104 | lvl ≥ 62 | TARGET | STATUS MANAFONT | JA SPECIFIC RAMPART | 0 |
| 105 | lvl ≥ 62 | TARGET | STATUS CHAINSPELL | JA SPECIFIC RAMPART | 0 |
| 106 | lvl ≥ 62 | TARGET | STATUS ASTRAL_FLOW | JA SPECIFIC RAMPART | 0 |
| 110 | lvl ≥ 75 | TARGET | NOT_STATUS FLASH | JA SPECIFIC DIVINE_EMBLEM | 0 |
| 114 | lvl ≥ 95 | SELF | NOT_STATUS PALISADE | JA SPECIFIC PALISADE | 0 |
| 117 | — | TARGET | NOT_STATUS FLASH | MA SPECIFIC FLASH | 0 |
| 118 | — | SELF | HPP_LT 75 | MA HIGHEST CURE | 0 |
| 119 | — | PARTY | HPP_LT 50 | MA HIGHEST CURE | 0 |
| 120 | — | SELF | NOT_STATUS ENLIGHT | MA SPECIFIC ENLIGHT | 0 |
| 121 | — | SELF | NOT_STATUS PHALANX | MA SPECIFIC PHALANX | 0 |
| 122 | — | SELF | NOT_STATUS REPRISAL | MA SPECIFIC REPRISAL | 0 |
| 123 | — | PARTY | STATUS SLEEP_I | MA SPECIFIC CURE | 0 |

## aagk

**SAM/DRG** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. At ≥1000 TP the default selector can draw from the list below.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 996 L15333 · pool 5996 L927 · resistance 146 L120
* Spell list · 0, none
* TP list · 1111 L4184 → tachi_yukikaze_3722 (3722), tachi_gekko_3723 (3723), dragonfall_3724 (3724), tachi_kasha_3725 (3725), tachi_fudo_3726 (3726)
* TP policy · default ASAP, RANDOM

## aahm

**WAR/NIN** · rules · MELEE by default · no Lua auto-attack override

Provoke precedes tank-composition tests. Uses Berserk and Innin on absence, Yonin and Warcry on presence as written. The full Ark Angel set toggles 50 MEVA.

MagicCastingCheck L14 · SpellCast L18 · MobSpawn L22 · MobDespawn L106 · MobDeath L110.

* Data · spell 992 L15293 · pool 5992 L923 · resistance 149 L121
* Spell list · 405 L2542 · 7 entries · utsusemi_ichi@12, kurayami_ichi@19, hojo_ichi@23, utsusemi_ni@37, kurayami_ni@44, hojo_ni@48, migawari_ichi@88
* TP list · 1107 L4155 → cross_reaver_3 (3706), swift_blade_3708 (3708), chant_du_cygne_3709 (3709)
* TP policy · L97 ASAP, RANDOM
* Listeners · COMBAT_TICK L38–73 · WEAPONSKILL_USE L99–103
* NPC adjustments · L25 addMobMod(CAN_PARRY, 3) · L27 addMod(UTSUSEMI_BONUS, 1) · L28 addMod(FASTCAST, 30) · L29 addMod(ENMITY, 15) · L30 addMod(DUAL_WIELD, 10) · L31 addMod(DMG, -500) · L32 addMod(HPP, 20)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 76 | lvl ≥ 10 | TARGET | ALWAYS | JA SPECIFIC PROVOKE | 0 |
| 80 | lvl ≥ 30 | SELF | NOT_PT_HAS_TANK 0 AND NOT_STATUS BERSERK | JA SPECIFIC BERSERK | 0 |
| 84 | lvl ≥ 40 | SELF | NOT_PT_HAS_TANK 0 AND NOT_STATUS INNIN | JA SPECIFIC INNIN | 0 |
| 85 | lvl ≥ 40 | SELF | PT_HAS_TANK 0 AND NOT_STATUS YONIN | JA SPECIFIC YONIN | 0 |
| 89 | lvl ≥ 70 | SELF | PT_HAS_TANK 0 AND NOT_STATUS WARCRY | JA SPECIFIC WARCRY | 0 |
| 92 | — | SELF | NOT_STATUS MIGAWARI | MA SPECIFIC MIGAWARI_ICHI | 0 |
| 93 | — | SELF | NOT_STATUS COPY_IMAGE | MA HIGHEST UTSUSEMI | 0 |
| 94 | — | TARGET | NOT_HAS_TOP_ENMITY 0 | MA HIGHEST HOJO | 30 |
| 95 | — | TARGET | NOT_HAS_TOP_ENMITY 0 | MA HIGHEST KURAYAMI | 30 |

## aamr

**BST/THF** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. At ≥1000 TP the default selector can draw from the list below.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 994 L15313 · pool 5994 L925 · resistance 151 L122
* Spell list · 0, none
* TP list · 1109 L4170 → rampage_3715 (3715), calamity_3716 (3716), havoc_spiral_3717 (3717), cloudsplitter_3718 (3718)
* TP policy · default ASAP, RANDOM

## aatt

**BLM/DRK** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. At ≥1000 TP the default selector can draw from the list below.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 995 L15323 · pool 5995 L926 · resistance 153 L123
* Spell list · 408 L2567 · 39 entries · no script spell requests · stone, poison@3–41, water@5, aero@9, bio@10–34, fire@13, blizzard@17, aspir@20, aspir_ii@20, thunder@21, stone_ii@26, water_ii@30, sleepga@31–55, aero_ii@34, bio_ii@35, fire_ii@38, blizzard_ii@42, poison_ii@42, stun@45, thunder_ii@46, stone_iii@51, water_iii@55, sleepga_ii@56, aero_iii@59, fire_iii@62, blizzard_iii@64, thunder_iii@66, stone_iv@68, water_iv@70, aero_iv@72–82, fire_iv@73, blizzard_iv@74, thunder_iv@75, stone_v@77, water_v@80, aero_v@83, fire_v@86, blizzard_v@89, thunder_v@92
* TP list · 1110 L4178 → amon_drive_3720 (3720), guillotine_3721 (3721)
* TP policy · default ASAP, RANDOM

## abenzio

**MNK** · shared · MELEE by default · no Lua auto-attack override

Only emits lifecycle messages when the master wears both Mandragora pieces, including +1 alternatives (L15–39). Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L21 · MobDespawn L28 · MobDeath L35.

* Data · spell 959 L14963 · pool 5959 L890 · resistance 136 L115
* Spell list · 0, none
* TP list · 1074, no active list
* TP policy · default ASAP, RANDOM

## abquhbah

**WAR** · rules · MELEE by default · no Lua auto-attack override

Tests the skillchain effect on SELF for Berserk and Warcry, so a chain on the enemy does not by itself block them. Restraint is unconditional.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L24 · MobDeath L28.

* Data · spell 982 L15193 · pool 5982 L913 · resistance 149 L121
* Spell list · 0, none
* TP list · 1097 L4097 → combo_1 (1), backhand_blow_1 (4), salaheem_spirit (3541)
* TP policy · L21 CLOSER_UNTIL_TP, RANDOM, 1500

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 17 | — | SELF | NOT_SC_AVAILABLE 0 | JA SPECIFIC BERSERK | 0 |
| 18 | — | SELF | NOT_SC_AVAILABLE 0 | JA SPECIFIC WARCRY | 0 |
| 19 | — | SELF | ALWAYS | JA SPECIFIC RESTRAINT | 0 |

## adelheid

**SCH/BLM** · rules · MELEE by default · no Lua auto-attack override

Record 936 on cast. Arts and Addendum precede four Stun triggers, day-selected weather and helix, tank/party heals and damage. No explicit burst rule.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L20 · MobDespawn L53 · MobDeath L57.

* Data · spell 968 L15053 · pool 5968 L899 · resistance 149 L121
* Spell list · 381 L2159 · 51 entries · stone@4, cure@5, water@8, aero@12, fire@16, cure_ii@17, geohelix@18, blizzard@20, hydrohelix@20, anemohelix@22, thunder@24, pyrohelix@24, cryohelix@26, ionohelix@28, cure_iii@30, stone_ii@30, noctohelix@30, luminohelix@32, water_ii@34, aero_ii@38, sandstorm@41, rainstorm@42, fire_ii@42, windstorm@43, firestorm@44, hailstorm@45, stun@45, thunderstorm@46, blizzard_ii@46, voidstorm@47, aurorastorm@48, thunder_ii@51, stone_iii@54, cure_iv@55, water_iii@57, aero_iii@60, fire_iii@63, blizzard_iii@66, thunder_iii@69, stone_iv@70, water_iv@71, aero_iv@72, fire_iv@73, blizzard_iv@74, thunder_iv@75, stone_v@79, water_v@83, aero_v@87, fire_v@91, blizzard_v@95, thunder_v@99
* TP list · 1083 L4019 → paralyzing_microtube (3466), silencing_microtube (3467), binding_microtube (3468), twirling_dervish (3469)
* TP policy · default ASAP, RANDOM
* Listeners · WEAPONSKILL_USE L44–50
* Source TODOs · L24, L32, L35, L41

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 23 | — | SELF | NOT_STATUS ADDENDUM_BLACK | JA SPECIFIC DARK_ARTS | 0 |
| 25 | — | SELF | NOT_STATUS ADDENDUM_BLACK | JA SPECIFIC ADDENDUM_BLACK | 0 |
| 27 | — | TARGET | READYING_WS 0 | MA SPECIFIC STUN | 0 |
| 28 | — | TARGET | READYING_MS 0 | MA SPECIFIC STUN | 0 |
| 29 | — | TARGET | READYING_JA 0 | MA SPECIFIC STUN | 0 |
| 30 | — | TARGET | CASTING_MA 0 | MA SPECIFIC STUN | 0 |
| 33 | — | SELF | NO_STORM 0 | MA STORM_DAY 0 | 0 |
| 36 | — | TARGET | NOT_STATUS HELIX | MA HELIX_DAY 0 | 0 |
| 38 | — | TANK | HPP_LT 50 | MA HIGHEST CURE | 0 |
| 39 | — | PARTY | HPP_LT 33 | MA HIGHEST CURE | 0 |
| 42 | — | TARGET | NOT_SC_AVAILABLE 0 | MA HIGHEST NONE | 75 |

## ajido_marujido

**BLM/RDM** · rules · NO_MOVE L32 · no Lua auto-attack override

Burst attempt before critical party Cure. Slow and general damage each have a separate minute retry. Stationary profile leaves auto-attack unchanged.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L35 · MobDeath L39. Teamwork messages for SHANTOTTO, STAR_SIBYL, KORU_MORU, KARAHA_BARUHA, SEMIH_LAFIHNA.

* Data · spell 904 L14413 · pool 5904 L835 · resistance 153 L123
* Spell list · 316 L1468 · 39 entries · cure, stone, water@5, aero@9, cure_ii@11, paralyze@12, fire@13, blizzard@17, cure_iii@21, thunder@21, slow@26, stone_ii@26, water_ii@30, aero_ii@34, fire_ii@38, cure_iv@41, blizzard_ii@42, thunder_ii@46, stone_iii@51, water_iii@55, aero_iii@59, cure_v@61, fire_iii@62, blizzard_iii@64, dispel@64, thunder_iii@66, stone_iv@68, water_iv@70, aero_iv@72, fire_iv@73, blizzard_iv@74, thunder_iv@75, stone_v@77, cure_vi@80, water_v@80, aero_v@83, fire_v@86, blizzard_v@89, thunder_v@92
* TP list · 1019, no active list
* TP policy · default ASAP, RANDOM

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 24 | — | TARGET | MB_AVAILABLE 0 | MA MB_ELEMENT NONE | 0 |
| 26 | — | PARTY | HPP_LT 25 | MA HIGHEST CURE | 0 |
| 28 | — | TARGET | NOT_STATUS SLOW | MA HIGHEST SLOW | 60 |
| 30 | — | TARGET | NOT_SC_AVAILABLE 0 | MA HIGHEST NONE | 60 |

## aldo

**THF** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23. Excludes ALDO_UC.

* Data · spell 930 L14673 · pool 5930 L861 · resistance 149 L121
* Spell list · 0, none
* TP list · 1045, no active list
* TP policy · default ASAP, RANDOM

## aldo_uc

**THF** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23. Excludes ALDO.

* Data · spell 1007 L15423 · pool 6007 L938 · resistance 149 L121
* Spell list · 0, none
* TP list · 1122, no active list
* TP policy · default ASAP, RANDOM

## amchuchu

**RUN/WAR** · rules · MELEE by default · no Lua auto-attack override

Rune tank with element-sensitive mitigation, burst-linked Lunge and Swipe, and separate HP/MP protection gates. The level checks govern registration.

MagicCastingCheck L15 · SpellCast L19 · MobSpawn L23 · MobDespawn L102 · MobDeath L106.

* Data · spell 969 L15063 · pool 5969 L900 · resistance 153 L123
* Spell list · 382 L2214 · 30 entries · barstone@4, barsleep@6, barwater@8, shell@10, baraero@12, barfire@16, barblind@17, protect@20, barblizzard@20, barsilence@22, regen@23, barthunder@24, shell_ii@30, barvirus@38, protect_ii@40, barpetrify@42, flash@45, regen_ii@48, shell_iii@50, stoneskin@55, foil@58, protect_iii@60, refresh@62, phalanx@68, shell_iv@70, regen_iii@70, baramnesia@76, protect_iv@80, shell_v@90, regen_iv@99
* TP list · 1084 L4027 → power_slash_1 (49), sickle_moon_1 (54), dimidiation_1 (61)
* TP policy · L93 CLOSER_UNTIL_TP, HIGHEST, 3000
* Listeners · WEAPONSKILL_USE L95–99
* NPC adjustments · L26 addMobMod(CAN_PARRY, 3) · L28 addMod(INSPIRATION_FAST_CAST, 50) · L29 addMod(ENMITY, 15) · L30 addMod(DMG, -500) · L31 addMod(HPP, 10) · L32 addMod(MPP, 10)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 37 | lvl ≥ 5 | SELF | NO_MAX_RUNE 0 | JA RUNE_DAY IGNIS | 0 |
| 41 | lvl ≥ 10 | TARGET | ALWAYS | JA SPECIFIC PROVOKE | 0 |
| 42 | lvl ≥ 10 | TARGET | CAST_ELE_MA_SELF VALLATION | JA SPECIFIC VALLATION | 0 |
| 46 | lvl ≥ 20 | SELF | NOT_STATUS SWORDPLAY | JA SPECIFIC SWORDPLAY | 0 |
| 50 | lvl ≥ 25 | TARGET | LUNGE_MB_AVAILABLE 0 | JA SPECIFIC LUNGE | 0 |
| 51 | lvl ≥ 25 | TARGET | LUNGE_MB_AVAILABLE 0 | JA SPECIFIC SWIPE | 0 |
| 55 | lvl ≥ 30 | SELF | NOT_STATUS BERSERK | JA SPECIFIC BERSERK | 0 |
| 59 | lvl ≥ 50 | TARGET | CASTING_ELE_MA_AOE 0 | JA SPECIFIC VALIANCE | 0 |
| 63 | lvl ≥ 60 | SELF | NOT_STATUS EMBOLDEN | JA SPECIFIC EMBOLDEN | 0 |
| 67 | lvl ≥ 65 | SELF | HPP_LT 50 | JA SPECIFIC VIVACIOUS_PULSE | 0 |
| 71 | lvl ≥ 75 | SELF | HPP_LT 75 | JA SPECIFIC BATTUTA | 0 |
| 75 | lvl ≥ 95 | TARGET | CASTING_ELE_MA_AOE 0 | JA SPECIFIC ONE_FOR_ALL | 0 |
| 78 | — | TARGET | NOT_STATUS FLASH | MA SPECIFIC FLASH | 0 |
| 79 | — | SELF | NOT_STATUS PHALANX | MA SPECIFIC PHALANX | 0 |
| 80 | — | SELF | NOT_STATUS FOIL | MA SPECIFIC FOIL | 0 |
| 81 | — | SELF | NOT_STATUS PROTECT | MA HIGHEST PROTECT | 0 |
| 82 | — | SELF | NOT_STATUS SHELL | MA HIGHEST SHELL | 0 |
| 84 | — | TARGET | CAST_ELE_MA_SELF 0 AND NEED_ELE_BAREFFECT 0 | MA DEF_BAR_ELEMENT 0 | 0 |
| 85 | — | SELF | NOT_STATUS REGEN AND HPP_LT 75 | MA HIGHEST REGEN | 0 |
| 86 | — | SELF | NOT_STATUS REFRESH AND MPP_LT 75 | MA SPECIFIC REFRESH | 0 |
| 88–91 | — | SELF | NOT_STATUS STONESKIN AND HPP_LT 75 AND MPP_GTE 50 | MA SPECIFIC STONESKIN | 0 |

## apururu_uc

**WHM/RDM** · rules · MID_RANGE L68 · auto-attack off L66

Shirt changes spawn message only. Nott and Convert precede emergency Cure. Sleep prompts Curaga, then routine healing, protections, melee Haste, cleansing and Stoneskin. Unity ranking and Devotion/Martyr remain TODO.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L20 · MobDespawn L71 · MobDeath L75.

* Data · spell 955 L14923 · pool 5955 L886 · resistance 153 L123
* Spell list · 367 L2015 · 41 entries · cure, poisona@6, protect@7, protectra@7, paralyna@9, cure_ii@11, blindna@14, curaga@16, shell@17, shellra@17, silena@19, cure_iii@21, protect_ii@27, protectra_ii@27, stoneskin@28, cursna@29, curaga_ii@31, erase@32, viruna@34, shell_ii@37, shellra_ii@37, stona@39, haste@40, cure_iv@41, protect_iii@47, protectra_iii@47, curaga_iii@51, shell_iii@57, shellra_iii@57, cure_v@61, protect_iv@63, protectra_iv@63, shell_iv@68, shellra_iv@68, curaga_iv@71, protectra_v@75, shellra_v@75, protect_v@76, shell_v@76, cure_vi@80, curaga_v@91
* TP list · 0, none
* TP policy · default ASAP, RANDOM
* NPC adjustments · L64 addMod(REGAIN, 75)
* Source TODOs · L30, L31, L32

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 34 | — | SELF | MPP_LT 51 AND LVL_GTE 50 AND TP_GTE 1000 | MS SPECIFIC NOTT | 0 |
| 36 | — | SELF | MPP_LT 25 | JA SPECIFIC CONVERT | 0 |
| 38 | — | PARTY | HPP_LT 25 | MA HIGHEST CURE | 0 |
| 40 | — | PARTY | STATUS SLEEP_I | MA SPECIFIC CURAGA | 0 |
| 41 | — | PARTY | STATUS SLEEP_II | MA SPECIFIC CURAGA | 0 |
| 43 | — | PARTY | HPP_LT 75 | MA HIGHEST CURE | 0 |
| 45 | — | PARTY | NOT_STATUS PROTECT | MA HIGHEST PROTECTRA | 0 |
| 46 | — | PARTY | NOT_STATUS SHELL | MA HIGHEST SHELLRA | 0 |
| 48 | — | MELEE | NOT_STATUS HASTE | MA HIGHEST HASTE | 0 |
| 50 | — | PARTY | STATUS POISON | MA SPECIFIC POISONA | 0 |
| 51 | — | PARTY | STATUS PARALYSIS | MA SPECIFIC PARALYNA | 0 |
| 52 | — | PARTY | STATUS BLINDNESS | MA SPECIFIC BLINDNA | 0 |
| 53 | — | PARTY | STATUS SILENCE | MA SPECIFIC SILENA | 0 |
| 54 | — | PARTY | STATUS PETRIFICATION | MA SPECIFIC STONA | 0 |
| 55 | — | PARTY | STATUS DISEASE | MA SPECIFIC VIRUNA | 0 |
| 56 | — | PARTY | STATUS CURSE_I | MA SPECIFIC CURSNA | 0 |
| 58 | — | SELF | STATUS_FLAG ERASABLE | MA SPECIFIC ERASE | 0 |
| 59 | — | PARTY | STATUS_FLAG ERASABLE | MA SPECIFIC ERASE | 0 |
| 61 | — | SELF | NOT_STATUS STONESKIN | MA SPECIFIC STONESKIN | 0 |

## arciela

**RDM** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23. Excludes ARCIELA_II.

* Data · spell 965 L15023 · pool 5965 L896 · resistance 149 L121
* Spell list · 378 L2137 · 18 entries · no script spell requests · paralyze@4, protect@7, slow@13, shell@17, protect_ii@27, shell_ii@37, haste@40, refresh@41, protect_iii@47, shell_iii@57, protect_iv@63, shell_iv@68, slow_ii@75, paralyze_ii@75, protect_v@77, refresh_ii@82, shell_v@87, haste_ii@96
* TP list · 1080, no active list
* TP policy · default ASAP, RANDOM

## arciela_ii

**RDM** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23. Excludes ARCIELA.

* Data · spell 1017 L15523 · pool 6017 L948 · resistance 149 L121
* Spell list · 426 L2776 · 42 entries · no script spell requests · stone, paralyze@4, water@5, fire@9, aero@9, slow@13, thunder@21, blizzard@24, stone_ii@26, water_ii@30, fire_ii@34, aero_ii@34, haste@40, refresh@41, thunder_ii@46, flurry@48, stone_iii@51, water_iii@55, blizzard_ii@56, fire_iii@59, aero_iii@59, dispel@64, thunder_iii@66, stone_iv@68, water_iv@70, fire_iv@72, aero_iv@72, blizzard_iii@73, slow_ii@75, paralyze_ii@75, thunder_iv@75, refresh_ii@82, addle@83, blizzard_iv@89, haste_ii@96, flurry_ii@96, fire_v@99, blizzard_v@99, aero_v@99, stone_v@99, thunder_v@99, water_v@99
* TP list · 1132, no active list
* TP policy · default ASAP, RANDOM

## areuhat

**WAR/PLD** · rules · MELEE by default · no Lua auto-attack override

Self buffs precede party Blood Rage. The OR group passes if either Warcry or Blood Rage is missing, including when the other is active.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L36 · MobDeath L40.

* Data · spell 939 L14763 · pool 5939 L870 · resistance 145 L119
* Spell list · 0, none
* TP list · 1054 L3863 → seraph_blade_1 (37), vorpal_blade_1 (40), savage_blade_1 (42), dragon_breath_3 (3438), hurricane_wing_3439 (3439)
* TP policy · L33 CLOSER_UNTIL_TP, HIGHEST, 2000
* Listeners · WEAPONSKILL_USE L25–31

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 18 | — | SELF | NOT_STATUS AGGRESSOR | JA SPECIFIC AGGRESSOR | 0 |
| 19 | — | SELF | NOT_STATUS BERSERK | JA SPECIFIC BERSERK | 0 |
| 20–23 | — | PARTY | NOT_STATUS WARCRY OR NOT_STATUS BLOOD_RAGE | JA SPECIFIC BLOOD_RAGE | 0 |

## august

**PLD/WAR** · rules · MELEE by default · no Lua auto-attack override

Daybreak request at level ≥51 and HP ≤66% with subanimation 0, unused state and 180 s since a recorded end (L99–115). Subanimation 5 enables the emblem/Holy sequence. Skill listeners time wing animations and clear the use flag. The special selector tracks the preceding move. Killer and shield bonuses are synthetic.

MagicCastingCheck L20 · SpellCast L24 · MobSpawn L28 · MobDespawn L164 · MobDeath L168. Teamwork messages for ARCIELA, TEODOR, ROSULATIA, MORIMAR.

* Data · spell 984 L15213 · pool 5984 L915 · resistance 149 L121
* Spell list · 397 L2413 · 8 entries · cure@5, cure_ii@17, cure_iii@30, flash@37, cure_iv@55, holy@55, reprisal@61, holy_ii@99
* TP list · 1099 L4109 → tartaric_sigil_trust (3653), null_field_trust (3654), alabaster_burst_trust (3655), noble_frenzy_trust (3656), fulminous_fury_trust (3657), no_quarter_trust (3658)
* TP policy · L146 OPENER, SPECIAL_AUGUST
* Listeners · COMBAT_TICK L99–115 · WEAPONSKILL_USE L148–161
* NPC adjustments · L36 setMobMod(CAN_SHIELD_BLOCK, 1) · L37 setMobMod(CAN_PARRY, 3) · L59 addMod(killerEffects[i], 8) · L75 setMod(SHIELD_MASTERY_TP, shieldMasteryPower) · L76 setMod(SHIELDBLOCKRATE, 35) · L77 addMod(UFASTCAST, 50) · L78 addMod(DMG, -1000) · L79 addMod(ENMITY, 25) · L80 addMod(HPP, 10) · L84 addMod(MDEF, modGrowthValMax(mob, 12)) · L85 addMod(SPELLINTERRUPT, modGrowthValMax(mob, 30)) · L86 addMod(HASTE_GEAR, modGrowthValMax(mob, 22)) · L87 addMod(ACC, modGrowthValMax(mob, 60)) · L88 addMod(ATT, modGrowthValMax(mob, 60)) · L89 addMod(MACC, modGrowthValMax(mob, 60)) · L90 addMod(EVA, modGrowthValMax(mob, 183)) · L91 addMod(MEVA, modGrowthValMax(mob, 299)) · L92 addMod(MATT, modGrowthValMax(mob, 60)) · L144 setMobSkillAttack(TRUST_AUGUST_MELEE)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 118 | lvl ≥ 10 | TARGET | ALWAYS | JA SPECIFIC PROVOKE | 0 |
| 122 | lvl ≥ 30 | SELF | NOT_STATUS SENTINEL | JA SPECIFIC SENTINEL | 0 |
| 126 | lvl ≥ 95 | SELF | NOT_STATUS PALISADE | JA SPECIFIC PALISADE | 0 |
| 131 | lvl ≥ 75 | SELF | SUB_ANIMATION 5 AND NOT_STATUS DIVINE_EMBLEM | JA SPECIFIC DIVINE_EMBLEM | 0 |
| 134 | — | TARGET | NOT_STATUS FLASH | MA SPECIFIC FLASH | 0 |
| 135 | — | SELF | HPP_LT 75 | MA HIGHEST CURE | 0 |
| 136 | — | SELF | NOT_STATUS REPRISAL | MA SPECIFIC REPRISAL | 0 |
| 137 | — | PARTY | HPP_LT 50 | MA HIGHEST CURE | 0 |
| 138 | — | PARTY | STATUS SLEEP_I | MA SPECIFIC CURE | 0 |
| 140–142 | — | TRIGGER_SELF_ACTION_TARGET | SUB_ANIMATION 5 AND STATUS DIVINE_EMBLEM | MA HIGHEST HOLY | 0 |

## ayame

**SAM** · rules · MELEE by default · no Lua auto-attack override

Hasso, Third Eye under top hate and Meditate below 1000 TP. Opener choice predicts compatibility with the master’s previous weapon skill.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L30 · MobDeath L34. Excludes AYAME_UC. Teamwork messages for NAJI, GILGAMESH.

* Data · spell 900 L14373 · pool 5900 L831 · resistance 149 L121
* Spell list · 0, none
* TP list · 1015 L3608 → tachi_enpi (144), tachi_hobaku (145), tachi_goten_1 (146), tachi_kagero (147), tachi_jinpu (148), tachi_yukikaze_1 (150), tachi_gekko_151 (151), tachi_kasha_152 (152)
* TP policy · L27 OPENER, SPECIAL_AYAME

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 21 | — | SELF | NOT_STATUS HASSO | JA SPECIFIC HASSO | 0 |
| 23 | — | SELF | HAS_TOP_ENMITY 0 | JA SPECIFIC THIRD_EYE | 0 |
| 25 | — | SELF | TP_LT 1000 | JA SPECIFIC MEDITATE | 0 |

## ayame_uc

**SAM** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23. Excludes AYAME.

* Data · spell 1005 L15403 · pool 6005 L936 · resistance 149 L121
* Spell list · 0, none
* TP list · 1120, no active list
* TP policy · default ASAP, RANDOM

## babban

**MNK** · shared · MELEE by default · no Lua auto-attack override

Both Mandragora head and body checks must pass for spawn, despawn or death messages (L15–39). Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L21 · MobDespawn L28 · MobDeath L35.

* Data · spell 958 L14953 · pool 5958 L889 · resistance 178 L136
* Spell list · 0, none
* TP list · 1073, no active list
* TP policy · default ASAP, RANDOM

## balamor

**DRK** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 983 L15203 · pool 5983 L914 · resistance 492 L242
* Spell list · 396 L2402 · 7 entries · no script spell requests · absorb_mnd@31, absorb_chr@33, absorb_vit@35, absorb_agi@37, absorb_int@39, absorb_dex@41, absorb_str@43
* TP list · 1098, no active list
* TP policy · default ASAP, RANDOM

## brygid

**GEO** · rules · NON_COMBAT L18 · auto-attack off L38

Passive CHR aura also modifies defense percentage and magic defense. The timed random rule is an animation.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L41 · MobDeath L45.

* Data · spell 970 L15073 · pool 5970 L901 · resistance 149 L121
* Spell list · 0, none
* TP list · 1085, no active list
* TP policy · default ASAP, RANDOM
* NPC adjustments · L20 addMod(AURA_SIZE, 600) · L34 addStatusEffect(COLURE_ACTIVE, effectParams)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 36 | — | SELF | TIMER 5 AND RANDOM 45 | ANIM_STRING RANDOM_ANIMATION 3 | 0 |

## chacharoon

**THF** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 963 L15003 · pool 5963 L894 · resistance 199 L152
* Spell list · 0, none
* TP list · 1078, no active list
* TP policy · default ASAP, RANDOM

## cherukiki

**WHM** · rules · MID_RANGE L54 · auto-attack off L52

Regen on master and melee comes before emergency healing. Wakes sleepers, applies group protection and Haste, then debuffs. No implemented erratic movement or sibling Meteor.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L57 · MobDeath L61. Teamwork messages for MAKKI_CHEBUKKI, KUKKI_CHEBUKKI, PRISHE, TENZEN.

* Data · spell 916 L14533 · pool 5916 L847 · resistance 153 L123
* Spell list · 328 L1674 · 24 entries · cure, paralyze@4, silence@4, protectra@7, cure_ii@11, slow@13, shellra@17, cure_iii@21, regen@21, protectra_ii@27, shellra_ii@37, haste@40, cure_iv@41, regen_ii@44, protectra_iii@47, shellra_iii@57, cure_v@61, protectra_iv@63, regen_iii@66, shellra_iv@68, protectra_v@75, shellra_v@75, cure_vi@80, regen_iv@86
* TP list · 0, none
* TP policy · default ASAP, RANDOM
* NPC adjustments · L50 addMod(REGEN, 5)
* Source TODOs · L23, L24, L25, L26, L27

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 29 | — | MASTER | NOT_STATUS REGEN | MA HIGHEST REGEN | 0 |
| 30 | — | MELEE | NOT_STATUS REGEN | MA HIGHEST REGEN | 0 |
| 32 | — | PARTY | HPP_LT 25 | MA HIGHEST CURE | 0 |
| 34 | — | PARTY | STATUS SLEEP_I | MA SPECIFIC CURE | 0 |
| 35 | — | PARTY | STATUS SLEEP_II | MA SPECIFIC CURE | 0 |
| 37 | — | PARTY | HPP_LT 75 | MA HIGHEST CURE | 0 |
| 39 | — | PARTY | NOT_STATUS PROTECT | MA HIGHEST PROTECTRA | 0 |
| 40 | — | PARTY | NOT_STATUS SHELL | MA HIGHEST SHELLRA | 0 |
| 42 | — | MASTER | NOT_STATUS HASTE | MA HIGHEST HASTE | 0 |
| 43 | — | MELEE | NOT_STATUS HASTE | MA HIGHEST HASTE | 0 |
| 45 | — | TARGET | NOT_STATUS PARALYSIS | MA HIGHEST PARALYZE | 60 |
| 46 | — | TARGET | NOT_STATUS SLOW | MA HIGHEST SLOW | 60 |
| 47 | — | TARGET | NOT_STATUS SILENCE | MA SPECIFIC SILENCE | 60 |

## cid

**WAR** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 937 L14743 · pool 5937 L868 · resistance 149 L121
* Spell list · 0, none
* TP list · 1052, no active list
* TP policy · default ASAP, RANDOM

## cornelia

**GEO/BRD** · rules · NON_COMBAT L18 · auto-attack off L38

Passive magic haste plus accuracy, ranged accuracy and magic accuracy. No direct combat action.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L41 · MobDeath L45.

* Data · spell 1002 L15373 · pool 6002 L933 · resistance 0 L43
* Spell list · 0, none
* TP list · 0, none
* TP policy · default ASAP, RANDOM
* NPC adjustments · L20 addMod(AURA_SIZE, 600) · L34 addStatusEffect(COLURE_ACTIVE, effectParams)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 36 | — | SELF | TIMER 5 AND RANDOM 45 | ANIM_STRING RANDOM_ANIMATION 4 | 0 |

## curilla

**PLD** · rules · MELEE by default · no Lua auto-attack override

Sentinel, Flash and party cures. Ability listener edits Sentinel recast by −50 and combat tick forces existing Sentinel subpower to 95. Shield mastery scales by level.

MagicCastingCheck L11 · SpellCast L15 · MobSpawn L19 · MobDespawn L73 · MobDeath L77. Teamwork messages for TRION, RAINEMARD, RAHAL, HALVER.

* Data · spell 902 L14393 · pool 5902 L833 · resistance 145 L119
* Spell list · 314 L1459 · 5 entries · cure@5, cure_ii@17, cure_iii@30, flash@45, cure_iv@55
* TP list · 1017 L3627 → red_lotus_blade_1 (34), seraph_blade_1 (37), vorpal_blade_1 (40), swift_blade (41)
* TP policy · L70 ASAP, RANDOM
* Listeners · ABILITY_USE L27–31 · COMBAT_TICK L33–38
* NPC adjustments · L53 setMod(SHIELD_MASTERY_TP, shieldMasteryPower) · L54 addMod(ENHANCES_GUARDIAN, 30) · L55 setMod(SHIELDBLOCKRATE, 25) · L56 addMod(CURE_CAST_TIME, 50) · L57 addMod(CURE_POTENCY, 25) · L58 addMod(ENMITY, 15) · L59 addMod(DMG, -500) · L60 addMod(HPP, 10) · L61 addMod(MPP, 30)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 64 | lvl ≥ 30 | SELF | NOT_STATUS SENTINEL | JA SPECIFIC SENTINEL | 0 |
| 67 | — | TARGET | NOT_STATUS FLASH | MA SPECIFIC FLASH | 0 |
| 68 | — | PARTY | HPP_LT 75 | MA HIGHEST CURE | 0 |

## darrcuiln

**WAR** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 991 L15283 · pool 5991 L922 · resistance 489 L240
* Spell list · 0, none
* TP list · 1106, no active list
* TP policy · default ASAP, RANDOM

## domina_shantotto

**BLM/DRK** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 934 L14713 · pool 5934 L865 · resistance 153 L123
* Spell list · 346 L1833 · 30 entries · no script spell requests · stone, water@5, fire@9, aero@9, blizzard@17, thunder@21, stone_ii@26, water_ii@30, fire_ii@34, aero_ii@34, blizzard_ii@42, thunder_ii@46, stone_iii@51, water_iii@55, fire_iii@59, aero_iii@59, blizzard_iii@64, thunder_iii@66, stone_iv@68, water_iv@70, fire_iv@72, aero_iv@72, blizzard_iv@74, thunder_iv@75, stone_v@77, water_v@80, fire_v@83, aero_v@83, blizzard_v@89, thunder_v@92
* TP list · 1049, no active list
* TP policy · default ASAP, RANDOM

## elivira

**RNG/WAR** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 941 L14783 · pool 5941 L872 · resistance 149 L121
* Spell list · 0, none
* TP list · 1056, no active list
* TP policy · default ASAP, RANDOM

## excenmille

**PLD** · rules · MELEE by default · no Lua auto-attack override

First-Trust San d’Oria progression conditional on Ronfaure and prior state (L12–22). Defensive trio of Sentinel, Flash and party Cure with Store TP.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L25 · MobDespawn L39 · MobDeath L43. Excludes EXCENMILLE_S. Teamwork messages for RAHAL.

* Data · spell 899 L14363 · pool 5899 L830 · resistance 145 L119
* Spell list · 311 L1450 · 5 entries · cure@5, cure_ii@17, cure_iii@30, flash@45, cure_iv@55
* TP list · 1014 L3601 → double_thrust (112), leg_sweep (115), penta_thrust (116)
* TP policy · default ASAP, RANDOM
* NPC adjustments · L36 addMod(STORETP, 25)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 30 | — | SELF | NOT_STATUS SENTINEL | JA SPECIFIC SENTINEL | 0 |
| 32 | — | TARGET | NOT_STATUS FLASH | MA SPECIFIC FLASH | 0 |
| 34 | — | PARTY | HPP_LT 75 | MA HIGHEST CURE | 0 |

## excenmille_s

**WAR** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23. Excludes EXCENMILLE.

* Data · spell 1004 L15393 · pool 6004 L935 · resistance 145 L119
* Spell list · 0, none
* TP list · 1119, no active list
* TP policy · default ASAP, RANDOM

## fablinix

**THF/RDM** · rules · MELEE by default · no Lua auto-attack override

Interrupts four action states. Tank healing has a higher threshold than general healing, followed by waking, Enwater and probabilistic shots.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L37 · MobDeath L41. Teamwork messages for MOOGLE.

* Data · spell 932 L14693 · pool 5932 L863 · resistance 327 L206
* Spell list · 344 L1823 · 6 entries · cure@8, cure_ii@26, enwater@27, stun@45, cure_iii@52, cure_iv@96
* TP list · 1047 L3818 → bomb_toss_3261 (3261), goblin_rush_3262 (3262)
* TP policy · L34 CLOSER_UNTIL_TP, HIGHEST, 1500
* Source TODOs · L32

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 20 | — | TARGET | READYING_WS 0 | MA SPECIFIC STUN | 0 |
| 21 | — | TARGET | READYING_MS 0 | MA SPECIFIC STUN | 0 |
| 22 | — | TARGET | READYING_JA 0 | MA SPECIFIC STUN | 0 |
| 23 | — | TARGET | CASTING_MA 0 | MA SPECIFIC STUN | 0 |
| 25 | — | TANK | HPP_LT 75 | MA HIGHEST CURE | 0 |
| 26 | — | PARTY | HPP_LT 50 | MA HIGHEST CURE | 0 |
| 27 | — | PARTY | STATUS SLEEP_I | MA SPECIFIC CURE | 0 |
| 28 | — | PARTY | STATUS SLEEP_II | MA SPECIFIC CURE | 0 |
| 30 | — | SELF | NOT_STATUS ENWATER | MA SPECIFIC ENWATER | 0 |
| 32 | — | TARGET | RANDOM 50 | RATTACK | 30 |

## ferreous_coffin

**WHM/WAR** · rules · MELEE by default · no Lua auto-attack override

Slow removal and Haste precede waking and healing. Cleansing focuses on highest hate. Dead-party Raise family comes last, with tiers I/II/III in the list at 25/56/70. Randgrith listener grants +20 accuracy for 20 seconds.

MagicCastingCheck L14 · SpellCast L18 · MobSpawn L22 · MobDespawn L64 · MobDeath L68.

* Data · spell 944 L14813 · pool 5944 L875 · resistance 146 L120
* Spell list · 356 L1914 · 17 entries · cure, paralyna@9, cure_ii@11, blindna@14, silena@19, cure_iii@21, raise@25, cursna@29, erase@32, viruna@34, stona@39, haste@40, cure_iv@41, raise_ii@56, cure_v@61, raise_iii@70, cure_vi@80
* TP list · 1059 L3895 → randgrith_1 (170)
* TP policy · L61 ASAP, RANDOM
* Listeners · WEAPONSKILL_USE L50–59
* NPC adjustments · L26 addMod(REFRESH, 2) · L27 addMod(ENHANCES_CURSNA, 20) · L56 addStatusEffect(ACCURACY_BOOST, { power = 20, duration = 20, origin = mob })
* Source TODOs · L57

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 29 | — | PARTY | STATUS SLOW | MA SPECIFIC ERASE | 0 |
| 30 | — | PARTY | NOT_STATUS HASTE | MA SPECIFIC HASTE | 0 |
| 32 | — | PARTY | STATUS SLEEP_I | MA SPECIFIC CURE | 0 |
| 33 | — | PARTY | STATUS SLEEP_II | MA SPECIFIC CURE | 0 |
| 35 | — | PARTY | HPP_LT 75 | MA HIGHEST CURE | 0 |
| 37 | — | TOP_ENMITY | STATUS PARALYSIS | MA SPECIFIC PARALYNA | 0 |
| 38 | — | TOP_ENMITY | STATUS BLINDNESS | MA SPECIFIC BLINDNA | 0 |
| 39 | — | TOP_ENMITY | STATUS SILENCE | MA SPECIFIC SILENA | 0 |
| 40 | — | TOP_ENMITY | STATUS PETRIFICATION | MA SPECIFIC STONA | 0 |
| 41 | — | TOP_ENMITY | STATUS DISEASE | MA SPECIFIC VIRUNA | 0 |
| 43 | — | TOP_ENMITY | STATUS CURSE_I | MA SPECIFIC CURSNA | 0 |
| 44 | — | TOP_ENMITY | STATUS CURSE_II | MA SPECIFIC CURSNA | 0 |
| 45 | — | TOP_ENMITY | STATUS BANE | MA SPECIFIC CURSNA | 0 |
| 46 | — | TOP_ENMITY | STATUS DOOM | MA SPECIFIC CURSNA | 0 |
| 48 | — | PARTY_DEAD | ALWAYS | MA HIGHEST RAISE | 0 |

## flaviria_uc

**DRG/WAR** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 957 L14943 · pool 5957 L888 · resistance 145 L119
* Spell list · 0, none
* TP list · 1072, no active list
* TP policy · default ASAP, RANDOM

## gadalar

**BLM** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 919 L14563 · pool 5919 L850 · resistance 149 L121
* Spell list · 331 L1712 · 4 entries · no script spell requests · blaze_spikes@10, firaga@28, firaga_ii@53, firaga_iii@69
* TP list · 1034, no active list
* TP policy · default ASAP, RANDOM

## gessho

**NIN/WAR** · rules · MELEE by default · no Lua auto-attack override

Provoke and Yonin plus shadow upkeep and timed accuracy/slow debuffs. Level curves increase attack-related and evasion modifiers.

MagicCastingCheck L10 · SpellCast L14 · MobSpawn L18 · MobDespawn L57 · MobDeath L61. Teamwork messages for NAJA_SALAHEEM, ABQUHBAH.

* Data · spell 918 L14553 · pool 5918 L849 · resistance 270 L194
* Spell list · 330 L1702 · 6 entries · utsusemi_ichi@12, kurayami_ichi@19, hojo_ichi@23, utsusemi_ni@37, kurayami_ni@44, hojo_ni@48
* TP list · 1033 L3736 → hane_fubuki_3256 (3256), shibaraku_trust (3257), shiko_no_mitate_trust (3258), happobarai_3259 (3259), rinpyotosha_trust (3260)
* TP policy · L54 CLOSER_UNTIL_TP, RANDOM, 1500
* Listeners · WEAPONSKILL_USE L47–52
* NPC adjustments · L24 addMobMod(CAN_PARRY, 1) · L26 addMod(MAIN_DMG_RATING, modGrowthValMax(mob, 35)) · L27 addMod(DOUBLE_ATTACK, modGrowthValMax(mob, 15)) · L28 addMod(ACC, modGrowthValMax(mob, 200)) · L29 addMod(EVA, modGrowthValMax(mob, 125)) · L30 addMod(FASTCAST, 30) · L31 addMod(ENMITY, 10)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 36 | lvl ≥ 5 | SELF | ALWAYS | JA SPECIFIC PROVOKE | 0 |
| 40 | lvl ≥ 40 | SELF | NOT_STATUS YONIN | JA SPECIFIC YONIN | 0 |
| 43 | — | SELF | NOT_STATUS COPY_IMAGE | MA HIGHEST UTSUSEMI | 0 |
| 44 | — | TARGET | NOT_STATUS BLINDNESS | MA HIGHEST KURAYAMI | 30 |
| 45 | — | TARGET | NOT_STATUS SLOW | MA HIGHEST HOJO | 30 |

## gilgamesh

**SAM** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 938 L14753 · pool 5938 L869 · resistance 149 L121
* Spell list · 0, none
* TP list · 1053, no active list
* TP policy · default ASAP, RANDOM

## halver

**PLD/WAR** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 972 L15093 · pool 5972 L903 · resistance 145 L119
* Spell list · 385 L2248 · 5 entries · no script spell requests · cure@5, cure_ii@17, cure_iii@30, flash@37, cure_iv@55
* TP list · 1087, no active list
* TP policy · default ASAP, RANDOM

## ingrid

**WHM** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23. Excludes INGRID_II.

* Data · spell 921 L14583 · pool 5921 L852 · resistance 149 L121
* Spell list · 333 L1750 · 5 entries · no script spell requests · banish@5, cursna@29, banish_ii@30, haste@40, banish_iii@65
* TP list · 1036, no active list
* TP policy · default ASAP, RANDOM

## ingrid_ii

**WHM** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23. Excludes INGRID.

* Data · spell 1016 L15513 · pool 6016 L947 · resistance 149 L121
* Spell list · 425 L2766 · 6 entries · no script spell requests · banish@5–29, cursna@29, banish_ii@30–64, holy@50–94, banish_iii@65–89, holy_ii@95
* TP list · 1131, no active list
* TP policy · default ASAP, RANDOM

## invincible_shield_uc

**WAR/MNK** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 954 L14913 · pool 5954 L885 · resistance 146 L120
* Spell list · 367 L2015 · 41 entries · no script spell requests · cure, poisona@6, protect@7, protectra@7, paralyna@9, cure_ii@11, blindna@14, curaga@16, shell@17, shellra@17, silena@19, cure_iii@21, protect_ii@27, protectra_ii@27, stoneskin@28, cursna@29, curaga_ii@31, erase@32, viruna@34, shell_ii@37, shellra_ii@37, stona@39, haste@40, cure_iv@41, protect_iii@47, protectra_iii@47, curaga_iii@51, shell_iii@57, shellra_iii@57, cure_v@61, protect_iv@63, protectra_iv@63, shell_iv@68, shellra_iv@68, curaga_iv@71, protectra_v@75, shellra_v@75, protect_v@76, shell_v@76, cure_vi@80, curaga_v@91
* TP list · 1069, no active list
* TP policy · default ASAP, RANDOM

## iroha

**SAM/BLM** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23. Excludes IROHA_II.

* Data · spell 997 L15343 · pool 5997 L928 · resistance 149 L121
* Spell list · 410 L2610 · 10 entries · no script spell requests · protectra@7, shellra@17, protectra_ii@27, shellra_ii@37, protectra_iii@47, shellra_iii@57, protectra_iv@63, shellra_iv@68, protectra_v@75, shellra_v@75
* TP list · 1112, no active list
* TP policy · default ASAP, RANDOM

## iroha_ii

**SAM/WHM** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23. Excludes IROHA.

* Data · spell 1018 L15533 · pool 6018 L949 · resistance 149 L121
* Spell list · 427 L2822 · 11 entries · no script spell requests · protectra@7, shellra@17, protectra_ii@27, shellra_ii@37, protectra_iii@47, shellra_iii@57, protectra_iv@63, shellra_iv@68, protectra_v@75, shellra_v@75, flare_ii@75
* TP list · 1133, no active list
* TP policy · default ASAP, RANDOM

## iron_eater

**WAR** · rules · MELEE by default · no Lua auto-attack override

Low master HP triggers Provoke. The ability dispatch redirects to the enemy.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L23 · MobDeath L27. Teamwork messages for NAJI.

* Data · spell 917 L14543 · pool 5917 L848 · resistance 146 L120
* Spell list · 0, none
* TP list · 1032 L3729 → shield_break (80), armor_break (83), steel_cyclone (88)
* TP policy · default ASAP, RANDOM

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 20 | — | MASTER | HPP_LT 50 | JA SPECIFIC PROVOKE | 0 |

## jakoh_uc

**THF/WAR** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 956 L14933 · pool 5956 L887 · resistance 151 L122
* Spell list · 0, none
* TP list · 1071, no active list
* TP policy · default ASAP, RANDOM

## joachim

**BRD/WHM** · rules · MID_RANGE L42 · auto-attack off L40

Record 937 on cast. Cleansing before March and Ballad, then party Cure and ranged attempts. Complements Ulmia via different song choices.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L20 · MobDespawn L45 · MobDeath L49.

* Data · spell 911 L14483 · pool 5911 L842 · resistance 149 L121
* Spell list · 323 L1596 · 26 entries · cure@2, armys_paeon@5, sword_madrigal@11, poisona@12, armys_paeon_ii@15, paralyna@18, cure_ii@22, mages_ballad@25, blindna@28, advancing_march@29, armys_paeon_iii@35, silena@38, battlefield_elegy@39, cure_iii@42, armys_paeon_iv@45, blade_madrigal@51, mages_ballad_ii@55, cursna@58, carnage_elegy@59, victory_march@60, armys_paeon_v@65, viruna@68, stona@78, armys_paeon_vi@78, cure_iv@82, mages_ballad_iii@85
* TP list · 1026, no active list
* TP policy · default ASAP, RANDOM
* Source TODOs · L31

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 23 | — | PARTY | STATUS POISON | MA SPECIFIC POISONA | 0 |
| 24 | — | PARTY | STATUS PARALYSIS | MA SPECIFIC PARALYNA | 0 |
| 25 | — | PARTY | STATUS BLINDNESS | MA SPECIFIC BLINDNA | 0 |
| 26 | — | PARTY | STATUS SILENCE | MA SPECIFIC SILENA | 0 |
| 27 | — | PARTY | STATUS PETRIFICATION | MA SPECIFIC STONA | 0 |
| 28 | — | PARTY | STATUS DISEASE | MA SPECIFIC VIRUNA | 0 |
| 29 | — | PARTY | STATUS CURSE_I | MA SPECIFIC CURSNA | 0 |
| 32 | — | SELF | NOT_STATUS MARCH | MA HIGHEST MARCH | 0 |
| 33 | — | SELF | NOT_STATUS BALLAD | MA HIGHEST MAGES_BALLAD | 0 |
| 35 | — | PARTY | HPP_LT 75 | MA HIGHEST CURE | 0 |
| 38 | — | TARGET | ALWAYS | RATTACK | 60 |

## karaha_baruha

**WHM/SMN** · rules · MELEE by default · no Lua auto-attack override

Cure and group/single protection precede Haste. Cursna is passed as MS with a spell ID. Five subsequent specific cures are absent from list 348. Damage listener maps six elements to delayed bar-spell requests. MP branch selects TP policy once at spawn.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L77 · MobDeath L81. Teamwork messages for STAR_SIBYL, ROBEL_AKBEL.

* Data · spell 936 L14733 · pool 5936 L867 · resistance 153 L123
* Spell list · 348 L1867 · 35 entries · cure, barwater@5, barstonra@5, protect@7, protectra@7, barwatera@9, cure_ii@11, baraera@13, shell@17, barfira@17, shellra@17, cure_iii@21, barblizzara@21, barthunder@25, barthundra@25, protect_ii@27, protectra_ii@27, shell_ii@37, shellra_ii@37, haste@40, cure_iv@41, protect_iii@47, protectra_iii@47, shell_iii@57, shellra_iii@57, cure_v@61, protect_iv@63, protectra_iv@63, shell_iv@68, shellra_iv@68, protect_v@75, shell_v@75, protectra_v@75, shellra_v@75, cure_vi@80
* TP list · 1051 L3844 → starburst (179), sunburst (180), spirit_taker (183), howling_moon_4 (3336)
* TP policy · L71 spawn MP <30% → ASAP, RANDOM / L73 otherwise → CLOSER_UNTIL_TP, HIGHEST, 3000
* Listeners · TAKE_DAMAGE L42–57 · WEAPONSKILL_USE L59–66
* Source TODOs · L16

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 22 | — | PARTY | HPP_LT 55 | MA HIGHEST CURE | 0 |
| 23 | — | PARTY | NOT_STATUS PROTECT | MA HIGHEST PROTECTRA | 0 |
| 24 | — | PARTY | NOT_STATUS SHELL | MA HIGHEST SHELLRA | 0 |
| 25 | — | PARTY | NOT_STATUS PROTECT | MA HIGHEST PROTECT | 0 |
| 26 | — | PARTY | NOT_STATUS SHELL | MA HIGHEST SHELL | 0 |
| 27 | — | PARTY | NOT_STATUS HASTE | MA HIGHEST HASTE | 0 |
| 29–34 | — | PARTY | STATUS CURSE_I OR STATUS CURSE_II OR STATUS BANE OR STATUS DOOM | MS SPECIFIC CURSNA | 0 |
| 35 | — | PARTY | STATUS PARALYSIS | MA SPECIFIC PARALYNA | 0 |
| 36 | — | PARTY | STATUS BLINDNESS | MA SPECIFIC BLINDNA | 0 |
| 37 | — | PARTY | STATUS SILENCE | MA SPECIFIC SILENA | 0 |
| 38 | — | PARTY | STATUS PETRIFICATION | MA SPECIFIC STONA | 0 |
| 39 | — | PARTY | STATUS DISEASE | MA SPECIFIC VIRUNA | 0 |

## kayeel_payeel

**BLM/SMN** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 976 L15133 · pool 5976 L907 · resistance 153 L123
* Spell list · 389 L2265 · 22 entries · no script spell requests · blizzard@17, thunder@21, blizzaga@32, thundaga@36, blizzard_ii@42, thunder_ii@46, freeze@50, burst@56, blizzaga_ii@57, thundaga_ii@61, blizzard_iii@64, thunder_iii@66, blizzaga_iii@71, thundaga_iii@73, blizzard_iv@74, thunder_iv@75, freeze_ii@75, burst_ii@75, thundaja@87, blizzard_v@89, thunder_v@92, blizzaja@93
* TP list · 1091, no active list
* TP policy · default ASAP, RANDOM

## king_of_hearts

**RDM/WHM** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 989 L15263 · pool 5989 L920 · resistance 61 L73
* Spell list · 402 L2501 · 37 entries · no script spell requests · dia, cure@2, protect@7, poisona@12, shell@17, paralyna@18, cure_ii@22, protect_ii@27, blindna@28, firaga@28, dia_ii@31, dispel@32, phalanx@33, shell_ii@37, silena@38, haste@40, refresh@41, cure_iii@42, protect_iii@47, firaga_ii@53, shell_iii@57, cursna@58, protect_iv@63, erase@64, viruna@68, shell_iv@68, firaga_iii@69, dia_iii@75, phalanx_ii@75, protect_v@77, stona@78, cure_iv@82, refresh_ii@82, shell_v@87, firaga_iv@90, temper@95, haste_ii@96
* TP list · 1104, no active list
* TP policy · default ASAP, RANDOM

## klara

**WAR** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 948 L14853 · pool 5948 L879 · resistance 149 L121
* Spell list · 0, none
* TP list · 1063, no active list
* TP policy · default ASAP, RANDOM

## koru_moru

**RDM** · rules · NO_MOVE L54 · auto-attack off L52

Convert below 5% MP and party Cure below 50%. Refresh avoids both Sublimation states on casters. Flurry avoids Haste. Phalanx II follows highest hate. Dispel, timed debuffs and single-target protections follow.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L57 · MobDeath L61. Teamwork messages for SHANTOTTO, SHANTOTTO_II, AJIDO_MARUJIDO.

* Data · spell 952 L14893 · pool 5952 L883 · resistance 153 L123
* Spell list · 364 L1946 · 29 entries · dia, cure@3, protect@7, slow@13, cure_ii@14, shell@17, cure_iii@26, protect_ii@27, dia_ii@31, dispel@32, distract@35, shell_ii@37, haste@40, refresh@41, protect_iii@47, cure_iv@48, flurry@48, shell_iii@57, protect_iv@63, shell_iv@68, dia_iii@75, slow_ii@75, phalanx_ii@75, protect_v@77, refresh_ii@82, distract_ii@85, shell_v@87, haste_ii@96, flurry_ii@96
* TP list · 1067, no active list
* TP policy · default ASAP, RANDOM

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 22 | — | SELF | MPP_LT 5 | JA SPECIFIC CONVERT | 0 |
| 24 | — | PARTY | HPP_LT 50 | MA HIGHEST CURE | 0 |
| 26 | — | MELEE | NOT_STATUS HASTE | MA HIGHEST HASTE | 0 |
| 28–32 | — | CASTER | NOT_STATUS REFRESH AND NOT_STATUS SUBLIMATION_ACTIVATED AND NOT_STATUS SUBLIMATION_COMPLETE | MA HIGHEST REFRESH | 0 |
| 34 | — | TANK | NOT_STATUS REFRESH | MA HIGHEST REFRESH | 0 |
| 36–39 | — | RANGED | NOT_STATUS FLURRY_II AND NOT_STATUS HASTE | MA HIGHEST FLURRY | 0 |
| 41 | — | TOP_ENMITY | NOT_STATUS PHALANX | MA SPECIFIC PHALANX_II | 0 |
| 43 | — | TARGET | STATUS_FLAG DISPELABLE | MA SPECIFIC DISPEL | 0 |
| 45 | — | TARGET | NOT_STATUS DIA | MA HIGHEST DIA | 60 |
| 46 | — | TARGET | NOT_STATUS SLOW | MA HIGHEST SLOW | 60 |
| 47 | — | TARGET | NOT_STATUS EVASION_DOWN | MA HIGHEST DISTRACT | 60 |
| 49 | — | PARTY | NOT_STATUS PROTECT | MA HIGHEST PROTECT | 0 |
| 50 | — | PARTY | NOT_STATUS SHELL | MA HIGHEST SHELL | 0 |

## kukki_chebukki

**BLM** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 961 L14983 · pool 5961 L892 · resistance 153 L123
* Spell list · 374 L2071 · 62 entries · no script spell requests · stone, water@5, aero@9, fire@13, stonega@15, shock@16, blizzard@17, rasp@18, waterga@19, choke@20, thunder@21, frost@22, aeroga@23, burn@24, stone_ii@26, drown@27, firaga@28, water_ii@30, sleepga@31, blizzaga@32, aero_ii@34, thundaga@36, fire_ii@38, stonega_ii@40, blizzard_ii@42, waterga_ii@44, thunder_ii@46, aeroga_ii@48, stone_iii@51, firaga_ii@53, water_iii@55, sleepga_ii@56, blizzaga_ii@57, aero_iii@59, thundaga_ii@61, fire_iii@62, stonega_iii@63, blizzard_iii@64, waterga_iii@65, thunder_iii@66, aeroga_iii@67, stone_iv@68, firaga_iii@69, water_iv@70, blizzaga_iii@71, aero_iv@72–82, fire_iv@73, thundaga_iii@73, blizzard_iv@74, thunder_iv@75, stone_v@77, water_v@80, stoneja@81, aero_v@83, waterja@84, fire_v@86, aeroja@87, thundaja@87, blizzard_v@89, firaja@90, thunder_v@92, blizzaja@93
* TP list · 1076, no active list
* TP policy · default ASAP, RANDOM

## kupipi

**WHM** · rules · NO_MOVE L57 · no Lua auto-attack override

First-Trust Windurst progression checks Sarutabaruta and prior state (L12–22). Emergency and waking rules precede routine healing, protections, cleanses, then timed debuffs. No auto-attack override.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L25 · MobDespawn L60 · MobDeath L64. Teamwork messages for SHANTOTTO, STAR_SIBYL.

* Data · spell 898 L14353 · pool 5898 L829 · resistance 153 L123
* Spell list · 310 L1419 · 27 entries · cure, poisona@6, paralyze@6, protectra@7, paralyna@9, cure_ii@11, slow@13, blindna@14, shellra@17, silena@19, cure_iii@21, protectra_ii@27, cursna@29, erase@32, viruna@34, shellra_ii@37, stona@39, cure_iv@41, flash@45, protectra_iii@47, shellra_iii@57, cure_v@61, protectra_iv@63, shellra_iv@68, protectra_v@75, shellra_v@75, cure_vi@80
* TP list · 1013 L3595 → starlight (163), moonlight (164)
* TP policy · default ASAP, RANDOM

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 31 | — | PARTY | HPP_LT 25 | MA HIGHEST CURE | 0 |
| 33 | — | PARTY | STATUS SLEEP_I | MA SPECIFIC CURE | 0 |
| 34 | — | PARTY | STATUS SLEEP_II | MA SPECIFIC CURE | 0 |
| 36 | — | PARTY | HPP_LT 75 | MA HIGHEST CURE | 0 |
| 38 | — | PARTY | NOT_STATUS PROTECT | MA HIGHEST PROTECTRA | 0 |
| 39 | — | PARTY | NOT_STATUS SHELL | MA HIGHEST SHELLRA | 0 |
| 41 | — | PARTY | STATUS POISON | MA SPECIFIC POISONA | 0 |
| 42 | — | PARTY | STATUS PARALYSIS | MA SPECIFIC PARALYNA | 0 |
| 43 | — | PARTY | STATUS BLINDNESS | MA SPECIFIC BLINDNA | 0 |
| 44 | — | PARTY | STATUS SILENCE | MA SPECIFIC SILENA | 0 |
| 45 | — | PARTY | STATUS PETRIFICATION | MA SPECIFIC STONA | 0 |
| 46 | — | PARTY | STATUS DISEASE | MA SPECIFIC VIRUNA | 0 |
| 47 | — | PARTY | STATUS CURSE_I | MA SPECIFIC CURSNA | 0 |
| 49 | — | SELF | STATUS_FLAG ERASABLE | MA SPECIFIC ERASE | 0 |
| 50 | — | PARTY | STATUS_FLAG ERASABLE | MA SPECIFIC ERASE | 0 |
| 52 | — | TARGET | NOT_STATUS PARALYSIS | MA HIGHEST PARALYZE | 60 |
| 53 | — | TARGET | NOT_STATUS SLOW | MA HIGHEST SLOW | 60 |
| 55 | — | TARGET | NOT_STATUS FLASH | MA SPECIFIC FLASH | 60 |

## kupofried

**GEO** · rules · NON_COMBAT L18 · auto-attack off L38

Passive EXP bonus with fixed subpower 20. No active healing or combat rule.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L41 · MobDeath L45.

* Data · spell 978 L15153 · pool 5978 L909 · resistance 185 L142
* Spell list · 0, none
* TP list · 1093, no active list
* TP policy · default ASAP, RANDOM
* NPC adjustments · L20 addMod(AURA_SIZE, 600) · L34 addStatusEffect(COLURE_ACTIVE, effectParams)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 36 | — | SELF | TIMER 5 AND RANDOM 45 | ANIM_STRING RANDOM_ANIMATION 4 | 0 |

## kuyin_hathdenna

**GEO** · rules · NON_COMBAT L33 · auto-attack off L57

Passive DEX and melee/ranged accuracy. Kit Empathizer changes the spawn message and adds one to the level input. Employment bonus stays zero.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L60 · MobDeath L64.

* Data · spell 950 L14873 · pool 5950 L881 · resistance 151 L122
* Spell list · 0, none
* TP list · 1065, no active list
* TP policy · default ASAP, RANDOM
* NPC adjustments · L35 addMod(AURA_SIZE, 600) · L53 addStatusEffect(COLURE_ACTIVE, effectParams)
* Source TODOs · L37

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 55 | — | SELF | TIMER 5 AND RANDOM 45 | ANIM_STRING RANDOM_ANIMATION 3 | 0 |

## lehko_habhoka

**THF/BLM** · rules · MELEE by default · no Lua auto-attack override

Burst first, then weakness-based damage outside resonance and independent ranged attempts.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L45 · MobDeath L49. Teamwork messages for ROMAA_MIHGO, ROBEL_AKBEL.

* Data · spell 922 L14593 · pool 5922 L853 · resistance 151 L122
* Spell list · 334 L1759 · 12 entries · stone@2, water@10, aero@18, fire@26, blizzard@34, thunder@42, stone_ii@52, water_ii@60, aero_ii@68, fire_ii@76, blizzard_ii@84, thunder_ii@92
* TP list · 1037 L3763 → inspirit (3230), debonair_rush (3231), iridal_pierce (3232), lunar_revolution (3233)
* TP policy · L29 ASAP, RANDOM
* Listeners · WEAPONSKILL_USE L31–36
* NPC adjustments · L42 addMod(MACC, power)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 21 | — | TARGET | MB_AVAILABLE 0 | MA MB_ELEMENT NONE | 0 |
| 23 | — | TARGET | NOT_SC_AVAILABLE 0 | MA BEST_AGAINST_TARGET 0 | 60 |
| 27 | — | TARGET | ALWAYS | RATTACK | 10 |

## leonoyne

**BLM/DRK** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 974 L15113 · pool 5974 L905 · resistance 145 L119
* Spell list · 387 L2257 · 4 entries · no script spell requests · ice_spikes@20, blizzaga@32, blizzaga_ii@57, blizzaga_iii@71
* TP list · 1089, no active list
* TP policy · default ASAP, RANDOM

## lhe_lhangavo

**MNK/WAR** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 964 L15013 · pool 5964 L895 · resistance 145 L119
* Spell list · 0, none
* TP list · 1079, no active list
* TP policy · default ASAP, RANDOM

## lhu_mhakaracca

**BST/WAR** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 943 L14803 · pool 5943 L874 · resistance 151 L122
* Spell list · 0, none
* TP list · 1058, no active list
* TP policy · default ASAP, RANDOM

## lilisette

**DNC** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23. Excludes LILISETTE_II.

* Data · spell 945 L14823 · pool 5945 L876 · resistance 484 L238
* Spell list · 0, none
* TP list · 1060, no active list
* TP policy · default ASAP, RANDOM

## lilisette_ii

**DNC** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23. Excludes LILISETTE.

* Data · spell 1013 L15483 · pool 6013 L944 · resistance 484 L238
* Spell list · 0, none
* TP list · 1128, no active list
* TP policy · default ASAP, RANDOM

## lion

**THF/NIN** · rules · MELEE by default · no Lua auto-attack override

Four intended interrupt rules use WS 3198. Ordinary rule dispatch has no WS arm. The TP skill list follows a separate code path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L36 · MobDeath L40. Excludes LION_II. Teamwork messages for ZEID, ALDO, GILGAMESH.

* Data · spell 907 L14443 · pool 5907 L838 · resistance 149 L121
* Spell list · 0, none
* TP list · 1022 L3661 → grapeshot_3198 (3198), pirate_pummel_3199 (3199), powder_keg_3200 (3200), walk_the_plank_3201 (3201)
* TP policy · L33 ASAP, RANDOM
* Source TODOs · L16

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 28 | — | TARGET | READYING_WS 0 | WS SPECIFIC 3198 | 0 |
| 29 | — | TARGET | READYING_MS 0 | WS SPECIFIC 3198 | 0 |
| 30 | — | TARGET | READYING_JA 0 | WS SPECIFIC 3198 | 0 |
| 31 | — | TARGET | CASTING_MA 0 | WS SPECIFIC 3198 | 0 |

## lion_ii

**THF/NIN** · rules · MELEE by default · no Lua auto-attack override

Shadow maintenance is the only gambit. The TP selector can wait until cap. Powder Keg listener is messaging.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L35 · MobDeath L39. Excludes LION. Teamwork messages for ZEID, PRISHE_II, LILISETTE_II, ARCIELA_II.

* Data · spell 1009 L15443 · pool 6009 L940 · resistance 149 L121
* Spell list · 418 L2663 · 2 entries · utsusemi_ichi@12, utsusemi_ni@37
* TP list · 1124 L4237 → grapeshot_3491 (3491), pirate_pummel_3492 (3492), powder_keg_3493 (3493), walk_the_plank_3494 (3494)
* TP policy · L32 CLOSER_UNTIL_TP, RANDOM, 3000
* Listeners · WEAPONSKILL_USE L23–28

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 30 | — | SELF | NOT_STATUS COPY_IMAGE | MA HIGHEST UTSUSEMI | 0 |

## luzaf

**COR/NIN** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 928 L14653 · pool 5928 L859 · resistance 145 L119
* Spell list · 0, none
* TP list · 1043, no active list
* TP policy · default ASAP, RANDOM

## maat

**MNK** · rules · MELEE by default · no Lua auto-attack override

Mantra whenever permitted, with a Bear Killer message listener. Default TP settings.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L29 · MobDeath L33. Excludes MAAT_UC.

* Data · spell 933 L14703 · pool 5933 L864 · resistance 149 L121
* Spell list · 0, none
* TP list · 1048 L3824 → bear_killer (3263), combo (3413), one_ilm_punch (3414), howling_fist (3415), dragon_kick (3416), asuran_fists_3417 (3417)
* TP policy · default ASAP, RANDOM
* Listeners · WEAPONSKILL_USE L21–26

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 19 | — | SELF | ALWAYS | JA SPECIFIC MANTRA | 0 |

## maat_uc

**MNK/WAR** · rules · MELEE by default · no Lua auto-attack override

Chakra below half HP, Counterstance under highest hate and Impetus. Master level 50 changes the TP policy.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L28 · MobDeath L32. Excludes MAAT.

* Data · spell 1006 L15413 · pool 6006 L937 · resistance 149 L121
* Spell list · 0, none
* TP list · 1121 L4222 → hollow_smite (3496)
* TP policy · L24 master lvl ≥ 50 → CLOSER_UNTIL_TP, HIGHEST, 3000
* Source TODOs · L17, L23

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 18 | — | SELF | HPP_LT 50 | JA SPECIFIC CHAKRA | 0 |
| 19 | — | SELF | HAS_TOP_ENMITY 0 | JA SPECIFIC COUNTERSTANCE | 0 |
| 20 | — | SELF | ALWAYS | JA SPECIFIC IMPETUS | 0 |

## makki_chebukki

**RNG** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 988 L15253 · pool 5988 L919 · resistance 153 L123
* Spell list · 0, none
* TP list · 1103, no active list
* TP policy · default ASAP, RANDOM

## margret

**RNG** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 962 L14993 · pool 5962 L893 · resistance 149 L121
* Spell list · 0, none
* TP list · 1077, no active list
* TP policy · default ASAP, RANDOM

## matsui_p

**NIN/BLM** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 1003 L15383 · pool 6003 L934 · resistance 153 L123
* Spell list · 0, none
* TP list · 0, none
* TP policy · default ASAP, RANDOM

## maximilian

**THF/WAR** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 975 L15123 · pool 5975 L906 · resistance 149 L121
* Spell list · 0, none
* TP list · 1090, no active list
* TP policy · default ASAP, RANDOM

## mayakov

**DNC** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 966 L15033 · pool 5966 L897 · resistance 149 L121
* Spell list · 0, none
* TP list · 1081, no active list
* TP policy · default ASAP, RANDOM

## mihli_aliapoh

**WHM** · rules · MELEE by default · no Lua auto-attack override

Record 934 on cast. Critical cures and waking precede Solace, routine cures, group protection, cleansing and timed debuffs. Retains melee movement.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L20 · MobDespawn L64 · MobDeath L68. Teamwork messages for RUGHADJEEN, GADALAR, NAJELITH, ZAZARG.

* Data · spell 909 L14463 · pool 5909 L840 · resistance 151 L122
* Spell list · 321 L1538 · 37 entries · cure, paralyze@4, poisona@6, protect@7, protectra@7, paralyna@9, cure_ii@11, slow@13, blindna@14, shell@17, shellra@17, silena@19, cure_iii@21, protect_ii@27, protectra_ii@27, cursna@29, esuna@32, erase@32, viruna@34, shell_ii@37, shellra_ii@37, stona@39, cure_iv@41, protect_iii@47, protectra_iii@47, shell_iii@57, shellra_iii@57, cure_v@61, protect_iv@63, protectra_iv@63, shell_iv@68, shellra_iv@68, protectra_v@75, shellra_v@75, protect_v@76, shell_v@76, cure_vi@80
* TP list · 1024 L3679 → brainshaker_1 (162), true_strike_1 (166), hexa_strike (168), scouring_bubbles_3203 (3203)
* TP policy · default ASAP, RANDOM
* Listeners · WEAPONSKILL_USE L54–61

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 28 | — | PARTY | HPP_LT 25 | MA HIGHEST CURE | 0 |
| 30 | — | PARTY | STATUS SLEEP_I | MA SPECIFIC CURE | 0 |
| 31 | — | PARTY | STATUS SLEEP_II | MA SPECIFIC CURE | 0 |
| 33 | — | SELF | NOT_STATUS AFFLATUS_SOLACE | JA SPECIFIC AFFLATUS_SOLACE | 0 |
| 35 | — | PARTY | HPP_LT 75 | MA HIGHEST CURE | 0 |
| 37 | — | PARTY | NOT_STATUS PROTECT | MA HIGHEST PROTECTRA | 0 |
| 38 | — | PARTY | NOT_STATUS SHELL | MA HIGHEST SHELLRA | 0 |
| 40 | — | PARTY | STATUS POISON | MA SPECIFIC POISONA | 0 |
| 41 | — | PARTY | STATUS PARALYSIS | MA SPECIFIC PARALYNA | 0 |
| 42 | — | PARTY | STATUS BLINDNESS | MA SPECIFIC BLINDNA | 0 |
| 43 | — | PARTY | STATUS SILENCE | MA SPECIFIC SILENA | 0 |
| 44 | — | PARTY | STATUS PETRIFICATION | MA SPECIFIC STONA | 0 |
| 45 | — | PARTY | STATUS DISEASE | MA SPECIFIC VIRUNA | 0 |
| 46 | — | PARTY | STATUS CURSE_I | MA SPECIFIC CURSNA | 0 |
| 48 | — | SELF | STATUS_FLAG ERASABLE | MA SPECIFIC ERASE | 0 |
| 49 | — | PARTY | STATUS_FLAG ERASABLE | MA SPECIFIC ERASE | 0 |
| 51 | — | TARGET | NOT_STATUS PARALYSIS | MA HIGHEST PARALYZE | 60 |
| 52 | — | TARGET | NOT_STATUS SLOW | MA HIGHEST SLOW | 60 |

## mildaurion

**PLD/WAR** · TP policy · MELEE by default · no Lua auto-attack override

No gambits. Applies MPP +100 and chooses an opener. The combined opener/closer behavior described in comments is absent.

MagicCastingCheck L13 · SpellCast L17 · MobSpawn L21 · MobDespawn L39 · MobDeath L43. Teamwork messages for PRISHE, ULMIA.

* Data · spell 971 L15083 · pool 5971 L902 · resistance 149 L121
* Spell list · 0, none
* TP list · 1086 L4039 → great_wheel (3470), light_blade_3 (3471), vortex (3472), stellar_burst_3473 (3473)
* TP policy · L36 OPENER, RANDOM
* Listeners · WEAPONSKILL_USE L27–32
* NPC adjustments · L34 addMod(MPP, 100)
* Source TODOs · L8

## mnejing

**PLD** · rules · MELEE by default · no Lua auto-attack override

Automaton skills handle hate, Flash, interrupts and dispel. Combat tick adds/removes 10 DEF and enmity for Nashmeira I. These are mob skills.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L60 · MobDeath L64.

* Data · spell 926 L14633 · pool 5926 L857 · resistance 364 L211
* Spell list · 0, none
* TP list · 1041 L3786 → chimera_ripper_automaton (1940), string_clipper_automaton (1941), shield_subverter (3245)
* TP policy · L57 CLOSER_UNTIL_TP, RANDOM, 1500
* Listeners · COMBAT_TICK L29–49
* NPC adjustments · L18 setMobMod(CAN_SHIELD_BLOCK, 1) · L19 setMobMod(CAN_PARRY, 3) · L21 setMod(SHIELD_MASTERY_TP, 40) · L22 setMod(SHIELDBLOCKRATE, 45) · L23 addMod(ENMITY, 15) · L24 addMod(DMG, -375) · L25 addMod(HPP, 20)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 51 | — | TARGET | ALWAYS | MS SPECIFIC PROVOKE_AUTOMATON | 30 |
| 52 | — | TARGET | NOT_STATUS FLASH | MS SPECIFIC FLASHBULB_AUTOMATON | 45 |
| 53 | — | TARGET | READYING_MS 0 | MS SPECIFIC SHIELD_BASH_AUTOMATON | 30 |
| 54 | — | TARGET | READYING_WS 0 | MS SPECIFIC SHIELD_BASH_AUTOMATON | 30 |
| 55 | — | TARGET | STATUS_FLAG DISPELABLE | MS SPECIFIC DISRUPTOR_AUTOMATON | 15 |

## monberaux

**PLD/RUN** · rules · NO_MOVE L138 · auto-attack off L126

Donation variables select spawn messaging, Final Elixir registration and alternate cleanse branches. Mix I uses the spawn-time randomInt(3,4) result. Retry timestamps are per rule. Both Holy Water branches pass 4242. Listeners decrement the master variable on use, zero TP on combat tick and rewrite the log category. No exhaustion recheck in that gambit.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L141 · MobDeath L145.

* Data · spell 999 L15363 · pool 5999 L930 · resistance 145 L119
* Spell list · 0, none
* TP list · 1114, no active list
* TP policy · default ASAP, RANDOM
* Listeners · WEAPONSKILL_USE L107–114 · COMBAT_TICK L129–131 · WEAPONSKILL_USE L134–136
* NPC adjustments · L45 setMod(MPP, -90) · L46 setMod(SLEEPRES, 100) · L47 setMod(LULLABYRES, 100) · L48 setMod(STATUSRES, 15)
* Source TODOs · L16, L17, L18

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 51 | — | PARTY | NOT_STATUS PROTECT | MS SPECIFIC 4255 (mix_guard_drink) | Mix I |
| 52 | — | PARTY | NOT_STATUS SHELL | MS SPECIFIC 4255 (mix_guard_drink) | Mix I |
| 56 | finalElixir ≠ 0 | PARTY | STATUS SLEEP_I | MS SPECIFIC 4231 (mix_final_elixir) | Mix I |
| 60 | — | PARTY | HPP_LT 40 | MS SPECIFIC 4237 (mix_max_potion) | Mix I |
| 61 | — | PARTY | HPP_LT 55 | MS SPECIFIC 4236 (max_potion) | Mix I |
| 65 | monbAoe = 0 | PARTY | STATUS BLINDNESS | MS SPECIFIC 4248 (mix_eye_drops_4248) | Mix I |
| 66 | monbAoe = 0 | PARTY | STATUS POISON | MS SPECIFIC 4246 (mix_antidote_4246) | Mix I |
| 67 | monbAoe = 0 | PARTY | STATUS SILENCE | MS SPECIFIC 4249 (mix_echo_drops_4249) | Mix I |
| 68 | monbAoe = 0 | PARTY | STATUS PARALYSIS | MS SPECIFIC 4247 (mix_para_b_gone_4247) | Mix I |
| 69 | monbAoe = 0 | PARTY | STATUS_FLAG ERASABLE | MS SPECIFIC 4253 (mix_panaceam1_4253) | Mix I |
| 70 | monbAoe = 0 | PARTY | STATUS PLAGUE | MS SPECIFIC 4251 (mix_vaccine_4251) | Mix I |
| 71 | monbAoe = 0 | PARTY | STATUS PETRIFICATION | MS SPECIFIC 4252 (mix_gold_needle_4252) | Mix I |
| 72–74 | monbAoe = 0 | PARTY | STATUS CURSE_I OR STATUS CURSE_II OR STATUS BANE OR STATUS DOOM | MS SPECIFIC 4242 (mix_holy_water) | Mix I |
| 78 | monbAoe ≠ 0 | PARTY | STATUS BLINDNESS | MS SPECIFIC 4240 (mix_eye_drops) | Mix I |
| 79 | monbAoe ≠ 0 | PARTY | STATUS POISON | MS SPECIFIC 4238 (mix_antidote) | Mix I |
| 80 | monbAoe ≠ 0 | PARTY | STATUS SILENCE | MS SPECIFIC 4241 (mix_echo_drops) | Mix I |
| 81 | monbAoe ≠ 0 | PARTY | STATUS PARALYSIS | MS SPECIFIC 4239 (mix_para_b_gone) | Mix I |
| 82 | monbAoe ≠ 0 | PARTY | STATUS_FLAG ERASABLE | MS SPECIFIC 4245 (mix_panaceam1) | Mix I |
| 83 | monbAoe ≠ 0 | PARTY | STATUS PLAGUE | MS SPECIFIC 4243 (mix_vaccine) | Mix I |
| 84 | monbAoe ≠ 0 | PARTY | STATUS PETRIFICATION | MS SPECIFIC 4244 (mix_gold_needle) | Mix I |
| 85–87 | monbAoe ≠ 0 | PARTY | STATUS CURSE_I OR STATUS CURSE_II OR STATUS BANE OR STATUS DOOM | MS SPECIFIC 4242 (mix_holy_water) | Mix I |
| 92 | — | PARTY | NOT_STATUS REGEN | MS SPECIFIC 4257 (mix_life_water) | 60 |
| 93 | — | PARTY | NOT_STATUS STR_BOOST | MS SPECIFIC 4261 (mix_samsons_strength) | 60 |
| 94 | — | PARTY | NOT_STATUS MAGIC_DEF_BOOST | MS SPECIFIC 4259 (mix_dragon_shield) | 60 |
| 95 | — | CASTER | NOT_STATUS MAGIC_ATK_BOOST | MS SPECIFIC 4258 (mix_elemental_power) | 60 |
| 96 | — | TARGET | ALWAYS | MS SPECIFIC 4260 (mix_dark_potion) | 60 |
| 99 | — | CASTER | MPP_LT 50 | MS SPECIFIC 4254 (mix_dry_ether_concoction) | 90 |
| 102 | — | PARTY | HPP_LT 65 | MS SPECIFIC 4235 (hyper_potion) | Mix I |

## moogle

**GEO** · rules · NON_COMBAT L20 · auto-attack off L40

Passive Refresh and magic skill-up rate. Timed animation only.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L43 · MobDeath L47. Teamwork messages for FABLINIX.

* Data · spell 931 L14683 · pool 5931 L862 · resistance 185 L142
* Spell list · 0, none
* TP list · 1046, no active list
* TP policy · default ASAP, RANDOM
* NPC adjustments · L22 addMod(AURA_SIZE, 600) · L36 addStatusEffect(COLURE_ACTIVE, effectParams)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 38 | — | SELF | TIMER 5 AND RANDOM 45 | ANIM_STRING RANDOM_ANIMATION 5 | 0 |

## morimar

**BST** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 990 L15273 · pool 5990 L921 · resistance 149 L121
* Spell list · 0, none
* TP list · 1105, no active list
* TP policy · default ASAP, RANDOM

## mumor

**DNC/WAR** · rules · MELEE by default · no Lua auto-attack override

Uka toggles +10 Samba duration. Steps and interrupts precede Samba logic. L68 puts JA in the predicate argument and reaction 0 in the action, which has no ordinary dispatch. The undead and best-samba branches are separate.

MagicCastingCheck L16 · SpellCast L20 · MobSpawn L24 · MobDespawn L78 · MobDeath L82. Excludes MUMOR_II. Teamwork messages for UKA_TOTLIHN, ULLEGORE.

* Data · spell 946 L14833 · pool 5946 L877 · resistance 149 L121
* Spell list · 0, none
* TP list · 1061 L3905 → skullbreaker_1 (165)
* TP policy · default ASAP, RANDOM
* Listeners · COMBAT_TICK L31–48

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 51 | — | SELF | NOT_STATUS SABER_DANCE | JA SPECIFIC SABER_DANCE | 0 |
| 54 | — | TARGET | NOT_STATUS WEAKENED_DAZE_5 | JA SPECIFIC STUTTER_STEP | 0 |
| 55 | — | TARGET | READYING_WS 0 | JA SPECIFIC VIOLENT_FLOURISH | 0 |
| 56 | — | TARGET | READYING_MS 0 | JA SPECIFIC VIOLENT_FLOURISH | 0 |
| 57 | — | TARGET | READYING_JA 0 | JA SPECIFIC VIOLENT_FLOURISH | 0 |
| 58 | — | TARGET | CASTING_MA 0 | JA SPECIFIC VIOLENT_FLOURISH | 0 |
| 68 | master WHM/RDM/SCH/PLD | SELF | NO_SAMBA JA | 0 SPECIFIC HASTE_SAMBA | 0 |
| 73 | — | TARGET | IS_ECOSYSTEM UNDEAD | JA SPECIFIC HASTE_SAMBA | 0 |
| 75 | — | SELF | NO_SAMBA 0 | JA BEST_SAMBA DRAIN_SAMBA | 0 |

## mumor_ii

**BLM** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23. Excludes MUMOR.

* Data · spell 1015 L15503 · pool 6015 L946 · resistance 149 L121
* Spell list · 424 L2707 · 55 entries · no script spell requests · stone, water@5, aero@9, fire@13, stonega@15, blizzard@17, waterga@19, thunder@21, aeroga@23, stone_ii@26, firaga@28, water_ii@30, blizzaga@32, aero_ii@34, thundaga@36, fire_ii@38, stonega_ii@40, blizzard_ii@42, waterga_ii@44, stun@45, thunder_ii@46, aeroga_ii@48, stone_iii@51, firaga_ii@53, water_iii@55, blizzaga_ii@57, aero_iii@59, thundaga_ii@61, fire_iii@62, stonega_iii@63, blizzard_iii@64, waterga_iii@65, thunder_iii@66, aeroga_iii@67, stone_iv@68, firaga_iii@69, water_iv@70, blizzaga_iii@71, aero_iv@72–82, fire_iv@73, thundaga_iii@73, blizzard_iv@74, thunder_iv@75, stone_v@77, water_v@80, stoneja@81, aero_v@83, waterja@84, fire_v@86, aeroja@87, thundaja@87, blizzard_v@89, firaja@90, thunder_v@92, blizzaja@93
* TP list · 1130, no active list
* TP policy · default ASAP, RANDOM

## naja_salaheem

**MNK/WAR** · rules · MELEE by default · no Lua auto-attack override

Focus and Dodge precede Counterstance when holding highest hate.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L38 · MobDeath L42. Excludes NAJA_UC. Teamwork messages for GESSHO, RONGELOUTS, ABQUHBAH.

* Data · spell 912 L14493 · pool 5912 L843 · resistance 151 L122
* Spell list · 0, none
* TP list · 1027 L3700 → true_strike_1 (166), hexa_strike (168), black_halo (169), peacebreaker (3215)
* TP policy · L22 ASAP, RANDOM
* Listeners · WEAPONSKILL_USE L24–29

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 31 | — | SELF | ALWAYS | JA SPECIFIC FOCUS | 0 |
| 33 | — | SELF | ALWAYS | JA SPECIFIC DODGE | 0 |
| 35 | — | SELF | HAS_TOP_ENMITY 0 | JA SPECIFIC COUNTERSTANCE | 0 |

## naja_uc

**THF/WAR** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23. Excludes NAJA_SALAHEEM.

* Data · spell 1008 L15433 · pool 6008 L939 · resistance 151 L122
* Spell list · 0, none
* TP list · 1123, no active list
* TP policy · default ASAP, RANDOM

## najelith

**RNG** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 929 L14663 · pool 5929 L860 · resistance 149 L121
* Spell list · 0, none
* TP list · 1044, no active list
* TP policy · default ASAP, RANDOM

## naji

**WAR** · rules · MELEE by default · no Lua auto-attack override

First-Trust Bastok progression checks Gustaberg and prior state (L12–22). Provoke requires another actor to have highest hate.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L25 · MobDespawn L33 · MobDeath L37. Teamwork messages for AYAME.

* Data · spell 897 L14343 · pool 5897 L828 · resistance 149 L121
* Spell list · 0, none
* TP list · 1012 L3588 → burning_blade_1 (33), red_lotus_blade_1 (34), vorpal_blade_1 (40)
* TP policy · default ASAP, RANDOM

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 30 | — | SELF | NOT_HAS_TOP_ENMITY 0 | JA SPECIFIC PROVOKE | 0 |

## nanaa_mihgo

**THF** · rules · MELEE by default · no Lua auto-attack override

Despoil is unconditional against the battle target. The opener uses the highest selector.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L25 · MobDeath L29. Teamwork messages for ROMAA_MIHGO.

* Data · spell 901 L14383 · pool 5901 L832 · resistance 151 L122
* Spell list · 0, none
* TP list · 1016 L3620 → wasp_sting_1 (16), dancing_edge (23), king_cobra_clamp (3189)
* TP policy · L22 OPENER, HIGHEST

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 20 | — | TARGET | ALWAYS | JA SPECIFIC DESPOIL | 0 |

## nashmeira

**PUP/WHM** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. At ≥1000 TP the default selector can draw from the list below.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23. Excludes NASHMEIRA_II.

* Data · spell 923 L14603 · pool 5923 L854 · resistance 149 L121
* Spell list · 335 L1775 · 12 entries · no script spell requests · cure@2, poisona@12, paralyna@18, cure_ii@22, blindna@28, silena@38, cure_iii@42, cursna@58, erase@64, viruna@68, stona@78, cure_iv@82
* TP list · 1038 L3771 → imperial_authority (3243)
* TP policy · default ASAP, RANDOM

## nashmeira_ii

**WHM/PUP** · rules · MELEE by default · no Lua auto-attack override

Cure below 75%, then Curaga below 50% on one qualifying member. No injured-member count. Cleanses follow.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L50 · MobDeath L54. Excludes NASHMEIRA. Teamwork messages for LILISETTE_II, ARCIELA_II, IROHA_II, LION_II, PRISHE_II.

* Data · spell 1012 L15473 · pool 6012 L943 · resistance 149 L121
* Spell list · 421 L2684 · 19 entries · cure, poisona@6, paralyna@9, cure_ii@11, blindna@14, curaga@16, silena@19, cure_iii@21, cursna@29, curaga_ii@31, erase@32, viruna@34, stona@39, cure_iv@41, curaga_iii@51, cure_v@61, curaga_iv@71, cure_vi@80, curaga_v@91
* TP list · 1127 L4257 → imperial_authority (3243)
* TP policy · L47 ASAP, RANDOM
* Listeners · WEAPONSKILL_USE L40–45
* Source TODOs · L25

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 24 | — | PARTY | HPP_LT 75 | MA HIGHEST CURE | 0 |
| 27 | — | PARTY | HPP_LT 50 | MA HIGHEST CURAGA | 0 |
| 29 | — | PARTY | STATUS POISON | MA SPECIFIC POISONA | 0 |
| 30 | — | PARTY | STATUS PARALYSIS | MA SPECIFIC PARALYNA | 0 |
| 31 | — | PARTY | STATUS BLINDNESS | MA SPECIFIC BLINDNA | 0 |
| 32 | — | PARTY | STATUS SILENCE | MA SPECIFIC SILENA | 0 |
| 33 | — | PARTY | STATUS PETRIFICATION | MA SPECIFIC STONA | 0 |
| 34 | — | PARTY | STATUS DISEASE | MA SPECIFIC VIRUNA | 0 |
| 35 | — | PARTY | STATUS CURSE_I | MA SPECIFIC CURSNA | 0 |
| 37 | — | SELF | STATUS_FLAG ERASABLE | MA SPECIFIC ERASE | 0 |
| 38 | — | PARTY | STATUS_FLAG ERASABLE | MA SPECIFIC ERASE | 0 |

## noillurie

**SAM/PLD** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 942 L14793 · pool 5942 L873 · resistance 145 L119
* Spell list · 354 L1906 · 4 entries · no script spell requests · cure@2, cure_ii@22, cure_iii@42, cure_iv@82
* TP list · 1057, no active list
* TP policy · default ASAP, RANDOM

## ovjang

**RDM** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 925 L14623 · pool 5925 L856 · resistance 366 L212
* Spell list · 337 L1791 · 28 entries · no script spell requests · stone@4, paralyze@6, water@9, slow@13, aero@14, silence@18, fire@19, blizzard@24, thunder@29, dispel@32, stone_ii@35, water_ii@40, aero_ii@45, fire_ii@50, blizzard_ii@55, thunder_ii@60, stone_iii@65, water_iii@67, aero_iii@69, fire_iii@71, blizzard_iii@73, thunder_iii@75, stone_iv@77, water_iv@80, aero_iv@83, fire_iv@86, blizzard_iv@89, thunder_iv@92
* TP list · 1040, no active list
* TP policy · default ASAP, RANDOM

## pieuje_uc

**WHM** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 953 L14903 · pool 5953 L884 · resistance 145 L119
* Spell list · 365 L1979 · 32 entries · no script spell requests · cure, poisona@6, protectra@7, paralyna@9, cure_ii@11, blindna@14, shellra@17, silena@19, cure_iii@21, regen@21, protectra_ii@27, cursna@29, esuna@32, erase@32, viruna@34, shellra_ii@37, stona@39, haste@40, cure_iv@41, regen_ii@44, flash@45, protectra_iii@47, auspice@55, shellra_iii@57, cure_v@61, protectra_iv@63, regen_iii@66, shellra_iv@68, protectra_v@75, shellra_v@75, cure_vi@80, regen_iv@86
* TP list · 1068, no active list
* TP policy · default ASAP, RANDOM

## prishe

**MNK/WHM** · rules · MELEE by default · no Lua auto-attack override

Only a party emergency Cure below 25%.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L27 · MobDeath L31. Excludes PRISHE_II. Teamwork messages for ULMIA, CHERUKIKI, KUKKI_CHEBUKKI, MAKKI_CHEBUKKI, MILDAURION.

* Data · spell 913 L14503 · pool 5913 L844 · resistance 145 L119
* Spell list · 325 L1626 · 4 entries · cure@2, cure_ii@22, cure_iii@42, cure_iv@82
* TP list · 1028 L3709 → nullifying_dropkick (3234), auroral_uppercut (3235), knuckle_sandwich_3236 (3236)
* TP policy · default ASAP, RANDOM

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 24 | — | PARTY | HPP_LT 25 | MA HIGHEST CURE | 0 |

## prishe_ii

**WHM/MNK** · rules · MELEE by default · no Lua auto-attack override

Psychoanima below 35% self HP. State-exit handler removes that rule by ID without testing wasExecuted. Curaga handles critical party HP or sleep. Hysteroanima logic is commented out.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L60 · MobDeath L64. Excludes PRISHE. Teamwork messages for TENZEN_II, NASHMEIRA_II, LILISETTE_II, ARCIELA_II, IROHA_II.

* Data · spell 1011 L15463 · pool 6011 L942 · resistance 145 L119
* Spell list · 420 L2675 · 5 entries · curaga@16, curaga_ii@31, curaga_iii@51, curaga_iv@71, curaga_v@91
* TP list · 1126 L4250 → nullifying_dropkick (3234), auroral_uppercut (3235), knuckle_sandwich_3236 (3236)
* TP policy · L57 ASAP, RANDOM
* Listeners · WEAPONSKILL_USE L38–43 · WEAPONSKILL_STATE_EXIT L45–55
* Source TODOs · L27, L34

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 26 | — | SELF | HPP_LT 35 | MS SPECIFIC PSYCHOANIMA | 0 |
| 30 | — | PARTY | HPP_LT 25 | MA HIGHEST CURAGA | 0 |
| 31 | — | PARTY | STATUS SLEEP_I | MA SPECIFIC CURAGA | 0 |
| 32 | — | PARTY | STATUS SLEEP_II | MA SPECIFIC CURAGA | 0 |

## qultada

**COR** · rules · MELEE by default · no Lua auto-attack override

Party roll checks followed by repeated ranged attempts. Opener timing is explicit. No override disabling melee.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L34 · MobDeath L38.

* Data · spell 967 L15043 · pool 5967 L898 · resistance 145 L119
* Spell list · 0, none
* TP list · 1082 L4011 → burning_blade_1 (33), savage_blade_1 (42), sniper_shot_1 (210), detonator_1 (215)
* TP policy · L25 OPENER, RANDOM
* NPC adjustments · L31 addMod(MACC, power)
* Source TODOs · L24

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 18 | — | PARTY | NOT_STATUS CORSAIRS_ROLL | JA SPECIFIC CORSAIRS_ROLL | 0 |
| 19 | — | PARTY | NOT_STATUS CHAOS_ROLL | JA SPECIFIC CHAOS_ROLL | 0 |
| 21 | — | TARGET | ALWAYS | RATTACK | 10 |

## rahal

**PLD/WAR** · rules · MELEE by default · no Lua auto-attack override

Hate response and OR-group Shield Bash interrupt, then master-conditioned Berserk, personal Sentinel, emergency healing and buffs. Flash uses ALWAYS despite the FLASH argument.

MagicCastingCheck L14 · SpellCast L18 · MobSpawn L22 · MobDespawn L63 · MobDeath L67. Teamwork messages for TRION, CURILLA, EXCENMILLE, EXCENMILLE_S.

* Data · spell 951 L14883 · pool 5951 L882 · resistance 145 L119
* Spell list · 363 L1935 · 7 entries · cure@5, cure_ii@17, cure_iii@30, flash@37, cure_iv@55, phalanx@77, enlight@85
* TP list · 1066 L3930 → fast_blade_1 (32), seraph_blade_1 (37), swift_blade (41), savage_blade_1 (42)
* TP policy · L60 CLOSER_UNTIL_TP, HIGHEST, 2500
* NPC adjustments · L31 addMod(ENMITY, 10) · L32 addMod(DMG, -500) · L33 addMod(HPP, 10)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 38 | lvl ≥ 10 | SELF | NOT_HAS_TOP_ENMITY 0 | JA SPECIFIC PROVOKE | 0 |
| 42–46 | lvl ≥ 15 | TARGET | CASTING_MA 0 OR READYING_JA 0 OR READYING_MS 0 OR READYING_WS 0 | JA SPECIFIC SHIELD_BASH | 0 |
| 50 | lvl ≥ 30 | MASTER | NOT_STATUS BERSERK | JA SPECIFIC BERSERK | 0 |
| 51 | lvl ≥ 30 | SELF | HPP_LT 35 | JA SPECIFIC SENTINEL | 0 |
| 54 | — | PARTY | HPP_LT 33 | MA HIGHEST CURE | 0 |
| 55 | — | SELF | NOT_STATUS ENLIGHT | MA HIGHEST ENLIGHT | 0 |
| 56 | — | SELF | NOT_STATUS PHALANX | MA HIGHEST PHALANX | 0 |
| 57 | — | TARGET | ALWAYS FLASH | MA SPECIFIC FLASH | 0 |
| 58 | — | PARTY | STATUS SLEEP_I | MA SPECIFIC CURE | 0 |

## rainemard

**RDM** · rules · MELEE by default · no Lua auto-attack override

Fixed Enfire and timed Distract. Maintains personal enhancements and explicitly targets Curilla for Haste, Phalanx II and Refresh.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L39 · MobDeath L43. Teamwork messages for CURILLA.

* Data · spell 920 L14573 · pool 5920 L851 · resistance 145 L119
* Spell list · 332 L1720 · 26 entries · protect@7, enthunder@16, shell@17, enstone@18, enaero@20, enblizzard@22, enfire@24, protect_ii@27, enwater@27, phalanx@33, phalanx_ii@33, distract@35, shell_ii@37, haste@40, refresh@41, frazzle@42, protect_iii@47, shell_iii@57, protect_iv@63, shell_iv@68, protect_v@77, refresh_ii@82, distract_ii@85, shell_v@87, frazzle_ii@92, haste_ii@96
* TP list · 1035 L3750 → burning_blade_1 (33), red_lotus_blade_1 (34), vorpal_blade_1 (40), savage_blade_1 (42)
* TP policy · default ASAP, RANDOM
* Source TODOs · L20

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 21 | — | SELF | NOT_STATUS ENFIRE | MA SPECIFIC ENFIRE | 0 |
| 23 | — | TARGET | NOT_STATUS EVASION_DOWN | MA HIGHEST DISTRACT | 60 |
| 25 | — | SELF | NOT_STATUS PHALANX | MA HIGHEST PHALANX | 0 |
| 26 | — | SELF | NOT_STATUS HASTE | MA HIGHEST HASTE | 0 |
| 27 | — | SELF | NOT_STATUS REFRESH | MA SPECIFIC REFRESH | 0 |
| 30 | — | CURILLA | NOT_STATUS HASTE | MA HIGHEST HASTE | 0 |
| 31 | — | CURILLA | NOT_STATUS PHALANX | MA SPECIFIC PHALANX_II | 0 |
| 32 | — | CURILLA | NOT_STATUS REFRESH | MA SPECIFIC REFRESH | 0 |
| 35 | — | SELF | NOT_STATUS PROTECT | MA HIGHEST PROTECT | 0 |
| 36 | — | SELF | NOT_STATUS SHELL | MA HIGHEST SHELL | 0 |

## robel_akbel

**BLM/SMN** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 977 L15143 · pool 5977 L908 · resistance 153 L123
* Spell list · 390 L2291 · 55 entries · no script spell requests · stone, water@5, aero@9, fire@13, stonega@15, blizzard@17, waterga@19, thunder@21, aeroga@23, stone_ii@26, firaga@28, water_ii@30, blizzaga@32, aero_ii@34, thundaga@36, fire_ii@38, stonega_ii@40, blizzard_ii@42, waterga_ii@44, stun@45, thunder_ii@46, aeroga_ii@48, stone_iii@51, firaga_ii@53, water_iii@55, blizzaga_ii@57, aero_iii@59, thundaga_ii@61, fire_iii@62, stonega_iii@63, blizzard_iii@64, waterga_iii@65, thunder_iii@66, aeroga_iii@67, stone_iv@68, firaga_iii@69, water_iv@70, blizzaga_iii@71, aero_iv@72–82, fire_iv@73, thundaga_iii@73, blizzard_iv@74, thunder_iv@75, stone_v@77, water_v@80, stoneja@81, aero_v@83, waterja@84, fire_v@86, aeroja@87, thundaja@87, blizzard_v@89, firaja@90, thunder_v@92, blizzaja@93
* TP list · 1092, no active list
* TP policy · default ASAP, RANDOM

## romaa_mihgo

**THF/WAR** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 949 L14863 · pool 5949 L880 · resistance 151 L122
* Spell list · 0, none
* TP list · 1064, no active list
* TP policy · default ASAP, RANDOM

## rongelouts

**WAR** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 973 L15103 · pool 5973 L904 · resistance 145 L119
* Spell list · 0, none
* TP list · 1088, no active list
* TP policy · default ASAP, RANDOM

## rosulatia

**BLM** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 985 L15223 · pool 5985 L916 · resistance 455 L222
* Spell list · 398 L2425 · 8 entries · no script spell requests · stone, stonega@15, stone_ii@26, stonega_ii@40, stone_iii@51, stonega_iii@63, stone_iv@68, stone_v@77
* TP list · 1100, no active list
* TP policy · default ASAP, RANDOM

## rughadjeen

**PLD** · rules · MELEE by default · no Lua auto-attack override

Undead checks for Holy Circle and Holy. Any of four other generals toggles DMG −2900. Raise requires the dead candidate to have ≥200% MP, unreachable with ordinary capped MP.

MagicCastingCheck L13 · SpellCast L17 · MobSpawn L21 · MobDespawn L119 · MobDeath L123. Teamwork messages for NASHMEIRA, GADALAR, NAJELITH, ZAZARG, MIHLI_ALIAPOH.

* Data · spell 960 L14973 · pool 5960 L891 · resistance 145 L119
* Spell list · 373 L2060 · 7 entries · cure, cure_ii@11, cure_iii@21, flash@37, cure_iv@41, raise@50, holy@55
* TP list · 1075 L3973 → power_slash_1 (49), sickle_moon_1 (54), ground_strike (56), victory_beacon_trust (3237)
* TP policy · L107 ASAP, RANDOM, 1000
* Listeners · COMBAT_TICK L47–83 · WEAPONSKILL_USE L109–116
* NPC adjustments · L30 addMod(FASTCAST, 30) · L31 addMod(CURE_POTENCY_RCVD, 30) · L32 addMod(TRIPLE_ATTACK, 3) · L33 addMod(DMG, -500) · L34 addMod(HPP, 20) · L35 addMod(MPP, 20) · L41 addMod(ENSPELL, FIRE) · L42 addMod(ENSPELL_DMG, potency) · L43 addMod(ENSPELL_CHANCE, 33)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 86 | lvl ≥ 5 | TARGET | IS_ECOSYSTEM UNDEAD | JA SPECIFIC HOLY_CIRCLE | 0 |
| 90 | lvl ≥ 30 | SELF | NOT_STATUS SENTINEL | JA SPECIFIC SENTINEL | 0 |
| 94 | lvl ≥ 50 | SELF | MPP_LT 50 AND TP_GTE 1000 | JA SPECIFIC CHIVALRY | 0 |
| 98 | lvl ≥ 75 | TARGET | NOT_STATUS FLASH | JA SPECIFIC DIVINE_EMBLEM | 0 |
| 101 | — | TARGET | NOT_STATUS FLASH | MA SPECIFIC FLASH | 0 |
| 102 | — | PARTY | HPP_LT 75 | MA HIGHEST CURE | 0 |
| 103 | — | PARTY_DEAD | MPP_GTE 200 | MA HIGHEST RAISE | 0 |
| 104 | — | TARGET | IS_ECOSYSTEM UNDEAD | MA SPECIFIC HOLY | 0 |
| 105 | — | PARTY | STATUS SLEEP_I | MA SPECIFIC CURE | 0 |

## sakura

**GEO** · rules · NON_COMBAT L18 · auto-attack off L38

Passive Regen and combat skill-up rate. Animation timer does not control the aura.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L41 · MobDeath L45.

* Data · spell 927 L14643 · pool 5927 L858 · resistance 55 L68
* Spell list · 0, none
* TP list · 1042, no active list
* TP policy · default ASAP, RANDOM
* NPC adjustments · L20 addMod(AURA_SIZE, 600) · L34 addStatusEffect(COLURE_ACTIVE, effectParams)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 36 | — | SELF | TIMER 5 AND RANDOM 45 | ANIM_STRING RANDOM_ANIMATION 4 | 0 |

## selhteus

**PLD** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 979 L15163 · pool 5979 L910 · resistance 477 L234
* Spell list · 0, none
* TP list · 1094, no active list
* TP policy · default ASAP, RANDOM

## semih_lafihna

**RNG/WAR** · rules · LONG_RANGE L46 · auto-attack off L40

Ranged buffs and attacks limited by the controller’s delay. Store TP +86 is an NPC approximation. Stealth Shot is disabled.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L49 · MobDeath L53. Teamwork messages for STAR_SIBYL, AJIDO_MARUJIDO.

* Data · spell 940 L14773 · pool 5940 L871 · resistance 151 L122
* Spell list · 0, none
* TP list · 1055 L3872 → sidewinder (3487), arching_arrow_3488 (3488), stellar_arrow (3489), lux_arrow (3490)
* TP policy · default ASAP, RANDOM
* Listeners · WEAPONSKILL_USE L30–35
* NPC adjustments · L44 addMod(STORETP, 86)
* Source TODOs · L27

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 21 | — | SELF | NOT_STATUS BARRAGE | JA SPECIFIC BARRAGE | 0 |
| 23 | — | SELF | NOT_STATUS SHARPSHOT | JA SPECIFIC SHARPSHOT | 0 |
| 25 | — | SELF | NOT_STATUS DOUBLE_SHOT | JA SPECIFIC DOUBLE_SHOT | 0 |
| 38 | — | TARGET | ALWAYS | RATTACK | 0 |

## shantotto

**BLM** · rules · NO_MOVE L34 · auto-attack off L32

Burst matching and a minute fallback only without resonance. Magic attack/accuracy scale with level divided by ten.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L37 · MobDeath L41. Excludes SHANTOTTO_II. Teamwork messages for AJIDO_MARUJIDO, STAR_SIBYL, KORU_MORU, KING_OF_HEARTS.

* Data · spell 896 L14333 · pool 5896 L827 · resistance 153 L123
* Spell list · 308 L1385 · 30 entries · stone, water@5, aero@9, fire@13, blizzard@17, thunder@21, stone_ii@26, water_ii@30, aero_ii@34, fire_ii@38, blizzard_ii@42, thunder_ii@46, stone_iii@51, water_iii@55, aero_iii@59, fire_iii@62, blizzard_iii@64, thunder_iii@66, stone_iv@68, water_iv@70, aero_iv@72, fire_iv@73, blizzard_iv@74, thunder_iv@75, stone_v@77, water_v@80, aero_v@83, fire_v@86, blizzard_v@89, thunder_v@92
* TP list · 1011, no active list
* TP policy · default ASAP, RANDOM
* NPC adjustments · L28 addMod(MATT, power) · L29 addMod(MACC, power) · L30 addMod(HASTE_MAGIC, 1000)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 23 | — | TARGET | MB_AVAILABLE 0 | MA MB_ELEMENT NONE | 0 |
| 25 | — | TARGET | NOT_SC_AVAILABLE 0 | MA HIGHEST NONE | 60 |

## shantotto_ii

**BLM** · rules · NO_MOVE L58 · no Lua auto-attack override

Burst matching with shorter fallback, level-scaled damage, accuracy workaround and alternate melee list. Skill and spell listeners provide messages. Closer ceiling 2500.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L61 · MobDeath L65. Excludes SHANTOTTO.

* Data · spell 1019 L15543 · pool 6019 L950 · resistance 153 L123
* Spell list · 428 L2837 · 6 entries · stone, water@5, fire@9, aero@9, blizzard@17, thunder@21
* TP list · 1134 L4292 → final_exam (3740), doctors_orders (3741), empirical_research (3742), lesson_in_pain (3743)
* TP policy · L41 CLOSER_UNTIL_TP, HIGHEST, 2500
* Listeners · WEAPONSKILL_USE L43–48 · MAGIC_USE L51–56
* NPC adjustments · L25 addMod(MATT, power) · L26 addMod(MACC, power) · L27 addMod(HASTE_MAGIC, 1000) · L30 addMod(MAGIC_DAMAGE, spellDamage) · L34 addMod(ACC, 1000) · L37 setMobSkillAttack(TRUST_SHANTOTTO_II_MELEE)
* Source TODOs · L33, L39

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 18 | — | TARGET | MB_AVAILABLE 0 | MA MB_ELEMENT NONE | 0 |
| 19 | — | TARGET | NOT_SC_AVAILABLE 0 | MA HIGHEST NONE | 45 |

## shikaree_z

**DRG/WHM** · rules · MELEE by default · no Lua auto-attack override

Self and master Slow/Haste before party waking, cleansing and healing. Dragon-specific circle, jumps and Super Jump under highest hate.

MagicCastingCheck L15 · SpellCast L19 · MobSpawn L23 · MobDespawn L57 · MobDeath L61.

* Data · spell 915 L14523 · pool 5915 L846 · resistance 151 L122
* Spell list · 327 L1657 · 13 entries · cure@2, poisona@12, paralyna@18, cure_ii@22, blindna@28, silena@38, cure_iii@42, cursna@58, erase@64, viruna@68, stona@78, haste@80, cure_iv@82
* TP list · 1030 L3721 → raiden_thrust_1 (114), skewer (118), wheeling_thrust (119), impulse_drive (120)
* TP policy · L54 CLOSER_UNTIL_TP, HIGHEST, 2000
* NPC adjustments · L27 addMod(STORETP, 174) · L28 addMod(JUMP_TP_BONUS, 164)
* Source TODOs · L7, L8

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 30 | — | SELF | STATUS SLOW | MA SPECIFIC ERASE | 0 |
| 31 | — | SELF | NOT_STATUS HASTE | MA SPECIFIC HASTE | 0 |
| 32 | — | MASTER | STATUS SLOW | MA SPECIFIC ERASE | 0 |
| 33 | — | MASTER | NOT_STATUS HASTE | MA SPECIFIC HASTE | 0 |
| 35 | — | PARTY | STATUS SLEEP_I | MA SPECIFIC CURE | 0 |
| 36 | — | PARTY | STATUS SLEEP_II | MA SPECIFIC CURE | 0 |
| 38 | — | PARTY | STATUS POISON | MA SPECIFIC POISONA | 0 |
| 39 | — | PARTY | STATUS PARALYSIS | MA SPECIFIC PARALYNA | 0 |
| 40 | — | PARTY | STATUS BLINDNESS | MA SPECIFIC BLINDNA | 0 |
| 41 | — | PARTY | STATUS SILENCE | MA SPECIFIC SILENA | 0 |
| 42 | — | PARTY | STATUS PETRIFICATION | MA SPECIFIC STONA | 0 |
| 43 | — | PARTY | STATUS DISEASE | MA SPECIFIC VIRUNA | 0 |
| 44 | — | PARTY | STATUS CURSE_I | MA SPECIFIC CURSNA | 0 |
| 46 | — | PARTY | HPP_LT 50 | MA HIGHEST CURE | 0 |
| 48 | — | TARGET | IS_ECOSYSTEM DRAGON | JA SPECIFIC ANCIENT_CIRCLE | 0 |
| 50 | — | TARGET | ALWAYS | JA SPECIFIC JUMP | 0 |
| 51 | — | TARGET | ALWAYS | JA SPECIFIC HIGH_JUMP | 0 |
| 52 | — | SELF | HAS_TOP_ENMITY 0 | JA SPECIFIC SUPER_JUMP | 0 |

## star_sibyl

**GEO** · rules · NON_COMBAT L24 · auto-attack off L44

Passive magic attack and magic accuracy. No damage spell rule.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L47 · MobDeath L51. Teamwork messages for AJIDO_MARUJIDO, SHANTOTTO, KUPIPI, KARAHA_BARUHA, SEMIH_LAFIHNA.

* Data · spell 935 L14723 · pool 5935 L866 · resistance 153 L123
* Spell list · 0, none
* TP list · 1050, no active list
* TP policy · default ASAP, RANDOM
* NPC adjustments · L26 addMod(AURA_SIZE, 600) · L40 addStatusEffect(COLURE_ACTIVE, effectParams)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 42 | — | SELF | TIMER 5 AND RANDOM 45 | ANIM_STRING RANDOM_ANIMATION 3 | 0 |

## sylvie_uc

**GEO/WHM** · rules · MELEE by default · auto-attack off L61

Requires a master. Regain supports Nott, followed by emergency and routine cures. Three Erase requests absent from list 394. Indi and Entrust depend on level and master job. Geomancy bonus at 99. Haste targets master then melee. Auto-attack off with default movement.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L64 · MobDeath L68.

* Data · spell 981 L15183 · pool 5981 L912 · resistance 149 L121
* Spell list · 394 L2379 · 19 entries · cure@2, indi_precision@10, poisona@12, indi_regen@15, paralyna@18, cure_ii@22, blindna@28, indi_refresh@30, indi_fury@34, silena@38, cure_iii@42, indi_acumen@46, cursna@58, viruna@68, indi_frailty@76, stona@78, haste@80, cure_iv@82, indi_haste@93
* TP list · 1096, no active list
* TP policy · default ASAP, RANDOM
* NPC adjustments · L28 addMod(GEOMANCY_SKILL, 8 * mob:getMainLvl() + 1) · L29 addMod(INDI_DURATION, 180) · L30 addMod(REGAIN, 50) · L33 addMod(GEOMANCY_BONUS, 3)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 36 | — | SELF | MPP_LT 66 AND LVL_GTE 50 AND TP_GTE 1000 | MS SPECIFIC NOTT | 0 |
| 38 | — | PARTY | HPP_LT 25 | MA HIGHEST CURE | 0 |
| 40 | — | PARTY | STATUS SLEEP_I | MA SPECIFIC CURE | 0 |
| 41 | — | PARTY | STATUS SLEEP_II | MA SPECIFIC CURE | 0 |
| 43 | — | PARTY | HPP_LT 75 | MA HIGHEST CURE | 0 |
| 45 | — | MASTER | STATUS_FLAG ERASABLE | MA SPECIFIC ERASE | 0 |
| 46 | — | PARTY | STATUS_FLAG ERASABLE | MA SPECIFIC ERASE | 0 |
| 47 | — | SELF | STATUS_FLAG ERASABLE | MA SPECIFIC ERASE | 0 |
| 50 | lvl ≥ 20 | SELF | NOT_STATUS COLURE_ACTIVE | MA BEST_INDI NONE | 0 |
| 54 | lvl ≥ 93 and master job ≠ GEO | SELF | NOT_STATUS ENTRUST | JA SPECIFIC ENTRUST | 0 |
| 55 | lvl ≥ 93 and master job ≠ GEO | SELF | STATUS ENTRUST | MA ENTRUSTED INDI_BUFF | 0 |
| 58 | — | MASTER | NOT_STATUS HASTE | MA SPECIFIC HASTE | 0 |
| 59 | — | MELEE | NOT_STATUS HASTE | MA SPECIFIC HASTE | 0 |

## tenzen

**SAM** · rules · MELEE by default · no Lua auto-attack override

Record 935 on cast. Hasso and defensive Third Eye. Closer releases at 1500.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L20 · MobDespawn L32 · MobDeath L36. Excludes TENZEN_II. Teamwork messages for IROHA.

* Data · spell 908 L14453 · pool 5908 L839 · resistance 149 L121
* Spell list · 0, none
* TP list · 1023 L3669 → amatsu_torimai (1390), amatsu_kazakiri (1391), amatsu_yukiarashi (1392), amatsu_tsukioboro (1393), amatsu_hanaikusa (1394), amatsu_tsukikage (1395)
* TP policy · L29 CLOSER_UNTIL_TP, HIGHEST, 1500

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 25 | — | SELF | NOT_STATUS HASSO | JA SPECIFIC HASSO | 0 |
| 27 | — | SELF | HAS_TOP_ENMITY 0 | JA SPECIFIC THIRD_EYE | 0 |

## tenzen_ii

**SAM/RNG** · rules · LONG_RANGE L42 · auto-attack off L40

Long-range shots without melee. Highest opener and Oisoya message.

MagicCastingCheck L17 · SpellCast L21 · MobSpawn L25 · MobDespawn L47 · MobDeath L51. Excludes TENZEN. Teamwork messages for PRISHE.

* Data · spell 1014 L15493 · pool 6014 L945 · resistance 149 L121
* Spell list · 0, none
* TP list · 1129 L4267 → oisoya_3542 (3542)
* TP policy · L44 OPENER, HIGHEST
* Listeners · WEAPONSKILL_USE L30–35

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 38 | — | TARGET | ALWAYS | RATTACK | 0 |

## teodor

**BLM/THF** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 986 L15233 · pool 5986 L917 · resistance 149 L121
* Spell list · 399 L2437 · 24 entries · no script spell requests · stonega@15, waterga@19, aeroga@23, firaga@28, blizzaga@32, thundaga@36, stonega_ii@40, waterga_ii@44, aeroga_ii@48, firaga_ii@53, blizzaga_ii@57, thundaga_ii@61, stonega_iii@63, waterga_iii@65, aeroga_iii@67, firaga_iii@69, blizzaga_iii@71, thundaga_iii@73, stoneja@81, waterja@84, aeroja@87, thundaja@87, firaja@90, blizzaja@93
* TP list · 1101, no active list
* TP policy · default ASAP, RANDOM

## trion

**PLD/WAR** · rules · MELEE by default · no Lua auto-attack override

Level-gated Provoke, Royal Bash interrupt with shared OR condition, Sentinel, Flash and party Cure. Random trigger threshold 1500 differs from a fixed release.

MagicCastingCheck L12 · SpellCast L16 · MobSpawn L20 · MobDespawn L81 · MobDeath L85. Teamwork messages for CURILLA, RAHAL, HALVER.

* Data · spell 905 L14423 · pool 5905 L836 · resistance 145 L119
* Spell list · 317 L1511 · 5 entries · cure@5, cure_ii@17, cure_iii@30, flash@37, cure_iv@55
* TP list · 1020 L3648 → trion_red_lotus_blade (968), trion_savage_blade (970), royal_bash_trust (3193), royal_savior_trust (3194)
* TP policy · L71 RANDOM, RANDOM, 1500
* Listeners · WEAPONSKILL_USE L73–78
* NPC adjustments · L27 setMobMod(CAN_SHIELD_BLOCK, 1) · L28 setMobMod(CAN_PARRY, 3) · L43 setMod(SHIELD_MASTERY_TP, shieldMasteryPower) · L44 setMod(SHIELDBLOCKRATE, 35) · L45 addMod(SPELLINTERRUPT, 30) · L46 addMod(FASTCAST, 30) · L47 addMod(ENMITY, 15) · L48 addMod(DMG, -500) · L49 addMod(HPP, 10) · L50 addMod(MPP, 10)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 53 | lvl ≥ 5 | SELF | ALWAYS | JA SPECIFIC PROVOKE | 0 |
| 57–61 | lvl ≥ 15 | TARGET | CASTING_MA 0 OR READYING_JA 0 OR READYING_MS 0 OR READYING_WS 0 | MS SPECIFIC ROYAL_BASH_TRUST | 60 |
| 65 | lvl ≥ 30 | SELF | NOT_STATUS SENTINEL | JA SPECIFIC SENTINEL | 0 |
| 68 | — | TARGET | NOT_STATUS FLASH | MA SPECIFIC FLASH | 0 |
| 69 | — | PARTY | HPP_LT 75 | MA HIGHEST CURE | 0 |

## uka_totlihn

**DNC/WAR** · rules · MELEE by default · no Lua auto-attack override

Mumor I or II toggles +10 Waltz potency. Healer-master Samba, Quickstep, interrupts, undead Samba, curing and cleansing dances, then Reverse Flourish.

MagicCastingCheck L16 · SpellCast L20 · MobSpawn L24 · MobDespawn L81 · MobDeath L85. Teamwork messages for MUMOR, ULLEGORE.

* Data · spell 947 L14843 · pool 5947 L878 · resistance 151 L122
* Spell list · 0, none
* TP list · 1062 L3910 → judgment (167)
* TP policy · L78 CLOSER_UNTIL_TP, RANDOM, 2000
* Listeners · COMBAT_TICK L31–49

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 57 | master WHM/RDM/SCH/PLD | SELF | NO_SAMBA 0 | JA SPECIFIC HASTE_SAMBA | 0 |
| 62 | — | TARGET | NOT_STATUS LETHARGIC_DAZE_5 | JA SPECIFIC QUICKSTEP | 20 |
| 63 | — | TARGET | READYING_WS 0 | JA SPECIFIC VIOLENT_FLOURISH | 0 |
| 64 | — | TARGET | READYING_MS 0 | JA SPECIFIC VIOLENT_FLOURISH | 0 |
| 65 | — | TARGET | READYING_JA 0 | JA SPECIFIC VIOLENT_FLOURISH | 0 |
| 66 | — | TARGET | CASTING_MA 0 | JA SPECIFIC VIOLENT_FLOURISH | 0 |
| 69 | — | TARGET | IS_ECOSYSTEM UNDEAD | JA SPECIFIC HASTE_SAMBA | 0 |
| 72 | — | PARTY | HPP_LT 50 | JA HIGHEST_WALTZ CURING_WALTZ | 0 |
| 73 | — | SELF | NO_SAMBA 0 | JA BEST_SAMBA DRAIN_SAMBA | 0 |
| 74 | — | SELF | STATUS_FLAG WALTZABLE | JA SPECIFIC HEALING_WALTZ | 0 |
| 77 | — | SELF | STATUS FINISHING_MOVE_5 | JA SPECIFIC REVERSE_FLOURISH | 60 |

## ullegore

**BLM** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 987 L15243 · pool 5987 L918 · resistance 74 L81
* Spell list · 400 L2465 · 32 entries · no script spell requests · stone, water@5, aero@9, fire@13, blizzard@17, thunder@21, stone_ii@26, water_ii@30, aero_ii@34, fire_ii@38, blizzard_ii@42, stun@45, thunder_ii@46, stone_iii@51, water_iii@55, aero_iii@59, fire_iii@62, blizzard_iii@64, thunder_iii@66, stone_iv@68, water_iv@70, aero_iv@72–82, fire_iv@73, blizzard_iv@74, thunder_iv@75, stone_v@77, water_v@80, aero_v@83, fire_v@86, blizzard_v@89, thunder_v@92, comet@94
* TP list · 1102, no active list
* TP policy · default ASAP, RANDOM

## ulmia

**BRD** · rules · MID_RANGE L27 · auto-attack off L25

Self song checks for Madrigal and Minuet. No dynamic coordination with Joachim in the rules.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L30 · MobDeath L34. Teamwork messages for PRISHE, MILDAURION.

* Data · spell 914 L14513 · pool 5914 L845 · resistance 145 L119
* Spell list · 326 L1634 · 19 entries · knights_minne, valor_minuet@3, sword_madrigal@11, knights_minne_ii@21, valor_minuet_ii@23, mages_ballad@25, advancing_march@29, knights_minne_iii@41, valor_minuet_iii@43, blade_madrigal@51, mages_ballad_ii@55, victory_march@60, knights_minne_iv@61, valor_minuet_iv@63, archers_prelude@71, knights_minne_v@80, sentinels_scherzo@82, mages_ballad_iii@85, valor_minuet_v@87
* TP list · 1029, no active list
* TP policy · default ASAP, RANDOM
* Source TODOs · L21

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 22 | — | SELF | NOT_STATUS MADRIGAL | MA HIGHEST MADRIGAL | 0 |
| 23 | — | SELF | NOT_STATUS MINUET | MA HIGHEST VALOR_MINUET | 0 |

## valaineral

**PLD/WAR** · rules · MELEE by default · no Lua auto-attack override

Record 933 on cast. Uriel Blade reacts to hate and other attackers. The listener timestamps use and restricts the message to the primary target. Level-gated defenses, resource conversion and anti-magic responses precede protections, party and self healing. Sentinel recast predicate reads definition data.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L20 · MobDespawn L107 · MobDeath L111.

* Data · spell 910 L14473 · pool 5910 L841 · resistance 145 L119
* Spell list · 322 L1579 · 13 entries · cure@5, protect@7, cure_ii@17, protect_ii@27, cure_iii@30, flash@37, protect_iii@47, cure_iv@55, reprisal@61, protect_iv@63, protect_v@77, phalanx@77, enlight@85
* TP list · 1025 L3687 → circle_blade_1 (38), savage_blade_1 (42), sanguine_blade (47), uriel_blade_1 (238)
* TP policy · L91 OPENER, RANDOM, 2000
* Listeners · WEAPONSKILL_USE L93–104
* NPC adjustments · L23 setMobMod(CAN_SHIELD_BLOCK, 1) · L24 setMobMod(CAN_PARRY, 3) · L39 setMod(SHIELD_MASTERY_TP, shieldMasteryPower) · L40 setMod(SHIELDBLOCKRATE, 35) · L41 addMod(SPELLINTERRUPT, 30) · L42 addMod(CURE_POTENCY, 50) · L43 addMod(FASTCAST, 30) · L44 addMod(REFRESH, 2) · L45 addMod(ENMITY, 25) · L46 addMod(DMG, -800) · L47 addMod(HPP, 10) · L48 addMod(MPP, 20)

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 51 | lvl ≥ 1 | TARGET | VAL_URIEL_CHECK 0 | MS SPECIFIC URIEL_BLADE_1 | 0 |
| 55 | lvl ≥ 5 | SELF | ALWAYS | JA SPECIFIC PROVOKE | 0 |
| 59 | lvl ≥ 30 | SELF | NOT_STATUS SENTINEL | JA SPECIFIC SENTINEL | 0 |
| 63 | lvl ≥ 50 | SELF | MPP_LT 50 AND TP_GTE 1000 | JA SPECIFIC CHIVALRY | 0 |
| 64 | lvl ≥ 50 | SELF | JA_ON_COOLDOWN SENTINEL AND NOT_STATUS SENTINEL | JA SPECIFIC DEFENDER | 0 |
| 68 | lvl ≥ 62 | TARGET | STATUS MANAFONT | JA SPECIFIC RAMPART | 0 |
| 69 | lvl ≥ 62 | TARGET | STATUS CHAINSPELL | JA SPECIFIC RAMPART | 0 |
| 70 | lvl ≥ 62 | TARGET | STATUS ASTRAL_FLOW | JA SPECIFIC RAMPART | 0 |
| 74 | lvl ≥ 70 | SELF | NOT_STATUS MAJESTY | JA SPECIFIC MAJESTY | 0 |
| 78 | lvl ≥ 75 | TARGET | CASTING_DEBUFF 0 | JA SPECIFIC FEALTY | 0 |
| 79 | lvl ≥ 75 | TARGET | NOT_STATUS FLASH | JA SPECIFIC DIVINE_EMBLEM | 0 |
| 82 | — | SELF | NOT_STATUS PROTECT | MA HIGHEST PROTECT | 0 |
| 83 | — | TARGET | NOT_STATUS FLASH | MA SPECIFIC FLASH | 0 |
| 84 | — | SELF | NOT_STATUS REPRISAL | MA SPECIFIC REPRISAL | 0 |
| 85 | — | PARTY | HPP_LT 50 | MA HIGHEST CURE | 0 |
| 86 | — | SELF | HPP_LT 70 | MA HIGHEST CURE | 0 |
| 87 | — | SELF | NOT_STATUS ENLIGHT | MA SPECIFIC ENLIGHT | 0 |
| 88 | — | SELF | NOT_STATUS PHALANX | MA SPECIFIC PHALANX | 0 |
| 89 | — | PARTY | STATUS SLEEP_I | MA SPECIFIC CURE | 0 |

## volker

**WAR** · rules · MELEE by default · no Lua auto-attack override

Tank presence chooses offensive buffs and low-tank-HP Provoke. Absence prompts Provoke, Defender and Retaliation. Master health supplies a further trigger.

MagicCastingCheck L11 · SpellCast L15 · MobSpawn L19 · MobDespawn L41 · MobDeath L45. Teamwork messages for NAJI, CID, KLARA.

* Data · spell 903 L14403 · pool 5903 L834 · resistance 149 L121
* Spell list · 0, none
* TP list · 1018 L3635 → red_lotus_blade_1 (34), spirits_within_1 (39), vorpal_blade_1 (40), savage_blade_1 (42)
* TP policy · default ASAP, RANDOM
* Source TODOs · L6, L38

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 27 | — | SELF | PT_HAS_TANK 0 | JA SPECIFIC BERSERK | 0 |
| 28 | — | SELF | PT_HAS_TANK 0 | JA SPECIFIC AGGRESSOR | 0 |
| 29 | — | TANK | HPP_LT 50 | JA SPECIFIC PROVOKE | 0 |
| 32 | — | TARGET | NOT_PT_HAS_TANK 0 | JA SPECIFIC PROVOKE | 0 |
| 33 | — | SELF | NOT_PT_HAS_TANK 0 | JA SPECIFIC DEFENDER | 0 |
| 34 | — | SELF | NOT_PT_HAS_TANK 0 | JA SPECIFIC RETALIATION | 0 |
| 36 | — | MASTER | HPP_LT 50 | JA SPECIFIC PROVOKE | 0 |

## ygnas

**WHM** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 998 L15353 · pool 5998 L929 · resistance 455 L222
* Spell list · 411 L2624 · 35 entries · no script spell requests · cure, poisona@6, protect@7, protectra@7, paralyna@9, cure_ii@11, blindna@14, shell@17, shellra@17, silena@19, cure_iii@21, protect_ii@27, protectra_ii@27, cursna@29, erase@32, viruna@34, shell_ii@37, shellra_ii@37, stona@39, haste@40, cure_iv@41, protect_iii@47, protectra_iii@47, shell_iii@57, shellra_iii@57, cure_v@61, protect_iv@63, protectra_iv@63, shell_iv@68, shellra_iv@68, protectra_v@75, shellra_v@75, protect_v@76, shell_v@76, cure_vi@80
* TP list · 1113, no active list
* TP policy · default ASAP, RANDOM

## yoran_oran_uc

**WHM** · rules · LONG_RANGE L45 · auto-attack off L44

Solace before two party Cure thresholds, protection and cleansing. Stoneskin absent from list 393. Regain exists without the proposed Nott rule.

MagicCastingCheck L8 · SpellCast L12 · MobSpawn L16 · MobDespawn L48 · MobDeath L52.

* Data · spell 980 L15173 · pool 5980 L911 · resistance 153 L123
* Spell list · 393 L2350 · 25 entries · cure, poisona@6, protectra@7, paralyna@9, cure_ii@11, blindna@14, shellra@17, silena@19, cure_iii@21, protectra_ii@27, cursna@29, erase@32, viruna@34, shellra_ii@37, stona@39, haste@40, cure_iv@41, protectra_iii@47, shellra_iii@57, cure_v@61, protectra_iv@63, shellra_iv@68, protectra_v@75, shellra_v@75, cure_vi@80
* TP list · 1095, no active list
* TP policy · default ASAP, RANDOM
* NPC adjustments · L24 addMod(CURE_POTENCY, 50) · L25 addMod(REGAIN, 50) · L26 addMod(MPP, 15)
* Source TODOs · L19, L20, L21, L22, L26

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 28 | — | SELF | NOT_STATUS AFFLATUS_SOLACE | JA SPECIFIC AFFLATUS_SOLACE | 0 |
| 29 | — | PARTY | HPP_LT 25 | MA HIGHEST CURE | 0 |
| 30 | — | PARTY | HPP_LT 75 | MA HIGHEST CURE | 0 |
| 31 | — | PARTY | NOT_STATUS PROTECT | MA HIGHEST PROTECTRA | 0 |
| 32 | — | PARTY | NOT_STATUS SHELL | MA HIGHEST SHELLRA | 0 |
| 33 | — | PARTY | STATUS POISON | MA SPECIFIC POISONA | 0 |
| 34 | — | PARTY | STATUS PARALYSIS | MA SPECIFIC PARALYNA | 0 |
| 35 | — | PARTY | STATUS BLINDNESS | MA SPECIFIC BLINDNA | 0 |
| 36 | — | PARTY | STATUS SILENCE | MA SPECIFIC SILENA | 0 |
| 37 | — | PARTY | STATUS PETRIFICATION | MA SPECIFIC STONA | 0 |
| 38 | — | PARTY | STATUS DISEASE | MA SPECIFIC VIRUNA | 0 |
| 39 | — | PARTY | STATUS CURSE_I | MA SPECIFIC CURSNA | 0 |
| 40 | — | SELF | STATUS_FLAG ERASABLE | MA SPECIFIC ERASE | 0 |
| 41 | — | PARTY | STATUS_FLAG ERASABLE | MA SPECIFIC ERASE | 0 |
| 42 | — | SELF | NOT_STATUS STONESKIN | MA SPECIFIC STONESKIN | 0 |

## zazarg

**MNK/WAR** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23.

* Data · spell 924 L14613 · pool 5924 L855 · resistance 146 L120
* Spell list · 0, none
* TP list · 1039, no active list
* TP policy · default ASAP, RANDOM

## zeid

**DRK** · shared · MELEE by default · no Lua auto-attack override

Shared engagement and melee follow the master. No listed TP move or script action beyond the shared attack path.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L19 · MobDeath L23. Excludes ZEID_II.

* Data · spell 906 L14433 · pool 5906 L837 · resistance 146 L120
* Spell list · 318 L1520 · 14 entries · no script spell requests · drain@10, aspir@20, absorb_mnd@31, absorb_chr@33, absorb_vit@35, stun@37, absorb_agi@37, absorb_int@39, absorb_dex@41, absorb_str@43, absorb_tp@45, absorb_acc@61, drain_ii@62, aspir_ii@78
* TP list · 1021, no active list
* TP policy · default ASAP, RANDOM

## zeid_ii

**DRK/WAR** · rules · MELEE by default · no Lua auto-attack override

Four Stun triggers precede Souleater and Last Resort. Ground Strike listener is messaging. Closer can hold to 3000.

MagicCastingCheck L7 · SpellCast L11 · MobSpawn L15 · MobDespawn L44 · MobDeath L48. Excludes ZEID. Teamwork messages for LION_II.

* Data · spell 1010 L15453 · pool 6010 L941 · resistance 146 L120
* Spell list · 419 L2669 · 2 entries · stun@37, absorb_attri@91
* TP list · 1125 L4245 → ground_strike (56)
* TP policy · L41 CLOSER_UNTIL_TP, RANDOM, 3000
* Listeners · WEAPONSKILL_USE L20–25

| Line | Spawn guard | Candidate | Condition | Request | Retry (s) |
|---|---|---|---|---|---:|
| 28 | — | TARGET | READYING_WS 0 | MA SPECIFIC STUN | 0 |
| 30 | — | TARGET | READYING_MS 0 | MA SPECIFIC STUN | 0 |
| 32 | — | TARGET | READYING_JA 0 | MA SPECIFIC STUN | 0 |
| 34 | — | TARGET | CASTING_MA 0 | MA SPECIFIC STUN | 0 |
| 37 | — | SELF | ALWAYS | JA SPECIFIC SOULEATER | 0 |
| 39 | — | SELF | ALWAYS | JA SPECIFIC LAST_RESORT | 0 |
