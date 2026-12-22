import { AnimatePresence, motion } from 'motion/react';
import { lazy, Suspense, useEffect, useState } from 'react';
import { useReplay } from '../store';
import { Banner } from './Banner';
import { EASE } from './bits';
import { FocusCard } from './FocusCard';
import { Help } from './Help';
import { Icon } from './icons';
import { PlayerBar } from './PlayerBar';
import { RunningOrder } from './RunningOrder';
import { usePhone, useUi } from './state';

const Drawer = lazy(() => import('./drawer/Drawer'));

/** Every panel over the picture. The wrapper lets the pointer through, so the scene can be dragged between panels. */
export function Overlay() {
  const hidden = useReplay((s) => s.uiHidden), intro = useUi((s) => s.intro), drawer = useUi((s) => s.drawer), phone = usePhone();
  return (
    <>
      <AnimatePresence>
        {!hidden && !intro && (
          <motion.main key="panels" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.25, ease: EASE }}
            className={`pointer-events-none absolute inset-0 grid gap-3 ${phone ? 'grid-cols-[minmax(0,1fr)] grid-rows-[auto_1fr_auto_auto] pt-[max(0.75rem,env(safe-area-inset-top))]' : 'grid-cols-[auto_minmax(0,1fr)] grid-rows-[minmax(0,1fr)_auto] p-4'}`}>
            <div className={phone ? 'min-w-0' : 'tower-room min-h-0'}><RunningOrder /></div>
            <div className={phone ? 'min-w-0 px-3' : 'relative min-w-0'}>
              <div className={phone ? '' : `absolute top-0 left-[1.5rem] ${drawer ? 'right-[41rem]' : 'right-[1.5rem]'}`}><Banner /></div>
              {!phone && !drawer && <div className="absolute right-0 bottom-0"><FocusCard /></div>}
            </div>
            {phone && <FocusCard />}
            <div className={phone ? '' : 'col-span-2'}><PlayerBar /></div>
          </motion.main>
        )}
      </AnimatePresence>
      <AnimatePresence>{drawer && !hidden && !intro && <Suspense key="drawer" fallback={null}><Drawer /></Suspense>}</AnimatePresence>
      <Help />
      {hidden && !intro && <ShowAgain />}
    </>
  );
}

/** While everything is hidden, moving the pointer brings up one small way back. */
function ShowAgain() {
  const [visible, setVisible] = useState(() => !/[?&]ui=0/.test(location.search)); // links with ui=0 start with a clean picture
  useEffect(() => {
    let id = setTimeout(() => setVisible(false), 3000);
    const wake = () => { setVisible(true); clearTimeout(id); id = setTimeout(() => setVisible(false), 2200); };
    addEventListener('pointermove', wake); addEventListener('pointerdown', wake);
    return () => { clearTimeout(id); removeEventListener('pointermove', wake); removeEventListener('pointerdown', wake); };
  }, []);
  return (
    <button type="button" onClick={() => useReplay.getState().set({ uiHidden: false })} style={{ opacity: visible ? 1 : 0 }}
      className="panel btn press absolute right-4 bottom-4 px-4! transition-opacity duration-300 focus-visible:opacity-100!"><Icon name="cockpit" />Show panels<kbd className="font-sans text-xs text-faint">H</kbd></button>
  );
}
