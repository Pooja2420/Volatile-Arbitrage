import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine,
} from "recharts";

export default function EquityChart({ points }) {
  if (!points || points.length === 0) {
    return (
      <div className="h-72 flex items-center justify-center text-ink-faint font-mono text-sm">
        No equity curve yet — run a backtest.
      </div>
    );
  }

  const isPositive = points[points.length - 1].equity >= 0;

  return (
    <ResponsiveContainer width="100%" height={280}>
      <AreaChart data={points} margin={{ top: 10, right: 16, left: 0, bottom: 0 }}>
        <defs>
          <linearGradient id="equityFill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={isPositive ? "#33D17A" : "#FF5C5C"} stopOpacity={0.35} />
            <stop offset="100%" stopColor={isPositive ? "#33D17A" : "#FF5C5C"} stopOpacity={0} />
          </linearGradient>
        </defs>
        <CartesianGrid stroke="#1B2029" vertical={false} />
        <XAxis
          dataKey="date"
          tick={{ fill: "#7C8797", fontSize: 11, fontFamily: "JetBrains Mono" }}
          tickLine={false}
          axisLine={{ stroke: "#262C36" }}
          minTickGap={40}
        />
        <YAxis
          tick={{ fill: "#7C8797", fontSize: 11, fontFamily: "JetBrains Mono" }}
          tickLine={false}
          axisLine={{ stroke: "#262C36" }}
          width={70}
        />
        <ReferenceLine y={0} stroke="#4A5261" strokeDasharray="3 3" />
        <Tooltip
          contentStyle={{
            background: "#171C24",
            border: "1px solid #262C36",
            borderRadius: 6,
            fontFamily: "JetBrains Mono",
            fontSize: 12,
          }}
          labelStyle={{ color: "#7C8797" }}
          formatter={(value) => [`$${Number(value).toFixed(2)}`, "Equity"]}
        />
        <Area
          type="monotone"
          dataKey="equity"
          stroke={isPositive ? "#33D17A" : "#FF5C5C"}
          strokeWidth={1.5}
          fill="url(#equityFill)"
        />
      </AreaChart>
    </ResponsiveContainer>
  );
}
