# Welcome to ChatGPT (4)

- Conversation ID: `6b288020-6a20-83e8-a59b-8b392597eb9a`
- Exported: 2026-12-21T05:02:27.668Z
- Scope: human-visible user/assistant messages on the active conversation branch
- Raw source: matching .raw.json archive containing the complete ChatGPT conversation endpoint response

---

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

## User

you told me to close it out, then you tell me to send a command through her konsole. how about you help me get her reconnected first

## Assistant

You're right. I gave you contradictory instructions. I had you stop her controller, then asked you to send an in-game command before reconnecting her. That's my mistake.

Let's get Hawtsforyou back online first. We'll use the same isolated worktree and the launch command that worked previously.

### 1. Open Konsole and reconnect Hawtsforyou

Run this:

```bash
cd /tmp/compainion-recovery-phase2

trace="generated/hawtsforyou-$(date -u +%Y%m%dT%H%M%SZ).jsonl"
echo "Diagnostic capture: $trace"

python3 -B psms_ffxi_control_v1.py \
  --enter Hawtsforyou \
  --party \
  --shadow-capture "$trace"
```

Enter her login credentials when prompted.

### 2. Once she's connected

Wait for her to join Exotaru's party. When the controller reports that she's grouped, enter these commands in **Hawtsforyou's in-game chat**, not Konsole:

```text
/follow
/vitals
/autoheal on
/autorest on
```

We'll verify the autorest announcement this time.

**Don't start combat or deliberately drain her MP yet.** First let's establish that she's connected, grouped, and autorest is actually enabled.

Paste the controller output once she's back.

## User

PARTY PASS — Exotaru
/follow
/vitals
/autoheal on
/autorest onAlready grouped with Exotaru.
Follow armed.
Paused — waiting for a fresh leader position.
=== PARTY VITALS — watching HP and MP changes. /vitals off to stop ===
Hawtsforyou      HP 29 (96%)  MP 2 (7%)  updated 7.6s ago
Exotaru          HP 96 (52%)  MP 74 (90%)  updated 7.6s ago
AUTOHEAL ON — Exotaru below 75% HP. /autoheal off to disable.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
Holding position.
AUTOHEAL — Waiting for current HP and MP.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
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
AUTOHEAL — Waiting for current HP and MP.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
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
AUTOHEAL — Waiting for current HP and MP.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.

## Assistant

She's reconnected and grouped with Exotaru. Good.

But there's one important thing: **the output still does not contain `AUTOREST ON`**. Hawtsforyou is at 2 MP (7%), so she is already below the documented 8 MP threshold.

Let's check the command directly while she's connected.

In **Hawtsforyou's in-game chat**, send just this one command:

```text
/autorest on
```

Wait for the controller's response and paste it here.

We should see:

```text
AUTOREST ON — below 8 MP, party OOM enabled.
```

Don't send any other commands yet. I want to establish whether the command handler is actually enabling autorest before we investigate the recovery loop.

## User

d MP. /vitals off stops the display. /track toggles diagnostics. /logout exits.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
/vitals
=== PARTY VITALS — watching HP and MP changes. /vitals off to stop ===
Hawtsforyou      HP 29 (96%)  MP 2 (7%)  updated 9.6s ago
Exotaru          HP 96 (52%)  MP 74 (90%)  updated 9.6s ago
Paused — waiting for a fresh leader position.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
Holding position.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.

## Assistant

I don't see a response to `/autorest on` in that output. I see another `/vitals` report, but no confirmation that autorest was enabled.

Also, the repeated **“Paused — waiting for a fresh leader position”** matters. The controller may not have the fresh party-position data it needs to make a safe recovery decision.

Let's avoid changing anything else until we know what commands Hawtsforyou is receiving.

**Please type this exact command in her in-game chat:**

```text
/autorest on
```

Then wait a few seconds and paste the next output, starting with the first line after you send it. Don't type `/vitals` afterward; I want to see the actual autorest response without another command obscuring it.

