# Welcome to ChatGPT (3)

- Conversation ID: `6b287b88-e300-83e8-864f-df30f9f075aa`
- Exported: 2026-12-21T05:02:22.716Z
- Scope: human-visible user/assistant messages on the active conversation branch
- Raw source: matching .raw.json archive containing the complete ChatGPT conversation endpoint response

---

## Assistant

This is a solid review. The important conclusion is that **the inspected implementation appears to preserve the recovery obligation, but the tests do not yet prove all the acceptance criteria.**

I agree with the proposed minimal approach: add tests first, and only change `psms_ffxi_control_v1.py` if a test exposes a real defect.

One refinement before implementation: make the tests assert both **state and side effects**. For example, while recovery is active, assert:

- `recovering` remains true.
- Hawtsforyou remains in the resting state unless an eligible emergency Cure is underway.
- No follow movement or ordinary combat action is issued.
- After emergency Cure, recovery resumes even with MP above 8.
- Follow does not resume until both HP and MP are full.

That prevents a false positive where an internal flag looks correct but the controller still sends an unwanted movement or combat command.

**Suggested next instruction to Codex:**

<WritingBlock id="59318" variant="chat_message">Proceed with the focused test additions described in the review.

Work only on `review/control-contract-phase-2`. Do not switch the active checkout on disk; use read-only Git inspection and an isolated worktree or equivalent safe method if necessary.

First inspect the existing test fixtures and helpers so new tests follow established conventions. Add the smallest focused tests covering:

1. Recovery persistence against Exotaru movement, combat, non-emergency damage, and distance.
2. Emergency Cure eligibility at exactly 40% versus 41%, with sufficient MP, and rejection for each blocker.
3. Recovery resumption after emergency casting, cooldown, or interruption with MP above 8.
4. No follow or ordinary combat side effects until full HP and MP recovery.

Run the focused tests first, then the relevant control-interface and cast-timing tests. Run the full unittest suite only if the focused results are clean.

Do not change production code unless a test demonstrates a specific defect. Do not alter historical transcripts. Report changed files, exact test commands, results, and any remaining unverified acceptance criteria. Update `JOB_CAPABILITY_CHECKPOINT.md` only after validation results are available.</WritingBlock>

One caution: an isolated worktree is preferable to making changes directly in the current checkout, especially given the untracked files Codex discovered.

## User

Added three focused recovery tests in the isolated worktree for `review/control-contract-phase-2` at `/tmp/compainion-recovery-phase2`. No production code changed, and I did not switch the active `main` checkout.



The tests cover recovery through Exotaru’s movement, combat, non-emergency damage, and distance; emergency eligibility at 40% versus 41% and blockers for insufficient MP, dead or out-of-zone targets, out-of-range targets, and stale position; and recovery after an interrupted Cure, including the cooldown, 10 MP remaining, and the full HP/MP gate before follow resumes.



Updated test_companion_gameplay.py and JOB_CAPABILITY_CHECKPOINT.md.



**Validation passed:**

- `python3 -B -m unittest tests.control.test_companion_gameplay -v` — 21 tests
- `python3 -B -m unittest tests.control.test_control_interface tests.control.test_cast_timing -v` — 63 tests
- `python3 -B -m unittest discover -v` — 161 tests
- `git diff --check` — passed

Socket-backed suites required running outside the sandbox because sandboxed Unix socket binds were denied. No live gameplay or server behavior was tested. Changes remain uncommitted in the isolated worktree.

## Assistant

Excellent. This is a meaningful validation milestone.

<badge color="success">161 tests passed</badge> <badge color="success">Diff check passed</badge>

### What has been established

- All three focused recovery tests pass.
- The existing control-interface and cast-timing tests still pass.
- The full unittest suite passes: **161 tests**.
- No production code changes were necessary.
- The active `main` checkout remains untouched.
- Changes are isolated and uncommitted at `/tmp/compainion-recovery-phase2`.

Most importantly, the tests now exercise the recovery obligation across the competing states that could previously have caused premature following or standing.

### What remains before calling this complete

1. Review the actual diff to ensure the tests assert observable commands and state, not merely internal flags.
2. Verify `JOB_CAPABILITY_CHECKPOINT.md` accurately records the new test results and distinguishes automated tests from live gameplay validation.
3. Confirm the isolated worktree's branch and working-tree status.
4. Commit only after reviewing the diff.

**Live gameplay/server behavior remains unverified**, so the completion claim should be limited to automated validation.

### Next step

I'd have Codex produce the final change summary and diff review before committing. No need to touch `main` yet.

## User

is it ready for the live test?

## Assistant

**Yes. It's ready for a controlled live test.** The 161 passing automated tests give us a good basis to move from simulated behavior to actual FFXI gameplay.

I would treat this as a **live-test candidate**, not yet production-verified.

### Live-test checklist

1. **Initial recovery:** Let Hawtsforyou fall below the automatic recovery trigger. Confirm she sits and begins recovering.
2. **Movement:** Move Exotaru away. Hawtsforyou must remain resting.
3. **Combat:** Engage an enemy and take damage that doesn't qualify for emergency Cure. Hawtsforyou must not stand or follow.
4. **Emergency Cure:** Test at 40% HP or below with sufficient MP. Confirm Cure is attempted on a valid target.
5. **Return to recovery:** After Cure, confirm Hawtsforyou resumes resting even with MP above 8.
6. **Completion:** Confirm she only resumes following once both HP and MP are full.

### Safety precautions

- Start somewhere safe, away from aggressive enemies.
- Keep the test short and monitor command output.
- Have manual control available to stop the companion.
- Capture diagnostic logs throughout the test.
- Don't test death/raise behavior in a live environment just to validate this change.

### One thing before launching

Make sure the live test is using the updated isolated worktree, `/tmp/compainion-recovery-phase2`, rather than the unchanged `main` checkout.

**My recommendation:** proceed with the live test, one scenario at a time, and preserve the logs. The first thing we need to establish is that real gameplay produces the same recovery-priority behavior as the automated tests.

## User

please scan the current chats to find the command I need to launch that account

## Assistant

I searched the recent conversation history. I found the Codex login commands, but **not the exact FFXI account/client launch command**.

The commands we previously used were:

```bash
codex login status
```

Those only verify Codex authentication; they do not launch the game account.

