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
#   OUTILS
# -----------------------------
def norm_text(x: Optional[str]) -> str:
    if pd.isna(x) or x is None:
        return ""
    return str(x).strip().upper()

def as_date_str(x) -> Optional[str]:
    if pd.isna(x):
        return None
    try:
        return pd.to_datetime(x).date().isoformat()
    except Exception:
        return str(x)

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

def progressive_unique_search(
    pool: pd.DataFrame,
    names: Optional[str],
    birth_exact: Optional[str],
    birth_approx: Optional[str],
    place: Optional[str],
    force_sex: Optional[str] = None
) -> Tuple[Optional[pd.Series], str]:
    
    current_pool = pool.copy()
    if force_sex is not None:
        current_pool = current_pool[current_pool["sexe_norm"] == force_sex]
    
    if not names or norm_text(names) == "":
        return None, "Nom manquant, impossible de rechercher."
    
    candidates = current_pool[current_pool["noms_complet_norm"] == norm_text(names)]
    if len(candidates) == 0:
        return None, f"Aucun individu trouvé avec le nom '{names}'."
    if len(candidates) == 1:
        return candidates.iloc[0], "Unique par nom."
        
    if birth_exact and as_date_str(birth_exact):
        candidates = candidates[candidates["date_naiss_str"] == as_date_str(birth_exact)]
    elif birth_approx and as_date_str(birth_approx):
        candidates = candidates[candidates["ne_vers_enf_str"] == as_date_str(birth_approx)]

    if len(candidates) == 0:
        return None, "Aucun individu trouvé après filtrage par date de naissance."
    if len(candidates) == 1:
        return candidates.iloc[0], "Unique par nom et date de naissance."

    if place and norm_text(place) != "":
        candidates = candidates[candidates["lieu_naiss_norm"] == norm_text(place)]

    if len(candidates) == 1:
        return candidates.iloc[0], "Unique par nom, date et lieu de naissance."
    
    if len(candidates) > 1:
        return None, f"Conflit: {len(candidates)} individus correspondent à ces informations."
    
    return None, "Aucun individu trouvé après tous les filtres."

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

# Nettoyage de la colonne 'sexe'
df["sexe"] = df["sexe"].apply(clean_scalar_value)

# Création des colonnes normalisées pour la recherche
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

# -----------------------------
#   CONSTRUCTION DES RELATIONS
# -----------------------------
nodes: Dict[str, Dict[str, Any]] = {}
rels: List[Dict[str, Any]] = []

def add_node_from_row(row: pd.Series):
    """
    Ajoute un nœud complet au dictionnaire s'il n'existe pas.
    """
    uid = row["uid"]
    if uid not in nodes:
        props = {}
        for k in CRITICAL_FIELDS:
            val = row.get(k, None)
            if isinstance(val, list):
                val = val[0] if val else None
            props[k] = val
        
        props["uid"] = uid
        props["ext_id"] = row["ext_id"]
        nodes[uid] = props

def create_partial_node(uid: str, name: str, birth_date: Optional[str] = None, birth_place: Optional[str] = None):
    """
    Crée un nœud partiel si l'UID n'existe pas encore.
    Cela est utile pour les parents/enfants qui n'ont pas d'enregistrement complet.
    """
    if uid not in nodes:
        nodes[uid] = {
            "uid": uid,
            "noms_complet": name,
            "date_naiss": birth_date,
            "lieu_naiss": birth_place,
            "is_partial": True
        }

start_rels = time.time()
parents_found = 0
children_found = 0
partial_nodes_created = 0

