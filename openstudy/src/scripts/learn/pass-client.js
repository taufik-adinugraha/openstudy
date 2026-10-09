// The page's side of pass-worker.js: one worker, one job at a time, results per satellite.
//
//   const w = passWorker();
//   const cancel = w.run({ sats, target, startMs, lookDays, passDays }, { onSat(id, res, k, n), onDone() });
//
// A new run() cancels the previous one. Where a module worker cannot start (an old
// browser) or stops with an error, the same job runs on the main thread through passes.js,
// in slices, as the page did before; the results arrive in the same shape.

import { computeLooks } from "./passes.js";

export function passWorker(orbitsRef) {
  let w = null, broken = false, job = 0, live = null;
  try { w = new Worker(new URL("./pass-worker.js", import.meta.url), { type: "module" }); } catch (e) { w = null; }
  const fallback = (spec, h, myJob) => {
    // passes.js reads each satellite's strip and daylight need from the inventory itself
    const cancel = computeLooks(orbitsRef(), { startMs: spec.startMs, passDays: spec.passDays, lookDays: spec.lookDays,
      target: spec.target, ids: spec.sats.map((s) => s.id),
      onDone: (res) => {
        if (myJob !== job) return;
        const ids = spec.sats.map((s) => s.id).filter((id) => res[id]);
        ids.forEach((id, i) => h.onSat(id, res[id], i + 1, ids.length));
        live = null; h.onDone();
      } });
    return cancel;
  };
  if (w) {
    w.onmessage = (e) => {
      const m = e.data || {};
      if (!live || m.job !== job) return;
      if (m.type === "sat") live.h.onSat(m.id, m.res, m.k, m.n);
      else if (m.type === "done") { const h = live.h; live = null; h.onDone(); }
    };
    w.onerror = (e) => {
      e.preventDefault?.(); broken = true; w.terminate(); w = null;
      if (live) { const { spec, h } = live; live.cancel = fallback(spec, h, job); }
    };
  }
  return {
    get offThread() { return !!w && !broken; },
    run(spec, h) {
      job += 1; const myJob = job;
      if (live) { live.cancel?.(); live = null; }
      if (!spec.sats.length) { queueMicrotask(() => { if (myJob === job) h.onDone(); }); return () => {}; }
      live = { spec, h, cancel: null };
      if (w && !broken) w.postMessage({ type: "run", job: myJob, sats: spec.sats, target: spec.target,
        startMs: spec.startMs, lookDays: spec.lookDays, passDays: spec.passDays ?? 0 });
      else live.cancel = fallback(spec, h, myJob);
      return () => {
        if (myJob !== job || !live) return;
        live.cancel?.(); live = null; job += 1;
        w?.postMessage({ type: "cancel" });
      };
    },
  };
}
