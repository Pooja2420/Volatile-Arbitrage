function Stat({ label, value, tone }) {
  const toneClass =
    tone === "long" ? "text-long" : tone === "short" ? "text-short" : "text-ink";
  return (
    <div className="border border-line rounded px-4 py-3 bg-bg-raised">
      <div className="text-[10px] uppercase tracking-widest text-ink-muted font-mono mb-1">
        {label}
      </div>
      <div className={`font-mono text-lg ${toneClass}`}>{value}</div>
    </div>
  );
}

export default function SummaryStats({ summary }) {
  if (!summary) return null;
  const pnlTone = summary.total_pnl >= 0 ? "long" : "short";
  const sharpeTone = summary.sharpe >= 0 ? "long" : "short";

  return (
    <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
      <Stat label="Total P&L" value={`$${summary.total_pnl.toFixed(0)}`} tone={pnlTone} />
      <Stat label="Sharpe" value={summary.sharpe.toFixed(2)} tone={sharpeTone} />
      <Stat label="Sortino" value={summary.sortino.toFixed(2)} />
      <Stat label="Max Drawdown" value={`$${summary.max_drawdown.toFixed(0)}`} tone="short" />
      <Stat label="CAGR" value={`${(summary.cagr * 100).toFixed(2)}%`} />
      <Stat label="Trading Days" value={summary.n_days} />
    </div>
  );
}
