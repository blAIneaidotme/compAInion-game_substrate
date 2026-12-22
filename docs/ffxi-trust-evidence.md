# Trust investigation · offline evidence and resumption

2026-12-21 · [Findings](ffxi-trust-checkpoint-02.md) · [Catalog](ffxi-trust-catalog.md)

## Checkouts and regression evidence

The initial PSMS checkout was clean on `feature/ffxi-dual-benchmark` at `ed08e60`. That origin had no requested branch. The adjacent gameplay repository supplied `origin/research/ffxi-trust-behavior` at `455b7e48e7c283674e63b52eb05852a52965ce6b`. Research was isolated in a separate worktree. CGS main was `cf8f037b6e2599b303d327fda746987e386fdfda` with an edited `psms_ffxi_control_v1.py`, untracked `compainion_control/ffxi_events.py`, `tests/control/test_fields_of_valor.py` and bytecode caches. These contain work outside the research branch. No switching, stashing or merging of that checkout was needed.

The same offline command, `python3 -B -m unittest discover -v`, ran in both CGS checkouts with temporary local Unix socket binding enabled. No game connection was used. An initial sandboxed run on the research baseline had 16 socket errors. Repeating with local sockets available eliminated all 16.

| Tree | Result | Interpretation |
|---|---|---|
| Research at 455b7e4 | 163 passed, 1 failed, 0 errors | `tests/control/test_companion_gameplay.py:286–306`, test_oom_quiet_period_and_full_recovery_resume_follow, line 297 expects an empty payload. At t=103, the controller returns CHARREQ for index 4. `rest_tick` can request fresh observations during recovery (controller 779–810, 959–999). This is different from resuming movement. |
| Current main including local work | 171 passed, 0 skipped | Main commit `6cbda25` already expects this position refresh. The seven additional local Fields of Valor tests cover page selection and event sequencing. This result describes the working copy, not a clean main checkout. |

The earlier 174-test claim is not reproduced. No test was edited or skipped to change these results. Between the two *committed* trees the controller and matrix are identical. The committed changes outside the research document concern the assertion, CI and development requirements. The local working copy adds the event-interaction hold.

### Coverage reviewed

* `tests/capabilities/test_white_mage.py` (28), `test_matrix.py` (7), `test_shadow.py` (12), `test_live_capture.py` (18) cover extraction, mechanics, equivalence of the projection and resolver, uncertain evidence, synthetic action correlation and capture isolation. In particular matrix lines 27–92 compare all template rows and test range, ages and unsupported methods.
* `tests/control/test_cast_timing.py` (8) covers YAML timing, hold start on send, early/late results and unknown duration. `test_companion_gameplay.py` (19) covers party identity, zone/index invalidation, stale observation handling, retries, KO/Raise, emergency wake-up, cancellation, Weakness and full recovery. See lines 82–180, 204–306 and 308–405. These do not establish an actual cross-zone handoff.
* `tests/control/test_control_interface.py` (55), `test_cli.py` (13) and `tests/configuration/test_model.py` (4) exercise the control boundary, delivery failures, socket permissions, operation ownership and configuration. The gameplay controller remains responsible for actions.
* LandSandBoat’s `scripts/tests/systems/trusts/release.lua:26–40` tests non-owner release, `gambits.lua:26–60` tests Amchuchu evaluating a cast after its target leaves, and `recovery.lua:83–132` covers both recovery grids and reset after fighting. These integration tests were reviewed as source only. The probes below do not run a map process.

## How the source pass was checked

The [catalog](ffxi-trust-catalog.md) is the durable per-file checkpoint. Static inspection stripped line and block comments while preserving line numbers, grouped multiline calls, retained source order and recorded spawn guards separately. The 445 textual gambit mentions include five disabled calls. Of 40 textual listener mentions one is commented. All 122 scripts implement the same five lifecycle hooks. A second count using Lua callbacks below agrees with the active source totals.

For each Trust-group spell, the spell stem and spell ID + 5000 found a matching pool name and ID. Each resistance ID had a row. The 62 assigned nonzero spell-list references resolve. Each specific MA name was checked against its list. The nine missing sites are recorded in the findings. For family selectors other than NONE the requested family was represented in the list at some level. The 49 active TP lists resolve their raw entries in mob skill data. IDs ≤255 were also checked against weapon skill definitions. These are static joins against local SQL text and YAML. They cannot prove deployed configuration or the eventual effectiveness of a skill.

**Resume without redoing the audit.** In CGS use `git worktree list` to locate `research/ffxi-trust-behavior` and `git log -1 research/ffxi-trust-behavior -- docs/ffxi-trust-checkpoint-02.md` for its latest checkpoint. The local commit can also be read directly with `git show research/ffxi-trust-behavior:docs/ffxi-trust-checkpoint-02.md`. Keep the original dirty main separate. Verify LandSandBoat HEAD and `git --no-optional-locks status --short`. On a new upstream pin, diff the following paths against the recorded revision. A changed shared handler can affect all entries even with unchanged Lua.

