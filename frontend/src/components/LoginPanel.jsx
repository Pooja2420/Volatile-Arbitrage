import { useState } from "react";
import { login } from "../api";

export default function LoginPanel({ onAuthed }) {
  const [username, setUsername] = useState("analyst");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError(null);
    setBusy(true);
    try {
      await login(username, password);
      onAuthed(username);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-bg-deep">
      <form
        onSubmit={handleSubmit}
        className="w-full max-w-sm border border-line bg-bg-panel rounded-md p-8"
      >
        <div className="flex items-center gap-2 mb-1">
          <span className="w-2 h-2 rounded-full bg-long" />
          <span className="font-mono text-xs tracking-widest text-ink-muted uppercase">
            VolArb Desk
          </span>
        </div>
        <h1 className="font-mono text-xl text-ink mb-6">Sign in to the terminal</h1>

        <label className="block text-xs text-ink-muted mb-1 font-mono uppercase tracking-wide">
          Username
        </label>
        <input
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          className="w-full mb-4 bg-bg-raised border border-line rounded px-3 py-2 font-mono text-sm text-ink focus:border-info outline-none"
        />

        <label className="block text-xs text-ink-muted mb-1 font-mono uppercase tracking-wide">
          Password
        </label>
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          className="w-full mb-6 bg-bg-raised border border-line rounded px-3 py-2 font-mono text-sm text-ink focus:border-info outline-none"
        />

        {error && (
          <div className="mb-4 text-short text-xs font-mono border border-short/30 bg-short/10 rounded px-3 py-2">
            {error}
          </div>
        )}

        <button
          type="submit"
          disabled={busy}
          className="w-full bg-signal text-bg-deep font-semibold text-sm rounded py-2 hover:brightness-110 transition disabled:opacity-50"
        >
          {busy ? "Authenticating…" : "Sign in"}
        </button>

        <p className="mt-5 text-[11px] text-ink-faint font-mono leading-relaxed">
          Demo credentials come from your backend .env (DEMO_USERNAME /
          DEMO_PASSWORD_HASH). Pricing tools below don't require sign-in —
          only the backtest engine is gated.
        </p>
      </form>
    </div>
  );
}
