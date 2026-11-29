"""Turn the Freesound downloads (sound-design/src/freesound) into the game's clips (assets/Audio).

SFX: trim leading silence, cut to length, fade out, mono 44.1 kHz, peak-normalise to -2 dBFS, Ogg Vorbis q4.
Music: skip intro, crossfade tail into head for a seamless loop, loudnorm -16 LUFS, MP3 128 kbps stereo.
Usage: python tools/process_audio.py [slot ...]
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
SRC = os.path.join(ROOT, 'sound-design', 'src', 'freesound')
OUT = os.path.join(ROOT, 'assets', 'Audio')
PICKS = json.load(open(os.path.join(ROOT, 'sound-design', 'picks.json'), encoding='utf8'))

# slot: (start s or None = auto-trim silence, max length s, fade-out s)
SFX = {
    'sfx_astra': (None, 0.5, 0.12),
    'sfx_hit': (None, 0.55, 0.2),
    'sfx_death': (None, 0.9, 0.25),
    'sfx_burst': (None, 1.4, 0.5),
    'sfx_conch': (0.40, 3.2, 1.0),
    'sfx_hurt': (None, 0.55, 0.12),
    'sfx_gate': (None, 2.9, 0.6),
    'sfx_close': (None, 1.5, 0.4),
    'sfx_pickup': (None, 1.1, 0.4),
    'sfx_roar': (None, 2.5, 0.5),
    'sfx_victory': (None, 7.9, 0.6),
    'sfx_defeat': (None, 4.9, 1.5),
    'sfx_spawn': (None, 1.6, 0.5),
    'sfx_warn': (None, 0.8, 0.15),
    'sfx_enemy_shot': (None, 0.7, 0.2),
    'sfx_slam': (None, 1.3, 0.5),
    'sfx_ui': (None, 0.16, 0.03),
}
# slot: (skip intro s, loop crossfade s)
MUSIC = {
    'music_main': (1.3, 1.5),
    'music_boss': (0.05, 1.5),
}


def run(args):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-y', *args], capture_output=True, text=True, encoding='utf8', errors='replace')
    if r.returncode:
        raise RuntimeError(r.stderr[-1500:])
    return r.stderr


def duration(path):
    r = subprocess.run(['ffprobe', '-v', 'quiet', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def peak(path, af=''):
    log = run(['-i', path, '-af', (af + ',' if af else '') + 'volumedetect', '-f', 'null', '-'])
    return float(re.search(r'max_volume: (-?[\d.]+) dB', log).group(1))


def do_sfx(slot, src):
    start, length, fade = SFX[slot]
    trim = f'atrim=start={start}' if start is not None else 'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.005'
    chain = f'{trim},asetpts=PTS-STARTPTS,atrim=end={length},afade=t=out:st={max(0, length - fade)}:d={fade}'
    chain_mono = f'aformat=channel_layouts=mono,{chain}'
    gain = -2.0 - peak(src, chain_mono)  # -2 dBFS leaves room for Vorbis overshoot
    dst = os.path.join(OUT, slot + '.ogg')
    # volumedetect caps at 0 dB on sources that clip, so a limiter catches what the gain misses
    run(['-i', src, '-af', f'aformat=sample_fmts=flt,{chain_mono},volume={gain:.2f}dB,alimiter=limit=0.76:level=false', '-ar', '44100', '-c:a', 'libvorbis', '-q:a', '4', dst])
    return dst


def do_music(slot, src):
    skip, xf = MUSIC[slot]
    end = duration(src) - 0.05
    dst = os.path.join(OUT, slot + '.mp3')
    # [body] = skip..end, [head] = skip..skip+xf ; crossfading body's tail into head makes the end flow into the start
    fc = (f'[0:a]atrim=start={skip}:end={end},asetpts=PTS-STARTPTS,asplit[a][b];'
          f'[b]atrim=end={xf},asetpts=PTS-STARTPTS[head];'
          f'[a]atrim=start={xf},asetpts=PTS-STARTPTS[body];'
          f'[body][head]acrossfade=d={xf}:c1=qsin:c2=qsin,loudnorm=I=-16:TP=-1.5:LRA=11[out]')
    run(['-i', src, '-filter_complex', fc, '-map', '[out]', '-ar', '44100', '-ac', '2', '-c:a', 'libmp3lame', '-b:a', '128k', dst])
    return dst


def main():
    slots = sys.argv[1:] or list(MUSIC) + list(SFX)
    for slot in slots:
        src = os.path.join(SRC, PICKS[slot]['id'] + '.mp3')
        dst = do_music(slot, src) if slot in MUSIC else do_sfx(slot, src)
        print(f'{slot:15} {duration(dst):6.2f}s  peak {peak(dst):6.1f} dB  {os.path.getsize(dst):>7} B')


if __name__ == '__main__':
    main()