```bash
git diff --name-only 38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc HEAD -- \
  scripts/actions scripts/globals scripts/combat scripts/effects scripts/tests/systems/trusts \
  src/map data sql/mob_pools.sql sql/mob_pool_mods.sql sql/mob_resistances.sql settings modules
```

### Recheck the catalog from the CGS research root

Run this block with `python3 -B -` on standard input. It reads the pinned local source and rebuilds the in-memory WHM projection. Expected output is `302 122 440`. It checks IDs, callback lines and all rule and listener starts. The prose and effective engine outcomes require separate review.

```python
from pathlib import Path
import re, subprocess
from compainion_capabilities.ffxi.extract import DEFAULT_ROOT as root, build
from compainion_capabilities.ffxi import diagnostics as cli

pin = '38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc'
assert subprocess.check_output(['git','-C',root,'rev-parse','HEAD'], text=True).strip()==pin
def source(path):
    return (root/path).read_text().splitlines()

doc = Path('docs/ffxi-trust-catalog.md').read_text()
parts = re.split(r'^## (\w+)\n',doc,flags=re.M)
sections = dict(zip(parts[1::2],parts[2::2]))
index = sections.pop('Index')
scripts = {p.stem:p for p in (root/'scripts/actions/spells/trust').glob('*.lua')}
b = build()
c,r = cli.snapshot(cli.example())
rows = cli.report(b,'matrix',c,r,None)['rows']
assert len(rows)==302
assert [x['key'] for x in rows if x['support']=='implemented']==['spell.cure']
ids = {x['key'][6:]:x['native_id'] for x in rows if x['kind']=='trust'}
assert sections.keys()==scripts.keys()==ids.keys() and len(sections)==122
spells,pools,res = map(source,['data/spells.yaml','sql/mob_pools.sql','sql/mob_resistances.sql'])
count = 0
for name, section in sections.items():
    assert f'[{name}](#{name})' in index
    text = scripts[name].read_text()
    text = re.sub(r'--\[\[.*?\]\]',lambda m:'\n'*m[0].count('\n'),text,flags=re.S)
    code = re.sub(r'--.*','',text).splitlines()
    def sites(token):
        return [i for i,s in enumerate(code,1) if token in s]
    assert sites('mob:addGambit(')==list(map(int,re.findall(r'^\| (\d+)',section,re.M))), name
    count += len(sites('mob:addGambit('))
    hooks = re.findall(r'(MagicCastingCheck|SpellCast|MobSpawn|MobDespawn|MobDeath) L(\d+)',section)
    assert len(hooks)==5 and all('spellObject.on'+h in code[int(i)-1] for h,i in hooks)
    assert sites('mob:addListener(')==list(map(int,re.findall(r'[A-Z_]+ L(\d+)–',section))),name
    sid,sl,pid,pl,rid,rl = map(int,re.search(
        r'spell (\d+) L(\d+) · pool (\d+) L(\d+) · resistance (\d+) L(\d+)',section).groups())
    assert sid==ids[name] and pid==sid+5000
    assert spells[sl-1].strip()==name+':' and int(spells[sl].split(':')[1])==sid
    assert f"({pid},'{name}'," in pools[pl-1] and f'({rid},' in res[rl-1]
assert count==440
print(len(rows),len(sections),count)
```

### Independent Lua registration probe

Save the following fenced block in a temporary file outside the checkout. From the clean, pinned LandSandBoat root, run `luajit -joff /tmp/trust455-probe.lua scripts/actions/spells/trust/*.lua` with that file path. It loads the real gambit enums and the actual 122 Lua files in a standalone interpreter. The fabricated actor provides the methods used by these scripts. Two synthetic profiles at each level 1–99 exercise WHM/full MP/no donations and GEO/20% MP/donations. Calling death then despawn here checks that both functions can be called. It does not model their real sequence. The probe counts unique registration lines per script and does not execute listeners, apply effects, model enmity, validate actual enum IDs outside the gambit namespace or run C++ action gates.

Observed output was `122 24156 440 39 34` for scripts, profile runs, gambit sites, listener sites and TP-setting sites respectively. Recheck the methods and inputs before applying this probe to another upstream revision.

