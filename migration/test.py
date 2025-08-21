import psycopg2
from neo4j import GraphDatabase

# ---------------------------
# Configuration PostgreSQL
# ---------------------------
PG_CONFIG = {
    "dbname": "bd_national",
    "user": "mass",
    "password": "",
    "host": "localhost",
    "port": "5437"
}

# ---------------------------
# Configuration Neo4j
# ---------------------------
NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "12345678"

# ---------------------------
# Ta requête SQL
# ---------------------------
SQL_QUERY = """
-- [TA REQUÊTE SQL COMPLÈTE] (elle reste inchangée)
-- ... tu peux la garder telle quelle ici
WITH enfant AS (
  SELECT *
  FROM naissance_propre_backup
  WHERE LOWER(noms_enfant) = LOWER('FADIMATOU')
    AND LOWER(prenoms_enfant) = LOWER('YOUSSOUFA')
),
fratrie AS (
  SELECT
    CONCAT_WS(' ', n.noms_enfant, n.prenoms_enfant) AS source_nom,
    n.date_naiss AS source_date,
    CONCAT_WS(' ', e.noms_enfant, e.prenoms_enfant) AS cible_nom,
    e.date_naiss AS cible_date,
    CASE WHEN n.sexe = '1' THEN 'FRERE_DE' ELSE 'SOEUR_DE' END AS relation_type
  FROM naissance_propre_backup n
  JOIN enfant e ON (
    ((LOWER(n.noms_pere) = LOWER(e.noms_pere) AND n.noms_pere IS NOT NULL AND e.noms_pere IS NOT NULL)
     OR
     (LOWER(n.noms_mere) = LOWER(e.noms_mere) AND n.noms_mere IS NOT NULL AND e.noms_mere IS NOT NULL))
    AND NOT (
      LOWER(n.noms_enfant) = LOWER(e.noms_enfant)
      AND LOWER(n.prenoms_enfant) = LOWER(e.prenoms_enfant)
      AND n.date_naiss = e.date_naiss
    )
  )
),
relations_parents AS (
  SELECT
    e.noms_pere AS source_nom,
    COALESCE(e.date_pere, e.ne_vers) AS source_date,
    CONCAT_WS(' ', e.noms_enfant, e.prenoms_enfant) AS cible_nom,
    e.date_naiss AS cible_date,
    'PERE_OF' AS relation_type
  FROM enfant e
  WHERE e.noms_pere IS NOT NULL
  UNION ALL
  SELECT
    e.noms_mere,
    COALESCE(e.date_mere, e.ne_vers_mere),
    CONCAT_WS(' ', e.noms_enfant, e.prenoms_enfant),
    e.date_naiss,
    'MERE_OF'
  FROM enfant e
  WHERE e.noms_mere IS NOT NULL
),
grands_parents AS (
  SELECT
    gp.noms_pere AS source_nom,
    COALESCE(gp.date_pere, gp.ne_vers) AS source_date,
    CONCAT_WS(' ', e.noms_enfant, e.prenoms_enfant) AS cible_nom,
    e.date_naiss AS cible_date,
    'GRAND_PERE_DE' AS relation_type
  FROM enfant e
  JOIN naissance_propre_backup gp
    ON LOWER(CONCAT_WS(' ', gp.noms_enfant, gp.prenoms_enfant)) = LOWER(e.noms_pere)
  UNION ALL
  SELECT
    gp.noms_mere,
    COALESCE(gp.date_mere, gp.ne_vers_mere),
    CONCAT_WS(' ', e.noms_enfant, e.prenoms_enfant),
    e.date_naiss,
    'GRAND_MERE_DE'
  FROM enfant e
  JOIN naissance_propre_backup gp
    ON LOWER(CONCAT_WS(' ', gp.noms_enfant, gp.prenoms_enfant)) = LOWER(e.noms_pere)
  UNION ALL
  SELECT
    gm.noms_pere,
    COALESCE(gm.date_pere, gm.ne_vers),
    CONCAT_WS(' ', e.noms_enfant, e.prenoms_enfant),
    e.date_naiss,
    'GRAND_PERE_DE'
  FROM enfant e
  JOIN naissance_propre_backup gm
    ON LOWER(CONCAT_WS(' ', gm.noms_enfant, gm.prenoms_enfant)) = LOWER(e.noms_mere)
  UNION ALL
  SELECT
    gm.noms_mere,
    COALESCE(gm.date_mere, gm.ne_vers_mere),
    CONCAT_WS(' ', e.noms_enfant, e.prenoms_enfant),
    e.date_naiss,
    'GRAND_MERE_DE'
  FROM enfant e
  JOIN naissance_propre_backup gm
    ON LOWER(CONCAT_WS(' ', gm.noms_enfant, gm.prenoms_enfant)) = LOWER(e.noms_mere)
)
SELECT * FROM fratrie
UNION ALL
SELECT * FROM relations_parents
UNION ALL
SELECT * FROM grands_parents;
"""

# ---------------------------
# Connexion PostgreSQL
# ---------------------------
def fetch_relations():
    conn = psycopg2.connect(**PG_CONFIG)
    cur = conn.cursor()
    cur.execute(SQL_QUERY)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

# ---------------------------
# Connexion Neo4j
# ---------------------------
def send_to_neo4j(relations):
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

    with driver.session() as session:
        for source_nom, source_date, cible_nom, cible_date, relation_type in relations:
            # Construction du Cypher avec type d’arête dynamique
            cypher = f"""
            MERGE (src:Person {{nom: $source_nom, date_naiss: $source_date}})
            MERGE (dst:Person {{nom: $cible_nom, date_naiss: $cible_date}})
            MERGE (src)-[r:{relation_type}]->(dst)
            """
            session.run(cypher, {
                "source_nom": source_nom,
                "source_date": source_date,
                "cible_nom": cible_nom,
                "cible_date": cible_date
            })

    driver.close()

# ---------------------------
# 🚀 Exécution
# ---------------------------
if __name__ == "__main__":
    relations = fetch_relations()
    print(f"{len(relations)} relations trouvées.")
    send_to_neo4j(relations)
    print("Importation dans Neo4j terminée.")