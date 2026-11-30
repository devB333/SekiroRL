"""Summary of a training run's episodes.jsonl. Usage: python tools/summarise_run.py models/<run>"""
import json
import statistics
import sys

rows = [json.loads(line) for line in open(sys.argv[1] + "/episodes.jsonl")]
fights = [r for r in rows if r.get("kind") == "episode"]
for r in rows:
    if r.get("kind") == "end":
        print("stopped:", r["why"], "| steps", r["steps"], "| reset failures", r["reset_failures"])
endings = {}
for f in fights:
    endings[f["ending"]] = endings.get(f["ending"], 0) + 1
print(f"{len(fights)} fights, {sum(f['steps'] for f in fights)} steps, endings {endings}, "
      f"invalid steps {sum(f['invalid'] for f in fights)}, deathblows {sum(f['deathblows'] for f in fights)}")
full = [f for f in fights if f["ending"] in ("death", "victory")]
parts = max(1, min(6, len(full) // 10))
size = len(full) // parts
print("fights in order, in equal parts (full fights only):")
for i in range(parts):
    part = full[i * size:(i + 1) * size] if i < parts - 1 else full[i * size:]
    left = [f["boss_hp_left"] for f in part if f["boss_hp_left"] is not None]
    print(f"  {part[0]['episode']:4d}-{part[-1]['episode']:4d}: "
          f"length mean {statistics.mean(f['steps'] for f in part) / 10:5.1f} s "
          f"median {statistics.median(f['steps'] for f in part) / 10:5.1f} s | "
          f"reward mean {statistics.mean(f['reward'] for f in part):+.3f} | "
          f"boss HP left mean {statistics.mean(left):.3f} min {min(left):.3f} | "
          f"lock presses mean {statistics.mean(f['lock_presses'] for f in part):.1f} | "
          f"reset mean {statistics.mean(f['reset_s'] for f in part):.1f} s")