for idx, x in df.iterrows():
    # 1. Ajouter le nœud principal X (qui a un enregistrement complet)
    add_node_from_row(x)
    
    # 2. Relations ascendantes (PÈRE et MÈRE)
    
    # Père
    pere_row, explanation_p = progressive_unique_search(
        pool=df, names=x.get("noms_pere"), birth_exact=x.get("date_pere"), 
        birth_approx=x.get("ne_vers"), place=x.get("lieu_naiss_pere"), force_sex="1"
    )
    if pere_row is not None:
        add_node_from_row(pere_row)
        rels.append({"type": "PERE_DE", "src_uid": pere_row["uid"], "dst_uid": x["uid"]})
        parents_found += 1
    elif x.get("noms_pere"):
        # Le père existe dans les données, mais n'a pas d'enregistrement complet.
        # On crée un nœud partiel.
        father_uid = hashlib.md5(f"PARTIAL_NODE_{norm_text(x['noms_pere'])}".encode()).hexdigest()
        create_partial_node(father_uid, x.get("noms_pere"), x.get("date_pere"), x.get("lieu_naiss_pere"))
        rels.append({"type": "PERE_DE", "src_uid": father_uid, "dst_uid": x["uid"]})
        partial_nodes_created += 1

    # Mère
    mere_row, explanation_m = progressive_unique_search(
        pool=df, names=x.get("noms_mere"), birth_exact=x.get("date_mere"), 
        birth_approx=x.get("ne_vers_mere"), place=x.get("lieu_naiss_mere"), force_sex="2"
    )
    if mere_row is not None:
        add_node_from_row(mere_row)
        rels.append({"type": "MERE_DE", "src_uid": mere_row["uid"], "dst_uid": x["uid"]})
        parents_found += 1
    elif x.get("noms_mere"):
        # La mère existe dans les données, mais n'a pas d'enregistrement complet.
        mother_uid = hashlib.md5(f"PARTIAL_NODE_{norm_text(x['noms_mere'])}".encode()).hexdigest()
        create_partial_node(mother_uid, x.get("noms_mere"), x.get("date_mere"), x.get("lieu_naiss_mere"))
        rels.append({"type": "MERE_DE", "src_uid": mother_uid, "dst_uid": x["uid"]})
        partial_nodes_created += 1

    # 3. Relations descendantes (ENFANTS)
    if str(x.get("sexe")).strip() == "1": # Si l'individu X est un père
        children_of_x = df[
            (df["noms_pere"].apply(norm_text) == norm_text(x["noms_complet"])) &
            (df["date_pere"].apply(as_date_str) == as_date_str(x.get("date_naiss"))) &
            (df["lieu_naiss_pere"].apply(norm_text) == norm_text(x.get("lieu_naiss")))
        ]
        for _, child_row in children_of_x.iterrows():
            add_node_from_row(child_row)
            rels.append({"type": "PERE_DE", "src_uid": x["uid"], "dst_uid": child_row["uid"]})
            children_found += 1
            
    elif str(x.get("sexe")).strip() == "2": # Si l'individu X est une mère
        children_of_x = df[
            (df["noms_mere"].apply(norm_text) == norm_text(x["noms_complet"])) &
            (df["date_mere"].apply(as_date_str) == as_date_str(x.get("date_naiss"))) &
            (df["lieu_naiss_mere"].apply(norm_text) == norm_text(x.get("lieu_naiss")))
        ]
        for _, child_row in children_of_x.iterrows():
            add_node_from_row(child_row)
            rels.append({"type": "MERE_DE", "src_uid": x["uid"], "dst_uid": child_row["uid"]})
            children_found += 1

print(f"Construction terminée en {time.time()-start_rels:.2f}s")
print(f"Résumé: Noeuds préparés: {len(nodes)} | Relations préparées: {len(rels)}")
print(f"Ascendants liés: {parents_found} | Descendants liés: {children_found} | Noeuds partiels créés: {partial_nodes_created}")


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
        p.date_naiss = row.date_naiss,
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

def write_relationships(tx, rows):
    types = {"PERE_DE": [], "MERE_DE": []}
    for r in rows:
        if r["type"] in types:
            types[r["type"]].append(r)

    for rel_type, batch in types.items():
        if not batch:
            continue
        
        query = f"""
        UNWIND $rows AS row
        MATCH (a:Person {{uid: row.src_uid}})
        MATCH (b:Person {{uid: row.dst_uid}})
        MERGE (a)-[:{rel_type}]->(b)
        """
        tx.run(query, rows=batch)

def chunked(iterable, size):
    it = list(iterable)
    for i in range(0, len(it), size):
        yield it[i:i+size]

with driver.session() as session:
    print("Début de l'écriture des nœuds dans Neo4j...")
    node_rows = list(nodes.values())
    for part in chunked(node_rows, 1000):
        session.execute_write(write_nodes, part)

    print("Début de l'écriture des relations dans Neo4j (sans APOC)...")
    if rels:
        session.execute_write(write_relationships, rels)

driver.close()
print(f"Terminé. Noeuds écrits: {len(nodes)} | Relations écrites: {len(rels)}")