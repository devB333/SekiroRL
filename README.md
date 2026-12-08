# SekiroRL

A reinforcement learning agent that fights Genichiro Ashina in *Sekiro: Shadows Die Twice*
on Windows. It reads the fight as numbers from the game's memory (reading only, never
writing), decides ten times a second with a small neural network, and plays through a
virtual Xbox controller.

**Where it stands (2026-12-06):** taking its most likely action every step, the trained
model won 48 of 50 fights, where a win is both health bars of the first Genichiro (two
deathblows). His third phase is not trained yet.

## How it works

```text
Sekiro process memory  ──read──▶  387 numbers  ──▶  policy network  ──▶  1 of 90 actions  ──▶  virtual Xbox 360 pad
   (HP, posture, animations)       (observation)     (MLP, 2 × 128)        (stick + button)        (vgamepad / ViGEmBus)
```

- **Observation, 387 numbers.** 11 fight values (HP and posture of both sides, distance and
  height difference to the boss, healing gourd charges, time into the current animation),
  the boss's and the player's current animation as one-hot blocks (100 and 263 slots), and
  13 validity bits that say whether each value could be read. No screenshots.
- **Actions, 90.** Every step is one of 9 stick directions combined with one of 10 button
  modes: none, attack, guard held, deflect, dodge, jump, sprint, heal, thrust, combat art.
- **Model.** Stable-Baselines3 `PPO` with its `MlpPolicy`: separate policy and value
  networks, each with two hidden layers of 128 tanh units, 144,091 parameters in total,
  trained on the CPU.
- **Training.** The policy first copies recorded human play (behaviour cloning), then
  improves by PPO on the live fight in real time. The game cannot be sped up, so one hour
  of training is one hour of fighting.
- **Reset.** Between fights the agent walks to the Sculptor's Idol and starts the rematch
  through the idol menu with controller input. This needs a save in which Genichiro is
  already beaten.

### Reward

Each step pays the change of the health and posture bars, as a fraction of the full bar:

| Event | Reward |
|---|---|
| Boss takes posture damage | +2.0 × fraction of his posture bar |
| Boss loses HP | +1.0 × fraction of his HP bar |
| Player heals | +1.0 × fraction of the player's HP bar |
| Player loses HP | −1.0 × fraction of the player's HP bar |
| Player takes posture damage | −0.25 × fraction of the player's posture bar |
| Boss recovers posture | taken back at half the rate it was paid |
| Player dies | −3.0, once |

A deathblow pays whatever was left of the boss's HP bar; there is no separate bonus for
winning. The numbers are in `sekirorl/loop.py` (`FightReward`).

## The read-only contract

The reader opens the game process with query and read permissions only. Nothing in this
repository writes to the game's memory, injects code or freezes values, and the reset is
done with ordinary controller input. A value that cannot be read is reported as unavailable,
never as zero. The memory offsets are for Sekiro 1.06 (`sekiro.exe` file version 1.6.0.0);
[`MEMORY_READER.md`](MEMORY_READER.md) lists them with their sources and how each was
checked against the running game.

This is a single-player hobby project. It is not affiliated with FromSoftware or Activision.

## Requirements

- Windows and 64-bit Python.
- Sekiro: Shadows Die Twice, version 1.06.
- For the Gymnasium wrapper, training and controller output: `pip install -r requirements.txt`
  (Gymnasium, Stable-Baselines3, PyTorch, `vgamepad`). `vgamepad` needs the
  [ViGEmBus](https://github.com/nefarius/ViGEmBus) driver.

The memory reader, the step loop and most of the tests use only the standard library.

## Getting started

All commands are for Windows PowerShell, run from the repository folder.

```powershell
# Tests (they use a simulated game; Sekiro does not need to run)
python -m unittest discover -s tests

# Read the fight state from the running game, one JSON line per sample
$gameProcess = Get-Process sekiro
python .\read_health.py --pid $gameProcess.Id | Out-File -Encoding utf8 session-01.jsonl

# Live check, first without and then with controller output
python -m sekirorl.smoke_test --pid $gameProcess.Id --dry-run
python -m sekirorl.smoke_test --pid $gameProcess.Id
```

Trained models and recordings are not in the repository (`models/`, `demos/` and `logs/` are
ignored by git), so the agent has to be trained on your own machine:

```powershell
# 1. Record your own play of the fight (sends nothing; your controller has to be on)
python -m sekirorl.demos record --pid $gameProcess.Id --minutes 30

# 2. Train a policy to copy the recording
python -m sekirorl.clone demos\demo-<time>.jsonl --name clone-1

# 3. Improve it with PPO on the live fight
python -u -m sekirorl.train --pid $gameProcess.Id --hours 8 --resume models\clone-1\last.zip --fine-tune --value-warmup 3 --name my-run

# 4. Watch the model play without training
python -m sekirorl.runner --pid $gameProcess.Id --send --auto-reset --policy model --model models\my-run\last.zip --episodes 5

# How a run is doing
python tools\summarise_run.py models\my-run
```

In step 4 the model takes its most likely action every step. Add `--sample` to draw actions
at random from its probabilities, as training does; that plays noticeably worse (63% against
88% of fights won for the same model on 2026-12-05).

### Before any run that sends input

- Start Sekiro with every physical controller switched off and load the save with the
  keyboard. If a controller is on when the game starts, the game ignores the virtual pad
  for that whole session.
- Keep the game window in front. The run stops, with the model saved and all buttons
  released, as soon as another window takes the front.
- Do not plug devices in during a run, and close VPN clients that reconnect on their own.
  Sekiro freezes for about a second whenever a device is added to Windows, and a fight that
  meets such a freeze is cut.

## Repository layout

| Path | What it holds |
|---|---|
| `sekirorl/memory.py` | Read-only process memory reader, pointer chains, boss lookup |
| `sekirorl/snapshot.py` | The raw snapshot and the observation layout |
| `sekirorl/actions.py`, `controller.py` | The 90 actions and the virtual pad |
| `sekirorl/loop.py`, `encounter.py` | The fixed-rate step loop, the reward and the fight rules |
| `sekirorl/reset.py` | The automatic reset through the idol menu |
| `sekirorl/env.py`, `train.py` | The Gymnasium environment and PPO training |
| `sekirorl/demos.py`, `clone.py` | Recording human play and behaviour cloning |
| `sekirorl/runner.py` | Whole episodes against the live game |
| `sekirorl/fake.py` | Simulated games used by the tests |
| `tools/` | Recorders, the run summary and a script that stops a run |
| `tests/` | `unittest` tests and recordings of four live fights |

## Further reading

- [`AGENTS.md`](AGENTS.md): every command, the training workflow and the project rules.
- [`docs/plan.md`](docs/plan.md): the staged roadmap and its decisions.
- [`docs/handoffs/current.md`](docs/handoffs/current.md): the log of the work and of each training run.
- [`Plan.md`](Plan.md): the feasibility report.
- [`MEMORY_READER.md`](MEMORY_READER.md): memory offsets, sources and live validation.
