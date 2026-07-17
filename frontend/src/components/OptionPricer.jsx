import { useState } from "react";
import { priceOption } from "../api";

const FIELD_CLASS =
  "w-full bg-bg-raised border border-line rounded px-3 py-2 font-mono text-sm text-ink focus:border-info outline-none";
const LABEL_CLASS = "block text-[10px] uppercase tracking-widest text-ink-muted font-mono mb-1";

export default function OptionPricer() {
  const [form, setForm] = useState({
    spot: 100, strike: 100, time_to_expiry: 0.5, rate: 0.04, vol: 0.25, is_call: true,
  });
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  function update(key, value) {
    setForm((f) => ({ ...f, [key]: value }));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError(null);
    setBusy(true);
    try {
      const res = await priceOption({
        ...form,
        spot: Number(form.spot),
        strike: Number(form.strike),
        time_to_expiry: Number(form.time_to_expiry),
        rate: Number(form.rate),
        vol: Number(form.vol),
      });
      setResult(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="border border-line bg-bg-panel rounded-md p-5">
      <h2 className="font-mono text-sm text-ink-muted uppercase tracking-widest mb-4">
        Black-Scholes Pricer
      </h2>
      <form onSubmit={handleSubmit} className="grid grid-cols-2 gap-3">
        <div>
          <label className={LABEL_CLASS}>Spot</label>
          <input type="number" className={FIELD_CLASS} value={form.spot} onChange={(e) => update("spot", e.target.value)} />
        </div>
        <div>
          <label className={LABEL_CLASS}>Strike</label>
          <input type="number" className={FIELD_CLASS} value={form.strike} onChange={(e) => update("strike", e.target.value)} />
        </div>
        <div>
          <label className={LABEL_CLASS}>Time (yrs)</label>
          <input type="number" step="0.01" className={FIELD_CLASS} value={form.time_to_expiry} onChange={(e) => update("time_to_expiry", e.target.value)} />
        </div>
        <div>
          <label className={LABEL_CLASS}>Rate</label>
          <input type="number" step="0.001" className={FIELD_CLASS} value={form.rate} onChange={(e) => update("rate", e.target.value)} />
        </div>
        <div>
          <label className={LABEL_CLASS}>Vol</label>
          <input type="number" step="0.01" className={FIELD_CLASS} value={form.vol} onChange={(e) => update("vol", e.target.value)} />
        </div>
        <div>
          <label className={LABEL_CLASS}>Type</label>
          <select className={FIELD_CLASS} value={form.is_call ? "call" : "put"}
            onChange={(e) => update("is_call", e.target.value === "call")}>
            <option value="call">Call</option>
            <option value="put">Put</option>
          </select>
        </div>
        <button type="submit" disabled={busy}
          className="col-span-2 mt-1 bg-info/90 text-bg-deep font-semibold text-sm rounded py-2 hover:brightness-110 transition disabled:opacity-50">
          {busy ? "Pricing…" : "Price option"}
        </button>
      </form>

      {error && <div className="mt-3 text-short text-xs font-mono">{error}</div>}

      {result && (
        <div className="mt-4 grid grid-cols-3 gap-2 font-mono text-xs">
          <ReadOut label="Price" value={result.price.toFixed(3)} />
          <ReadOut label="Delta" value={result.delta.toFixed(3)} />
          <ReadOut label="Gamma" value={result.gamma.toFixed(4)} />
          <ReadOut label="Vega" value={result.vega.toFixed(3)} />
          <ReadOut label="Theta" value={result.theta.toFixed(3)} />
          <ReadOut label="Rho" value={result.rho.toFixed(3)} />
        </div>
      )}
    </div>
  );
}

function ReadOut({ label, value }) {
  return (
    <div className="border border-line rounded px-2 py-2 bg-bg-raised text-center">
      <div className="text-ink-faint text-[9px] uppercase tracking-widest mb-0.5">{label}</div>
      <div className="text-ink">{value}</div>
    </div>
  );
}
