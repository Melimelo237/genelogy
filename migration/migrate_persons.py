import os
import pandas as pd
from py2neo import Graph
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()

# Connexions
engine = create_engine(
    f"postgresql+psycopg2://{os.getenv('PG_USER')}:{os.getenv('PG_PASSWORD')}@{os.getenv('PG_HOST')}:{os.getenv('PG_PORT')}/{os.getenv('PG_DATABASE')}"
)

graph = Graph(os.getenv("NEO4J_URI"), auth=(os.getenv("NEO4J_USER"), os.getenv("NEO4J_PASSWORD")))

def get_last_migrated_id():
    result = graph.run("MATCH (p:Person) RETURN max(p.id) AS max_id").data()
    max_id = result[0]["max_id"]
    return int(max_id) if max_id is not None else 0

def migrate_persons():
    last_id = get_last_migrated_id()
    print(f"📍 Dernier ID dans Neo4j : {last_id}")

    # Requête avec filtre sur ID
    query = f"""
    SELECT id, noms_enfant, prenoms_enfant, sexe, date_naiss, lieu_naiss,
           noms_pere, date_pere, ne_vers,
           noms_mere, date_mere, ne_vers_mere, num_acte
    FROM naissance_propre
    WHERE id > {last_id}
    ORDER BY id ASC
    """
    df = pd.read_sql(query, engine)
    print(f"✅ {len(df)} nouvelles personnes à migrer.")

    if df.empty:
        print("ℹ️ Aucune nouvelle donnée. Fin.")
        return

    df.fillna("", inplace=True)
    persons = df.to_dict("records")

    query_neo4j = """
    UNWIND $persons AS person
    MERGE (p:Person {id: person.id})
    SET p.noms = person.noms_enfant,
        p.prenoms = person.prenoms_enfant,
        p.sexe = person.sexe,
        p.date_naiss = person.date_naiss,
        p.lieu_naiss = person.lieu_naiss,
        p.num_acte = person.num_acte,
        p.noms_pere = person.noms_pere,
        p.date_pere = person.date_pere,
        p.ne_vers = person.ne_vers,
        p.noms_mere = person.noms_mere,
        p.date_mere = person.date_mere,
        p.ne_vers_mere = person.ne_vers_mere
    """
    print("⏳ Migration vers Neo4j...")
    graph.run(query_neo4j, persons=persons)
    print("✅ Migration terminée.")

if __name__ == "__main__":
    migrate_persons()