// NETRA evidence graph schema (Neo4j 5 + GDS).
//
// Nodes:
//   Incident, SourceDocument, LegalProvision, Authority, Measure, Model, TaxonomyNode, EpochAnchor
// Edges:
//   (:Incident)-[:EVIDENCED_BY {confidence, verified_by}]->(:SourceDocument)
//   (:Incident)-[:MAY_VIOLATE {confidence}]->(:LegalProvision)
//   (:LegalProvision)-[:ENFORCED_BY]->(:Authority)
//   (:Authority)-[:CAN_TAKE]->(:Measure)
//   (:Incident)-[:INVOLVES_MODEL]->(:Model)
//   (:Incident)-[:CLASSIFIED_AS]->(:TaxonomyNode)
//   (:SourceDocument)-[:CITED_IN]->(:Incident)
//   (:EpochAnchor)-[:ANCHORS {confidence}]->(:SourceDocument)
//   (:Incident)-[:SIMILAR_TO {score}]->(:Incident)

CREATE CONSTRAINT incident_id IF NOT EXISTS
FOR (i:Incident) REQUIRE i.id IS UNIQUE;

CREATE CONSTRAINT source_document_id IF NOT EXISTS
FOR (d:SourceDocument) REQUIRE d.id IS UNIQUE;

CREATE CONSTRAINT source_document_cid IF NOT EXISTS
FOR (d:SourceDocument) REQUIRE d.cid IS UNIQUE;

CREATE CONSTRAINT legal_provision_id IF NOT EXISTS
FOR (l:LegalProvision) REQUIRE l.id IS UNIQUE;

CREATE CONSTRAINT authority_id IF NOT EXISTS
FOR (a:Authority) REQUIRE a.id IS UNIQUE;

CREATE CONSTRAINT measure_id IF NOT EXISTS
FOR (m:Measure) REQUIRE m.id IS UNIQUE;

CREATE CONSTRAINT model_id IF NOT EXISTS
FOR (m:Model) REQUIRE m.id IS UNIQUE;

CREATE CONSTRAINT taxonomy_node_code IF NOT EXISTS
FOR (t:TaxonomyNode) REQUIRE t.code IS UNIQUE;

CREATE CONSTRAINT epoch_anchor_epoch IF NOT EXISTS
FOR (e:EpochAnchor) REQUIRE e.epoch IS UNIQUE;

CREATE INDEX incident_date IF NOT EXISTS
FOR (i:Incident) ON (i.date);

CREATE INDEX incident_jurisdiction IF NOT EXISTS
FOR (i:Incident) ON (i.jurisdiction);

CREATE INDEX incident_severity IF NOT EXISTS
FOR (i:Incident) ON (i.severity);

CREATE INDEX incident_status IF NOT EXISTS
FOR (i:Incident) ON (i.status);

CREATE INDEX source_document_sha256 IF NOT EXISTS
FOR (d:SourceDocument) ON (d.sha256);

CREATE INDEX epoch_anchor_root IF NOT EXISTS
FOR (e:EpochAnchor) ON (e.merkle_root);
