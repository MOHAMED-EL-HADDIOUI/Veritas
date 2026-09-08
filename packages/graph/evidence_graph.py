from __future__ import annotations

import networkx as nx

G = nx.MultiDiGraph()
REL = ["SOURCE_OF","CONTAINS","MENTIONS","SUPPORTS","CONTRADICTS","DERIVED_FROM","CITES","AUTHORED_BY","PUBLISHED_BY","RELATED_TO","DEPENDS_ON","VALIDATED_BY","REFUTES","CORROBORATES"]
def add_node(nid, kind, **attrs): G.add_node(nid, kind=kind, **attrs)
def add_edge(a, b, rel):
    assert rel in REL; G.add_edge(a, b, rel=rel)
def supports(claim_id): return [n for n in G.predecessors(claim_id) if any(d.get("rel") in ("SUPPORTS","CORROBORATES") for d in G.get_edge_data(n, claim_id).values())] if claim_id in G else []
def contradicts(claim_id): return [n for n in G.predecessors(claim_id) if any(d.get("rel") in ("CONTRADICTS","REFUTES") for d in G.get_edge_data(n, claim_id).values())] if claim_id in G else []
CYPHER = {
 "find_supports": "MATCH (s:Source)-[:SUPPORTS]->(c:Claim {id:$cid}) RETURN s",
 "find_contradictions": "MATCH (s:Source)-[:CONTRADICTS]->(c:Claim {id:$cid}) RETURN s",
 "find_independent": "MATCH (s1:Source)-[:SUPPORTS]->(c:Claim)<-[:SUPPORTS]-(s2:Source) WHERE NOT (s1)-[:DERIVED_FROM]->(s2) RETURN s1,s2",
 "find_lineage": "MATCH p=(s:Source)-[:DERIVED_FROM*]->(root:Source) RETURN p",
 "find_strongest": "MATCH (e:Evidence)-[:SUPPORTS]->(c:Claim {id:$cid}) RETURN e ORDER BY e.weight DESC LIMIT 5",
 "find_claims_of_source": "MATCH (s:Source {id:$sid})-[:SUPPORTS|CONTRADICTS]->(c:Claim) RETURN c",
 "find_suspicious": "MATCH (s:Source) WHERE s.conflict_rate > 0.5 RETURN s",
}
