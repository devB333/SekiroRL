# Handoff: record the user's play (Stage 5), after the first PPO run from scratch

Written: 2026-11-27, late evening; last brought up to date 2026-12-06. Status: **an
8-hour training session with a new reward term (3.0 off at the player's death) ran on
2026-12-06 from 04:46 to 12:46 in a new run folder, `models/ppo-death-1/`, from the last
model of `models/ppo-from-clone-2/`: 139 victories in 191 fights (73%) with drawn actions,
against 67% in the old run's last 400 fights; the difference is within what chance gives.
**With its most likely action that model then won 48 of 50 fights (96%; 17:00 to 18:53,
game PID 8276)**, against 23 of 26 for the old model the day before. A 6-hour session of the
same run started at 19:13, was stopped at 19:55 by another window in front, and went on
at 19:58 and was stopped at 22:49 by another window in front (68 fights, 57 victories).
**A 7-hour session of the same run started on 2026-12-07 at 12:58 (game PID 21100, ends
about 19:59); see the section of 2026-12-07.** The user asked on Discord about more training toward 97 to 99% and
about the third phase; answered; the user chose more training of phases 1 and 2 first. See the section of 2026-12-06 at the
end. Before it:** **PPO
from the copy of the user's play (`models/ppo-from-clone-2/`) trained 1,796,521
steps in 2,008 fights. Drawing its actions, as training does, it wins about 67% (last 400
fights, no clear trend in them). Taking its most likely action it won
23 of 26 fights on 2026-12-05 (see that section): the model is stronger than the training
log says.
The stops of 2026-11-28, 12-03 and 12-04 are explained: Sekiro freezes for about a second
whenever a device is added to Windows, and Proton VPN retrying a lost connection added one
every 7 s. The reset times its inputs at the idol by the game's clock and waits such
periods out (section of 2026-12-04); that code has still not met a real freeze.
Before all this: the PPO run from scratch showed no learning; the user's own play is
recorded (17 fights, 12 wins, 54 minutes of fighting); the action set grew from 30 to 90
and the observation changed (gourds, fine animation time, new vocabulary). Commits are
pushed to `master` regularly.**

How this folder works: `current.md` describes the task in progress. When a gate is approved,
move this file to `done/` (named `YYYY-MM-DD-short-title.md`) and write a new `current.md`.
The previous handoff, `done/2026-11-27-stage-4-repeatable-encounter.md`, has every live
result of Stage 4, the user's idol menu notes, and the known gaps of the reset.

## Read first

1. `AGENTS.md` - project rules, the read-only memory contract, all commands.
2. `docs/plan.md` - decisions, stages, gates, the log in section F.
3. `MEMORY_READER.md`, the sections dated 2026-11-27 - death and respawn animations, the
   deflect and block reading, the lock-on address.

## What the user decided on 2026-11-27

- **G04 approved** ("Yes write the script"), with the one-hour soak waived and with these
  never seen live: a victory, the second deathblow and what follows it, a step-limit ending.
- Episodes run through **both health bars of the first Genichiro** (`--deathblows 2`).
  The third bar is another character (entity `1110801`) that the reader does not find.
- **Reward** (`loop.FightReward`), per full bar: boss posture damage +2.0, boss HP +1.0,
  player HP -1.0, player posture damage -0.25. The user set the order; the numbers are the
  agent's.
- **Lock-on** on the boss in every fight, kept by `reset.LockKeeper`.
- After the PPO run: **record the user's play next**, and **add actions**: sprint, heal,
  charged thrust, combat art. **Read the gourd count from memory** instead of counting
  drinks. The user also asked for the Mikiri counter; it needs no new action (dodge toward
  a thrust is `forward+dodge`) and the user was told so.
- Raised earlier and still open: a **penalty for button spamming**. Nothing is written.

## The PPO run from scratch (`models/run-3h/`, plan task S06-T04)

Three starts into one folder; `episodes.jsonl` has all of them.

| Start | Fights | Steps at the end | Why it stopped |
|---|---|---|---|
| 1 | 16 | 4,881 | The user turned the screen off |
| 2 | 1 | 4,923 | Another window was in front |
| 3 | 88 | 35,478 | The game window lost the front after 2 hours |

- 105 fights, all lost, no deathblow. 16 invalid steps, all in the three fights that were
  cut by the focus loss. Every reset worked without a retry (24 to 45 s).
- **No learning.** In groups of about 17 fights: length 30, 37, 38, 35, 36, 29 s; boss HP
  left 96, 93, 95, 95, 94, 96%. Best single fight: 67% left.
- Lock-on: 183 presses in 105 fights, 567 steps not locked of 35,478. The longest fight
  was 764 steps.
- `winutil.keep_awake()` held for the 2 hours of the third start.
- **This model has 30 outputs and cannot be loaded now that there are 50 actions.**
- Summary script: `python.exe tools/summarise_run.py models/run-3h`.

## What was written after the run

- **Action set, 50 actions** (`sekirorl/actions.py`): four button modes added after the
  first six, so actions 0 to 29 keep their numbers. `sprint` (dodge held), `heal`
  (`use_item`, D-pad up, new in `controller.BUTTONS`), `thrust` (attack held),
  `combat_art` (guard and attack tapped together; a mode may now name several buttons).
  **None of the four has been sent to the game.** Whether the user's bindings are B and
  D-pad up, and which combat art is equipped, were asked and not answered yet.
- **`sekirorl/pad.py`**: `XInputPads.read(slot)` with `XInputGetState` only.
- **`sekirorl/demos.py`**:
  - `record`: pad state on every change (polled 125 times a second, all four slots),
    a snapshot 62.5 times a second, raw values only, to `demos/` (ignored by git).
  - `fights()`: cuts a recording the way `StepLoop` does (same start rule, same validity
    rule through the new `loop.Liveness`, same endings, same reward).
  - `Labeller`: the nearest action for each step from what the pad did between that
    step's start and the next, with flags for what the action leaves out (`diagonal`,
    `lost_press`, `outside`, `held_<button>`, `two_held`).
  - `report`: fights, label counts and the share of flagged steps (plan task S05-T03).
- `logs/scratch/find_gourds.py` (scratch, ignored by git): value scan and pointer search
  for the gourd count, reads only. Its self-test found the known HP route.

## Recording session of 2026-11-27 (game PID 16608, controller on)

