from __future__ import annotations

"""Graph sync: Neo4j (bolt) when NEO4J_URI set, else in-memory networkx (packages.graph)."""
from packages.adapters import settings as S


class GraphBackend:
    def __init__(self): self.backend = "neo4j" if S.NEO4J_URI else "memory"
    def upsert_node(self, nid, kind, props: dict | None = None):
        if self.backend == "neo4j":
            from neo4j import GraphDatabase
            d = GraphDatabase.driver(S.NEO4J_URI, auth=(__import__("os").getenv("NEO4J_USER", "neo4j"), __import__("os").getenv("NEO4J_PASS", "veritas123")))
            with d.session() as s:
                s.run("MERGE (n:Node {id:$id}) SET n.kind=$kind, n.props=$props", id=nid, kind=kind, props=props or {})
            d.close(); return
        from packages.graph import evidence_graph as G
        G.add_node(nid, kind, **(props or {}))
    def link(self, a, b, rel):
        if self.backend == "neo4j":
            import os

            from neo4j import GraphDatabase
            d = GraphDatabase.driver(S.NEO4J_URI, auth=(os.getenv("NEO4J_USER", "neo4j"), os.getenv("NEO4J_PASS", "veritas123")))
            with d.session() as s:
                s.run("MATCH (x:Node {id:$a}),(y:Node {id:$b}) MERGE (x)-[r:REL {rel:$rel}]->(y)", a=a, b=b, rel=rel)
            d.close(); return
        from packages.graph import evidence_graph as G
        G.add_edge(a, b, rel)
