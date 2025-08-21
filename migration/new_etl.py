import os
import time
import hashlib
from typing import Optional, Dict, Any, Tuple, List

import pandas as pd
from sqlalchemy import create_engine
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

# -----------------------------
#   CONFIG
# -----------------------------
PG_USER = os.getenv("PG_USER")
PG_PASSWORD = os.getenv("PG_PASSWORD")
PG_HOST = os.getenv("PG_HOST", "mass")
PG_PORT = os.getenv("PG_PORT", "5437")
PG_DATABASE = os.getenv("PG_DATABASE")

NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USER = os.getenv("NEO4J_USER")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

SOURCE_TABLE = "backup"

CRITICAL_FIELDS = [
    "noms_complet", "noms_enfant", "prenoms_enfant", "date_naiss", "sexe", "ne_vers_enf",
    "lieu_naiss", "noms_pere", "date_pere", "ne_vers", "lieu_naiss_pere",
    "noms_mere", "date_mere", "ne_vers_mere", "lieu_naiss_mere",
    "id", "num_acte", "NIPU"
]

# -----------------------------
#   OUTILS DE NORMALISATION
# -----------------------------
def norm_text(x: Optional[str]) -> str:
    if pd.isna(x) or x is None:
        return ""
    return str(x).strip().upper()

def as_date_str(x) -> Optional[str]:
    if pd.isna(x):
        return None
    try:
        # Convertit en objet datetime, puis retourne seulement la date au format ISO
        return pd.to_datetime(x).date().isoformat()
    except Exception:
        # Si la conversion échoue, tente de prendre les 10 premiers caractères (la date)
        if isinstance(x, str) and len(x) >= 10:
            return x[:10]
        return None

def clean_scalar_value(value):
    if isinstance(value, list):
        return str(value[0]).strip() if value else None
    return str(value).strip() if pd.notna(value) else None

def make_ext_id(row: pd.Series) -> str:
    parts = []
    for f in CRITICAL_FIELDS:
        v = row.get(f, None)
        if "date" in f or "ne_vers" in f:
            parts.append(as_date_str(v) or "")
        else:
            parts.append(norm_text(v))
    key = "||".join(parts)
    return hashlib.md5(key.encode("utf-8")).hexdigest()

def build_uid(row: pd.Series) -> str:
    num_acte = row.get("num_acte")
    if pd.isna(num_acte) or str(num_acte).strip() == "":
        return row["ext_id"]
    return str(num_acte).strip()

# -----------------------------
#   CHARGEMENT ET NETTOYAGE DES DONNÉES
# -----------------------------
start = time.time()
engine = create_engine(f"postgresql://{PG_USER}:{PG_PASSWORD}@{PG_HOST}:{PG_PORT}/{PG_DATABASE}")
print(f"Connexion à la base de données...")

query = f"""
SELECT
  noms_complet, noms_enfant, prenoms_enfant, date_naiss, sexe, ne_vers_enf, lieu_naiss,
  noms_pere, date_pere, ne_vers, lieu_naiss_pere,
  noms_mere, date_mere, ne_vers_mere, lieu_naiss_mere,
  id, num_acte, "NIPU"
FROM {SOURCE_TABLE}
"""
df = pd.read_sql(query, engine)
print(f"Extraction PostgreSQL: {len(df)} lignes en {time.time()-start:.2f}s")


df["date_naiss"] = df["date_naiss"].apply(lambda x: pd.to_datetime(x).date().isoformat() if pd.notna(x) else None)
df["date_pere"] = df["date_pere"].apply(lambda x: pd.to_datetime(x).date().isoformat() if pd.notna(x) else None)
df["date_mere"] = df["date_mere"].apply(lambda x: pd.to_datetime(x).date().isoformat() if pd.notna(x) else None)
df["sexe"] = df["sexe"].apply(clean_scalar_value)
df["noms_complet_norm"] = df["noms_complet"].apply(norm_text)
df["lieu_naiss_norm"] = df["lieu_naiss"].apply(norm_text)
df["sexe_norm"] = df["sexe"].astype(str).str.strip()
df["date_naiss_str"] = df["date_naiss"].apply(as_date_str)
df["ne_vers_enf_str"] = df["ne_vers_enf"].apply(as_date_str)

for f in CRITICAL_FIELDS:
    if f not in df.columns:
        df[f] = None
df["ext_id"] = df.apply(make_ext_id, axis=1)
df["uid"] = df.apply(build_uid, axis=1)