- **The user's controller is a DualSense on USB.** XInput does not show it (Steam
  translates it inside the game only). `pad.DualSensePad` reads its HID input reports,
  opened for reading only, and maps them to the Xbox layout; the recorder sees it as slot
  4. The user pressed L1, R1, circle, cross, D-pad up, R3 and pushed the stick forward,
  and all seven came through in order. The Bluetooth report shapes are written from
  documentation and untested.
- **Gourd charges found in memory** (`MEMORY_READER.md`, last section): the Healing Gourd
  entry of the item list, found by item ID `0x40000BB8`. 9 to 3 over six drinks the user
  counted. In the recording every fight starts at 9 and falls as the user heals.
  `Snapshot.gourds`, `memory.STATUS["gourds"] = "live"` on this one session.
- **Lock-on reads right in this second session**: 0.6% of the user's fight steps read as
  not locked.
- **Recordings** (`demos/`, ignored by git):
  - `user-2026-11-27-a.jsonl`: 2 minutes, stopped at the user's request before a fight.
  - `user-2026-11-27-b.jsonl`: 60 minutes, **14 fights, 10 victories through both
    deathblows**, 26,787 steps (45 minutes of fighting), 0 late polls. The last fight was
    cut by the end of the recording.
  - `user-2026-11-27-c.jsonl`: 11.6 minutes, stopped when the user said they were done:
    3 fights, 2 victories, 5,786 steps.
  - Together: **17 fights, 12 victories, 32,573 steps.**
  - The "pad states missed" figure in a report is meaningless for the DualSense: its
    sticks jitter by one unit faster than the recorder polls. The shortest button presses
    in the recording are about 0.08 s, ten polls long.
  - `agent-check.jsonl`: the agent's own play, kept as the recorder's live check.
- **First live victories.** The offline cut counted both deathblows and ended those fights
  as `victory`, so the deathblow rules of `encounter.py` hold on ten real wins. The live
  loop has still not ended a fight that way.
- **With 50 actions the labels left out 15.8% of steps, all of it diagonal movement**
  (plus one press outside the action set). **The agent added the four diagonals on its
  own call** (9 movements times 10 button modes = 90 actions; the numbering of all
  actions changed). With them, one step in each recording is left flagged. The user has
  been told and can reverse it.
- Buttons in recording b: guard held 47%, nothing 36%, deflect 8%, attack 6%, dodge 2%,
  thrust 0.7%, jump 0.5%, sprint 0.3%, heal 0.1%, combat art 12 steps. Movement: forward
  51%, none 22%, right 9%, forward-right 8.5%, back-right 5%, the rest under 2% each.
- The user said Ichimonji can be charged or pressed once. In the recordings it was used
  14 times, always as a tap of about 0.1 s, so no held version was added.
- How long the user holds a tap: attack, dodge and jump about 0.09 s (the agent's tap is
  0.05 s). 19 attack presses and 12 dodge presses were held 0.3 s or more.

## Observation, changed on 2026-11-27 (schema `v3-gourds-b550a3c1`, 387 values)

- Added: `gourds` (charges / 10), and the two animation times a second time on a 1 s
  scale (`*_anim_elapsed_fine`). Reason for the second: in a cloning test on simulated
  attacks the network learned which attack it was at once and the moment inside it much
  later, because a tenth of a second is 0.02 on the 5 s scale. Not compared on real play.
- The animation vocabulary was rebuilt with all recordings: 99 boss and 262 player IDs.
  Command: `python.exe tools/build_vocabulary.py "logs/2026-11-25/*live*.jsonl.gz"
  "logs/*/run-*.jsonl" "demos/*.jsonl"`. (The pattern `*-live*` in the tool's own text
  misses `live-03.jsonl.gz`.) **Do not rebuild it again while `models/clone-1/` or
  anything trained from it is in use.**

## Behaviour cloning (`sekirorl/clone.py`, plan task S05-T05)

- `python.exe -m sekirorl.clone demos/<files> --name <run>`: cross-entropy on the action
  head with rare actions weighted up, value head fitted to the discounted reward of the
  recording, every fifth fight held out, each recording cut at four shifts of the step
  grid. Saves `models/<run>/last.zip` (loadable by `train.py --resume`) and `clone.json`.
- `python.exe -m sekirorl.runner --pid <pid> --send --auto-reset --policy model --model
  models/<run>/last.zip --episodes 5` lets a saved model play; `--sample` draws actions
  as training does instead of taking the most likely one. **Never run on the game.**
- **`models/clone-1/`**: recordings b and c, 90 actions, 20 epochs, 14 fights to learn
  from and 3 held out. On the held-out fights the most likely action matches the label
  in 47.5% of steps, the buttons in 73.2%, the movement in 64.5%. Found by the copy:
  guard held 86%, nothing 70%, deflect 45%, attack 34%, dodge 60%, jump 81%, thrust 89%,
  heal 31%. A press one step early or late counts as a miss in these numbers, and the
  high numbers for holds partly come from the player's own animation being in the
  observation. **This says nothing yet about how it plays.**
- `models/clone-trial-1/` is an earlier trial with 50 actions and an older vocabulary;
  it cannot be loaded any more.

## Checks

- `python.exe -m unittest discover -s tests` on Windows: 278 passed, none skipped.
  `tests/test_demos.py` includes a round trip: random actions sent through `StepLoop`
  are read back by the labeller as the same input. `tests/test_clone.py` clones a
  simulated recording and plays it back through the runner's model policy.
- Live, with the trainer running: `python.exe -m sekirorl.demos pads` saw the virtual pad
  in slot 0 with the agent's presses. A 4-minute `record` of the agent's own play gave
  15,000 snapshots, 0 late polls, 2 missed pad states; `report` cut the same fight the
  trainer logged (241 steps, reward -0.991, boss HP left 0.957).
- A bug in the simulation was found and fixed on the way: `FakeRematch` counted
  deathblows across fights, so a fight after one with a single deathblow went to the
  final cutscene one deathblow early.

## The copies on the game, 2026-11-27 late (game PID 25896, controller off)

Third game session of the day. Gourds read 9 at the idol, so the gourd route holds across
a restart. Lock-on: one press per fight, at most one unlocked step.

