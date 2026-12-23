import Link from "next/link";

const GATES = [
  { n: "01", title: "Entity Resolution", desc: "Every cited entity maps to a canonical node in the Neo4j evidence graph." },
  { n: "02", title: "Path Connectivity", desc: "Every asserted relation has an explicit path linking Incident to SourceDocument." },
  { n: "03", title: "IPFS CID Re-hash", desc: "Rust recomputes CIDv1 (raw, sha2-256, base32) from fetched bytes; tampering fails." },
  { n: "04", title: "Merkle + On-Chain Anchor", desc: "Proof leaf hashes up to the 32-byte root anchored in EpochAnchor.sol." },
  { n: "05", title: "Confidence Decay", desc: "C_path = C_claim × ∏ C_edge × 0.85^(path_len - 1), computed in Rust." },
];

export default function HomePage() {
  return (
    <div className="space-y-14">
      <section className="rounded-2xl border border-slate-800 bg-gradient-to-br from-panel via-slate-900 to-obsidian p-10">
        <div className="inline-flex items-center gap-2 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-3 py-1 text-xs font-medium text-emerald-300">
          Five-Gate Falsifiability Oracle · v1.0
        </div>
        <h1 className="mt-5 max-w-3xl text-4xl font-bold tracking-tight text-white sm:text-5xl">
          Verification-first AI-harm accountability for India.
        </h1>
        <p className="mt-4 max-w-2xl text-base leading-relaxed text-slate-300">
          NETRA tracks AI harms, statutory hooks, regulatory advisories, and enforcement gaps.
          No claim is surfaced as <strong className="text-emerald-300">SUPPORTED</strong> unless
          every gate in the Rust verification core passes against content-addressed IPFS bytes,
          Merkle batch proofs, and an on-chain epoch root.
        </p>
        <div className="mt-8 flex flex-wrap gap-3">
          <Link
            href="/explore"
            className="rounded-lg bg-emerald-500 px-5 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-emerald-400"
          >
            Open Graph Explorer →
          </Link>
          <Link
            href="/incident/NETRA-IN-2024-001"
            className="rounded-lg border border-slate-700 bg-slate-900 px-5 py-2.5 text-sm font-medium text-slate-200 transition hover:border-slate-500"
          >
            Inspect Sample Evidence Chain
          </Link>
        </div>
      </section>

      <section className="space-y-5">
        <h2 className="text-xl font-semibold text-white">The Five-Gate Verification Algorithm</h2>
        <div className="grid gap-4 md:grid-cols-5">
          {GATES.map((g) => (
            <div key={g.n} className="rounded-xl border border-slate-800 bg-panel p-5">
              <div className="font-mono text-xs font-bold text-emerald-400">GATE {g.n}</div>
              <div className="mt-2 font-semibold text-white">{g.title}</div>
              <p className="mt-1.5 text-xs leading-relaxed text-slate-400">{g.desc}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="grid gap-4 md:grid-cols-3">
        <div className="rounded-xl border border-slate-800 bg-panel p-6">
          <div className="font-mono text-xs text-cyan-400">LAYER 1 · HOT</div>
          <h3 className="mt-2 text-lg font-semibold text-white">IPFS Content Addressing</h3>
          <p className="mt-2 text-sm text-slate-400">
            Canonical extracts are pinned via Pinata/Kubo. Any single-bit mutation changes the CIDv1 immediately.
          </p>
        </div>
        <div className="rounded-xl border border-slate-800 bg-panel p-6">
          <div className="font-mono text-xs text-purple-400">LAYER 2 · ANCHOR</div>
          <h3 className="mt-2 text-lg font-semibold text-white">Merkle Batch + EpochAnchor.sol</h3>
          <p className="mt-2 text-sm text-slate-400">
            Only a 32-byte Merkle root is written on-chain per epoch. Warm retention on Filecoin; permanent on Arweave.
          </p>
        </div>
        <div className="rounded-xl border border-slate-800 bg-panel p-6">
          <div className="font-mono text-xs text-emerald-400">LAYER 3 · CORE</div>
          <h3 className="mt-2 text-lg font-semibold text-white">Rust Verifier (FFI + WASM)</h3>
          <p className="mt-2 text-sm text-slate-400">
            Single source of truth for CIDv1, Merkle proof verification, constant-time anchor checks, and decay math.
          </p>
        </div>
      </section>
    </div>
  );
}
