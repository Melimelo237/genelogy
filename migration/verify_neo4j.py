# migration/verify_graph.py
import os
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "neo4j")

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

with driver.session() as session:
    full_count = session.run("MATCH (n:Full) RETURN count(n) AS c").single()["c"]
    partial_count = session.run("MATCH (n:Partial) RETURN count(n) AS c").single()["c"]
    rel_count = session.run("MATCH ()-[r:CHILD_OF]->() RETURN count(r) AS c").single()["c"]

    print(f"Nœuds complets : {full_count}")
    print(f"Nœuds partiels : {partial_count}")
    print(f"Relations CHILD_OF : {rel_count}")

    print("\nExemple d’enfant avec ses parents :")
    query = """
    MATCH (c:Full)-[:CHILD_OF]->(p:Person)
    RETURN c.noms_complet AS enfant, collect(p.noms_complet) AS parents
    LIMIT 5
    """
    for record in session.run(query):
        print(f"Enfant: {record['enfant']} | Parents: {record['parents']}")

driver.close()