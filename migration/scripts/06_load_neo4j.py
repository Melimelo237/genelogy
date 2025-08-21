from dotenv import load_dotenv
import os
import pandas as pd
from neo4j import GraphDatabase

# Charger .env
load_dotenv()

NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USER = os.getenv("NEO4J_USER")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

nodes = pd.read_csv("migration/output/nodes.csv")
rels = pd.read_csv("migration/output/rels.csv")

def create_nodes(tx, batch):
    tx.run("""
    UNWIND $batch AS row
    MERGE (p:Person {canonical_id: row.`id:ID(Person)`})
    SET p.full_name = row.full_name,
        p.full_name_norm = row.full_name_norm,
        p.dob = row.dob,
        p.sex = row.sex,
        p.source_ids = row.source_ids,
        p.acte_nums = row.acte_nums
    """, batch=batch)

def create_rels(tx, batch):
    tx.run("""
    UNWIND $batch AS row
    MATCH (a:Person {canonical_id: row.`:START_ID(Person)`})
    MATCH (b:Person {canonical_id: row.`:END_ID(Person)`})
    MERGE (a)-[r:PARENT_OF]->(b)
    """, batch=batch)

BATCH_SIZE = 500

with driver.session() as session:
    for i in range(0, len(nodes), BATCH_SIZE):
        session.write_transaction(create_nodes, nodes.iloc[i:i+BATCH_SIZE].to_dict('records'))
    for i in range(0, len(rels), BATCH_SIZE):
        session.write_transaction(create_rels, rels.iloc[i:i+BATCH_SIZE].to_dict('records'))

print("✅ Import dans Neo4j terminé.")