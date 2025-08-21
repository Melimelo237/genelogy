import os
import psycopg2
import pandas as pd
from py2neo import Graph
from dotenv import load_dotenv
from sqlalchemy import create_engine

# Charger les variables d'environnement
load_dotenv()

# Connexion PostgreSQL via SQLAlchemy
pg_user = os.getenv("PG_USER")
pg_password = os.getenv("PG_PASSWORD")
pg_host = os.getenv("PG_HOST")
pg_port = os.getenv("PG_PORT")
pg_database = os.getenv("PG_DATABASE")

engine = create_engine(f"postgresql+psycopg2://{pg_user}:{pg_password}@{pg_host}:{pg_port}/{pg_database}")

# Connexion Neo4j
NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USER = os.getenv("NEO4J_USER")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

graph = Graph(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

def clear_neo4j_data(graph):
    print("🗑️ Vidage de Neo4j...")
    graph.run("MATCH (n) DETACH DELETE n")
    print("✅ Neo4j vidé.")

def migrate_persons_only():
    # Charger données
    query = """
        SELECT id, noms_enfant, prenoms_enfant, sexe, date_naiss, lieu_naiss,
               noms_pere, date_pere, ne_vers, noms_mere, date_mere, ne_vers_mere, num_acte
        FROM naissance_propre;
    """
    df = pd.read_sql(query, engine)
    print(f"✅ Données extraites : {len(df)} lignes.")

    # Nettoyage
    df = df.dropna(subset=["noms_enfant"])
    df = df.fillna("")
    df = df.apply(lambda col: col.map(lambda x: x.strip() if isinstance(x, str) else x))

    clear_neo4j_data(graph)

    tx = graph.begin()

    for idx, row in df.iterrows():
        # Créer enfant
        tx.run("""
            MERGE (p:Person {id: $id})
            SET p.noms = $noms,
                p.prenoms = $prenoms,
                p.sexe = $sexe,
                p.date_naiss = $date_naiss,
                p.lieu_naiss = $lieu_naiss,
                p.num_acte = $num_acte,
                p.type = 'enfant'
        """, id=row["id"], noms=row["noms_enfant"], prenoms=row["prenoms_enfant"],
             sexe=row["sexe"], date_naiss=row["date_naiss"],
             lieu_naiss=row["lieu_naiss"], num_acte=row["num_acte"])

        # Créer père
        if row["noms_pere"]:
            father_id = f"pere-{row['id']}"
            tx.run("""
                MERGE (f:Person {id: $id})
                SET f.noms = $noms,
                    f.date_naiss = $date_naiss,
                    f.ne_vers = $ne_vers,
                    f.type = 'pere'
            """, id=father_id, noms=row["noms_pere"],
                 date_naiss=row["date_pere"], ne_vers=row["ne_vers"])

        # Créer mère
        if row["noms_mere"]:
            mother_id = f"mere-{row['id']}"
            tx.run("""
                MERGE (m:Person {id: $id})
                SET m.noms = $noms,
                    m.date_naiss = $date_naiss,
                    m.ne_vers = $ne_vers,
                    m.type = 'mere'
            """, id=mother_id, noms=row["noms_mere"],
                 date_naiss=row["date_mere"], ne_vers=row["ne_vers_mere"])

        if idx % 1000 == 0 and idx != 0:
            graph.commit(tx)
            print(f"✅ {idx} personnes insérées.")
            tx = graph.begin()

    graph.commit(tx)
    print("✅ Migration sans relations terminée.")

if __name__ == "__main__":
    migrate_persons_only()