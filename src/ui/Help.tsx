import { useEffect, useRef } from 'react';
import { useReplay } from '../store';
import { IconButton } from './bits';
import { SHORTCUTS } from './shortcuts';
import { useUi } from './state';

export function Help() {
  const open = useUi((s) => s.help), set = useUi((s) => s.set);
  const notes = useReplay((s) => s.race?.notes ?? []);
  const box = useRef<HTMLDialogElement>(null);
  useEffect(() => { if (open) box.current?.showModal(); else box.current?.close(); }, [open]);
  return (
    <dialog ref={box} onClose={() => set({ help: false })} onClick={(e) => e.target === box.current && set({ help: false })} aria-labelledby="help-title"
      className="m-auto max-h-[86vh] w-[min(40rem,calc(100vw-1.5rem))] scale-97 rounded-panel bg-panel p-0 text-ink opacity-0 shadow-2xl transition-[opacity,scale,display,overlay] duration-200 ease-(--ease-out) transition-discrete backdrop:bg-black/50 open:scale-100 open:opacity-100 starting:open:scale-97 starting:open:opacity-0">
      <div className="p-6">
        <div className="flex items-start justify-between"><h2 id="help-title" className="text-2xl font-bold tracking-tight">Shortcuts</h2><IconButton icon="close" label="Close" onClick={() => set({ help: false })} className="-mt-1 -mr-2" /></div>
        <dl className="mt-4 grid grid-cols-2 gap-x-8 gap-y-2.5 max-[600px]:grid-cols-1">
          {SHORTCUTS.map(([keys, what]) => (
            <div key={what} className="flex items-center justify-between gap-3"><dt className="text-soft">{what}</dt>
              <dd className="flex shrink-0 items-center gap-1">{keys.map((k) => k === 'to' ? <span key={k} className="text-xs text-soft">to</span> : <kbd key={k} className="grid h-6 min-w-6 place-items-center bg-raised px-1.5 font-sans text-xs font-semibold">{k}</kbd>)}</dd></div>
          ))}
        </dl>
        <h2 className="mt-7 text-lg font-bold">Where the numbers come from</h2><ul className="mt-2 flex list-disc flex-col gap-1.5 pl-4 leading-relaxed text-soft marker:text-faint">{notes.map((n) => <li key={n}>{n}</li>)}</ul>
      </div>
    </dialog>
  );
}
