"""Cuts the freely licensed recordings (public domain, see docs/SOUND.md) into the short sounds the player places round the track: public/audio/*.m4a.
Loops get their ends folded into each other and 0.25 s of overlap on both sides, so the player can loop inside the file without a seam.
Run: uv run --with numpy --with scipy python data/scripts/audio/sounds.py"""
import subprocess, tempfile, numpy as np
from pathlib import Path
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt
R = Path(__file__).resolve().parents[3]; S = R/'research/audio/free'; O = R/'public/audio'; SR = 48000
def cut(n, a, b):
    f = S/f'{n}.wav'
    if not f.exists() or f.stat().st_mtime < (S/f'{n}.mp3').stat().st_mtime: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', S/f'{n}.mp3', '-ar', str(SR), '-ac', '2', f], check=False)
    _, x = wavfile.read(f, mmap=True); return x[int(a*SR):int(b*SR)].astype(np.float32)/32768
def band(x, lo, hi):
    if lo: x = sosfiltfilt(butter(2, lo, 'high', fs=SR, output='sos'), x, axis=0)
    if hi: x = sosfiltfilt(butter(2, hi, 'low', fs=SR, output='sos'), x, axis=0)
    return x
def shelf(x, f, db): h = sosfiltfilt(butter(1, f, 'high', fs=SR, output='sos'), x, axis=0); return x+h*(10**(db/20)-1)
def drips(x, f=2300, lim=1.5):
    """It rained during the stadium recording: single drops stand far above the crowd in the treble; they are pushed down to its level."""
    h = sosfiltfilt(butter(3, f, 'high', fs=SR, output='sos'), x, axis=0); e = np.sqrt(np.convolve((h**2).mean(1), np.ones(240)/240, 'same')+1e-12); m = np.repeat([np.median(e[max(0, i-24000):i+24000]) for i in range(0, len(e), 2400)], 2400)[:len(e)]; g = np.convolve(np.minimum(1, lim*m/e)**1.6, np.ones(300)/300, 'same'); return x-h+h*g[:, None]
def loop(x, fade):
    n = int(fade*SR); u = np.linspace(0, np.pi/2, n)[:, None]; y = x[:-n].copy(); y[:n] = x[:n]*np.sin(u)+x[-n:]*np.cos(u); e = int(.25*SR); return np.concatenate([y[-e:], y, y[:e]]), (len(y))/SR
def even(x, win=1.2, k=.7):
    """Evens out slow level changes, so a loop does not breathe."""
    w = int(win*SR); p = np.sqrt(np.convolve((x**2).mean(1), np.hanning(w)/np.hanning(w).sum(), 'same')+1e-9); return x*((np.median(p)/p)**k)[:, None]
def edge(x, a=.004, b=.05): n, m = int(a*SR), int(b*SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n)[:, None]; x[-m:] *= np.cos(np.linspace(0, np.pi/2, m))[:, None]; return x
def save(n, x, rms=None, peak=.9, mono=False, kb=112):
    if mono: x = x.mean(1, keepdims=True)
    x = x*(rms/np.sqrt((x**2).mean())) if rms else x*(peak/np.abs(x).max()); m = np.abs(x).max(); x = np.tanh(x) if m > .95 else x
    with tempfile.TemporaryDirectory() as d: wavfile.write(f'{d}/a.wav', SR, (np.clip(x, -1, 1)*32767).astype('<i2')); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{d}/a.wav', '-c:a', 'aac', '-b:a', f'{kb if not mono else kb*2//3}k', O/f'{n}.m4a'], check=True)
    print(f'{n:12s} {len(x)/SR:5.2f} s  peak {np.abs(x).max():.2f} rms {np.sqrt((x**2).mean()):.3f}  {(O/f"{n}.m4a").stat().st_size/1e3:.0f} kB')
if __name__ == '__main__':
    # Stadium in Tbilisi, recorded outside: the roar comes over the roof, so the top is brought back towards the grandstand spectrum
    x, p = loop(even(shelf(drips(band(cut('stadium_tbilisi', 13.6, 25.6), 170, 7500)), 1500, 7)), 2.); save('cheer', x, rms=.12); print('   loop', round(p, 3))
    save('roar', edge(shelf(drips(band(cut('stadium_tbilisi', 8.4, 24.5), 170, 7500)), 1500, 7), .3, 3.), peak=.8)
    x, p = loop(even(band(cut('crowd_talking', 20, 42), 120, 9000)), 2.); save('talk', x, rms=.12); print('   loop', round(p, 3))
    # Impact wrenches in a tyre shop
    save('gun1', edge(band(cut('tire_shop', 32.24, 32.74), 150, None)), mono=True); save('gun2', edge(band(cut('tire_shop', 34.98, 35.48), 150, None)), mono=True); save('gun3', edge(band(cut('tire_shop', 60.55, 61.12), 150, None)), mono=True)
    # New Year's fireworks over the Tagus
    for i, (a, b) in enumerate(((344.1, 346.6), (346.7, 349.8), (349.8, 352.6))): save(f'boom{i+1}', edge(band(cut('fireworks_lisboa', a, b), 30, None), .002, 1.2), peak=.85)