```lua
-- Run with LuaJIT from the pinned source root. No game services.
dofile('scripts/globals/gambits.lua')
local function noop() end
local function zero() return 0 end
local function symbols()
    return setmetatable({}, {__index=function(t,k)
        local v = symbols()
        t[k] = v
        return v
    end})
end
xi = symbols()
xi.trust.message, xi.trust.teamworkMessage = noop, noop
xi.trust.modGrowthValMax = zero
xi.trust.canCast, xi.trust.spawn = zero, zero
xi.roe.onRecordTrigger = noop
utils = {clamp=function(x,a,b) return math.min(b,math.max(a,x)) end}
math.randomInt = function(a,b) return a end
local level, job, mp, donated
local mob = {
    addMod=noop, setMod=noop, addMobMod=noop, setMobMod=noop,
    setAnimationSub=noop, setAutoAttackEnabled=noop, setMobSkillAttack=noop,
    addStatusEffect=noop, getEquipID=zero, getZoneID=zero,
    getEminenceProgress=function() return false end,
    hasTitle=function() return false end,
    getMainLvl=function() return level end, getMainJob=function() return job end,
    getMPP=function() return mp end,
    getCharVar=function(_,k)
        if k=='finalElixir' or k=='monbAoe' then return donated end
        return 0
    end
}
function mob:getMaster() return self end
local scripts, runs, total = 0, 0, {}
for _,path in ipairs(arg) do
    local obj = dofile(path)
    scripts = scripts + 1
    local seen = {}
    for _,method in ipairs({'addGambit','addListener','setTrustTPSkillSettings'}) do
        mob[method] = function(_,a,b,c)
            if method=='addGambit' then
                assert(type(a)=='number' and type(b)=='table' and #c==3)
            end
            local line = debug.getinfo(2,'l').currentline
            if not seen[line] then
                seen[line] = true
                total[method] = (total[method] or 0) + 1
            end
            return tostring(line)
        end
    end
    for lv=1,99 do
        for _,scenario in ipairs({{xi.job.WHM,100,0},{xi.job.GEO,20,1}}) do
            level,job,mp,donated = lv,unpack(scenario)
            assert(obj.onMagicCastingCheck(mob,mob,{})==0)
            assert(obj.onSpellCast(mob,mob,{})==0)
            obj.onMobSpawn(mob)
            obj.onMobDeath(mob)
            obj.onMobDespawn(mob)
            runs = runs + 1
        end
    end
end
print(scripts,runs,total.addGambit,total.addListener,total.setTrustTPSkillSettings)
```

## Specific magic cross-check

On 2026-12-22 the local pinned source, [catalog](ffxi-trust-catalog.md)
and [WHM inventory](whm-capability-inventory.csv) agreed on 122 summons.
Of 440 active registration sites in 61 scripts, 151 request MA SPECIFIC.
Matching the requested name against the assigned list in
`data/mob_spell_lists.yaml` leaves these nine exceptions.

| Script and Lua lines | List | Absent there | Existing WHM keys |
|---|---:|---|---|
| karaha_baruha 35–39 | 348 | Five status cures | spell.paralyna, spell.blindna, spell.silena, spell.stona, spell.viruna |
| sylvie_uc 45–47 | 394 | Three Erase requests | spell.erase |
| yoran_oran_uc 42 | 393 | Stoneskin | spell.stoneskin |

The seven distinct PC keys already exist. Preserve the nine sites as
source requests subject to the [registration check](ffxi-trust-checkpoint-02.md#5-candidate-selection-conditions-and-scheduling).
Adding capability rows would duplicate data and would not change NPC
eligibility. No controller binding or live result follows from this join.

### Restored player comparisons · 2026-12-22

The [resumption branch](../JOB_CAPABILITY_CHECKPOINT.md#player-controller-baseline-restored--2026-12-22)
retains main's full CHARREQ assertion plus 13 recovered tests. The gameplay
and cast-timing suites passed 40/40. For H2 and R1 the PC tests cover the
inclusive 40% gate and recovery after interruption. For A1 they require a
new vitals observation after a result before repeating Cure. Refer to the
test names in `tests/control/test_companion_gameplay.py` on this branch.
Original line numbers above describe the earlier trees.

## Player comparisons for checkpoint 03

**F1** · `test_follow_tracks_leader_trail_around_corner_stop_and_return`
in `tests/control/test_companion_gameplay.py` supplies fresh same-zone
leader positions at 250 ms intervals over two perpendicular 12-unit legs,
a ten-second stop and the return. Local output packets follow the trail,
hold at a 2.2-unit gap and return to 2.2 units from the start. At two units
beyond the corner the follower is still on the first leg. This checks
path distance with one anchor. It cannot score predecessor choice, spacing
bands, server acceptance or collision avoidance.

**A1** · [Cure replay](whm-shadow.md#a1-player-comparison--2026-12-22)
compares six complete attempts with the same six prefixes before result.
All six changed from unobserved to confirmed. The observed effect size and
deployment remain unknown. Neither comparison supplies a native trial.
