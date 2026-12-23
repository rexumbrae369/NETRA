"""Neo4j Graph Data Science (GDS) wrappers: FastRP, KNN, Louvain, PageRank."""

from __future__ import annotations

from typing import Any

from netra.graph.client import GraphClient, get_graph_client

PROJECTION_NAME = "netra_evidence_graph"


def project_graph(client: GraphClient | None = None, name: str = PROJECTION_NAME) -> dict[str, Any]:
    """Ensure an in-memory GDS projection exists for incidents, laws, authorities, and taxonomy."""
    graph = client or get_graph_client()
    graph.run_cypher(
        "CALL gds.graph.drop($name, false) YIELD graphName RETURN graphName",
        {"name": name},
    )
    rows = graph.run_cypher(
        """
        CALL gds.graph.project(
            $name,
            ['Incident', 'LegalProvision', 'Authority', 'TaxonomyNode', 'Model'],
            {
                MAY_VIOLATE: {orientation: 'UNDIRECTED'},
                ENFORCED_BY: {orientation: 'UNDIRECTED'},
                CLASSIFIED_AS: {orientation: 'UNDIRECTED'},
                INVOLVES_MODEL: {orientation: 'UNDIRECTED'}
            }
        )
        YIELD graphName, nodeCount, relationshipCount
        RETURN graphName, nodeCount, relationshipCount
        """,
        {"name": name},
    )
    return rows[0] if rows else {"graphName": name}


def run_fastrp(
    client: GraphClient | None = None,
    name: str = PROJECTION_NAME,
    embedding_dimension: int = 64,
    property_name: str = "fastrp_embedding",
) -> list[dict[str, Any]]:
    """Mutate node FastRP embeddings in the projected GDS graph."""
    graph = client or get_graph_client()
    return graph.run_cypher(
        """
        CALL gds.fastRP.mutate($name, {
            embeddingDimension: $dim,
            mutateProperty: $prop,
            randomSeed: 42
        })
        YIELD nodePropertiesWritten, computeMillis
        RETURN nodePropertiesWritten, computeMillis
        """,
        {"name": name, "dim": embedding_dimension, "prop": property_name},
    )


def run_knn(
    client: GraphClient | None = None,
    name: str = PROJECTION_NAME,
    property_name: str = "fastrp_embedding",
    top_k: int = 3,
) -> list[dict[str, Any]]:
    """Write [:SIMILAR_TO {score}] edges between Incident nodes using GDS KNN."""
    graph = client or get_graph_client()
    return graph.run_cypher(
        """
        CALL gds.knn.write($name, {
            nodeLabels: ['Incident'],
            nodeProperties: [$prop],
            topK: $topK,
            writeRelationshipType: 'SIMILAR_TO',
            writeProperty: 'score'
        })
        YIELD relationshipsWritten, computeMillis
        RETURN relationshipsWritten, computeMillis
        """,
        {"name": name, "prop": property_name, "topK": top_k},
    )


def compute_similarity(client: GraphClient | None = None, top_k: int = 3) -> dict[str, Any]:
    """Full FastRP + KNN pipeline that persists [:SIMILAR_TO {score}] edges."""
    graph = client or get_graph_client()
    proj = project_graph(graph)
    emb = run_fastrp(graph)
    knn = run_knn(graph, top_k=top_k)
    return {"projection": proj, "fastrp": emb, "knn": knn}


def run_louvain(client: GraphClient | None = None, name: str = PROJECTION_NAME) -> list[dict[str, Any]]:
    """Run Louvain community detection across the projected evidence graph."""
    graph = client or get_graph_client()
    return graph.run_cypher(
        """
        CALL gds.louvain.stream($name)
        YIELD nodeId, communityId
        WITH gds.util.asNode(nodeId) AS n, communityId
        WHERE n:Incident
        RETURN n.id AS id, communityId
        ORDER BY communityId, id
        """,
        {"name": name},
    )


def run_pagerank(client: GraphClient | None = None, name: str = PROJECTION_NAME) -> list[dict[str, Any]]:
    """Compute PageRank centrality to highlight pivotal provisions, models, and authorities."""
    graph = client or get_graph_client()
    return graph.run_cypher(
        """
        CALL gds.pageRank.stream($name)
        YIELD nodeId, score
        WITH gds.util.asNode(nodeId) AS n, score
        RETURN coalesce(n.id, n.code) AS id, labels(n) AS labels, score
        ORDER BY score DESC
        LIMIT 25
        """,
        {"name": name},
    )
