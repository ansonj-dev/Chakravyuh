"""Search Freesound CC0 sounds through the keyless Openverse API.

Writes sound-design/candidates.json: {slot: [results...]}.
Openverse anonymous limits: 20 requests/min, 200/day, page_size <= 20.
Usage: python tools/freesound_search.py [slot ...]
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'sound-design', 'candidates.json')
UA = 'scene-audio-research/1.0'

# slot -> list of queries (first good hits win); durations in seconds (min, max)
SLOTS = {
    'music_main': (['tanpura drone', 'sitar loop', 'indian music loop'], (20, 240)),
    'music_boss': (['taiko drums loop', 'war drums loop', 'tribal drums'], (15, 240)),
    'sfx_astra': (['magic zap', 'arrow whoosh'], (0.1, 3)),
    'sfx_hit': (['sword hit flesh', 'punch impact'], (0.1, 2)),
    'sfx_death': (['monster death', 'creature dying'], (0.3, 4)),
    'sfx_burst': (['magic explosion', 'energy blast'], (0.3, 4)),
    'sfx_conch': (['conch shell', 'shankh'], (0.5, 20)),
    'sfx_hurt': (['male grunt pain', 'hurt grunt'], (0.1, 2)),
    'sfx_gate': (['stone door', 'stone grinding'], (1, 8)),
    'sfx_close': (['heavy door slam', 'gate close'], (0.5, 5)),
    'sfx_pickup': (['magic chime', 'pickup chime'], (0.2, 3)),
    'sfx_roar': (['monster roar', 'demon roar'], (0.8, 6)),
    'sfx_victory': (['victory fanfare', 'success fanfare'], (2, 15)),
    'sfx_defeat': (['gong', 'game over'], (1.5, 10)),
    'sfx_spawn': (['magic spawn', 'portal'], (0.4, 4)),
    'sfx_warn': (['charge up', 'power up whoosh'], (0.2, 3)),
    'sfx_enemy_shot': (['fireball', 'magic shot'], (0.1, 3)),
    'sfx_slam': (['ground slam', 'heavy impact thud'], (0.3, 4)),
    'sfx_ui': (['ui click', 'button click'], (0.03, 1)),
}


def search(q):
    r = subprocess.run(
        ['curl.exe', '-sS', '--fail', '-A', UA, '-G', 'https://api.openverse.org/v1/audio/',
         '--data-urlencode', 'q=' + q, '--data-urlencode', 'license=cc0,pdm',
         '--data-urlencode', 'source=freesound', '--data-urlencode', 'page_size=20'],
        capture_output=True, text=True, encoding='utf8')
    if r.returncode != 0:
        raise RuntimeError(r.stderr)
    return json.loads(r.stdout).get('results', [])


def main():
    data = json.load(open(OUT, encoding='utf8')) if os.path.exists(OUT) else {}
    slots = sys.argv[1:] or list(SLOTS)
    for slot in slots:
        queries, (dmin, dmax) = SLOTS[slot]
        hits, seen = [], set()
        for q in queries:
            for r in search(q):
                d = (r.get('duration') or 0) / 1000
                fid = r['foreign_landing_url'].rstrip('/').split('/')[-1]
                if fid in seen or not (dmin <= d <= dmax):
                    continue
                seen.add(fid)
                hits.append({'id': fid, 'title': r['title'], 'creator': r.get('creator'),
                             'license': r['license'], 'license_version': r.get('license_version'),
                             'duration': round(d, 2), 'page': r['foreign_landing_url'],
                             'url': r['url'], 'query': q, 'tags': [t['name'] for t in (r.get('tags') or [])][:8]})
            time.sleep(3.5)
        data[slot] = hits
        print(f'{slot}: {len(hits)} candidates')
        json.dump(data, open(OUT, 'w', encoding='utf8'), indent=1)


if __name__ == '__main__':
    main()
