"""Build multi-cycle engine textures from the local 2026 acoustic measurements.

uv run --with numpy --with scipy python data/scripts/audio/bank.py
Inputs: research/audio/{track,wav}. Output: public/audio/motors.{json,bin}.
Each bank has coast and drive rows. Each column covers a range of RPM.
"""
import json
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.io import wavfile
import orders

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / 'research/audio'
OUT = ROOT / 'public/audio'
SIZE, LENGTH, WINDOW = 256, 128, 32  # angular samples, loop cycles, analysis cycles
RATE = 48000
RNG = np.random.default_rng(2026)
# Each microphone captures a different balance between exhaust and drivetrain.
# For teams with no clean section, use the nearest available engine family.
ONBOARD = {
    'redbull': [3, 6], 'mercedes': [63, 12], 'mclaren': [1, 81],
    'ferrari': [16, 44], 'alpine': [10], 'audi': [27], 'haas': [87]
}
# Clean, stationary runs. Identifying each car by sound alone isn't reliable.
STARTS = [(11.8, 18.6), (75.4, 83.6), (100.2, 107.3), (36.8, 41.2), (114, 117.5)]
INSIDE = [7800, 10000, 11200, 12300]
OUTSIDE = [6800, 10200, 12000]


class Source:
    def __init__(self, name):
        self.name = name
        sr, self.wav = wavfile.read(SRC / f'wav/{name}.wav', mmap=True)
        assert sr == RATE
        tracks = [np.load(p) for p in sorted((SRC / 'track').glob(f'{name}_*.npz'))]
        t, r, c = (np.concatenate([a[k] for a in tracks]) for k in ['t', 'rpm', 'conf'])
        order = np.argsort(t)
        self.t, self.conf = t[order], c[order]
        self.r, self.clear = orders.smooth_rpm(self.t, r[order], self.conf)
        self.pedal = np.zeros_like(t)
        self.car = np.zeros_like(t)
        if name == 'race_onboards':
            d = np.load(SRC / 'track/orders.npz')
            self.pedal = np.interp(self.t, d['t'], d['throttle']) / 100
            for s in json.loads((SRC / 'track/align2.json').read_text()):
                self.car[(self.t > s['a']+.22) & (self.t < s['b']-.22)] = s['car']

    def pick(self, mask, rpm, drive):
        # Select strong pitch tracks clear of cuts, team radio and gear changes.
        score = np.minimum(self.conf, .9) - .33 * np.abs(self.r - rpm) / 1800
        if self.name == 'race_onboards':
            score -= .47 * np.abs(self.pedal - drive)
        score -= np.maximum(0, .18 - self.clear) * 3
        score = gaussian_filter1d(score, 7)
        score[~mask | (self.t < .5) | (self.t > self.t[-1]-.5)] = -np.inf
        chosen = []
        for _ in range(10):
            i = score.argmax()
            if not np.isfinite(score[i]):
                break
            chosen.append(self.grain(i))
            score -= .34 * np.exp(-.5*((self.t-self.t[i])/.28)**2)
        return chosen

    def grain(self, i):
        # Sample at fixed crank angles, so a rising engine still lies on integer
        # orders. The original timebase (including pass-by Doppler) is discarded.
        t = self.t[i]
        a = int((t-.45)*RATE)
        x = self.wav[a:a+int(.9*RATE)].astype(float).mean(axis=1)
        rt = (a+np.arange(len(x))) / RATE
        angle = np.cumsum(np.interp(rt, self.t, self.r)) / (120*RATE)
        mid = angle[len(x)//2]
        pos = mid + np.arange(WINDOW*SIZE)/SIZE - WINDOW/2
        y = np.interp(pos, angle, x)
        return y / max(1, y.std())


def texture(grains, phase, outside):
    # Phase-lock the sidebands of each order to a common engine. Preserve
    # combustion fluctuations within each band. An unrelated voice or stray
    # engine in the background should never come through as a recognizable clip.
    n = SIZE * WINDOW
    window = np.hanning(n+1)[:-1]
    order = np.arange(n//2+1) / WINDOW
    line = np.rint(order).astype(int)
    dst = np.zeros(LENGTH*SIZE)
    spectra = np.fft.rfft(np.array(grains) * window)
    amp = np.sqrt(np.mean(abs(spectra)**2, axis=0))
    # Equalise the order envelopes before joining. Otherwise the strongest
    # harmonic can jump between fragments (particularly with trackside mics).
    reference = np.sqrt(np.mean(abs(spectra[:, ::WINDOW])**2, axis=0))
    for j, spec in enumerate(spectra[:2*LENGTH//WINDOW]):
        anchor = np.angle(spec[::WINDOW])
        rotation = (phase-anchor)[line]
        dev = np.abs(order-line)
        # Re-synthesise the diffuse part with independent phases. Suppress
        # distant cars in the outside mics; wind and tyres are added in world time.
        tone = np.exp(-(dev / (.155+.00165*line))**2)
        noise = np.exp(2j*np.pi*RNG.random(len(spec)))
        level = abs(spec[::WINDOW])
        eq = np.clip(reference / (level + .001), .18, 4) ** .57
        locked = spec * np.exp(1j*rotation) * eq[line]
        core = reference[line] * np.exp(1j*phase[line]) * np.where(dev == 0, 1, np.where(dev == 1/WINDOW, -.5, 0))
        # A coherent centre to strong orders, leaving their measured skirts.
        balance = np.interp(line, [1, 10, 24, 64], [.31, .27, .14, .025])
        band = (balance*core + (1-balance)*locked) * tone
        band += amp * noise * np.sqrt(1-tone**2) * (.66 if outside else .86)
        band *= np.minimum(1, 2.0*amp/(abs(band)+1e-6))
        band *= np.interp(order, [0, .6, 1, 95, 120], [0, .05, 1, 1, 0])
        # Compensate the interpolation roll-off. Keep the top of the
        # spectrum diffuse so it doesn't whistle as the revs rise.
        band *= np.interp(order, [0, 4, 10, 22, 45, 85, 115], [1, .87, 1, 1.22, 1.53, 1.89, 2])
        if outside:
            # The stationary mics capture much more top end than trackside
            # mics. Keep the firing frequency prominent in the far field.
            band *= np.interp(order, [0, 2, 3, 5, 6, 7, 9, 12, 18, 30, 96],
                              [.6, .64, 1.2, .92, 1.54, .84, .99, .88, .59, .44, .35])
        piece = np.fft.irfft(band)
        # A second taper for the random-phase floor, which is not windowed.
        piece *= np.sqrt(window / (window**1.5 + (1-window)**1.5)**2)
        dst[(np.arange(n)+j*n//2) % len(dst)] += piece
    power = (dst.reshape(-1, SIZE)**2).mean(1)
    env = gaussian_filter1d(power, 2.3, mode='wrap')
    gain = (np.mean(env)/env)**.4
    dst *= np.interp(np.arange(len(dst))/SIZE-.5, np.arange(LENGTH), gain, period=LENGTH)
    return dst / dst.std()


def main():
    board, start, spa = map(Source, ['race_onboards', 'pstart_bahrain26', 'track_spa26b'])
    rows = []
    for team, cars in ONBOARD.items():
        mask = np.isin(board.car, cars)
        phase = RNG.random(SIZE//2+1) * 2*np.pi
        for drive in (0, 1):
            for rpm in INSIDE:
                pool = board.pick(mask, rpm, drive)
                rows.append(texture(pool, phase, False))
    # In the clear, receding part of each pass the exhaust is exposed.
    # Choose different passes for the different exterior voices.
    for i, (a, b) in enumerate(STARTS):
        phase = RNG.random(SIZE//2+1) * 2*np.pi
        runs = start.pick((start.t > a) & (start.t < b), 11700, 1)
        mask = (spa.t % 5 > i) & (spa.t % 5 < i+1) & (spa.r < 10500)
        tail = spa.pick(mask & (spa.t < 145), 9300, 1)
        coast = spa.pick(mask & (spa.t > 145), 9600, 0)
        for drive in (0, 1):
            for j in range(len(OUTSIDE)):
                w = [.28, .49, .72][j] if drive else [.08, .16, .30][j]
                a1 = texture(runs, phase, True)
                a2 = texture(tail if drive else coast, phase, True)
                y = a1*w + a2*(1-w)
                rows.append(y/y.std())
    data = np.asarray(rows)
    assert np.isfinite(data).all() and abs(data).max() < 8
    np.round(data*4096).astype('<i2').tofile(OUT / 'motors.bin')
    header = dict(size=SIZE, cycles=LENGTH, inside=INSIDE, outside=OUTSIDE,
                  teams=list(ONBOARD), exteriors=len(STARTS))
    (OUT / 'motors.json').write_text(json.dumps(header)+'\n')
    print(header, data.shape, abs(data).max())


if __name__ == '__main__':
    main()