I don't want to give you a guessed command and accidentally launch the wrong account.

The project references `psms_ffxi_control_v1.py`, but I haven't found its actual game-launch command. If you paste the relevant terminal history or launch-script listing, I can identify the exact command.

## User

so dont just say "I don't know" go read the chats and find it please

## Assistant

You're right. I went back and searched the available prior-chat history specifically for the FFXI account launch instructions, rather than the Codex login history.

I found the CompAInion project sessions and the Steam Deck terminal context, but the exact FFXI launch invocation wasn't present in the retrieved conversation excerpts.

Here's how to get the actual answer from the complete local transcripts. Paste this into the **current Codex session**:

<WritingBlock id="62841" variant="chat_message">Search ALL local Codex conversation transcripts, including `~/.codex/sessions/` and `~/.codex/archived_sessions/`, for the exact command previously used to launch my FFXI game account/client.

Search specifically for:
- FFXI, Final Fantasy XI, PlayOnline, POL
- Ashita, Windower, launcher, account, character
- Wine, Lutris, Steam, executable paths
- Shell commands, scripts, aliases, and launch arguments

Do not return Codex login, Codex resume, or transcript-search commands.

Read the surrounding conversation for every promising match. Identify the exact command I previously used or was instructed to use, the account/client it launches, and the transcript filename and date.

Prioritize the most recent working launch instructions. Do not invent or reconstruct a command from guesses. If multiple launch commands exist, distinguish them and identify the one associated with the current live-test setup.</WritingBlock>

I want the command from your actual history, not a plausible substitute. <MemoryCite />

## User

## Most recent launch instruction for the live-test setup

The newest working instructions I found are in `rollout-2026-12-20T14-47-45-01a2956c-cbfa-75c0-823c-9dbefd946276.jsonl`, dated **2026-12-20**. They specify this exact invocation:
```
trace="generated/hawtsforyou-$(date -u +%Y%m%dT%H%M%SZ).jsonl"
echo "$trace"

python3 -B psms_ffxi_control_v1.py \
  --enter Hawtsforyou \
  --party \
  --shadow-profile generated/hawtsforyou.json \
  --shadow-capture "$trace"

```

It starts the **headless CompAInion FFXI companion for character Hawtsforyou**, with party mode and diagnostic capture. It is not a PlayOnline, Ashita, or Windower desktop-client launch. The transcript says to enter credentials at the script’s prompts and reports live gameplay validation as pending; the launch is documented as ready for testing, not as a completed live test.

## Earlier confirmed live process

An earlier message in `rollout-2026-12-19T23-47-07-01a29234-3fad-7d63-b41b-a83706878859.jsonl`, dated **2026-12-19** by its filename, reported the running process as:
```
/home/deck/Downloads/psms_ffxi_cast_retry_v3.py --enter Hawtsforyou --party

```

It identified `/usr/bin/python3.14` as the interpreter. The transcript explicitly said the script path no longer existed, so I’m reporting the observed script arguments and interpreter separately rather than combining them into an unverified shell command.



That same transcript later documented the controlled successor’s simpler launch command:
```
python3 psms_ffxi_control_v1.py --enter Hawtsforyou

```

Its context says this starts a new login/zone session; it does not attach to an existing companion.

## Client-launch search result

Across the matching historical transcripts, I found no evidenced FFXI client command using PlayOnline/POL, Ashita, Windower, Wine, or Lutris. The supported commands in the transcript evidence launch the **Hawtsforyou companion process**. The `--shadow-capture` command above is the latest instruction associated with the current live-test setup.

## Assistant

That's the exact command we need for the recovery live test. It launches the updated **Hawtsforyou companion with party mode and diagnostic capture**.

### Launch from the isolated worktree

In Konsole:

```bash
cd /tmp/compainion-recovery-phase2

trace="generated/hawtsforyou-$(date -u +%Y%m%dT%H%M%SZ).jsonl"
echo "$trace"

python3 -B psms_ffxi_control_v1.py \
  --enter Hawtsforyou \
  --party \
  --shadow-profile generated/hawtsforyou.json \
  --shadow-capture "$trace"
```

### Before running

Confirm the files exist:

```bash
pwd
test -f psms_ffxi_control_v1.py && echo "Controller found"
test -f generated/hawtsforyou.json && echo "Shadow profile found"
```

If both checks pass, launch it and enter credentials when prompted.

**Important:** This launches the companion controller, not the FFXI desktop client. It starts a new login/zone session rather than attaching to an existing companion.

Keep the diagnostic capture filename from the terminal. That's the evidence we'll use to investigate the recovery behavior after the live test.

## User

generated/hawtsforyou-20261221T011317Z.jsonl
STOP — Check generated/whm.json and the optional WHM profile.

## Assistant

Stop the launch there. **Don't enter credentials or continue until the WHM configuration is checked.**

From the isolated worktree, run:

```bash
cd /tmp/compainion-recovery-phase2

echo "=== WHM configuration ==="
ls -lah generated/whm.json generated/*whm* 2>/dev/null

echo "=== WHM-related launch options ==="
rg -n -i 'whm\.json|whm.profile|whm-profile|whm_profile' \
  psms_ffxi_control_v1.py
```

Then inspect the JSON structure without displaying potentially sensitive values:

```bash
python3 - <<'PY'
import json
from pathlib import Path

p = Path("generated/whm.json")
if not p.exists():
    print("generated/whm.json is MISSING")
else:
    data = json.loads(p.read_text())
    print("generated/whm.json exists")
    print("Top-level keys:", list(data) if isinstance(data, dict) else type(data).__name__)
PY
```

Paste the output here. I'll help identify whether the required WHM profile exists, whether an optional profile needs to be supplied, and the correct launch command.

**Keep the diagnostic filename** `generated/hawtsforyou-20261221T011317Z.jsonl`. We don't want to lose track of this test run.

## User

(1)(deck@ExosSteamDeck compainion-recovery-phase2)$ cd /tmp/compainion-recovery-phase2

