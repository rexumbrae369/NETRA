import React from "react";

type Status = "SUPPORTED" | "UNSUPPORTED" | "PROVENANCE_FAIL" | "ANCHOR_FAIL" | string;

const STYLE_MAP: Record<string, { bg: string; border: string; text: string; label: string }> = {
  SUPPORTED: {
    bg: "bg-emerald-500/15",
    border: "border-emerald-400/40",
    text: "text-emerald-300",
    label: "SUPPORTED · 5/5 GATES",
  },
  UNSUPPORTED: {
    bg: "bg-amber-500/15",
    border: "border-amber-400/40",
    text: "text-amber-300",
    label: "UNSUPPORTED",
  },
  PROVENANCE_FAIL: {
    bg: "bg-red-500/15",
    border: "border-red-400/40",
    text: "text-red-300",
    label: "PROVENANCE FAIL",
  },
  ANCHOR_FAIL: {
    bg: "bg-rose-500/15",
    border: "border-rose-400/40",
    text: "text-rose-300",
    label: "ANCHOR FAIL",
  },
};

export function ProvenanceBadge({ status }: { status: Status }) {
  const s = STYLE_MAP[status] ?? STYLE_MAP.UNSUPPORTED;
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-semibold tracking-wide ${s.bg} ${s.border} ${s.text}`}
    >
      <span className="h-1.5 w-1.5 rounded-full bg-current" />
      {s.label}
    </span>
  );
}
