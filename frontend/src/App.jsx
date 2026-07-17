import { useState } from "react";
import LoginPanel from "./components/LoginPanel";
import BacktestPanel from "./components/BacktestPanel";
import EquityChart from "./components/EquityChart";
import SummaryStats from "./components/SummaryStats";
import Blotter from "./components/Blotter";
import OptionPricer from "./components/OptionPricer";
import { runBacktest } from "./api";

export default function App() {
  const [user, setUser] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  async function handleRun(params) {
    setLoading(true);
    setError(null);
    try {
      const res = await runBacktest(params);
      setResult(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  if (!user) {
    return <LoginPanel onAuthed={setUser} />;
  }

  return (
    <div className="min-h-screen bg-bg-deep">
      <header className="border-b border-line px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <span className="w-2 h-2 rounded-full bg-long animate-pulse" />
          <span className="font-mono text-sm tracking-widest uppercase text-ink">VolArb Desk</span>
          <span className="text-ink-faint font-mono text-xs">/ implied vs. realized vol arbitrage</span>
        </div>
        <span className="font-mono text-xs text-ink-muted">
          signed in as <span className="text-info">{user}</span>
        </span>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8 grid grid-cols-1 lg:grid-cols-[320px_1fr_320px] gap-6">
        <div className="space-y-6">
          <BacktestPanel onRun={handleRun} loading={loading} />
          <OptionPricer />
        </div>

        <div className="space-y-6">
          <div className="border border-line bg-bg-panel rounded-md p-5">
            <h2 className="font-mono text-sm text-ink-muted uppercase tracking-widest mb-4">
              Equity Curve
            </h2>
            {error && (
              <div className="mb-4 text-short text-xs font-mono border border-short/30 bg-short/10 rounded px-3 py-2">
                {error}
              </div>
            )}
            <EquityChart points={result?.equity_curve} />
          </div>
          <div>
            <h2 className="font-mono text-sm text-ink-muted uppercase tracking-widest mb-3">
              Performance
            </h2>
            <SummaryStats summary={result?.summary} />
          </div>
        </div>

        <Blotter points={result?.equity_curve} />
      </main>

      <footer className="max-w-7xl mx-auto px-6 pb-8 text-ink-faint font-mono text-[11px]">
        Strategy: delta-hedged options entered/flattened on a z-scored IV−RV spread.
        Free-data path uses a smoothed realized-vol proxy for IV — wire in a real
        options-chain provider (WRDS/OptionMetrics) for production-grade signals.
      </footer>
    </div>
  );
}