## User

AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for current HP and MP.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
/autorest on
/raiseaccept retries a pending Raise. Automatic acceptance is enabled.
/sound party uses <scall1>. /sound local uses desktop audio or terminal bell. /sound off sends plain OOM.
/heal rests. /stand gets up. /autorest on announces OOM below 8 MP and rests when safe. /autorest off disables it.
During recovery, /autoheal on allows emergency Cure at 40% HP or less.
/cure Exotaru casts once. /autoheal on or /autoheal off controls healing below 75%.
Emotes: bow, salute, laugh, no, yes, wave, goodbye, joy, cheer, clap, smile, dance
/party accepts Exotaru’s next invite. /follow also enables movement. /stop disables both. /vitals shows and watches HP and MP. /vitals off stops the display. /track toggles diagnostics. /logout exits.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
/vitals
=== PARTY VITALS — watching HP and MP changes. /vitals off to stop ===
Hawtsforyou      HP 29 (96%)  MP 2 (7%)  updated 9.6s ago
Exotaru          HP 96 (52%)  MP 74 (90%)  updated 9.6s ago
Paused — waiting for a fresh leader position.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
Holding position.
AUTOHEAL — Waiting for a fresh Exotaru position and target index.
AUTOHEAL — Waiting for MP — 2 available, 8 needed.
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
AUTOHEAL — Waiting for current HP and MP.
AUTOHEAL — Waiting for MP — 2 availabl


it's not fucking working. are you completely incapable of doing this right now?

## Assistant

No. You're right to be angry. I've had you repeat commands without diagnosing why they fail, and I've wasted your time.

**I can see a concrete problem now:** `/autorest on` is returning the general command-help text instead of the expected `AUTOREST ON` confirmation. That means we cannot assume the command handler is being reached. I should have caught that instead of asking you to repeat it.

Hawtsforyou is currently connected. **Don't disconnect her. Don't send any more in-game commands.**

### Let's inspect the actual command handler

Open a **second Konsole tab** with `Ctrl+Shift+T`, leaving her controller running in the original tab.

Run this read-only command:

```bash
cd /tmp/compainion-recovery-phase2

sed -n '1150,1195p' psms_ffxi_control_v1.py
```

Paste the output here.

I want to establish why `/autorest on` falls through to help, then trace why the recovery loop isn't resting her. We should fix the cause in the isolated worktree and run the tests before asking you to risk another live session.

## User

sed -n '1150,1195p' psms_ffxi_control_v1.py
            self.disable_auto()
            say('Cure result message', msg, '— healing unconfirmed. Check /vitals.')
        self.finish_cast(now)
        self.cure_ready = now + CURE_RECAST

    def command(self, line, seq, now):
        cmd = line.strip().lower().lstrip('/')
        if cmd == 'raiseaccept':
            if self.dead is True and self.raise_offer:
                self.raise_sent = False
                return self.accept_raise(seq)
            say('No pending Raise offer.')
            return b''
        if self.dead is not False and (cmd in EMOTES or cmd in ('follow','heal','heal on','rest','stand','heal off') or cmd.startswith('cure ')):
            say('Movement and actions locked until living HP is confirmed.')
            return b''
        if cmd in ('sound party','sound local','sound off'):
            self.sound = cmd.split()[1]
            say('OOM sound mode', self.sound)
            return b''
        if cmd in ('autorest on','autorest off','autorest'):
            if cmd == 'autorest on' and not self.target:
                say('Join Exotaru’s party first.')
                return b''
            if cmd != 'autorest':
                self.autorest = cmd == 'autorest on'
                if not self.autorest:
                    self.recovering = False
                self.quiet_since = now
                if self.autorest:
                    self.watch_vitals = True
            say('AUTOREST ON — below 8 MP, party OOM enabled.' if self.autorest else 'AUTOREST OFF')
            return b''
        if cmd in ('heal','heal on','rest'):
            return self.camp(seq, now, True)
        if cmd in ('stand','heal off'):
            self.quiet_since = now
            self.recovering = False
            if self.rest != 'idle':
                return self.camp(seq, now, False)
            say('Already standing.')
            return b''
        if cmd in ('stop','quit','logout'):
            self.autorest = False
            self.wake = self.rest != 'idle'
        if self.rest != 'idle' and (cmd.startswith('cure ') or cmd in EMOTES):

