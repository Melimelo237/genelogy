# migration/etl_rels.py
import os
import time
import psycopg2
from neo4j import GraphDatabase
from dotenv import load_dotenv
from typing import Dict, Any, List, Tuple, Optional
from etl_nodes import (
    PG_CONFIG, FIELDS, SOURCE_TABLE, fetch_postgres_rows,
    sanitize_full_row, build_full_uid, build_partial_uid
)

load_dotenv()

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "neo4j")
BATCH_SIZE = int(os.getenv("BATCH_SIZE", "1000"))

def write_relationships(driver, rels: List[Dict[str, str]]):
    """
    rels: [{child_uid, parent_uid, rel_type}]
    """
    cypher = """
    UNWIND $rels AS r
    MATCH (c:Person {uid: r.child_uid})
    MATCH (p:Person {uid: r.parent_uid})
    MERGE (c)-[rel:CHILD_OF]->(p)
    """
    with driver.session() as session:
        session.run(cypher, rels=rels)

if __name__ == "__main__":
    t0 = time.time()
    rows = fetch_postgres_rows()
    rels: List[Dict[str, str]] = []

    for r in rows:
        child = sanitize_full_row(r)
        child_uid = build_full_uid(child)

        # Père
        if child.get("noms_pere"):
            father_uid = build_partial_uid(
                name=child.get("noms_pere"),
                sexe="1",
                birth_exact=child.get("date_pere"),
                birth_approx=child.get("ne_vers"),
                place=child.get("lieu_naiss_pere"),
            )
            rels.append({"child_uid": child_uid, "parent_uid": father_uid, "rel_type": "CHILD_OF"})

        # Mère
        if child.get("noms_mere"):
            mother_uid = build_partial_uid(
                name=child.get("noms_mere"),
                sexe="2",
                birth_exact=child.get("date_mere"),
                birth_approx=child.get("ne_vers_mere"),
                place=child.get("lieu_naiss_mere"),
            )
            rels.append({"child_uid": child_uid, "parent_uid": mother_uid, "rel_type": "CHILD_OF"})

    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

    def chunked(lst, n):
        for i in range(0, len(lst), n):
            yield lst[i:i+n]

    total_written = 0
    for chunk in chunked(rels, BATCH_SIZE):
        write_relationships(driver, chunk)
        total_written += len(chunk)
        print(f"Batch +{len(chunk)} relations (total {total_written})")

    driver.close()
    print(f"Terminé en {time.time()-t0:.2f}s | Relations créées : {total_written}")