import { useSound } from '../audio/settings';
import { useReplay } from '../store';
import { IconButton, Popover } from './bits';
import { CAMERAS } from './cameras';
import { clockText, rateText, RATES } from './format';
import { Icon } from './icons';
import { stepMoment, useFacts, useNow, usePhone, useUi } from './state';
import { Timeline } from './Timeline';

/** One slim row on a computer; on a phone the timeline sits above the buttons. */
export function PlayerBar() {
  const facts = useFacts(), phone = usePhone();
  const playing = useReplay((s) => s.playing), toggle = useReplay((s) => s.toggle), setReplay = useReplay((s) => s.set);
  const drawer = useUi((s) => s.drawer), set = useUi((s) => s.set);
  return (
    <section aria-label="Playback" className="panel pointer-events-auto flex items-center gap-0.5 px-1.5 py-1.5 max-[759px]:flex-wrap max-[759px]: max-[759px]:px-4 max-[759px]:pb-[max(0.75rem,env(safe-area-inset-bottom))]">
      <IconButton icon="prev" solid label="Previous moment" keys="," onClick={() => stepMoment(facts, -1)} />
      <button type="button" aria-label={playing ? 'Pause' : 'Play'} title={`${playing ? 'Pause' : 'Play'} (space)`} onClick={toggle}
        className="press mx-0.5 grid h-10 w-12 shrink-0 place-items-center bg-(--lead) text-white hover:brightness-115 max-[759px]:h-11 max-[759px]:w-14"><Icon name={playing ? 'pause' : 'play'} solid size="1.25rem" strokeWidth={1.5} /></button>
      <IconButton icon="next" solid label="Next moment" keys="." onClick={() => stepMoment(facts, 1)} />
      <Speed />
      {!phone && <Elapsed />}
      <div className="mr-4 ml-3 min-w-0 flex-1 max-[759px]:order-first max-[759px]:mx-1 max-[759px]:mb-1 max-[759px]:basis-full"><Timeline /></div>
      {phone && <span className="flex-1" />}
      <SoundControl />
      <CameraPicker />
      <button type="button" aria-expanded={drawer} aria-label="Race data" title="Race data (D)" onClick={() => set({ drawer: !drawer })} className="btn press hover-wash aria-expanded:bg-wash"><Icon name="data" /><span className="max-[999px]:hidden">Race data</span></button>
      {!phone && <IconButton icon="help" label="Help and shortcuts" keys="?" onClick={() => set({ help: true })} />}
      <IconButton icon="hide" label="Hide everything" keys="H" onClick={() => setReplay({ uiHidden: true })} />
    </section>
  );
}

function Elapsed() {
  const now = useNow();
  return <p className="num min-w-[4.25rem] text-right font-semibold" aria-label={`Race time ${clockText(now)}`}>{clockText(now)}</p>;
}

function Speed() {
  const rate = useReplay((s) => s.rate), setRate = useReplay((s) => s.setRate);
  return (
    <Popover label={`Playback speed, ${rate} times`} align="left" button={() => <span className="num min-w-6">{rateText(rate)}</span>}>
      {(close) => (
        <div className="flex gap-0.5">
          {RATES.map((r) => <button key={r} type="button" aria-pressed={r === rate} onClick={() => { setRate(r); close(); }} className={`press num h-9 min-w-11 font-semibold ${r === rate ? 'bg-ink text-night' : 'hover-wash'}`}>{rateText(r)}</button>)}
        </div>
      )}
    </Popover>
  );
}

const Switch = ({ on, icon, children, onClick }: { on: boolean; icon: 'radio' | 'crowd'; children: string; onClick: () => void }) => (
  <button type="button" role="switch" aria-checked={on} onClick={onClick} className="press hover-wash flex h-10 w-full items-center gap-2.5 px-2.5 font-semibold">
    <Icon name={icon} size="1.25rem" className="text-soft" />{children}<span className="flex-1" />
    <span className={`h-5 w-9 p-0.5 transition-colors duration-150 ${on ? 'bg-(--up)' : 'bg-wash'}`}><span className={`block size-4 bg-ink transition-transform duration-150 ease-(--ease-out) ${on ? 'translate-x-4' : ''}`} /></span>
  </button>
);