| Model | How actions are picked | Fights | Length | Boss HP left | Opening attack |
|---|---|---|---|---|---|
| `clone-1` (rare actions weighted up) | most likely | 5 | 153, 19, 153, 25, 21 s | 79, 100, 93, 100, 97% | hit 5 of 5 |
| `clone-2` (no weighting) | drawn (`--sample`) | 3 | 40, 47, 60 s | 91, 93, 90% | 1 hit, 1 deflect, 1 block |

For comparison, PPO from scratch: about 30 s and 96% left.

- The user, watching `clone-1`: it heals instead of deflecting, is not aggressive enough,
  and mistimes its attacks on openings. Its presses over the 5 fights: heal 2.1% of steps
  (the user 0.1%), dodge 8% (2%), deflect 4% (8%), guard held 33% (47%); it emptied its
  gourds. Cause: the weighting of rare actions in `clone.py` (`--class-power 0.5`).
- `clone-2` was trained with `--class-power 0`. Drawn actions over its 3 fights: guard held
  42%, nothing 39%, deflect 8%, attack 5%, dodge 3.6%, thrust 1%, heal 0.2%. The user
  cancelled it after 3 fights to get to PPO and did not comment on how it looked.
- First live use of sprint, heal, thrust and the diagonals by the agent: sent without
  errors. Nobody checked on screen that each did what it should. Combat art and jump were
  not chosen in these fights.
- **Gourds read `None` for 305 samples in the `clone-1` fights**, after the count had
  reached 1 and never 0. Guess, unchecked: with no charge left the entry has another item
  ID. The observation then marks the count as unknown.
- Logs: `logs/2026-11-27/run-234613.jsonl` (`clone-1`), `run-235654.jsonl` (`clone-2`).

## Reward, changed on 2026-11-28 at the user's request

Boss posture he recovers is now taken back at half the rate it was paid
(`FightReward(boss_posture_recovery=0.5)`); the user: "it's very important that you keep
the posture bar up". Posture coming back by more than 10% of the bar in one step is the
refill after a deathblow and costs nothing. In the recordings his fastest recovery in a
step was 1.1% of the bar, and the refill came one sample (16 ms) after the HP refill, so a
step can see it alone. Also seen there: at a deathblow his HP goes to 1 while posture can
still read 77 or 25, not 0; `encounter.py` then counts the deathblow at the refill, about
2 s later, through its second rule.

## The PPO runs from the copy

Start model for both: `models/clone-3/` (as `clone-2`, value head refitted to the new
reward). `--fine-tune` (`train.FINE_TUNE`): learning rate 1e-4, entropy 0.002, clip 0.1
instead of 3e-4, 0.01, 0.2. The agent's numbers, not tuned.