## Assistant

Thank you. This is useful, and I need to correct my previous diagnosis.

**The command handler does support `/autorest on`.** The code explicitly recognizes it, enables `self.autorest`, and should print `AUTOREST ON — below 8 MP, party OOM enabled.`

So the problem is not that this command is missing from the handler. The unexpected help response suggests the incoming command may not be reaching this handler as `/autorest on`, or another part of the input-processing path is intercepting it.

Let's trace that path rather than changing the recovery code blindly.

The next step is to inspect how incoming chat messages are dispatched. Keep Hawtsforyou running in the original terminal.

In the second Konsole tab, run:

```bash
cd /tmp/compainion-recovery-phase2

rg -n -C 5 'self\.command\(|\.command\(line|Unknown command|/raiseaccept retries|/autorest on announces|cmd in .*help|cmd == .help.' psms_ffxi_control_v1.py
```

Paste the results.

This should show whether the incoming chat parser is stripping, splitting, or misrouting the command before it reaches the handler.

I won't ask you to restart her or repeat the command. We'll diagnose the running version's code path first.

## User

1255-                self.wake = True \
1256-                say('Standing before logout. Repeat /logout to proceed if standing is unconfirmed.') \
1257-            else: \
1258-                self.quit = True \
1259-        else: \
1260:            say('**/raiseaccept retries** a pending Raise. Automatic acceptance is enabled.') \
1261-            say('/sound party uses \<scall1>. /sound local uses desktop audio or terminal bell. /sound off sends plai\
n OOM.') \
1262:            say('/heal rests. /stand gets up. **/autorest on announces** OOM below 8 MP and rests when safe. /autorest o\
ff disables it.') \
1263-            say(f'During recovery, /autoheal on allows emergency Cure at {EMERGENCY_HP}% HP or less.') \
1264-            say('/cure Exotaru casts once. /autoheal on or /autoheal off controls healing below 75%.') \
1265-            say('Emotes:', ', '.join(EMOTES)) \
1266-            say('/party accepts Exotaru’s next invite. /follow also enables movement. /stop disables both. /vitals s\
hows and watches HP and MP. /vitals off stops the display. /track toggles diagnostics. /logout exits.') \
1267-        return b'' \
\-- \
1280-                'follow stays suspended until the action result is observed.') \
1281-        if self.sent and now-self.last_emote > 6: \
1282-            say('No server confirmation for /' + self.sent) \
1283-            self.sent = None \
1284-        if line is not None: \
1285:            payload = **self.command(**&#x6C;ine, seq, now) \
1286-            if payload or self.quit: \
1287-                return payload \
1288-        if self.logout_after_rest and self.rest == 'idle': \
1289-            self.quit = True \
1290-            return b''\
&#x20;\

## Assistant

There it is. That output is coming from the **generic unknown-command fallback at line 1259**.

So `/autorest on` is not matching the command condition at lines 1170–1181. The recovery routine hasn't even had a chance to respond to that command.

We need to find out what text the parser is actually passing into `self.command()`.

In the second Konsole tab, run:

```bash
cd /tmp/compainion-recovery-phase2

rg -n 'line\s*=|def .*chat|def .*message|chat.*parse|parse.*chat|self\.command' psms_ffxi_control_v1.py
```

Paste the output.

**Hawtsforyou can stay connected.** We're now tracing a specific failure in command recognition, rather than guessing at the recovery logic.

## User

39:**def require(ok, message**): \
81:    dead**line =** time.monotonic() + 12 \
300:**def message**s(raw): \
542:    **def status(self, message**): \
1032:        dead**line =** now + float(duration) \
1035:            dead**line =** self.cast_wait_until \
1269:    def tick(self, seq, now, **line=**&#x4E;one): \
1285:            payload = **self.command**(line, seq, now) \
1558:    pending.confirmation_dead**line =** now + PARTY_LEAVE_CONFIRM_TIMEOUT \
1637:        dead**line =** time.monotonic() + 12 \
1681:                        dead**line =** time.monotonic() + seconds if seconds else math.inf \
1696:                **line =** None \
1703:                        **line =** sys.stdin.readline() or '/logout' \
1706:                        dead**line =** 0 \
1712:                    dead**line =** time.monotonic() + 45 \
1720:                    terminal\_**line=**&#x6C;ine, seq=seq, now=time.monotonic(),\
&#x20;\

## Assistant

This gives us the next important clue: the controller reads terminal input at line 1703, then passes it through `tick()` at line 1720. We need to see how server chat messages become commands and whether terminal input is being confused with in-game chat.

In the second Konsole tab, run:

```bash
cd /tmp/compainion-recovery-phase2

sed -n '280,325p' psms_ffxi_control_v1.py
sed -n '1675,1730p' psms_ffxi_control_v1.py
```

Paste both outputs.

Keep Hawtsforyou connected. I won't ask you to repeat `/autorest on` again until we've identified the input path.

## User

require(len(body) >= 21 and digest(body[:-16]) == body[-16:],
            'Map checksum failed. World entry unconfirmed.')
    bits, = struct.unpack_from('<I', body, len(body)-20)
    require(8 <= bits <= (len(body)-20)*8, 'Invalid map bit count.')
    if body[0] == 0:
        return body[1:bits//8]
    require(body[0] == 1, 'Unknown map encoding.')
    result = bytearray()
    n = value = 0
    for pos in range(8, bits):
        value |= ((body[pos//8] >> (pos % 8)) & 1) << n
        n += 1
        if (n, value) in codes:
            result.append(codes[n, value])
            n = value = 0
        require(n < 32, 'Unknown map code.')
    require(n == 0, 'Incomplete map code.')
    return bytes(result)


def messages(raw):
    while raw:
        require(len(raw) >= 4, 'Truncated map packet.')
        size = (raw[1] & 254)*2
        require(4 <= size <= len(raw), 'Invalid map packet size.')
        yield struct.unpack_from('<H', raw)[0] & 511, raw[4:size]
        raw = raw[size:]


def frame(seq, ack, payload, codec=None):
    header = struct.pack('<HH4xI16x', seq, ack, int(time.time()))
    if codec is None:
        return header + payload + digest(payload)
    data = bytes(1) + payload
    data += struct.pack('<I', len(data)*8)
    return header + codec.transform(data + digest(data), False)


def zone_login(cid, name):
    req = bytearray(92)
    struct.pack_into('<BBH', req, 0, 10, 46, 1)
    struct.pack_into('<I', req, 12, cid)
    struct.pack_into('15s', req, 34, name.encode('ascii'))
    struct.pack_into('<4sH', req, 84, b'WIN', 2)
    req[4] = sum(req[8:]) & 255
    return frame(1, 0, req)
                        require(body[:4] == struct.pack('<I', cid), 'Wrong map character.')
                        print('MAP LOGIN PASS —', name, flush=True)
                        logged = True
                        payload = struct.pack('<BBH8x', 12, 6, seq)
                    elif kind == 8 and logged and not ready and not leaving:
                        ready = True
                        deadline = time.monotonic() + seconds if seconds else math.inf
                        say('ZONE PASS —', name, f'• {seconds}s limit' if seconds else '• no session timer')
                        if controls.accept:
                            say('PARTY READY — Exotaru only. Standing still.')
                        say('Automatic Raise acceptance enabled. KO locks movement.')
                        say('Autoheal and autorest off. /heal rests. After PARTY PASS use /autorest on for OOM party chat and recovery. /vitals watches HP and MP. /help lists commands. /logout ends the session.')
                    elif kind == 11:
                        require(body and body[0] == 1, 'Map requested another transition. Stopping.')
                        udp.send(frame(seq, ack, struct.pack('<BBHHH', 13, 4, seq, 1, 0), codec))
                        print('LOGOUT reply received and acknowledged.')
                        require(ready, 'Zone entry unconfirmed.')
                        return
                if pending_action is not None and expire_party_leave_confirmation(
                        control_broker, event_journal, pending_action, time.monotonic()):
                    pending_action = None
                line = None
                if ready and not leaving and not payload and time.monotonic() < deadline:
                    # Deterministic tick order: receive() for every server event;
                    # poll one terminal line; atomically claim/process at most one
                    # external request; then tick() handles terminal input before
                    # the existing autonomous controller policies.
                    if sys.stdin.isatty() and select.select([sys.stdin], [], [], 0)[0]:
                        line = sys.stdin.readline() or '/logout'
                    payload = controls.tick(seq, time.monotonic(), line)
                    if controls.quit:
                        deadline = 0
                if time.monotonic() >= deadline:
                    controls.disable_auto()
                    if leaving or not logged:
                        raise Failure('No confirmed departure. Allow server timeout before reconnecting.')
                    leaving = True
                    deadline = time.monotonic() + 45
                    print('Requesting normal logout…', flush=True)
                    payload = struct.pack('<BBHHH', 0xe7, 4, seq, 1, 1)
                # One request is drained every map-loop iteration, including
                # iterations carrying output or performing normal logout.
                control_result = process_control_request(
                    control_broker, control_adapter, event_journal,
                    ready=ready, leaving=leaving, controls_quit=controls.quit,
                    terminal_line=line, seq=seq, now=time.monotonic(),
                    outgoing_payload_busy=bool(payload), pending_action=pending_action)
                if isinstance(control_result, PendingPartyLeave):
                    pending_action = control_result
                    payload = control_result.payload
                heartbeat.beat()
                request = frame(seq, ack, payload, codec)
                time.sleep(0.25)
        finally:
            if pending_action is not None:
                try:

## Assistant

This confirms the input path: **the companion reads commands from the Konsole terminal running `psms_ffxi_control_v1.py`**, via `sys.stdin.readline()` at line 1703. It does not read `/autorest on` from FFXI's in-game chat.

I gave you the wrong direction earlier by having you enter these as in-game chat commands. Sorry.

One important distinction: the code you showed does recognize `autorest on`. If that exact input reaches `command()`, it should print `AUTOREST ON — below 8 MP, party OOM enabled.` or, if the party target is missing, `Join Exotaru’s party first.` The generic help output means it is reaching the fallback instead.

**Please tell me one thing:** when you entered `/autorest on` and got the help text, did you type it in the Konsole tab running the Python process, or in FFXI's chat window? Keep Hawtsforyou connected while we pin this down.

## User

well, since it appeared in the history of that terminal output I sent you, I'm guessing it must have been that I typed it into that terminal window. unless you know some magical way that I could have typed it into the client window and it just happened to appear in the terminal window. that is sarcasm btw. NO the only way that text could have appeared in the terminal paste, is if it was typed into the terminal

## Assistant

You're right. I should have inferred that from the terminal output instead of asking you an obvious question. You typed it into Konsole. My mistake.

The source confirms that terminal input is passed to `tick()`, and `tick()` passes it to `command()`. The unresolved problem is why `autorest on` is reaching the generic help fallback even though the handler explicitly recognizes it.

Let's stop making you repeat commands. I need to inspect the exact command handler and tick logic together, particularly how `line` is transformed before dispatch. Please run this single read-only command:

```bash
sed -n '1145,1300p' psms_ffxi_control_v1.py
```

I'll trace the actual branches against the output you observed before asking you to do anything else. Hawtsforyou can remain connected.

## User

if msg == 7:
            self.cure_failures = 0
            self.last_success = now
            say('CURE CONFIRMED — Exotaru recovered', field(181,17), 'HP.')
        else:
            self.disable_auto()
            say('Cure result message', msg, '— healing unconfirmed. Check /vitals.')
        self.finish_cast(now)
        self.cure_ready = now + CURE_RECAST

    def command(self, line, seq, now):
        cmd = line.strip().lower().lstrip('/')
        if cmd == 'raiseaccept':
            if self.dead is True and self.raise_offer:
                self.raise_sent = False
                return self.accept_raise(seq)
            say('No pending Raise offer.')
            return b''
        if self.dead is not False and (cmd in EMOTES or cmd in ('follow','heal','heal on','rest','stand','heal off') or cmd.startswith('cure ')):
            say('Movement and actions locked until living HP is confirmed.')
            return b''
        if cmd in ('sound party','sound local','sound off'):
            self.sound = cmd.split()[1]
            say('OOM sound mode', self.sound)
            return b''
        if cmd in ('autorest on','autorest off','autorest'):
            if cmd == 'autorest on' and not self.target:
                say('Join Exotaru’s party first.')
                return b''
            if cmd != 'autorest':
                self.autorest = cmd == 'autorest on'
                if not self.autorest:
                    self.recovering = False
                self.quiet_since = now
                if self.autorest:
                    self.watch_vitals = True
            say('AUTOREST ON — below 8 MP, party OOM enabled.' if self.autorest else 'AUTOREST OFF')
            return b''
        if cmd in ('heal','heal on','rest'):
            return self.camp(seq, now, True)
        if cmd in ('stand','heal off'):
            self.quiet_since = now
            self.recovering = False
            if self.rest != 'idle':
                return self.camp(seq, now, False)
            say('Already standing.')
            return b''
        if cmd in ('stop','quit','logout'):
            self.autorest = False
            self.wake = self.rest != 'idle'
        if self.rest != 'idle' and (cmd.startswith('cure ') or cmd in EMOTES):
            say('Resting. Use /stand first.')
            return b''
        if cmd in ('autoheal on', 'autoheal off', 'autoheal'):
            if cmd == 'autoheal off':
                self.disable_auto()
            elif cmd == 'autoheal on' and self.target:
                self.autoheal = self.watch_vitals = True
                self.cure_failures = 0
                self.cure_wait_reason = None
                say('AUTOHEAL ON — Exotaru below 75% HP. /autoheal off to disable.')
            elif cmd == 'autoheal on':
                say('Join Exotaru’s party first, then /autoheal on.')
            else:
                say('Autoheal', 'on' if self.autoheal else 'off')
            return b''
        if cmd in ('stop', 'logout', 'quit'):
            self.disable_auto()
        if cmd.split() == ['cure', 'exotaru']:
            refresh = self.refresh_observations(seq, now, manual=True)
            if refresh:
                say('Refreshing party or position data. Cure not sent. Repeat /cure Exotaru after the update.')
                return refresh
            return self.request_cure(seq, now)
        if cmd in EMOTES:
            if now - self.last_emote < 2:
                say('Wait two seconds between emotes.')
            else:
                self.last_emote, self.sent = now, cmd
                say('Sending /' + cmd)
                return struct.pack('<BBHIHBBHH', 0x5d, 8, seq, 0, 0, EMOTES[cmd], 0, 0, 0)
        elif cmd in ('party', 'follow'):
            self.accept = not self.target
            self.preparing = self.hold_for = None
            self.follow = cmd == 'follow'
            self.reset_trail()
            self.state = ''
            say('Only Exotaru party invites enabled.' if self.accept else 'Already grouped with Exotaru.')
            say('Follow armed.' if self.follow else 'Standing still.')
        elif cmd in ('vitals', 'vitals on', 'vitals off'):
            self.watch_vitals = cmd != 'vitals off'
            if self.watch_vitals:
                say('=== PARTY VITALS — watching HP and MP changes. /vitals off to stop ===')
                for uid in dict.fromkeys([self.cid, *self.party]):
                    self.show_vitals(uid, now)
            else:
                say('Vitals display off.')
        elif cmd == 'track':
            self.trace = not self.trace
            self.report_at = 0
            say('Position diagnostics', 'on' if self.trace else 'off')
        elif cmd == 'stop':
            self.preparing = self.hold_for = None
            self.follow = self.accept = self.invite = False
            self.reset_trail()
            say('Stopped. Auto-accept off.')
        elif cmd in ('logout', 'quit'):
            self.preparing = self.hold_for = None
            if self.rest != 'idle' and not self.logout_after_rest:
                self.logout_after_rest = True
                self.wake = True
                say('Standing before logout. Repeat /logout to proceed if standing is unconfirmed.')
            else:
                self.quit = True
        else:
            say('/raiseaccept retries a pending Raise. Automatic acceptance is enabled.')
            say('/sound party uses <scall1>. /sound local uses desktop audio or terminal bell. /sound off sends plain OOM.')
            say('/heal rests. /stand gets up. /autorest on announces OOM below 8 MP and rests when safe. /autorest off disables it.')
            say(f'During recovery, /autoheal on allows emergency Cure at {EMERGENCY_HP}% HP or less.')
            say('/cure Exotaru casts once. /autoheal on or /autoheal off controls healing below 75%.')
            say('Emotes:', ', '.join(EMOTES))
            say('/party accepts Exotaru’s next invite. /follow also enables movement. /stop disables both. /vitals shows and watches HP and MP. /vitals off stops the display. /track toggles diagnostics. /logout exits.')
        return b''

    def tick(self, seq, now, line=None):
        dt = max(0, min(now-self.last, 0.40))
        self.last = now
        self._shadow('check', now)
        self.advance_cast_wait(now)
        if (self.casting and self.casting[1] is not None
                and now-self.casting[1] >= 7 and not self.cast_timed_out):
            self.cast_timed_out = True
            self._shadow('timeout', now)
            self.disable_auto()
            say('Cure unconfirmed. Check /vitals and the game log. No retry sent; '
                'follow stays suspended until the action result is observed.')
        if self.sent and now-self.last_emote > 6:
            say('No server confirmation for /' + self.sent)
            self.sent = None
        if line is not None:
            payload = self.command(line, seq, now)
            if payload or self.quit:
                return payload
        if self.logout_after_rest and self.rest == 'idle':
            self.quit = True
            return b''
        if self.dead is not False:
            if self.dead and self.autoraise:
                return self.accept_raise(seq)
            return b''
        if self.auto_pending:
            self.auto_pending = False
            if not self.needs_cure(now):
                self.preparing = None
                self._shadow('cancelled', now)
                say('Auto Cure cancelled before casting — conditions changed.')

## Assistant

I've traced the handler now. The logic is unambiguous:

```python
cmd = line.strip().lower().lstrip('/')
if cmd in ('autorest on', 'autorest off', 'autorest'):
```

`/autorest on` should match. It cannot legitimately reach the help fallback if that exact string reaches this version of `command()`.

So the problem is not that you don't know how to enter the command. We have a discrepancy between the source we're inspecting and what the running process is doing.

Let's check whether the live process is running the expected script and whether there are multiple companion instances. This won't interrupt Hawtsforyou:

```bash
pgrep -af 'psms_ffxi_control_v1.py'
```

Paste the output. I'll use that to narrow down the discrepancy rather than send you around in another command loop.
