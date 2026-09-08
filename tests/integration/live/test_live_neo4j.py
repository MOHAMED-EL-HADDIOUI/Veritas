import pytest
from neo4j import GraphDatabase

from tests.integration.live.hosts import NEO4J, reachable

pytestmark = pytest.mark.skipif(not reachable("localhost", 7687), reason="no live neo4j")
def db():
    return GraphDatabase.driver(NEO4J, auth=("neo4j", "veritas123"))
def test_evidence_graph_live():
    d = db()
    with d.session() as s:
        s.run("MATCH (n:LiveT) DETACH DELETE n")
        s.run("CREATE (:LiveT:Source {id:'s1', title:'Annual'})-[:SUPPORTS]->(:LiveT:Claim {id:'c1'})")
        s.run("MATCH (a:LiveT:Source {id:'s1'}) CREATE (a)-[:DERIVED_FROM]->(:LiveT:Source {id:'s0'})")
        s.run("CREATE (:LiveT:Source {id:'s2'})-[:CONTRADICTS]->(:LiveT:Claim {id:'c1'})")
        n = s.run("MATCH (x:LiveT:Source)-[r:SUPPORTS]->(c:LiveT:Claim {id:'c1'}) RETURN count(*) AS n").single()["n"]
        assert n == 1
        lin = s.run("MATCH p=(a:LiveT:Source)-[:DERIVED_FROM]->(b:LiveT:Source) RETURN count(p) AS n").single()["n"]
        assert lin == 1
        con = s.run("MATCH (x:LiveT:Source)-[:CONTRADICTS]->(c:LiveT:Claim {id:'c1'}) RETURN x.id AS id").single()["id"]
        assert con == "s2"
        s.run("MATCH (n:LiveT) DETACH DELETE n")
        assert s.run("MATCH (n:LiveT) RETURN count(*) AS n").single()["n"] == 0
    d.close()