# Préparation des nœuds pour la migration
nodes = df.to_dict('records')

print(f"Préparation des nœuds terminée. Nombre de nœuds à migrer: {len(nodes)}")

# -----------------------------
#   ENVOI NEO4J
# -----------------------------
driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

def write_nodes(tx, rows):
    query = """
    UNWIND $rows AS row
    MERGE (p:Person {uid: row.uid})
    ON CREATE SET
        p.ext_id = row.ext_id,
        p.noms_complet = row.noms_complet,
        p.noms_enfant = row.noms_enfant,
        p.prenoms_enfant = row.prenoms_enfant,
        p.date_naiss = date(row.date_naiss),
        p.sexe = toString(row.sexe),
        p.ne_vers_enf = row.ne_vers_enf,
        p.lieu_naiss = row.lieu_naiss,
        p.noms_pere = row.noms_pere,
        p.date_pere = row.date_pere,
        p.ne_vers = row.ne_vers,
        p.lieu_naiss_pere = row.lieu_naiss_pere,
        p.noms_mere = row.noms_mere,
        p.date_mere = row.date_mere,
        p.ne_vers_mere = row.ne_vers_mere,
        p.lieu_naiss_mere = row.lieu_naiss_mere,
        p.id = row.id,
        p.num_acte = row.num_acte,
        p.NIPU = row.NIPU
    ON MATCH SET
        p.ext_id = row.ext_id,
        p.noms_complet = row.noms_complet,
        p.noms_enfant = row.noms_enfant,
        p.prenoms_enfant = row.prenoms_enfant,
        p.date_naiss = date(row.date_naiss),
        p.sexe = toString(row.sexe),
        p.ne_vers_enf = row.ne_vers_enf,
        p.lieu_naiss = row.lieu_naiss,
        p.noms_pere = row.noms_pere,
        p.date_pere = row.date_pere,
        p.ne_vers = row.ne_vers,
        p.lieu_naiss_pere = row.lieu_naiss_pere,
        p.noms_mere = row.noms_mere,
        p.date_mere = row.date_mere,
        p.ne_vers_mere = row.ne_vers_mere,
        p.lieu_naiss_mere = row.lieu_naiss_mere,
        p.id = row.id,
        p.num_acte = row.num_acte,
        p.NIPU = row.NIPU
    """
    tx.run(query, rows=rows)

def create_relationships(tx):
    print("Création des relations PERE_DE...")
    # Requête pour créer les relations de père
    query_pere = """
    MATCH (enfant:Person)
    WHERE enfant.noms_pere IS NOT NULL
    MATCH (pere:Person {noms_complet: enfant.noms_pere})
    WHERE pere.date_naiss = date(enfant.date_pere)
      AND pere.lieu_naiss = enfant.lieu_naiss_pere
    MERGE (pere)-[:PERE_DE]->(enfant)
    """
    tx.run(query_pere)

    print("Création des relations MERE_DE...")
    # Requête pour créer les relations de mère
    query_mere = """
    MATCH (enfant:Person)
    WHERE enfant.noms_mere IS NOT NULL
    MATCH (mere:Person {noms_complet: enfant.noms_mere})
    WHERE mere.date_naiss = date(enfant.date_mere)
      AND mere.lieu_naiss = enfant.lieu_naiss_mere
    MERGE (mere)-[:MERE_DE]->(enfant)
    """
    tx.run(query_mere)
    
    print("Création des relations FILS_DE/FILLE_DE...")
    query_child = """
    MATCH (parent:Person)-[:PERE_DE|MERE_DE]->(enfant:Person)
    WHERE parent.sexe = '1'
    MERGE (enfant)-[:FILS_DE]->(parent)
    """
    tx.run(query_child)
    
    query_daughter = """
    MATCH (parent:Person)-[:PERE_DE|MERE_DE]->(enfant:Person)
    WHERE parent.sexe = '2'
    MERGE (enfant)-[:FILLE_DE]->(parent)
    """
    tx.run(query_daughter)
    

def chunked(iterable, size):
    it = list(iterable)
    for i in range(0, len(it), size):
        yield it[i:i+size]

with driver.session() as session:
    print("Début de l'écriture des nœuds dans Neo4j...")
    for part in chunked(nodes, 1000):
        session.execute_write(write_nodes, part)

    print("Début de la création des relations dans Neo4j...")
    session.execute_write(create_relationships)

driver.close()
print(f"Migration terminée. Noeuds écrits: {len(nodes)}")