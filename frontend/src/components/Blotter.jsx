function directionMeta(direction) {
  if (direction === "short_vol") return { label: "SELL VOL", tone: "text-short", dot: "bg-short" };
  if (direction === "long_vol") return { label: "BUY VOL", tone: "text-long", dot: "bg-long" };
  return { label: "FLAT", tone: "text-ink-faint", dot: "bg-ink-faint" };
}

export default function Blotter({ points }) {
  if (!points || points.length === 0) {
    return (
      <div className="border border-line bg-bg-panel rounded-md p-5 h-full flex items-center justify-center">
        <span className="text-ink-faint font-mono text-xs">Blotter empty — awaiting run.</span>
      </div>
    );
  }

  // Collapse consecutive same-direction rows into discrete "events" —
  // a real blotter logs state transitions, not every bar.
  const events = [];
  let prevDir = null;
  for (const p of points) {
    if (p.direction !== prevDir) {
      events.push(p);
      prevDir = p.direction;
    }
  }
  const recent = events.slice(-14).reverse();

  return (
    <div className="border border-line bg-bg-panel rounded-md p-5 h-full flex flex-col">
      <h2 className="font-mono text-sm text-ink-muted uppercase tracking-widest mb-4">
        Signal Blotter
      </h2>
      <div className="flex-1 overflow-y-auto space-y-1.5 pr-1">
        {recent.map((p, i) => {
          const meta = directionMeta(p.direction);
          return (
            <div
              key={`${p.date}-${i}`}
              className="flex items-center justify-between border-b border-line/50 py-1.5 font-mono text-xs"
            >
              <div className="flex items-center gap-2">
                <span className={`w-1.5 h-1.5 rounded-full ${meta.dot}`} />
                <span className="text-ink-faint">{p.date}</span>
              </div>
              <span className={`${meta.tone} font-semibold tracking-wide`}>{meta.label}</span>
              <span className="text-ink-muted">${p.equity.toFixed(0)}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