function SoundControl() {
  const { on, volume, radio, crowd, set } = useSound(), heard = on && volume > 0;
  return (
    <Popover label={heard ? 'Sound' : 'Sound, muted'} className="w-[17rem]" trigger="btn btn-icon press" button={() => <Icon name={heard ? 'sound' : 'mute'} />}>
      {() => (
        <>
          <div className="flex h-11 items-center gap-1 pr-3">
            <button type="button" aria-label={heard ? 'Mute' : 'Turn the sound on'} title={`${heard ? 'Mute' : 'Turn the sound on'} (M)`} onClick={() => set(heard ? { on: false } : { on: true, volume: volume || 0.8 })} className="btn btn-icon press hover-wash"><Icon name={heard ? 'sound' : 'mute'} /></button>
            <input type="range" min={0} max={100} value={Math.round((on ? volume : 0) * 100)} aria-label="Volume" onChange={(e) => set({ on: true, volume: Number(e.target.value) / 100 })} className="volume min-w-0 flex-1" style={{ '--v': `${(on ? volume : 0) * 100}%` } as React.CSSProperties} />
          </div>
          <Switch on={radio} icon="radio" onClick={() => set({ radio: !radio })}>Team radio</Switch>
          <Switch on={crowd} icon="crowd" onClick={() => set({ crowd: !crowd })}>Crowd</Switch>
          <p className="px-2.5 pt-1 pb-1.5 text-xs text-soft">Best with headphones: every car sounds from where it is.</p>
        </>
      )}
    </Popover>
  );
}

function CameraPicker() {
  const camera = useReplay((s) => s.camera), setCamera = useReplay((s) => s.setCamera), phone = usePhone();
  const now = CAMERAS.find((c) => c.mode === camera)!;
  const labels = useReplay((s) => s.labels), set = useReplay((s) => s.set);
  return (
    <Popover label={`Camera: ${now.name}`} className="w-[31rem] max-w-[calc(100vw-1.5rem)] max-[759px]:-right-24" button={(open) => <><Icon name={now.icon} />{!phone && <span className="flex min-w-[8.25rem] items-center gap-1.5 text-left max-[999px]:min-w-0"><span className="max-[999px]:hidden">{now.name}</span><Icon name="down" size="1rem" className={`text-soft transition-transform duration-200 ${open ? '' : 'rotate-180'}`} /></span>}</>}>
      {(close) => (
        <div className="grid grid-cols-2 gap-x-2">
          {(['On board', 'From outside'] as const).map((group) => (
            <div key={group} role="radiogroup" aria-label={group}>
              <p className="px-2.5 pt-1.5 pb-1 text-xs font-semibold text-soft">{group}</p>
              {CAMERAS.map((c, i) => c.group === group && (
                <button key={c.mode} type="button" role="radio" aria-checked={c.mode === camera} onClick={() => { setCamera(c.mode); close(); }}
                  className={`press flex w-full items-center gap-2.5 px-2.5 py-1.5 text-left ${c.mode === camera ? 'bg-ink text-night' : 'hover-wash'}`}>
                  <Icon name={c.icon} size="1.25rem" className={`shrink-0 ${c.mode === camera ? '' : 'text-soft'}`} />
                  <span className="min-w-0 flex-1 leading-tight"><span className="block truncate font-semibold">{c.name}</span><span className={`block truncate text-xs ${c.mode === camera ? 'opacity-70' : 'text-soft'}`}>{c.about}</span></span>
                  <kbd className={`font-sans text-xs max-[759px]:hidden ${c.mode === camera ? 'opacity-60' : 'text-faint'}`}>{(i + 1) % 10}</kbd>
                </button>
              ))}
            </div>
          ))}
          <button type="button" role="switch" aria-checked={labels} onClick={() => set({ labels: !labels })} className="press hover-wash col-span-2 mt-1.5 flex h-10 items-center gap-2.5 px-2.5 font-semibold">
            <Icon name="tag" size="1.25rem" className="text-soft" />Names above the cars<span className="flex-1" />
            <span className={`h-5 w-9 p-0.5 transition-colors duration-150 ${labels ? 'bg-(--up)' : 'bg-wash'}`}><span className={`block size-4 bg-ink transition-transform duration-150 ease-(--ease-out) ${labels ? 'translate-x-4' : ''}`} /></span>
          </button>
        </div>
      )}
    </Popover>
  );
}
