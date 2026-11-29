"""Download chosen Freesound previews and confirm each licence on its Freesound page.

Reads sound-design/candidates.json, writes sound-design/src/freesound/<id>.mp3
and sound-design/picks.json (slot -> metadata incl. verified licence).
"""
import json
import os
import re
import subprocess
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SD = os.path.join(HERE, '..', 'sound-design')
UA = 'scene-audio-research/1.0'

PICKS = {
    'music_main': '411661',
    'music_boss': '608808',
    'sfx_astra': '394178',
    'sfx_hit': '547035',
    'sfx_death': '434129',
    'sfx_burst': '413219',  # 256960 page showed no licence (likely removed)
    'sfx_conch': '78974',
    'sfx_hurt': '464486',
    'sfx_gate': '243699',
    'sfx_close': '367221',
    'sfx_pickup': '376745',
    'sfx_roar': '489901',
    'sfx_victory': '242207',
    'sfx_defeat': '157432',
    'sfx_spawn': '478179',
    'sfx_warn': '592573',
    'sfx_enemy_shot': '539972',
    'sfx_slam': '669714',
    'sfx_ui': '253168',
}


def curl(*args):
    return subprocess.run(['curl.exe', '-sSL', '--fail', '-A', UA, *args], capture_output=True)


def main():
    cands = json.load(open(os.path.join(SD, 'candidates.json'), encoding='utf8'))
    out_path = os.path.join(SD, 'picks.json')
    picks = json.load(open(out_path, encoding='utf8')) if os.path.exists(out_path) else {}
    for slot, fid in PICKS.items():
        if picks.get(slot, {}).get('id') == fid and picks[slot].get('verified'):
            continue
        meta = next(c for c in cands[slot] if c['id'] == fid)
        dst = os.path.join(SD, 'src', 'freesound', fid + '.mp3')
        if not os.path.exists(dst):
            r = curl('-o', dst, meta['url'])
            if r.returncode:
                print(slot, 'DOWNLOAD FAILED', r.stderr.decode()[:200])
                continue
        page = curl(meta['page']).stdout.decode('utf8', 'replace')
        lic = re.findall(r'creativecommons\.org/(publicdomain/zero|licenses/[a-z-]+)/([\d.]+)', page)
        lic_set = sorted(set('/'.join(x) for x in lic))
        verified = lic_set == ['publicdomain/zero/1.0']
        meta.update({'slot': slot, 'file': os.path.relpath(dst, SD), 'page_licences': lic_set, 'verified': verified})
        picks[slot] = meta
        print(f"{slot:15} {fid:7} {'CC0 OK' if verified else 'CHECK ' + str(lic_set)}  {meta['title'][:40]} by {meta['creator']}")
        json.dump(picks, open(out_path, 'w', encoding='utf8'), indent=1)
        time.sleep(4)


if __name__ == '__main__':
    main()