echo "=== WHM configuration ==="
ls -lah generated/whm.json generated/*whm* 2>/dev/null

echo "=== WHM-related launch options ==="
rg -n -i 'whm\.json|whm.profile|whm-profile|whm_profile' \
  psms_ffxi_control_v1.py
=== WHM configuration ===
=== WHM-related launch options ===
1814:            raise Failure('Check generated/whm.json and the optional WHM profile.') from exc
(deck@ExosSteamDeck compainion-recovery-phase2)$ python3 - <<'PY'
import json
from pathlib import Path

p = Path("generated/whm.json")
if not p.exists():
    print("generated/whm.json is MISSING")
else:
    data = json.loads(p.read_text())
    print("generated/whm.json exists")
    print("Top-level keys:", list(data) if isinstance(data, dict) else type(data).__name__)
PY
generated/whm.json is MISSING

## Assistant

Confirmed: `generated/whm.json` is missing from the isolated worktree. The controller is stopping during WHM configuration loading, before the live test can proceed.

**Don't create an empty JSON file or copy a profile blindly.** We need to establish the expected configuration and whether the existing WHM profile can be reused.

Run these read-only commands:

```bash
cd /tmp/compainion-recovery-phase2

echo "=== WHM loader and failure context ==="
sed -n '1750,1835p' psms_ffxi_control_v1.py

echo "=== Generated files ==="
find generated -maxdepth 3 -type f -printf '%p\n' | sort

echo "=== WHM documentation and references ==="
rg -n -i 'generated/whm|whm profile|whm_profile|shadow-profile' \
  docs tests *.md 2>/dev/null
```

This will tell us:

1. What `whm.json` must contain.
2. Whether it is mandatory or optional.
3. Where the correct profile is supposed to come from.
4. Whether an existing WHM configuration is available elsewhere in the project.

Paste the output. We'll fix the configuration without disturbing the recovery changes or your active `main` checkout.

## User

\=== WHM loader and failure context === \
&#x20;   visit(port, cid, name, codec, codes, seconds, party_ready, spell_cast_times, \*diagnostics) \
&#x20;\
&#x20;\
def select_character(view, data, token, records, target): \
&#x20;   matches = [(cid, name) for cid, name in records if name.casefold() == target.casefold()] \
&#x20;   require(len(matches) == 1, 'Expected exactly one matching character on this account.') \
&#x20;   cid, name = matches[0] \
&#x20;   # view_session::read_func 0x07 checks ID, name and ownership before \
&#x20;   # requesting the next step on the data channel. \
&#x20;   payload = struct.pack('\<I4x16s', cid, name.encode('ascii')) \
&#x20;   view\.sendall(HEADER.pack(HEADER.size + len(payload), b'IXFF', 7, token) + payload) \
&#x20;   require(exact(data, 5) == bytes([2, 0, 0, 0, 0]), 'Unexpected selection response.') \
&#x20;   print('SELECT PASS —', name) \
&#x20;   return cid, name \
&#x20;\
&#x20;\
def lobby(identity, account, token, version, target=None, trial=None): \
&#x20;   with connect(identity, DATA) as data: \
&#x20;       data.sendall(struct.pack('\<B11x16s', 0xfe, token)) \
&#x20;       with connect(identity, VIEW) as view: \
&#x20;           view\.sendall(HEADER.pack(128, b'IXFF', 0x26, token) + \
&#x20;                        bytes(88) + version.encode('ascii').ljust(12, b'\0')) \
&#x20;           info = response(view, 5) \
&#x20;           require(len(info) == 12, 'Invalid version response.') \
&#x20;           view\.sendall(HEADER.pack(32, b'IXFF', 0x1f, token) + bytes(4)) \
&#x20;           require(exact(data, 5)[0] == 1, 'Expected lobby account request.') \
&#x20;           data.sendall(struct.pack('\<BI4s3x16s', 0xa1, account, socket.inet_aton(HOST), token)) \
&#x20;           listing = exact(data, 328) \
&#x20;           records = roster(response(view, 0x20), listing) \
&#x20;           names = [name for \_, name in records] \
&#x20;           print('LOBBY PASS —', ', '.join(names) if names else 'no characters') \
&#x20;           if target is not None: \
&#x20;               cid, name = select_character(view, data, token, records, target) \
&#x20;               if trial: \
&#x20;                   handoff(data, view, cid, name, token, struct.unpack_from('\<I', info)[0], trial) \
&#x20;           return names \
&#x20;\
&#x20;\
def main(): \
&#x20;   parser = argparse.ArgumentParser(description=\_\_doc\_\_) \
&#x20;   parser.add_argument('--cert', type=Path) \
&#x20;   parser.add_argument('--client-version', default='30261204_0', help='FFXI build, defaults to the paired server revisio\
n') \
&#x20;   mode = parser.add_mutually_exclusive_group() \
&#x20;   mode.add_argument('--auth-only', action='store_true') \
&#x20;   mode.add_argument('--select', metavar='NAME', help='Check character selection then disconnect') \
&#x20;   mode.add_argument('--enter', metavar='NAME', help='Attempt a live zone visit and request logout') \
&#x20;   parser.add_argument('--source', type=Path, default=SOURCE) \
&#x20;   parser.add_argument('--seconds', type=int, default=0) \
&#x20;   parser.add_argument('--party', action='store_true', help="Start ready for Exotaru's next party invitation") \
&#x20;   parser.add_argument('--shadow-capture', type=Path, metavar='NEW_JSONL', \
&#x20;                       help='Record optional read-only Hawtsforyou Cure diagnostics') \
&#x20;   parser.add_argument('--shadow-profile', type=Path, metavar='PROFILE_JSON', \
&#x20;                       help='Optional saved Hawtsforyou WHM progression for offline replay') \
&#x20;   args = parser.parse_args() \
&#x20;   if args.shadow_profile and not args.shadow_capture: \
&#x20;       parser.error('--shadow-profile requires --shadow-capture') \
&#x20;   capture = None \
&#x20;   if args.shadow_capture: \
&#x20;       if (args.enter or '').casefold() != 'hawtsforyou': \
&#x20;           parser.error('--shadow-capture requires --enter Hawtsforyou') \
&#x20;       from compainion_capabilities.ffxi.live import CureCapture \
&#x20;       try: \
&#x20;           capture = CureCapture(args.shadow_capture, args.shadow_profile) \
&#x20;       except (OSError, TypeError, AttributeError, KeyError, ValueError) as exc: \
&#x20;           raise Failure('Check generated/whm.json and the optional WHM profile.') from exc \
&#x20;   try: \
&#x20;       with capture if capture is not None else nullcontext(): \
&#x20;           if capture is not None: \
&#x20;               say('SHADOW CAPTURE — local Cure observations enabled.') \
&#x20;           \_run(args, capture) \
&#x20;   except FileExistsError as exc: \
&#x20;       if capture is None or hasattr(capture, 'worker'): \
&#x20;           raise \
&#x20;       raise Failure('Shadow capture requires a new file. Choose another filename.') from exc \
&#x20;   finally: \
&#x20;       if capture is not None and hasattr(capture, 'worker'): \
&#x20;           say('SHADOW CAPTURE —', capture.count, 'events written.', \
&#x20;               'Capture incomplete.' if capture.failed else 'Writer closed.') \
&#x20;\
&#x20;\
def \_run(args, capture): \
&#x20;   trial = None \
&#x20;   if args.enter is not None: \
&#x20;       require(0 <= args.seconds <= 3600, 'Use 0 for unlimited or 1 to 3600 seconds.') \
&#x20;       print('Checking local LandSandBoat resources at', args.source) \
&#x20;       trial = (\*resources(args.source), load_spell_cast_times(args.source), \
\=== Generated files === \
generated/.gitignore \
\=== WHM documentation and references === \
JOB_CAPABILITY_CHECKPOINT.md \
32:local-only **generated/whm**.json. Ran extraction twice and verified identical \
95:python3 -B -m compainion_capabilities.ffxi demo --catalog **generated/whm**.json \
96:python3 -B -m compainion_capabilities.ffxi character --catalog **generated/whm**.json --snapshot generated/hawtsforyou.jso\
n --key spell.cure \
100:\`python3 -B -m compainion_capabilities.ffxi.extract --output **generated/whm**.json\`. \
117:Run python3 -B -m compainion_capabilities.ffxi matrix --catalog **generated/whm**.json \
176:**generated/whm**-synthetic.jsonl and **generated/whm**-synthetic-report.json show \
188:python3 -B -m compainion_capabilities.ffxi matrix --catalog **generated/whm**.json --snapshot generated/hawtsforyou.json \
\--key spell.cure \
189:python3 -B -m compainion_capabilities.ffxi.shadow replay --catalog **generated/whm**.json --input **generated/whm**-synthetic\
.jsonl \
207:--**shadow-profile** optionally supplies persisted WHM progression. No resolver \
238:**generated/whm**.json and generated/hawtsforyou.json recorded 11 events, one \
254:python3 -B psms_ffxi_control_v1.py --enter Hawtsforyou --party --**shadow-profile** generated/hawtsforyou.json --shadow-c\
apture "$trace" \
255:python3 -B -m compainion_capabilities.ffxi.shadow replay --catalog **generated/whm**.json --input "$trace" \
&#x20;\
tests/capabilities/test_live_capture.py \
202:                str(self.path), '--**shadow-profile**', str(self.profile)] \
&#x20;\
docs/job-capabilities.md \
42:python3 -B -m compainion_capabilities.ffxi coverage --catalog **generated/whm**.json \
43:python3 -B -m compainion_capabilities.ffxi job --catalog **generated/whm**.json --key spell.cure \
44:python3 -B -m compainion_capabilities.ffxi job --catalog **generated/whm**.json --kind ability \
45:python3 -B -m compainion_capabilities.ffxi character --catalog **generated/whm**.json --snapshot generated/hawtsforyou.jso\
n --key spell.cure \
46:python3 -B -m compainion_capabilities.ffxi upcoming --catalog **generated/whm**.json --snapshot generated/hawtsforyou.json\
&#x20;\--kind spell \
47:python3 -B -m compainion_capabilities.ffxi demo --catalog **generated/whm**.json \
48:python3 -B -m compainion_capabilities.ffxi methods --catalog **generated/whm**.json --json \
56:python3 -B -m compainion_capabilities.ffxi.extract --output **generated/whm**-review\.json \
167:python3 -B -m compainion_capabilities.ffxi matrix --catalog **generated/whm**.json --snapshot generated/hawtsforyou.json \
\--key spell.cure \
168:python3 -B -m compainion_capabilities.ffxi matrix --catalog **generated/whm**.json --snapshot generated/hawtsforyou.json \
\--kind spell --json \
&#x20;\
docs/whm-shadow\.md \
21:  --**shadow-profile** generated/hawtsforyou.json --shadow-capture "$trace" \
34:The profile is optional. Omit --**shadow-profile** if saved progression is \
37:repository's **generated/whm**.json for sanitization. The trace path must be new. \
50:python3 -B -m compainion_capabilities.ffxi.shadow replay --catalog **generated/whm**.json --input "$trace" \
51:(umask 077; set -C; python3 -B -m compainion_capabilities.ffxi.shadow replay --catalog **generated/whm**.json --input "$tr\
ace" --json > "$trace.report.json") \
95:python3 -B -m compainion_capabilities.ffxi.shadow example --catalog **generated/whm**.json | \
96:  python3 -B -m compainion_capabilities.ffxi.shadow capture --catalog **generated/whm**.json | \
97:  python3 -B -m compainion_capabilities.ffxi.shadow replay --catalog **generated/whm**.json \
112:python3 -B -m compainion_capabilities.ffxi.shadow capture --catalog **generated/whm**.json > generated/session.jsonl \
113:python3 -B -m compainion_capabilities.ffxi.shadow replay --catalog **generated/whm**.json --input generated/session.jsonl\
&#x20;\--json > generated/comparison.json\
&#x20;\

## Assistant

Found the cause. The controller is working as designed; its required WHM capability catalog is missing.

The important distinction:

- `generated/whm.json` — **required** for shadow capture.
- `generated/hawtsforyou.json` — optional saved WHM progression profile. It can be omitted if unavailable.

Your own `JOB_CAPABILITY_CHECKPOINT.md` documents the extraction command.

### Step 1 — Generate the missing WHM catalog

From the isolated worktree, run:

```bash
cd /tmp/compainion-recovery-phase2

python3 -B -m compainion_capabilities.ffxi.extract \
  --output generated/whm.json
```

### Step 2 — Verify it

```bash
ls -lh generated/whm.json
python3 -B -m compainion_capabilities.ffxi demo \
  --catalog generated/whm.json
```

### Step 3 — Check the diagnostic filename

Before retrying, make sure the failed attempt didn't leave a file behind:

```bash
test ! -e generated/hawtsforyou-20261221T011317Z.jsonl \
  && echo "Diagnostic filename available" \
  || echo "Diagnostic file already exists — choose a new filename"
```

**Don't change the controller or create a placeholder JSON.** The catalog needs to be extracted from the project's local game resources.

Once extraction and verification succeed, we can retry the original launch with the optional profile omitted if necessary.

## User

(**deck@ExosSteamDeck compainion-recovery-phase2**)$ cd /tmp/compainion-recovery-phase2 \
&#x20;\
python3 -B -m compainion_capabilities.ffxi.extract \ \
&#x20; --output generated/whm.json \
{ \
&#x20; "controllers": [ \
&#x20;   "spell.cure" \
&#x20; ], \
&#x20; "counts": { \
&#x20;   "ability": 9, \
&#x20;   "skill": 9, \
&#x20;   "spell": 114, \
&#x20;   "trait": 23, \
&#x20;   "trust": 122, \
&#x20;   "weapon_skill": 25 \
&#x20; }, \
&#x20; "effects": 668, \
&#x20; "equipment": 5242, \
&#x20; "levels": 99, \
&#x20; "spell_acquisition": { \
&#x20;   "job_point_gift": 2, \
&#x20;   "scroll": 109, \
&#x20;   "temporary_equipment": 2, \
&#x20;   "unknown": 1 \
&#x20; }, \
&#x20; "total": 302, \
&#x20; "unknown_routes": [ \
&#x20;   "spell.diaga_ii" \
&#x20; ], \
&#x20; "unresolved": { \
&#x20;   "ability.asylum": [ \
&#x20;     "Hostile target conflicts with party protection Lua" \
&#x20;   ], \
&#x20;   "spell.diaga_ii": [ \
&#x20;     "No verified acquisition route" \
&#x20;   ], \
&#x20;   "spell.full_cure": [ \
&#x20;     "Capture needed in upstream data", \
&#x20;     "No matching Lua action handler found" \
&#x20;   ], \
&#x20;   "spell.protectra_v": [ \
&#x20;     "Merit flag and scroll route require server confirmation" \
&#x20;   ], \
&#x20;   "spell.shellra_v": [ \
&#x20;     "Merit flag and scroll route require server confirmation" \
&#x20;   ] \
&#x20; } \
} \
(**deck@ExosSteamDeck compainion-recovery-phase2**)$ ls -lh generated/whm.json \
python3 -B -m compainion_capabilities.ffxi demo \ \
&#x20; --catalog generated/whm.json \
-rw-r--r-- 1 deck deck 888K Dec 20 18:14 generated/whm.json \
WHM | demo | LandSandBoat 38d0a402d0 \
Synthetic Hawtsforyou WHM 1 and Exotaru \
normal  eligible=yes  unlocked=yes  learned=yes  equipped=?  available=yes  implemented=yes  executable=yes \
weakness  eligible=yes  unlocked=yes  learned=yes  equipped=?  available=no  implemented=yes  executable=no \
&#x20; blockers  MP requires 8, observed 6 \
&#x20; execution_reasons  Controller Cure MP requires 8, observed 6 \
&#x20; notes  Weakness affects maximum HP/MP and speed. Use observed MP and cooldowns. \
insufficient_mp  eligible=yes  unlocked=yes  learned=yes  equipped=?  available=no  implemented=yes  executable=no \
&#x20; blockers  MP requires 8, observed 7 \
&#x20; execution_reasons  Controller Cure MP requires 8, observed 7 \
out_of_range  eligible=yes  unlocked=yes  learned=yes  equipped=?  available=no  implemented=yes  executable=no \
&#x20; blockers  Out of range at 25.00 yalms \
&#x20; execution_reasons  Outside controller range of 19 yalms \
resting  eligible=yes  unlocked=yes  learned=yes  equipped=?  available=no  implemented=yes  executable=no \
&#x20; blockers  resting must be False \
dead  eligible=yes  unlocked=yes  learned=yes  equipped=?  available=no  implemented=yes  executable=no \
&#x20; blockers  Caster HP requires 1, observed 0, Blocked by ko \
6 entries \
(**deck@ExosSteamDeck compainion-recovery-phase2**)$ test ! -e generated/hawtsforyou-20261221T011317Z.jsonl \ \
&#x20; && echo "Diagnostic filename available" \ \
&#x20; || echo "Diagnostic file already exists — choose a new filename" \
Diagnostic filename available \
(**deck@ExosSteamDeck compainion-recovery-phase2**)$ \
&#x20;\

## Assistant

<badge color="success">WHM catalog generated and verified</badge>

Excellent. The missing dependency is now present:

- `generated/whm.json` generated successfully (888 KB).
- Catalog extraction found 302 capabilities.
- Cure is registered as the controller capability.
- The demo successfully evaluated normal, Weakness, insufficient MP, out-of-range, resting, and dead scenarios.
- Your original diagnostic filename is still available.

The demo is synthetic; it does not establish live server behavior.

### Next: launch the live companion

You can now retry the original command. The saved progression profile is optional, so let's omit it for this first live capture:

```bash
cd /tmp/compainion-recovery-phase2

python3 -B psms_ffxi_control_v1.py \
  --enter Hawtsforyou \
  --party \
  --shadow-capture generated/hawtsforyou-20261221T011317Z.jsonl
```

Enter credentials when prompted.

**Keep the terminal open.** Once Hawtsforyou is connected and the party session is established, we'll begin the controlled recovery test and preserve the diagnostic output.

## User

and what was I supposed to put in her window after we're in a party?

## Assistant

You're asking about the **in-game text to enter in Hawtsforyou's chat window once she's in Exotaru's party**, not the terminal launch command.

I don't have the exact wording recovered yet, and I don't want to invent a command that could interfere with the live test.

Ask the current Codex session to search the transcripts for:

<WritingBlock id="61942" variant="chat_message">Search all local Codex transcripts for the exact instructions given to the user for what to type into Hawtsforyou's in-game chat window after Exotaru invites her to the party.

Look for instructions involving party setup, companion activation, chat commands, tells, autorest, follow, and WHM behavior.

Return the exact text to enter, preserving capitalization and slash prefixes, plus the transcript filename and surrounding context. Do not infer or invent the command.</WritingBlock>

**Hold off typing anything into her window until we recover the original instruction.**

## User

The latest explicit instructions are in `rollout-2026-12-20T14-47-45-01a2956c-cbfa-75c0-823c-9dbefd946276.jsonl`, dated **2026-12-20**. In the “Launch Hawtsforyou” instructions, the transcript says: “After Exotaru invites Hawtsforyou and `PARTY PASS` appears, enable the existing gameplay functions:” Then it gives these exact lines to enter:
```
/follow
/vitals
/autoheal on
/autorest on

```

An earlier message in that same transcript says to use these commands after party membership is confirmed:
```
/follow
/autoheal on
/autorest on
/sound party

```

The later, more specific live diagnostic instructions add `/vitals` and don’t include `/sound party`. I found no matching instruction to send a tell or whisper.

## Assistant

That's it. After Exotaru invites Hawtsforyou and **`PARTY PASS`** appears, enter these four commands in Hawtsforyou's in-game chat window, one at a time:

```text
/follow
/vitals
/autoheal on
/autorest on
```

These are the latest explicit instructions for the live diagnostic setup.

Then leave her running and we'll test the recovery behavior:

1. Let her enter automatic recovery.
2. Move Exotaru away.
3. Check that Hawtsforyou stays resting.
4. Test emergency Cure.
5. Confirm she returns to resting until HP and MP are full.

Keep the diagnostic capture running throughout.

## User

/follow
/vitals
/autoheal on
/autorest onAlready grouped with Exotaru.
Follow armed.
Paused — waiting for current same-zone party data.
=== PARTY VITALS — watching HP and MP changes. /vitals off to stop ===
Hawtsforyou      HP 30 (100%)  MP 26 (100%)  updated 202.8s ago
Exotaru          HP 143 (78%)  MP 74 (90%)  updated 202.8s ago
AUTOHEAL ON — Exotaru below 75% HP. /autoheal off to disable.
AUTOHEAL — Waiting for Exotaru in a current same-zone party roster.
Holding position.
AUTOHEAL — Waiting for current HP and MP.
AUTOHEAL — Waiting for current HP and MP.
AUTOHEAL — Waiting for current HP and MP.
Sending follow movement.
Holding position.
Sending follow movement.
AUTOHEAL — Waiting for current HP and MP.
Holding position.
Sending follow movement.
Holding position.
Sending follow movement.
Holding position.
Sending follow movement.
Holding position.
Sending follow movement.
Holding position.
Sending follow movement.
Holding position.
Sending follow movement.
Holding position.
Sending follow movement.
Holding position.
Sending follow movement.
Holding position.
Sending follow movement.
Holding position.
Sending follow movement.
Exotaru          HP 142 (77%)  MP 74 (90%)  updated 0.0s ago
Exotaru          HP 141 (77%)  MP 74 (90%)  updated 0.0s ago
Holding position.
Sending follow movement.
Holding position.
Sending follow movement.
Holding position.
Sending follow movement.
Holding position.
Sending follow movement.
Holding position.
Sending follow movement.
Exotaru          HP 140 (76%)  MP 74 (90%)  updated 0.0s ago
Exotaru          HP 137 (74%)  MP 74 (90%)  updated 0.0s ago
Holding position before Cure.
AUTO CURE — Exotaru at 74%
CURE REQUEST — Exotaru. Waiting for server result and cast-duration hold.
CAST INITIATED — Cure • configured casting duration 2.000 seconds; follow hold 2.000 seconds.
AUTOHEAL — Wait for the current cast or recast timer.
Holding follow until cast timing and action state both clear.
CAST WAIT EXPIRED — Cure • monotonic hold 2.000 seconds elapsed.
CURE CONFIRMED — Exotaru recovered 11 HP.
FOLLOW RESUMED — Exotaru • cast hold released. Movement depends on fresh position and distance.
Hawtsforyou      HP 30 (100%)  MP 18 (69%)  updated 0.0s ago
Exotaru          HP 148 (80%)  MP 74 (90%)  updated 0.0s ago
Sending follow movement.
Exotaru          HP 147 (80%)  MP 74 (90%)  updated 0.0s ago
Holding position.
Exotaru          HP 143 (78%)  MP 74 (90%)  updated 0.0s ago
Sending follow movement.
Holding position.
Sending follow movement.
Holding position.
Sending follow movement.
Holding position.
Sending follow movement.
Exotaru          HP 141 (77%)  MP 74 (90%)  updated 0.0s ago
Exotaru          HP 140 (76%)  MP 74 (90%)  updated 0.0s ago
Exotaru          HP 139 (75%)  MP 74 (90%)  updated 0.0s ago
Holding position.
Sending follow movement.
Holding position.
Sending follow movement.
Holding position.
Sending follow movement.
Exotaru          HP 137 (74%)  MP 74 (90%)  updated 0.0s ago
Holding position before Cure.
AUTO CURE — Exotaru at 74%
AUTOHEAL — Waiting for current HP and MP.
Auto Cure cancelled before casting — conditions changed.
Holding position before Cure.
AUTO CURE — Exotaru at 74%
CURE REQUEST — Exotaru. Waiting for server result and cast-duration hold.
CAST INITIATED — Cure • configured casting duration 2.000 seconds; follow hold 2.000 seconds.
AUTOHEAL — Wait for the current cast or recast timer.
Holding follow until cast timing and action state both clear.
CAST WAIT EXPIRED — Cure • monotonic hold 2.000 seconds elapsed.
CURE CONFIRMED — Exotaru recovered 11 HP.
FOLLOW RESUMED — Exotaru • cast hold released. Movement depends on fresh position and distance.
Hawtsforyou      HP 30 (100%)  MP 10 (38%)  updated 0.0s ago
Sending follow movement.
Exotaru          HP 148 (80%)  MP 74 (90%)  updated 0.0s ago
Hawtsforyou      HP 29 (96%)  MP 10 (38%)  updated 0.0s ago
Exotaru          HP 147 (80%)  MP 74 (90%)  updated 0.0s ago
Exotaru          HP 146 (79%)  MP 74 (90%)  updated 0.0s ago
Holding position.
Exotaru          HP 144 (78%)  MP 74 (90%)  updated 0.0s ago
Sending follow movement.
Exotaru          HP 143 (78%)  MP 74 (90%)  updated 0.0s ago
Holding position.
Exotaru          HP 142 (77%)  MP 74 (90%)  updated 0.0s ago
Exotaru          HP 141 (77%)  MP 74 (90%)  updated 0.0s ago
Exotaru          HP 139 (75%)  MP 74 (90%)  updated 0.0s ago
Exotaru          HP 137 (74%)  MP 74 (90%)  updated 0.0s ago
Holding position before Cure.
AUTO CURE — Exotaru at 74%
CURE REQUEST — Exotaru. Waiting for server result and cast-duration hold.
CAST INITIATED — Cure • configured casting duration 2.000 seconds; follow hold 2.000 seconds.
AUTOHEAL — Wait for the current cast or recast timer.
Holding follow until cast timing and action state both clear.
Exotaru          HP 135 (73%)  MP 74 (90%)  updated 0.0s ago
CAST WAIT EXPIRED — Cure • monotonic hold 2.000 seconds elapsed.
Exotaru          HP 134 (73%)  MP 74 (90%)  updated 0.0s ago
CURE CONFIRMED — Exotaru recovered 11 HP.
FOLLOW RESUMED — Exotaru • cast hold released. Movement depends on fresh position and distance.
Hawtsforyou      HP 29 (96%)  MP 2 (7%)  updated 0.0s ago
Exotaru          HP 145 (79%)  MP 74 (90%)  updated 0.0s ago
Holding position.
Sending follow movement.
Exotaru          HP 143 (78%)  MP 74 (90%)  updated 0.0s ago
Holding position.
Exotaru          HP 141 (77%)  MP 74 (90%)  updated 0.0s ago
Sending follow movement.
Holding position.
Exotaru          HP 140 (76%)  MP 74 (90%)  updated 0.0s ago
Sending follow movement.
Holding position.
Exotaru          HP 134 (73%)  MP 74 (90%)  updated 0.0s ago
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
Sending follow movement.
Holding position.
AUTOHEAL — Waiting for current HP and MP.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
Exotaru          HP 132 (72%)  MP 74 (90%)  updated 0.0s ago
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
Exotaru          HP 131 (71%)  MP 74 (90%)  updated 0.0s ago
Exotaru          HP 129 (70%)  MP 74 (90%)  updated 0.0s ago
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
Exotaru          HP 127 (69%)  MP 74 (90%)  updated 0.0s ago
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
Exotaru          HP 125 (68%)  MP 74 (90%)  updated 0.0s ago
Exotaru          HP 123 (67%)  MP 74 (90%)  updated 0.0s ago
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for current HP and MP.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
Exotaru          HP 121 (66%)  MP 74 (90%)  updated 0.0s ago
Exotaru          HP 119 (65%)  MP 74 (90%)  updated 0.0s ago
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
Exotaru          HP 115 (62%)  MP 74 (90%)  updated 0.0s ago
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
Exotaru          HP 112 (61%)  MP 74 (90%)  updated 0.0s ago
AUTOHEAL — Waiting for current HP and MP.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
Exotaru          HP 111 (60%)  MP 74 (90%)  updated 0.0s ago
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for current HP and MP.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
Exotaru          HP 110 (60%)  MP 74 (90%)  updated 0.0s ago
AUTOHEAL — Waiting for current HP and MP.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
Exotaru          HP 109 (59%)  MP 74 (90%)  updated 0.0s ago
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for current HP and MP.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
Exotaru          HP 108 (59%)  MP 74 (90%)  updated 0.0s ago
Exotaru          HP 107 (58%)  MP 74 (90%)  updated 0.0s ago
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
Exotaru          HP 106 (57%)  MP 74 (90%)  updated 0.0s ago
AUTOHEAL — Waiting for current HP and MP.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for current HP and MP.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.

## Assistant

**We have an important live-test finding. I would pause the test here.**

The log confirms that the companion successfully connected, joined the party, received commands, observed Exotaru's HP, and successfully cast Cure.

But there is something concerning:

### What happened

1. Hawtsforyou started at 100% HP and MP.
2. `/autoheal on` triggered Cure when Exotaru reached 74% HP.
3. Three Cure casts succeeded, consuming Hawtsforyou's MP from 26 to 2.
4. Hawtsforyou then reported:

   `AUTOHEAL — Waiting for MP — 2 available, 8 needed.`

5. Despite that, the log continued showing:
   - `Sending follow movement.`
   - `Holding position.`
   - `AUTOHEAL — Waiting for a fresh Exotaru position and target index.`

### Why this matters

Our acceptance criteria require Hawtsforyou to stop following once automatic recovery begins and remain resting until HP and MP are full.

The output does **not** show an unambiguous transition into persistent recovery. Continued follow movement at 2 MP is suspicious.

<badge color="warning">Recovery priority not yet verified</badge>

### What I want you to do now

Stop the controller with **Ctrl+C in its terminal** so the diagnostic capture can close. Don't continue deliberately draining MP or testing combat yet.

Then run:

```bash
cd /tmp/compainion-recovery-phase2

ls -lh generated/hawtsforyou-20261221T011317Z.jsonl
```

We need to inspect that capture against the controller's state transitions.

**This is exactly why we did the live test.** The automated tests passed, but actual gameplay may have exposed a gap between autoheal MP exhaustion and persistent recovery. Let's establish whether it is a real defect before changing anything.

## User

she's not auto resting

## Assistant

You're right. That's the key problem, and the live output makes it clear: **Hawtsforyou is not entering automatic resting after exhausting her MP.**

She reached 2 MP, repeatedly reported insufficient MP for Cure, but continued alternating between holding position and sending follow movement.

That means we have not passed the live recovery test.

### Immediate action

Stop the controller with **Ctrl+C** so the diagnostic capture closes cleanly.

Then, in Konsole, run:

```bash
cd /tmp/compainion-recovery-phase2

rg -n -i 'autorest|recovering|rest_tick|set_autorest|follow' \
  psms_ffxi_control_v1.py
```

I want to investigate the interaction between `/autorest on` and automatic healing.

**Important distinction:** `/autoheal on` and `/autorest on` are separate controls. The log confirms autoheal activated, but it does not confirm that autorest entered its recovery state.

We need to fix that before another live test.

## User

394:        self.accept = self.invite = self.**follow** = self.lock = False \
402:        self.**autorest** = self.auto_cycle = self.wake = self.announced = False \
404:        self.**recovering** = False \
438:    def set\_**follow**(self, enabled): \
441:        if self.**follow** == enabled: \
447:            return False, '**follow**\_target_not_observed' \
451:            return False, '**follow**\_target_unavailable' \
453:        self.**follow** = enabled \
511:    def **set_autorest**(self, enabled): \
514:        if self.**autorest** == enabled: \
526:        self.**autorest** = enabled \
528:            self.**recovering** = False \
566:                if not self.**recovering**: \
567:                    self.**autorest** = self.announced = False \
627:            self.**follow** = False \
635:            self.**recovering** = self.announced = False \
648:            say('RESURRECTION CONFIRMED — HP restored. **Follow** remains off.') \
666:                say('REST CONFIRMED — **recovering** MP.') \
672:                say('Rest ended.', 'Recovery pending.' if self.**recovering** else \
673:                    '**Follow** enabled.' if self.**follow** else 'Standing still.') \
691:                    or self.**follow**\_suspended_for_cast(now) \
723:    def **rest_tick**(self, seq, now): \
728:        if not self.**autorest**: \
729:            self.**recovering** = False \
733:                if not self.**recovering**: \
734:                    self.auto_cycle = self.**autorest** = False \
742:                # Recheck after the server confirms standing before releasing **follow**. \
746:                if not self.**autorest**: \
755:        if (not self.**autorest** or self.lock or self.preparing \
756:                or self.**follow**\_suspended_for_cast(now)): \
759:            if self.**recovering**: \
760:                self.**recovering** = self.announced = False \
764:        if not self.**recovering**: \
767:            self.**recovering** = True \
848:            self.**follow** = False \
850:            say('Position updated. **Follow** paused.') \
899:        if ((not uid and not self.**recovering**) or self.lock or self.dead is not False or self.casting \
901:                or not (manual or self.autoheal or self.**autorest** or self.**follow** or self.rest == 'resting')): \
903:        need_vitals = manual or self.autoheal or self.**autorest** or self.rest == 'resting' \
930:        if self.**follow**\_suspended_for_cast(now) or now < self.cure_ready: \
957:        if self.**recovering** and (not leader or leader[2] > EMERGENCY_HP): \
984:            if self.**follow**: \
989:        self.hold_for = uid if self.**follow** else None \
1003:        if self.**follow** and self.hold_for is None: \
1028:                '• timing data unavailable. **Follow** remains suspended.') \
1044:            f'**follow** hold {self.cast_wait_effective_duration:.3f} seconds.') \
1055:                and self.casting is None and self.hold_for is not None and self.**follow** \
1056:                and not self.**recovering**): \
1060:            self.\_shadow('**follow**\_released', now) \
1061:            say('**FOLLOW** RESUMED —', self.labels.get(held, 'party target'), \
1064:    def **follow**\_suspended_for_cast(self, now): \
1163:        if self.dead is not False and (cmd in EMOTES or cmd in ('**follow**','heal','heal on','rest','stand','heal off')\
&#x20;or cmd.startswith('cure ')): \
1170:        if cmd in ('**autorest** on','**autorest** off','**autorest**'): \
1171:            if cmd == '**autorest** on' and not self.target: \
1174:            if cmd != '**autorest**': \
1175:                self.**autorest** = cmd == '**autorest** on' \
1176:                if not self.**autorest**: \
1177:                    self.**recovering** = False \
1179:                if self.**autorest**: \
1181:            say('**AUTOREST** ON — below 8 MP, party OOM enabled.' if self.**autorest** else '**AUTOREST** OFF') \
1187:            self.**recovering** = False \
1193:            self.**autorest** = False \
1226:        elif cmd in ('party', '**follow**'): \
1229:            self.**follow** = cmd == '**follow**' \
1233:            say('**Follow** armed.' if self.**follow** else 'Standing still.') \
1248:            self.**follow** = self.accept = self.invite = False \
1262:            say('/heal rests. /stand gets up. /**autorest** on announces OOM below 8 MP and rests when safe. /**autorest** o\
ff disables it.') \
1266:            say('/party accepts Exotaru’s next invite. /**follow** also enables movement. /stop disables both. /vitals s\
hows and watches HP and MP. /vitals off stops the display. /track toggles diagnostics. /logout exits.') \
1280:                '**follow** stays suspended until the action result is observed.') \
1316:        recovery = self.**rest_tick**(seq, now) \
1329:        if line is None and (self.autoheal or self.**autorest**): \
1333:        if self.**follow**: \
1334:            if self.**follow**\_suspended_for_cast(now): \
1336:                    self.status('Holding **follow** until cast timing and action state both clear.') \
1339:        if line is None and self.**follow** and not (self.autoheal or self.**autorest**): \
1343:        if not (self.**follow** or self.accept or self.target): \
1359:        if self.**recovering**: \
1360:            return self.status('Holding **follow** until recovery completes.') \
1410:            self.**follow** = False \
1412:            return self.status('Trail too long. Regroup and type /**follow**.') \
1413:        # **Follow** the recorded path around turns. Keep the final 2.2 units free. \
1439:            self.status('Sending **follow** movement.') \
1686:                        say('Autoheal and **autorest** off. /heal rests. After PARTY PASS use /**autorest** on for OOM party\
&#x20;chat and recovery. /vitals watches HP and MP. /help lists commands. /logout ends the session.')\
&#x20;\

## Assistant

This narrows it down considerably. The code has an explicit recovery mechanism:

- `self.autorest` enables automatic resting.
- `self.recovering` marks an active recovery obligation.
- `rest_tick()` is responsible for entering and maintaining recovery.
- The main loop calls `rest_tick()` at line 1316.
- Follow movement is supposed to be blocked while `self.recovering` is true (line 1359).

The important clue is the command handler at lines 1170–1181. It should announce:

```text
AUTOREST ON — below 8 MP, party OOM enabled.
```

But your pasted live log didn't show that announcement.

### One check before changing code

In Hawtsforyou's in-game chat, enter:

```text
/autorest
```

That should report the current autorest state. Please paste the exact response.

If it reports OFF, we need to investigate why `/autorest on` wasn't enabled. If it reports ON, then the problem is further down in `rest_tick()` or its interaction with the main loop. I don't want to change recovery logic until we establish which side is failing.
