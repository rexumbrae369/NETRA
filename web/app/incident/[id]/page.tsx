import Link from "next/link";
import { ConfidenceBar } from "@/components/ConfidenceBar";
import { ProvenanceBadge } from "@/components/ProvenanceBadge";

interface Incident {
  id: string;
  title: string;
  date: string;
  jurisdiction: string;
  status: string;
  severity: string;
  confidence: number;
  summary: string;
  taxonomy_refs: string[];
  legal_provisions: { id: string; statute: string; section: string; label: string }[];
  authorities: { id: string; name: string }[];
  measures: { id: string; name: string }[];
  source_documents: { id: string; cid: string; sha256: string; url: string; title: string }[];
  model?: { id: string; name: string; provider: string };
}

interface ChainResult {
  status: string;
  confidence: number;
  path: string[];
  cids: string[];
  merkle_proof?: { leaf_index: number; path_bits: number; siblings: string[] };
  merkle_root?: string;
  anchor_tx?: string;
  epoch?: number;
  gates?: Record<string, boolean>;
  reason?: string | null;
}

export default async function IncidentPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const apiBase = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

  let incident: Incident | null = null;
  let chain: ChainResult | null = null;
  let fetchError: string | null = null;

  try {
    const [incRes, chainRes] = await Promise.all([
      fetch(`${apiBase}/incidents/${encodeURIComponent(id)}`, { cache: "no-store" }),
      fetch(`${apiBase}/incidents/${encodeURIComponent(id)}/evidence-chain`, { cache: "no-store" }),
    ]);
    if (!incRes.ok) throw new Error(`Incident lookup returned ${incRes.status}`);
    incident = await incRes.json();
    if (chainRes.ok) chain = await chainRes.json();
  } catch (err) {
    fetchError = err instanceof Error ? err.message : "Failed to reach NETRA API";
  }

  if (fetchError || !incident) {
    return (
      <div className="rounded-xl border border-rose-500/30 bg-panel p-8 text-sm text-rose-200">
        <div className="font-semibold">Unable to load incident {id}</div>
        <p className="mt-2 text-rose-300/80">{fetchError}</p>
        <Link href="/explore" className="mt-4 inline-block text-emerald-400 hover:underline">
          ← Back to Graph Explorer
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="font-mono text-xs text-slate-400">
            {incident.id} · {incident.date} · {incident.jurisdiction}
          </div>
          <h1 className="mt-1 text-2xl font-bold text-white">{incident.title}</h1>
        </div>
        <ProvenanceBadge status={chain?.status ?? "UNSUPPORTED"} />
      </div>

      <div className="grid gap-6 lg:grid-cols-[1fr_360px]">
        <div className="space-y-6">
          <section className="rounded-xl border border-slate-800 bg-panel p-6">
            <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400">Summary</h2>
            <p className="mt-3 text-sm leading-relaxed text-slate-200">{incident.summary}</p>
            <div className="mt-4 flex flex-wrap gap-2">
              {incident.taxonomy_refs.map((code) => (
                <span
                  key={code}
                  className="rounded-md border border-teal-500/30 bg-teal-500/10 px-2 py-0.5 font-mono text-xs text-teal-300"
                >
                  {code}
                </span>
              ))}
            </div>
          </section>

          <section className="rounded-xl border border-slate-800 bg-panel p-6">
            <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
              Statutory & Regulatory Hooks
            </h2>
            <ul className="mt-3 space-y-3">
              {incident.legal_provisions.map((law) => (
                <li key={law.id} className="rounded-lg border border-slate-800 bg-slate-900/60 p-3">
                  <div className="font-semibold text-purple-300">
                    {law.statute} — §{law.section}
                  </div>
                  <div className="mt-0.5 text-xs text-slate-400">{law.label}</div>
                </li>
              ))}
            </ul>
          </section>

          <section className="rounded-xl border border-slate-800 bg-panel p-6">
            <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
              Source Documents & CIDs
            </h2>
            <div className="mt-3 space-y-3">
              {incident.source_documents.map((doc) => (
                <div key={doc.id} className="rounded-lg border border-slate-800 bg-slate-900/60 p-3 text-xs">
                  <div className="font-semibold text-white">{doc.title}</div>
                  <div className="mt-1 break-all font-mono text-cyan-300">CID: {doc.cid}</div>
                  <div className="mt-0.5 break-all font-mono text-slate-400">SHA-256: {doc.sha256}</div>
                </div>
              ))}
            </div>
          </section>
        </div>

        <aside className="space-y-6">
          <div className="rounded-xl border border-slate-800 bg-panel p-6 space-y-4">
            <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
              Verification Result
            </h2>
            <ConfidenceBar value={chain?.confidence ?? 0} />
            {chain?.gates && (
              <div className="space-y-2 border-t border-slate-800 pt-4 text-xs">
                {Object.entries(chain.gates).map(([gate, ok]) => (
                  <div key={gate} className="flex items-center justify-between">
                    <span className="font-mono text-slate-300">{gate}</span>
                    <span className={ok ? "font-semibold text-emerald-400" : "font-semibold text-rose-400"}>
                      {ok ? "PASS" : "FAIL"}
                    </span>
                  </div>
                ))}
              </div>
            )}
            {chain?.merkle_root && (
              <div className="border-t border-slate-800 pt-4 text-[11px]">
                <div className="text-slate-400">Epoch {chain.epoch ?? 1} Merkle Root</div>
                <div className="mt-1 break-all font-mono text-emerald-300">{chain.merkle_root}</div>
                <div className="mt-2 text-slate-400">Anchor Tx</div>
                <div className="mt-0.5 break-all font-mono text-slate-300">{chain.anchor_tx}</div>
              </div>
            )}
          </div>

          <div className="rounded-xl border border-slate-800 bg-panel p-6">
            <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
              Enforcing Authorities
            </h2>
            <ul className="mt-3 space-y-1.5 text-sm text-amber-200">
              {incident.authorities.map((a) => (
                <li key={a.id}>• {a.name}</li>
              ))}
            </ul>
          </div>
        </aside>
      </div>
    </div>
  );
}
