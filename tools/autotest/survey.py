"""Converted-map AI navigation survey: one short Instant Action match per map index, ranked by bots moving.
usage: python survey.py [first_index] [last_index] [seconds]   (indices 15+ are the converted maps)"""
import json, sys, time
from bf3gym import BF3Env, OUT

first, last = (int(a) for a in sys.argv[1:3]) if len(sys.argv) > 2 else (15, 43)
secs = float(sys.argv[3]) if len(sys.argv) > 3 else 75
rows = []
for i in range(first, last + 1):
    env = BF3Env()
    try:
        env.reset({'map': i, 'name': f'survey_{i}'})
        env.step(['rel 300 0'], secs)
        r = env.close()
    except Exception as e:
        r = {'error': str(e)}
        env.close()
    rows.append({'index': i, **r})
    print(json.dumps({k: rows[-1].get(k) for k in ('index', 'level', 'moving_pct', 'firing_pct', 'fps_min', 'error')}), flush=True)
    time.sleep(3)
out = OUT / f'survey_{time.strftime("%Y%m%d_%H%M%S")}.tsv'
cols = ['index', 'level', 'moving_pct', 'firing_pct', 'seen_target_seconds', 'bot_seconds', 'fps_min', 'fps_median',
        'audio_fullscale_samples', 'exceptions', 'error']
with open(out, 'w') as fh:
    fh.write('\t'.join(cols) + '\n')
    for r in sorted(rows, key=lambda r: r.get('moving_pct', -1)):
        fh.write('\t'.join(str(r.get(c, '')) for c in cols) + '\n')
print('wrote', out)
