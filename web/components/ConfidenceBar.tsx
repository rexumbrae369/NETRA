import React from "react";

export function ConfidenceBar({ value, label = "Decayed Path Confidence" }: { value: number; label?: string }) {
  const pct = Math.max(0, Math.min(100, Math.round(value * 1000) / 10));
  const color =
    pct >= 70 ? "from-emerald-500 to-teal-400" : pct >= 40 ? "from-amber-500 to-yellow-400" : "from-red-500 to-rose-400";

  return (
    <div className="w-full space-y-1.5">
      <div className="flex items-center justify-between text-xs text-slate-300">
        <span>{label}</span>
        <span className="font-mono font-semibold text-white">{pct.toFixed(1)}%</span>
      </div>
      <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-800">
        <div
          className={`h-full rounded-full bg-gradient-to-r ${color} transition-all duration-500`}
          style={{ width: `${pct}%` }}
        />
      </div>
      <p className="font-mono text-[10px] text-slate-500">
        C_path = C_claim × ∏ C_edge × 0.85^(path_len - 1)
      </p>
    </div>
  );
}
