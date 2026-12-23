import { GraphExplorer } from "@/components/GraphExplorer";

export default function ExplorePage() {
  const apiBase = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Evidence Graph Explorer</h1>
        <p className="mt-1 text-sm text-slate-400">
          Interactive Neo4j/Cytoscape view of incidents, legal provisions, enforcing authorities, models,
          OWASP/MITRE taxonomy nodes, IPFS source documents, and on-chain epoch anchors.
        </p>
      </div>
      <GraphExplorer apiBase={apiBase} />
    </div>
  );
}