- **`models/ppo-from-clone-1/`, stopped by the agent after 13 fights, on a wrong
  reading.** Reward per fight: -0.42, -0.83, -0.76, -0.77, -0.17 (mean -0.59) in the
  first two batches, then -1.08, -1.09, -0.93, -1.21, -1.27, -1.16, -1.24, -0.92 (mean
  -1.11) after two updates. The agent took this for PPO damaging the copy and blamed the
  value head. **Both were wrong**: see the baseline below, and the logged value loss was
  0.03 from the first update on (returns are discounted with gamma 0.995, so the value
  learned from the user's fights is about +0.5, not their undiscounted +8). The user was
  told the wrong explanation at length on Discord and then the correction.
- **`models/ppo-from-clone-2/`, running.** Same, with `--value-warmup 3`: for the first
  three batches only the value head learns (`train.freeze_actions`), then everything.
  Command: `python.exe -u -m sekirorl.train --pid 25896 --hours 8 --resume
  models/clone-3/last.zip --fine-tune --value-warmup 3 --name ppo-from-clone-2`.
  The first reset of this run failed once ("still 'off_mark' after 6 s", right after the
  previous run was killed mid-reset) and the retry worked.
- **Baseline of the copy (`clone-3`, actions drawn, new reward), from the three warm-up
  batches: 17 fights, mean reward -1.12 (from -1.63 to -0.49), mean length 45 s, boss HP
  left 92% on average.** Fights 18 onward are PPO's. Judge it on 15 fights or more at a
  time; 5 fights of this policy can average anywhere from -0.6 to -1.3.
- Read it with `python.exe tools/summarise_run.py models/ppo-from-clone-2`.
  `step_<n>.zip` every fifth batch allows going back.
- If it stops on focus loss, resume with `--resume models/ppo-from-clone-2/last.zip
  --fine-tune --name ppo-from-clone-2` and **no** `--value-warmup` (unless it stopped
  inside the first three batches).

## The 8-hour PPO run from the copy, finished 2026-11-28 (`models/ppo-from-clone-2/`)

Ended on time: 267 fights, 177,354 steps in fights (179,007 counted by PPO), 0 invalid
steps, every reset worked (longest 45 s; the one failure was the first try of the run).
All 267 fights ended in death. **18 fights reached the first deathblow, none the second.**

Mean reward per fight, 25 fights a group (the first 17 are the copy with its actions
frozen): -1.12, then -0.95, -0.76, -0.38, -0.75, +0.35, -0.30, -0.30, +0.07, -0.16,
+0.30. Fight length went from 45 s to 65-90 s; boss HP left from 92% to about 78%. Best
single fight +3.90. Fights with a deathblow per group: 0, 0, 1, 2, 0, 6, 1, 0, 2, 2, 4.
The value head's explained variance rose from below zero to about 0.6.

So PPO from the copy learns, unsteadily: about 1.2 points per fight gained in 8 hours.
The agent's guess, given to the user: 30 to 80 more hours to reliable wins if it does not
stall, and three ways to shorten that (more recorded fights; ending fights at the first
deathblow until that is reliable; less dead time in the reset, which is a third of
every hour). The user has not chosen among them.

## The user's plan for the reward (2026-11-28)

"Wait for a bit until it gets a successful record majority of the time but then optimize
for speed." So: no change to the reward until the agent wins most fights (two deathblows).
Then add a cost per second of fight (or another reward for faster wins); nothing is
written for it. The button-spam penalty from earlier is still open and was not raised
again.

Progress of `ppo-from-clone-2` at 2 hours: mean reward per fight in groups of 17 went
-1.12 (the copy), -0.95, -0.88, -0.74, then +0.03 over the next 5; fights lengthened from
45 s to about 100 s; **two fights reached the first deathblow** (rewards +2.09 and +2.00),
the first the agent has ever landed. The user saw one on screen.

## The 6-hour extension, stopped after 2 h 20 min (2026-11-28, 08:26 to 10:46)

`python.exe -u -m sekirorl.train --pid 25896 --hours 6 --resume
models/ppo-from-clone-2/last.zip --fine-tune --name ppo-from-clone-2`. Same folder;
`after-8h.zip` there is the model as the 8-hour run left it.

- 66 fights, 56,211 steps. Mean reward +0.56 (first half +0.46, second half +0.67), mean
  length 85 s, boss HP left 78% on average, lowest 41%. **14 fights reached the first
  deathblow, none the second.** So it went on learning at about the earlier pace.
- **It stopped on three failed resets in a row.** Fight 66 ended as `invalid_reads` (5
  invalid steps; the only such ending in 333 fights). Then: "walking to the idol: 4.1 m
  away after 5 stretches, having started 2.3 m away"; "walking to the idol: the player is
  now 'away' (player animation 600)"; "confirming the rematch in the menu: still 'sitting'
  after 6 s". **The cause is not known**: the trainer keeps no per-step rows and the
  reset's own log is not written anywhere. The model was saved (235,217 steps).
- The agent's session lost its connection while looking at this, so the user found the run
  dead 45 minutes later ("The 6 hr isn't running") and nothing was summarised for them
  until the next session.

## The 12-hour run, started 2026-11-28 at 23:12 (game PID 26388, fourth game session)

The user: "I want to start a 12hr ppo session". Same model, same folder, same settings;
`before-12h.zip` is the model as it was at the start. Started through a shell loop that
starts the trainer again (same command, hours left) when it stops on a failed reset that
is not a focus loss, at most five times, 30 s apart:

    python.exe -u -m sekirorl.train --pid 26388 --hours <left> --resume
    models/ppo-from-clone-2/last.zip --fine-tune --name ppo-from-clone-2

The loop is not in the repo; its output is in `logs/2026-11-28/train-12h-<n>.log`, one
file per start. The loop is the agent's addition, because of how the extension ended; the
user was told.

- The first reset of this run failed once in the same way as the morning's: "walking to
  the idol: 2.4 m away after 7 stretches, having started 0.6 m away". The retry worked
  (37.9 s) and fight 1 was played. The player had been standing 0.6 m from the walk's
  target and 2.6 m from the respawn point. **So `WalkTo` can walk away from a target it
  starts close to; not looked into.** A guess, unchecked: from that close every stretch is
  a short push with the slow stick, and the direction read from such a short move is poor.
- Gourds read 9 at the idol in this session too.
- **First victory, 2026-11-29 at about 02:23: fight 95 of this start (fight 428 of the
  folder).** 2,329 steps (233 s), both deathblows, reward +6.068, ending `victory`. The
  user saw it ("The model just beat him"). It is the first fight the live loop has ended
  as a victory. **The reset after it worked at the first try in 53.8 s** (usual: 40 s) and
  fight 96 was played, so the way back from the third phase (stand still, die, respawn,
  walk to the idol) holds once. Up to then in this start: 96 fights, 20 with a first
  deathblow, no stop and no restart by the loop.
- `docs/start-ppo-session.md` (in `.gitignore`, at the user's request) tells the user how
  to start a run on their own.

## Result of the 12-hour run (2026-11-28 23:12 to 2026-11-29 11:12)

Ended on time, in one start: the restart loop never had to act. 340 fights, 290,474 steps
in fights (526,311 counted by PPO since the copy), 0 invalid steps, every reset worked
after the first one of the run (longest 54.4 s, after a victory). `after-22h.zip` is the
model as this run left it.

**17 victories, 110 fights with a first deathblow** (the 10 h 20 min before: 0 and 32 in
333). In groups of 40 fights:

| Fights | Mean reward | Length | First deathblow | Victories |
|---|---|---|---|---|
| 1-40 | +0.37 | 84 s | 7 | 0 |
| 41-80 | +0.28 | 71 s | 9 | 0 |
| 81-120 | +0.92 | 94 s | 12 | 2 |
| 121-160 | +1.11 | 91 s | 13 | 1 |
| 161-200 | +1.05 | 83 s | 13 | 1 |
| 201-240 | +1.32 | 84 s | 14 | 7 |
| 241-280 | +1.45 | 89 s | 16 | 4 |
| 281-320 | +1.31 | 87 s | 16 | 1 |
| 321-340 (20) | +1.56 | 86 s | 10 | 1 |

- Reward and first deathblows rose through the whole run (first deathblow: from about 1
  fight in 5 to 1 in 2 in the last 20). **Victories did not rise steadily**: 7 in fights
  201-240, then 4, 1, 1. With so few, that can be chance; it is not known.
- A victory takes 90 to 232 s (median 163 s) and scores +5.1 to +6.1.
- Mean boss HP left says little now: his HP refills at the first deathblow.
- The user's condition for changing the reward ("a successful record majority of the
  time") is not met: 5% of the run, 9% of its last 140 fights.
- Seen on screen by the user: the first victory. Nobody has watched how it wins.

## Sessions since the 12-hour run, and the stop at the idol on 2026-11-30

All into `models/ppo-from-clone-2/`, read from its `episodes.jsonl`:

| Start | Asked | Fights | Victories | Mean reward | Why it stopped |
|---|---|---|---|---|---|
| 2026-11-29 19:17 | 1 h | 28 | 5 | 1.84 | Time is up |
| 2026-11-30 00:38 | 8 h | 215 | 46 | 2.23 | Time is up |
| 2026-11-30 11:13 | 8 h | 92 | 27 | 2.59 | Reset failed at 14:35, after 3 h 22 min |
| 2026-11-30 14:44 | 5 h | 17 | 3 | 2.21 | Reset failed at 15:23, after 39 min |
| 2026-11-30 15:25 | 4.3 h | running | | | |

**The stop at 14:35.** After the death in fight 92 the reset walked to the idol, pressed
X, and the player did not sit: `sitting down at the idol: still 'off_mark' after 6 s
(player animation 0)`, three tries in a row. Five more starts failed the same way or were
stopped by the user, one of them after a restart of the game (new PID 7368, same save).

- What was read at the time: the player alive and idle at x 163.43, z 22.87, 0.10 m from
  the walk's point and inside the area where earlier sits happened; the game clock
  running; no physical controller in any slot; the game window in front; nothing on
  screen but the player beside the idol, the camera looking straight down.
- Because the player was already within 0.3 m of the point, every retry walked nothing
  and pressed X on the same spot. That is why three tries, and a game restart, changed
  nothing.
- The user then moved the player 0.39 m from the point. The next start walked in again
  and X was taken at the first press (reset 22.4 s, fight 1 a victory).
- **Cause: the way the player faced.** The reader has no facing, but the stop at 15:23
  (same message, player at x 163.44, z 22.86, 0.09 m from the point) was caught on a
  screenshot: the player stands with their back to the idol and the game shows no prompt.
- Not known: why the walk ends that way. A last stretch that corrects an overshoot would
  do it. It happened once before 2026-11-30 (one failure on 2026-11-28) and twice within
  an hour that day, both times ending within 2 cm of the same place.

**What was changed** (`RematchReset._sit`): when the sit press is not taken and the walk
steers, the reset walks back to the respawn point, walks in again and presses once more
(`SIT_APPROACHES = 2`), before it reports the failure. The path that has worked on the
game is unchanged. `FakeRematch` got an optional facing (`facing_deg`) so the tests can
stand the player on the point with their back to the idol.

**Seen on the game once:** the run started at 15:25 found the player as the stop at 15:23
had left them, on the point with their back to the idol. It went into the fight with no
failed try, so the walk back and the second approach worked. The steps it took were not
kept: the trainer prints nothing for a reset that succeeds.

**Also changed:** a failed try now keeps the reset's own log (`RetryingReset.failure_logs`)
and the trainer writes it into the `end` row as `reset_logs`; the walk's note says where
it ended and which way its last stretch moved. So the next stop of this kind shows how
the walk ended.

How these sessions were started: a minimised PowerShell window running the usual command,
its output also written to `models\ppo-from-clone-2\session-<date>-<time>.log` (UTF-16).
The Steam window was in front at 15:25; a window that comes in front of the game stops a
run.

## The stops explained: the game freezes when a device is added (2026-12-04)

The user: "watch if training fails, why did it fail before? Can you fix it?"

Sessions since 2026-11-30, all into `models/ppo-from-clone-2/`:

| Start | Asked | Fights | Victories | Mean reward | Why it stopped |
|---|---|---|---|---|---|
| 2026-11-30 15:24 | 4.3 h | 96 | 33 | 3.12 | No `end` row. The log ends at 19:10 on a first failed reset try ("the menu inputs picked something else"); not explained |
| 2026-12-01 00:21 | 12 h | 291 | 136 | 3.72 | Time is up |
| 2026-12-01 16:14 | 12 h | 2 | 0 | | No `end` row; not explained |
| 2026-12-03 04:22 | 8 h | 174 | 100 | 4.00 | Reset failed at 11:18 (five failed tries from 11:14 on) |
| 2026-12-04 02:41 | 11 h | 120 | 80 | 4.39 | Reset failed at 07:38 |
| 2026-12-04 08:48 | 11 h | 0 | | | Reset failed at 08:50, same game process |
| 2026-12-04 10:55 | 2 h | 46 | 32 | 4.50 | Time is up |

**What the logs showed.** Resets took 40.7 s (median, every hour of every session) until
the minute a run broke. Each break began with a fight ending as `invalid_reads`; no fight
in 1,700 has 1 to 4 invalid steps. Then the walk strayed and the menu inputs did not
confirm, on every try.

**The cause.** The Windows System log has a burst of `NetBT 4311` (a network device being
created) starting in the same second as each of those fights:

- 2026-11-28 10:44:32 to 11:00 (fight 66 cut at 10:44:33; run stopped 10:46)
- 2026-12-01 10:46:09 to 10:46:39 (fight 253 cut at 10:46:08; the run went on)
- 2026-12-03 06:19:39, one event (fight 47 cut at 06:19:39; the run went on)
- 2026-12-03 11:13:23 to 11:30 (fights 172 to 174 cut after 2 to 4 s; run stopped 11:18)
- 2026-12-04 07:37:11 to 08:52:34, 667 times (fight 120 cut at 07:37:11; run stopped
  07:38; the start at 08:48 failed at 08:50)

The device is `SWD\Wintun\{9BEB3451-...}`, network name "ProTUN": Proton VPN's tunnel,
removed and created again every 7 s while the client tries to reconnect
(`Kernel-PnP/Configuration` 400/410/420, `NetworkProfile` 10000 "Connecting to ...").

**Measured on the game (PID 9984, reads only, no input):** plugging in a virtual pad
stopped the frame token and the in-game time for 1.30 s and 0.70 s; unplugging it for
about 0.1 s. Whether a network device freezes the game for as long as a pad was not
measured; the cut fights say at least 0.5 s. A press made and released inside a freeze is
never seen by the game, which is what the menu and the walk suffered from.

**What was changed** (commit `1227efb`):

- `RematchReset._pace`: the walk's stretches, the sit press, the menu presses and the back
  presses are held and spaced by the game's progress (in-game time, frame token, player
  position, read every 20 ms). Time the game stood still is waited again and a hold does
  not end inside a freeze. Without freezes the inputs go out when they did before (a test
  compares the two). The Die presses keep the plain clock: they repeat until they work.
- `RematchReset.wait_steady`, used by `RetryingReset`: before a try that follows a failed
  one, and before the reset that follows an `invalid_reads` ending, wait until the game has
  run 10 s without a freeze (at most an hour). So a run idles through such a period.
- `train.py`: every reset's log goes to `models/<run>/resets.jsonl`; a fight's row has
  `invalid_reasons`; a reset with more than one try, a freeze or a wait prints a line.
- `FakeRematch(freezes=...)` simulates the freezes. With a 1 s freeze every 7 s the reset
  by the clock alone fails for more than half the offsets tried; the paced one gets through
  all 28.
- `python.exe -m unittest discover -s tests`: 304 passed, none skipped.

**The 2-hour run with this code (2026-12-04, 10:55 to 12:55, watched by the agent):** ended
on time. 46 fights, 48,543 steps, 0 invalid steps, **32 victories and 14 deaths** (16 of 23
in each half), 39 fights with a first deathblow, mean reward +4.50; a victory took 86 to
176 s (median 115 s). All 47 resets worked at the first try: 39.9 s after a death and
53.9 s after a victory (medians), the longest 57.3 s; one needed the second approach to
the idol. The idol menu took 7.75 s, as written, so the game's progress can be read with
the menu open. **No freeze happened in these two hours** (no device was added: the System
log has no `NetBT 4311` in that time), **so the new code has not met a real freeze.**
`backup-20261204-1055.zip` is the model as it was before the run.

Proton VPN's services were stopped when the run started (the service stopped at 08:52).
Tailscale was running; no break lines up with it.

## Most likely action against drawn actions, and the sessions of 2026-12-04/05

Sessions since the 2-hour run, all into `models/ppo-from-clone-2/`:

| Start | Asked | Fights | Victories | Mean reward | Why it stopped |
|---|---|---|---|---|---|
| 2026-12-04 18:17 | 2 h | 47 | 26 | 4.02 | 20:10, game window not in front (at "choose Die") |
| 2026-12-05 03:53 | 6 h | 1 | 0 | | 03:55, see below |
| 2026-12-05 03:55 | 6 h | 23 | 15 | 4.18 | 04:52, see below |
| 2026-12-05 17:52 | 5 h | 16 | 10 | 4.34 | 18:31, stopped by the agent for the test below |
| 2026-12-05 19:34 | 3.28 h | 84 | 55 | 4.37 | Time is up (22:51) |

- The session of 19:34: 27 victories in its first 42 fights and 28 in its last 42, 70
  fights with a first deathblow, a victory in 69 to 144 s (median 101 s), 0 invalid steps,
  all 85 resets at the first try, no freeze. The agent watched it at the user's request
  ("Make sure the current training session stays active"); it never had to restart it.
- The stops at 03:55 and 04:52 are the same: the last fight ended as `invalid_reads`
  (5 invalid steps: "in-game time not advancing", and at 04:52 also "game window not in
  foreground"), the reset then waited for the game to run steadily, and the wait ended
  with "game window not in foreground". Something took the front at night; what it was
  has not been looked into. No `NetBT 4311` was checked for those times.
- Win rate by training time, drawn actions: hours 0-10 0%, 10-20 5%, 20-30 17%, 30-40
  30%, 40-50 46%, 50-60 59%, 60-68 63%. In blocks of 100 fights since hour 54: 62, 54, 68,
  62, 60. About 1.3 points an hour from hour 20 to 55, flat or nearly so since.

**The test (the user: "try taking the most likely actions instead now and see how it goes
for an hour").** Training was stopped at 18:31 and the runner played the saved model
(`backup-20261205-1831.zip`, the same weights as `last.zip` then) without `--sample`, from
18:32 to 19:33:

- **26 fights, 23 victories, 3 deaths (88%)**, mean reward +5.41, 0 invalid steps, every
  reset at the first try. A victory took 75 to 123 s (median 90 s); with drawn actions the
  median is about 110 s. It got stuck in no fight. The opening attack read "nothing" in all
  27 fights (not looked into).
- With drawn actions the same model wins about 63% (126 of its last 200 training fights).
  23 of 26 at a true rate of 60% happens less than once in 100 tries; the true rate of the
  most likely action is somewhere from about 70% to 96%.
- Logs: `logs/2026-12-05/run-greedy-1832.jsonl` and `.out`.
- Told to the user: train with drawn actions, judge and show the model with the most
  likely action; the user's 95% is to be read on the latter. Offered: a short test of
  this kind after each training session. Not answered yet.

**How the run was stopped and started again.** `tools/stop_run.py <pid>` sends Ctrl+C to
the console of the trainer (or runner): `end` row "interrupted", model saved, inputs
neutral, game window still in front. It was sent a few seconds after a fight began, so the
reset was never caught in the idol menu; the next program then found the player in a fight
with no input, waited for the death and walked to the idol as usual. The trainer was
started again from a bash shell as a hidden window, which did not take the front from the
game:

    powershell.exe -NoProfile -Command "Start-Process -WindowStyle Hidden -FilePath
    powershell.exe -ArgumentList '-NoProfile','-Command','cd C:\Users\djb20\SekiroRL;
    python -u -m sekirorl.train --pid 5140 --hours 3.28 --resume
    models\ppo-from-clone-2\last.zip --fine-tune --name ppo-from-clone-2 *>
    models\ppo-from-clone-2\session-20261205-1935.log'"

Three programs each made their own virtual pad in this game session (trainer, runner,
trainer) and the game listened to each.

## The death penalty and the run `ppo-death-1` (2026-12-06)

**One more session of the old run.** `ppo-from-clone-2` was started again on 2026-12-05 at
23:16 (not by this handoff's author; `backup-20261205-2316.zip` is the model before it) and
stopped at 02:43 with "game window not in foreground while waiting for the game to run
steadily", the third night stop of that kind: 82 full fights, 58 victories, 82,186 steps.
Its `last.zip` (02:43, 1,796,521 steps) is what the new run started from.

**The user asked (about 04:35): change the reward or keep training, to win 95 to 99%?** What the
agent found in `logs/2026-12-05/run-greedy-1832.jsonl` (the 26 fights with the most likely
action) and answered:

- The three lost fights were not slow failures to heal. Two were the same sequence: at 68%
  HP, hit for 13% and then 39% during the player's own attack (boss animations 3028 and
  9600), knocked down for 2.5 s (player animation 100300/100301) at 16%, hit again on the
  ground; nine gourds unused. The third: posture broken at 76% HP, three hits, six gourds
  left. Each took about 4 s from the first hit to the death.
- 22 hits of 25% of the bar or more in the 26 fights; 13 landed during the player's own
  swing (player animations 50313001, 50313101, 50300100), 5 on a player already down.
- 68 runs of heal presses, 21 drinks. 13 of the drinks were at 57% HP or less, 8 at 88%
  or more. Only 3% of steps were below 50% HP.
- The reward counted HP linearly and nothing marked death; with gamma 0.995 at 10 steps a
  second about 20 s of the reward a death gives up is felt (about 1.2).
- Recommended: one term, a penalty at death; nothing else changed; the speed reward later.
  Said: 95% looks reachable, 99% is not promised (the user's own play won 12 of 17);
  about 100 test fights tell 95% from 88%, about 300 without a loss are needed to claim 99%.

**The user: "ok lets do it and train for 8hrs".**

- `loop.FightReward(death=3.0)` and `FightReward.ended(outcome)`: -3.0 once, on the step
  that ends a fight in death; added by `StepLoop.step` and by `demos.fights` (so the value
  targets of behaviour cloning carry it too). 3.0 is the agent's number, about half of what
  a won fight pays. `train.py --death-penalty` (0 gives the old reward); the reward's
  numbers are in each session's `meta` row. The runner uses the default, so the reward in
  its logs is not comparable with logs from before this day either.
- `python.exe -m unittest discover -s tests`: 309 passed, none skipped. Commit `cd673fc`.
- Started at 04:45 as a hidden window (the recipe of 2026-12-05), session log
  `models/ppo-death-1/session-20261206-0445.log`:
  `python -u -m sekirorl.train --pid 21368 --hours 8 --resume
  models\ppo-from-clone-2\last.zip --fine-tune --value-warmup 3 --name ppo-death-1`.
  The user had started Sekiro at 04:42 and clicked its window when asked on Discord. The
  first fight was a victory (941 steps, +6.097) and the first reset took 21.9 s.
- **Mean reward of this run is not comparable with `ppo-from-clone-2`** (every death is 3.0
  lower). Compare on victories. The old run's last 400 fights with drawn actions: 69, 63,
  65, 70 victories per 100.
- **The session ended on time at 12:46** (`end` row "time is up", 1,988,000 steps in total,
  191,479 of them in this session): **191 fights, 139 victories, 52 deaths (73%)**, 0
  invalid steps, no failed reset, no night stop. In quarters: 32 of 48, 39 of 48, 35 of
  48, 33 of 47. Deaths before the first deathblow 21, after it 31. A victory took a median
  of 106 s (old run: 108 s), the longest 179 s, and 4 of 139 took more than 150 s (old run:
  15 of 267), so the penalty has not made the play passive.
- **What it shows: nothing yet.** 73% of 191 is 67 to 79% at the usual 95% range, and the
  old run's last 400 fights were 67% (62 to 72%). Not worse; not shown to be better.
- **The test with the most likely action (the user, 16:5x: "yeah run the most likey action
  model lets test it"; then "keep me updated on discord").** The user had restarted Sekiro
  (PID 8276). `sekirorl.runner --pid 8276 --send --auto-reset --policy model --model
  models\ppo-death-1\last.zip --episodes 50`, as a hidden window, 16:56 to 18:53; logs
  `logs/2026-12-06/run-greedy-1656.jsonl` and `.out`. Updates went to Discord after fight 1
  and every 10 fights.
  - **50 fights, 48 victories, 2 deaths (96%)**, 0 invalid steps of 43,636, every reset at
    the first try. Losses: fights 9 and 22, both after the first deathblow; then 28
    victories in a row. A victory took 72 to 113 s (median 85 s). Opening attack: deflect
    2, nothing 48.
  - 48 of 50 is 86 to 99.5% at the usual 95% range; the old model's 23 of 26 is 70 to 98%.
    The two ranges overlap: better is likely, not shown. And the model had 8 more hours of
    training of any kind, so what the penalty alone did is not separated.
  - Against the test of 2026-12-05 (26 fights), per fight: hits of 25% of the bar or more
    0.48 (was 0.85); of those, during the player's own swing 0.10 (was 0.50); drinks 0.46
    (was 0.81); victories without losing any HP 22 of 50 (was 8 of 26); steps below 50% HP
    2.2% (was 2.9%).
  - The losses: fight 22 went 68% -> 29% -> 3% -> dead in 2.9 s (boss animations 3007,
    8010, 3037; knocked down in between), 8 gourds left. Fight 9 was slower: 68% -> 35%
    during its own swing (3068), up to 55%, then 49% -> 10% -> dead (3022 twice), about a
    minute after it was last above 60%.
- **Asked by the user on Discord during the test, and answered:** (1) more training toward
  97 to 99%: yes, same model, sessions of 8 to 12 hours with a test after each; 99% not
  promised and about 300 test fights without a loss needed to claim it. (2) the third
  phase: possible; missing are the reading of the other character (`memory.
  GENICHIRO_WAY_OF_TOMOE`, seen dormant only), the fight rules after the second deathblow,
  his animations in the vocabulary (which changes the observation, so the model has to be
  carried over, not restarted), and recordings of the user in that phase. Estimate given:
  a few days to build and check live, then one to two weeks of overnight runs; a rough
  guess. Suggested: train phases 1 and 2 at night, build the phase 3 reading by day. **The
  user has not chosen yet.**
- Not done: the 100-fight test of the old model with the most likely action, as a firm
  baseline (23 of 26 leaves 70 to 96%). The model file stays
  (`models/ppo-from-clone-2/last.zip`), so it can be run at any time.

**Second session of `ppo-death-1` (the user on Discord, 19:13: "ok lets just try to get the
first 2 fights to near complete wins. Start a 6hr training session").** Before that the
user asked how long the third phase would take to reach the same reliability; told about 2
to 3 weeks as a rough guess (a few days to build, then 5 to 10 nights: an estimated 10 to
20 hours of phase 3 fighting at about 15 minutes of it per hour of running). The third
phase is put off by the user's message above.

- Started 2026-12-06 19:13, game PID 8276, 6 hours (ends about 01:15), hidden window, log
  `models/ppo-death-1/session-20261206-1913.log`: `python -u -m sekirorl.train --pid 8276
  --hours 6 --resume models\ppo-death-1\last.zip --fine-tune --name ppo-death-1`.
  `backup-20261206-1913.zip` is the model before it (the one that won 48 of 50).
- First fight a victory. Its row says boss HP left 1.0; that is the bar read after the
  refill, as in 66 of the 643 victories of the old run, not something new.
- **Stopped at 19:55 after 42 minutes**: "game window not in foreground while trying to
  pick the rematch in the idol menu". 17 fights, 11 victories (3 of the first 8, 8 of the
  last 9), 0 invalid steps, 2,004,358 steps in total. The window in front afterwards was
  Windows Terminal ("Windows PowerShell"), `TextInputHost` had started at 19:55:18, and the
  keyboard or mouse was in use at 19:56: someone was at the PC. This is not the unexplained
  night stop.
- Started again at 19:56 for 5.3 hours with a Discord note to click the game: the window
  came in front, then lost it within seconds ("... while trying to walk back to the respawn
  point: the sit press was not taken"); no fight, no step.
- **Started again at 19:58 on the user's word in the terminal ("resume")**, 5.3 hours (ends
  about 01:16), log `models/ppo-death-1/session-20261206-1958.log`. The window was in front
  at once; first fight a victory at 20:01.
- **Result: stopped at 22:49:25 after 2 h 51 min**, "game window not in foreground while
  trying to choose Die" (the reset after fight 68, a victory). 68 fights, 57 victories
  (84%; 26 of the first 34, 31 of the last 34), 11 deaths, 0 invalid steps, 67,353 steps,
  2,071,710 in total. Resets 53.9 s at the median, 55.2 s at most, none retried.
  Who took the front is not known. The System log has the WSL virtual switch starting at
  22:50:35, a minute after the stop, which fits someone opening a terminal at the PC; that
  is the agent's reading, not something seen.
- The run so far, drawn actions: 277 fights, 208 victories. By session: 139 of 191 (73%),
  11 of 17, 57 of 68 (84%).

## Third session of `ppo-death-1` (2026-12-07)

The user in the terminal, 12:58: "start training for 7hrs".

- The user had started Sekiro at 12:56 (PID 21100). Checked before the start: no physical
  controller in any slot (`sekirorl.demos pads`), the save loaded (player HP 960 of 960),
  the game window in front, no VPN client and no other trainer running.
- Started 12:58, 7 hours (ends about 19:59), hidden window, log
  `models/ppo-death-1/session-20261207-1258.log`: `python -u -m sekirorl.train --pid 21100
  --hours 7 --resume models\ppo-death-1\last.zip --fine-tune --name ppo-death-1`.
  `backup-20261207-1258.zip` is the model before it (2,071,710 steps).
- First fight a victory at 13:00 (835 steps, reset 24.8 s, 0 invalid): the game listens to
  the virtual pad in this game session.
- Result: not yet.

## Next step, in order

0. The session and the 50-fight test of 2026-12-06 are done (see the section). Waiting
   for the user's choice: another training session of `ppo-death-1`, the third phase, or
   both. Written before the test: a
   test with the most likely action
   (`sekirorl.runner ... --policy model --model models\ppo-death-1\last.zip`), 50 fights or
   more, and the same for the old model; then more training of `ppo-death-1` (`--resume
   models\ppo-death-1\last.zip --fine-tune --name ppo-death-1`, no `--value-warmup`). If the new run is worse, the old model is
   untouched. If deaths fall but fights get long and passive, lower `--death-penalty`.

1. The user's condition for the speed reward was "a successful record majority of the
   time", then "optimize for speed"; on 2026-12-06 the user's aim became 95 to 99% first.
   Nothing is written for the speed reward yet.
2. The freeze handling has not met a real freeze. To try it: run a few episodes with
   `sekirorl.runner --send --auto-reset` while another process plugs a virtual pad in and
   out every 7 s (a scratch script did this without input on 2026-12-04). Not done during
   a training run: whether a second virtual pad changes which pad the game listens to is
   not known. Offered to the user on 2026-12-04; not answered yet.
3. If a later run makes it worse: go back to `after-22h.zip`.
4. Still open with the user: the diagonals (added on the agent's call), the button-spam
   penalty, whether more fights should be recorded, and the three ways to shorten
   training named above. The restart loop is not in the repo; if the user wants it kept,
   it belongs in `train.py` or `tools/`.
5. Find out what the gourd entry looks like at zero charges.
6. Commit after each finished piece (plan section C).

## How training works (`sekirorl/train.py`)

- SB3 `PPO("MlpPolicy")`, two hidden layers of 128, CPU. Settings in `train.DEFAULTS`:
  2048 steps a batch, batch size 256, 10 epochs, gamma 0.995, entropy 0.01, learning
  rate 3e-4. None of these has been tuned.
- Observation: `snapshot.encode` (see the section above). **The animation vocabulary must
  not be rebuilt while a model is in use**; a rebuild changes the layout.
- PPO cannot act while it learns. The pause is 0.30 s for a batch of 2048; the loop takes
  up to 1 s as one late step (`train.PAUSE_S`). No fight was cut by a pause in any run.
- The game window has to stay in front for the whole run. Screen off, lock, or any other
  window in front stops the run (model saved, inputs released).
- `reset.RetryingReset` tries a failed reset three times, not when the window is not in
  front. **The B back-out of an open idol menu has never run on the game.**
- Files per run: `models/<run>/last.zip` after every batch, `step_<n>.zip` every fifth
  batch, `episodes.jsonl`. `models/` is ignored by git.

## Known gaps

- Never seen live by the step loop: a step-limit ending, the B back-out, the combat art.
  A victory and the reset after it have been seen once (2026-11-29).
- The walk to the idol failed by walking away from its target on 2026-11-28 and
  2026-12-04. Both were inside a burst of Proton VPN retries (game freezes); see the
  section of 2026-12-04. The one failed first try at the start of the runs of 2026-11-28
  (23:12) is not explained by this.
- A fight that meets a freeze of 0.5 s or more is still cut (`invalid_reads`).
- Any device added to Windows freezes the game, not only the VPN's.
- The sit press at the idol was ignored twice on 2026-11-30 with the player on the walk's
  point, back to the idol. The walk back and in again that answers it has met the game
  once. Why the walk leaves the player facing away is not known, and a reset that needed
  the second approach leaves no trace in the run's log.
- The labeller's rules are the agent's own guesses at what matters: a hold of 0.3 s or
  more is a sprint or a thrust, a stick under 0.35 is "stay", more than 22.5 degrees off
  a direction is flagged. They have not been looked at against real play.
- A tap of a button that a hold mode already has down (attack right after thrust, dodge
  right after sprint) sends no new press.
- The gourd route and the DualSense reader come from one game session.
- The copy is scored step by step against the labels; there is no measure yet that
  forgives a press one step off, and none of how it plays.
- Why the lock drops in fights and why re-locking takes several presses is not known;
  the trainer logs no per-step rows.
- Running with the screen off is untested (idea: borderless window mode).
- The lock-on address and the death and respawn animation IDs come from one game session.
- The boss's animation time as read steps back now and then; not looked into.

## Open points carried forward

- Commit regularly and push to `master` without being asked (the user's request of
  2026-11-27; `docs/plan.md` section C). The work of Stage 4, the PPO run and Stage 5 so
  far went in as two commits on 2026-11-27.
- Posture is encoded as bar fill; the player's own animation is in the observation. Both
  were put to the user and not objected to.
