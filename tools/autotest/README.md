# autotest (bf3gym)

A gym-style harness that plays SWBF3 01/12 unattended and records how the game behaved.

```
python bf3gym.py '{"map":"HOTH","name":"hoth_smoke"}' 90     # one match; prints result.json
python survey.py 15 43 75                                     # converted maps, ranked by bot movement
```

In code:
```
env = BF3Env(); obs = env.reset(scenario); obs, info = env.step(actions, seconds); env.close()
```

How each call works:
- `reset()` launches the game. It refuses to start if a BattlefrontIII it didn't launch is already running.
- It then drives the menus through `um win drive`: title, profile, Instant Action, then map index N with the arrow keys. It presses Enter through each sub-list until the log shows `[ia] map added`, clicks PROCEED, waits for `[ai] match:`, and picks the faction and class.
- `close()` saves `log.txt`, `ai_record.csv`, `settings.ini`, the Addon file list and `result.json` to `SWBF3_analysis/autotest/<run>/`. It then kills the game by PID.

Scenario keys:

| key | meaning |
|---|---|
| `map` | a name from the first page of the map list, or an index (0–14 stock maps, 15+ converted maps) |
| `rows` | the row to pick in each list after the map; default `[0, 0, 0]` = the first row of each (Down on a one-row list would focus MATCH SETTINGS) |
| `faction` | `left`, `auto` or `right` |
| `cls` | `soldier`, `heavy`, `sniper`, `support` or `specialist` |

Observations:

| field | meaning |
|---|---|
| `level` | from the minimap texture |
| fps | `[gpu]` frames per second: min, p10 and median |
| `game_thread_ms` | game-thread CPU time per second, averaged |
| `audio_fullscale_samples` | samples at full scale, from the aw1 lines |
| `moving_pct` | share of bot-seconds spent moving more than 0.5 m/s |
| `firing_pct` | share of bot-seconds with a target in view within 60 m in which the bot was firing |
| `exceptions` | count of native exceptions caught by Frida |

Requirements: Python with `frida`, and the universal-modder `um` CLI. Set `UM_PATH` if `um` isn't on PATH.

The harness assumes a 1600x900 windowed client.
