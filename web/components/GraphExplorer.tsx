"use client";

import React, { useEffect, useRef, useState } from "react";
import cytoscape from "cytoscape";
import Link from "next/link";

interface GraphNode {
  data: {
    id: string;
    label: string;
    type: string;
    fullTitle?: string;
    severity?: string;
    confidence?: number;
    jurisdiction?: string;
    cid?: string;
  };
}

interface GraphEdge {
  data: {
    id: string;
    source: string;
    target: string;
    label: string;
    confidence?: number;
  };
}

const NODE_COLORS: Record<string, string> = {
  Incident: "#f43f5e",
  SourceDocument: "#06b6d4",
  LegalProvision: "#a855f7",
  Authority: "#f59e0b",
  Model: "#3b82f6",
  TaxonomyNode: "#14b8a6",
  EpochAnchor: "#10b981",
};

export function GraphExplorer({ apiBase }: { apiBase: string }) {
  const containerRef = useRef<HTMLDivElement>(null);
  const [selected, setSelected] = useState<GraphNode["data"] | null>(null);
  const [stats, setStats] = useState({ nodes: 0, edges: 0, backend: "loading" });
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cy: cytoscape.Core | null = null;
    let active = true;

    async function load() {
      try {
        const res = await fetch(`${apiBase}/incidents/graph/subgraph`);
        if (!res.ok) throw new Error(`API returned ${res.status}`);
        const data: { nodes: GraphNode[]; edges: GraphEdge[]; backend: string } = await res.json();
        if (!active || !containerRef.current) return;

        setStats({ nodes: data.nodes.length, edges: data.edges.length, backend: data.backend });

        cy = cytoscape({
          container: containerRef.current,
          elements: [...data.nodes, ...data.edges],
          style: [
            {
              selector: "node",
              style: {
                label: "data(label)",
                "font-size": 9,
                color: "#e2e8f0",
                "text-valign": "bottom",
                "text-margin-y": 4,
                "background-color": (ele: cytoscape.NodeSingular) => NODE_COLORS[ele.data("type")] || "#64748b",
                width: (ele: cytoscape.NodeSingular) => (ele.data("type") === "Incident" ? 28 : ele.data("type") === "EpochAnchor" ? 26 : 18),
                height: (ele: cytoscape.NodeSingular) => (ele.data("type") === "Incident" ? 28 : ele.data("type") === "EpochAnchor" ? 26 : 18),
                "border-width": 1.5,
                "border-color": "#0f172a",
              },
            },
            {
              selector: "edge",
              style: {
                width: 1.5,
                "line-color": "#334155",
                "target-arrow-color": "#475569",
                "target-arrow-shape": "triangle",
                "curve-style": "bezier",
                label: "data(label)",
                "font-size": 7,
                color: "#64748b",
                "text-rotation": "autorotate",
              },
            },
            {
              selector: "node:selected",
              style: {
                "border-width": 3,
                "border-color": "#f8fafc",
              },
            },
          ],
          layout: { name: "cose", animate: false, padding: 30, nodeRepulsion: () => 6000 },
        });

        cy.on("tap", "node", (evt) => {
          setSelected(evt.target.data());
        });
      } catch (err) {
        if (active) setError(err instanceof Error ? err.message : "Failed to load graph");
      }
    }

    load();
    return () => {
      active = false;
      cy?.destroy();
    };
  }, [apiBase]);

  return (
    <div className="grid gap-4 lg:grid-cols-[1fr_320px]">
      <div className="relative overflow-hidden rounded-xl border border-slate-800 bg-panel">
        <div className="flex items-center justify-between border-b border-slate-800 px-4 py-2 text-xs text-slate-400">
          <span>
            Evidence Graph · <strong className="text-slate-200">{stats.nodes}</strong> nodes ·{" "}
            <strong className="text-slate-200">{stats.edges}</strong> edges
          </span>
          <span className="font-mono text-emerald-400">backend: {stats.backend}</span>
        </div>
        {error ? (
          <div className="flex h-[560px] items-center justify-center p-6 text-sm text-rose-300">
            Could not load graph from {apiBase}: {error}. Start the API with{" "}
            <code className="ml-1 rounded bg-slate-800 px-1.5 py-0.5 font-mono">
              uvicorn netra.api.main:app
            </code>
          </div>
        ) : (
          <div ref={containerRef} className="h-[560px] w-full" />
        )}
      </div>

      <aside className="flex flex-col gap-4 rounded-xl border border-slate-800 bg-panel p-4">
        <div>
          <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-400">Legend</h2>
          <div className="mt-2 grid grid-cols-2 gap-2 text-xs">
            {Object.entries(NODE_COLORS).map(([type, color]) => (
              <div key={type} className="flex items-center gap-2 text-slate-300">
                <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: color }} />
                {type}
              </div>
            ))}
          </div>
        </div>

        <div className="border-t border-slate-800 pt-4">
          <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-400">Selected Node</h2>
          {selected ? (
            <div className="mt-2 space-y-2 text-sm">
              <div className="font-mono text-xs text-cyan-400">{selected.type}</div>
              <div className="font-semibold text-white">{selected.fullTitle || selected.label}</div>
              <div className="break-all font-mono text-[11px] text-slate-400">{selected.id}</div>
              {selected.jurisdiction && (
                <div className="text-xs text-slate-300">Jurisdiction: {selected.jurisdiction}</div>
              )}
              {selected.severity && (
                <div className="text-xs text-slate-300">Severity: {selected.severity}</div>
              )}
              {selected.cid && (
                <div className="break-all font-mono text-[11px] text-emerald-300">CID: {selected.cid}</div>
              )}
              {selected.type === "Incident" && (
                <Link
                  href={`/incident/${encodeURIComponent(selected.id)}`}
                  className="mt-3 inline-flex w-full items-center justify-center rounded-lg bg-emerald-500 px-3 py-2 text-xs font-semibold text-slate-950 transition hover:bg-emerald-400"
                >
                  Inspect Evidence Chain →
                </Link>
              )}
            </div>
          ) : (
            <p className="mt-2 text-xs text-slate-500">Click any node in the graph to inspect its metadata and provenance links.</p>
          )}
        </div>
      </aside>
    </div>
  );
}
