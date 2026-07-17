import { useState } from "react";

const FIELD_CLASS =
  "w-full bg-bg-raised border border-line rounded px-3 py-2 font-mono text-sm text-ink focus:border-info outline-none";
const LABEL_CLASS = "block text-[10px] uppercase tracking-widest text-ink-muted font-mono mb-1";

export default function BacktestPanel({ onRun, loading }) {
  const [form, setForm] = useState({
    ticker: "SPY",
    start: "2022-01-01",
    end: "2024-01-01",
    lookback: 60,
    entry_z: 1.0,
    exit_z: 0.25,
    holding_days: 21,
    rv_window: 20,
    capital_base: 100000,
  });

  function update(key, value) {
    setForm((f) => ({ ...f, [key]: value }));
  }

  function handleSubmit(e) {
    e.preventDefault();
    onRun({
      ...form,
      lookback: Number(form.lookback),
      entry_z: Number(form.entry_z),
      exit_z: Number(form.exit_z),
      holding_days: Number(form.holding_days),
      rv_window: Number(form.rv_window),
      capital_base: Number(form.capital_base),
    });
  }

  return (
    <form onSubmit={handleSubmit} className="border border-line bg-bg-panel rounded-md p-5">
      <h2 className="font-mono text-sm text-ink-muted uppercase tracking-widest mb-4">
        Backtest Configuration
      </h2>

      <div className="grid grid-cols-2 gap-3 mb-3">
        <div className="col-span-2">
          <label className={LABEL_CLASS}>Ticker</label>
          <input className={FIELD_CLASS} value={form.ticker}
            onChange={(e) => update("ticker", e.target.value.toUpperCase())} />
        </div>
        <div>
          <label className={LABEL_CLASS}>Start</label>
          <input type="date" className={FIELD_CLASS} value={form.start}
            onChange={(e) => update("start", e.target.value)} />
        </div>
        <div>
          <label className={LABEL_CLASS}>End</label>
          <input type="date" className={FIELD_CLASS} value={form.end}
            onChange={(e) => update("end", e.target.value)} />
        </div>
        <div>
          <label className={LABEL_CLASS}>Z-score lookback</label>
          <input type="number" className={FIELD_CLASS} value={form.lookback}
            onChange={(e) => update("lookback", e.target.value)} />
        </div>
        <div>
          <label className={LABEL_CLASS}>RV window</label>
          <input type="number" className={FIELD_CLASS} value={form.rv_window}
            onChange={(e) => update("rv_window", e.target.value)} />
        </div>
        <div>
          <label className={LABEL_CLASS}>Entry |z|</label>
          <input type="number" step="0.1" className={FIELD_CLASS} value={form.entry_z}
            onChange={(e) => update("entry_z", e.target.value)} />
        </div>
        <div>
          <label className={LABEL_CLASS}>Exit |z|</label>
          <input type="number" step="0.05" className={FIELD_CLASS} value={form.exit_z}
            onChange={(e) => update("exit_z", e.target.value)} />
        </div>
        <div>
          <label className={LABEL_CLASS}>Holding days</label>
          <input type="number" className={FIELD_CLASS} value={form.holding_days}
            onChange={(e) => update("holding_days", e.target.value)} />
        </div>
        <div>
          <label className={LABEL_CLASS}>Capital base ($)</label>
          <input type="number" className={FIELD_CLASS} value={form.capital_base}
            onChange={(e) => update("capital_base", e.target.value)} />
        </div>
      </div>

      <button
        type="submit"
        disabled={loading}
        className="w-full mt-2 bg-signal text-bg-deep font-semibold text-sm rounded py-2 hover:brightness-110 transition disabled:opacity-50"
      >
        {loading ? "Running backtest…" : "Run backtest"}
      </button>
    </form>
  );
}
