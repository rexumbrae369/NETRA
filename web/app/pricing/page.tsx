const TIERS = [
  {
    name: "Open",
    price: "$0",
    quota: "1,000 req / mo",
    verifications: "250 verifications",
    features: ["Public incident explorer", "CIDv1 recomputation", "Open CC-BY-4.0 seed dataset"],
    highlight: false,
  },
  {
    name: "Pro",
    price: "$49",
    quota: "50,000 req / mo",
    verifications: "10,000 verifications",
    features: ["FastRP + KNN similarity API", "FastMCP autonomous-agent server", "Webhook alerts"],
    highlight: true,
  },
  {
    name: "Team",
    price: "$199",
    quota: "250,000 req / mo",
    verifications: "75,000 verifications",
    features: ["Shared evidence workspace", "Arweave permanent pinning", "Priority support"],
    highlight: false,
  },
  {
    name: "Enterprise",
    price: "$999",
    quota: "2.5M req / mo",
    verifications: "1M verifications",
    features: ["Dedicated Neo4j GDS cluster", "Custom EpochAnchor contract", "Audit exports & SLA"],
    highlight: false,
  },
];

export default function PricingPage() {
  return (
    <div className="space-y-8">
      <div className="text-center">
        <h1 className="text-3xl font-bold text-white">Usage-Based Pricing</h1>
        <p className="mt-2 text-sm text-slate-400">
          Metered via Stripe Meters. Cryptographic verification stays open and reproducible for everyone.
        </p>
      </div>
      <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-4">
        {TIERS.map((tier) => (
          <div
            key={tier.name}
            className={`flex flex-col rounded-2xl border p-6 ${
              tier.highlight
                ? "border-emerald-500/60 bg-emerald-950/20"
                : "border-slate-800 bg-panel"
            }`}
          >
            <div className="text-sm font-semibold text-white">{tier.name}</div>
            <div className="mt-3 flex items-baseline gap-1">
              <span className="text-3xl font-bold text-white">{tier.price}</span>
              <span className="text-xs text-slate-400">/month</span>
            </div>
            <div className="mt-2 font-mono text-xs text-emerald-300">{tier.quota}</div>
            <div className="font-mono text-[11px] text-slate-400">{tier.verifications} included</div>
            <ul className="mt-5 flex-1 space-y-2 text-xs text-slate-300">
              {tier.features.map((f) => (
                <li key={f}>✓ {f}</li>
              ))}
            </ul>
            <a
              href="mailto:hello@netra.observer"
              className={`mt-6 rounded-lg py-2 text-center text-xs font-semibold transition ${
                tier.highlight
                  ? "bg-emerald-500 text-slate-950 hover:bg-emerald-400"
                  : "border border-slate-700 text-slate-200 hover:border-slate-500"
              }`}
            >
              Get API Key
            </a>
          </div>
        ))}
      </div>
    </div>
  );
}
