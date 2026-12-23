import { create } from 'zustand';

interface SoundSettings { on: boolean; volume: number; radio: boolean; crowd: boolean; /** The browser lets sound start only after a click or a key. */ running: boolean; set(partial: Partial<SoundSettings>): void }
const KEY = 'vegas-sound';
const saved = (): Partial<SoundSettings> => { try { const s = JSON.parse(localStorage.getItem(KEY) ?? '{}'); return { on: s.on ?? true, volume: Math.min(1, Math.max(0, s.volume ?? 0.8)), radio: s.radio ?? true, crowd: s.crowd ?? true }; } catch { return {}; } };
export const useSound = create<SoundSettings>((set, get) => ({
  on: true, volume: 0.8, radio: true, crowd: true, running: false, ...saved(),
  set: (partial) => { set(partial); const { on, volume, radio, crowd } = get(); try { localStorage.setItem(KEY, JSON.stringify({ on, volume, radio, crowd })); } catch { /* private window */ } },
}));
