import os
import time
import hashlib
import psycopg2
from neo4j import GraphDatabase
from dotenv import load_dotenv
from typing import Dict, Any, List, Tuple, Optional

load_dotenv()

# =========================
# CONFIG
# =========================
PG_CONFIG = {
    "host": os.getenv("PG_HOST", "localhost"),
    "port": os.getenv("PG_PORT", "5437"),
    "dbname": os.getenv("PG_DATABASE"),
    "user": os.getenv("PG_USER"),
    "password": os.getenv("PG_PASSWORD", ""),
}
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "neo4j")
BATCH_SIZE = int(os.getenv("BATCH_SIZE", "1000"))
SOURCE_TABLE = os.getenv("SOURCE_TABLE", "backup")  # adapte si besoin: "backup"

# 18 champs critiques
FIELDS = [
    "noms_complet", "noms_enfant", "prenoms_enfant", "date_naiss", "sexe", "ne_vers_enf",
    "lieu_naiss", "noms_pere", "date_pere", "ne_vers", "lieu_naiss_pere",
    "noms_mere", "date_mere", "ne_vers_mere", "lieu_naiss_mere",
    "id", "num_acte"
]

# =========================
# UTILS
# =========================
def norm_text(x: Optional[str]) -> str:
    if x is None:
        return ""
    return str(x).strip().upper()

def date_str(x: Any) -> Optional[str]:
    # on laisse tel quel si None
    if x is None:
        return None
    s = str(x).strip()
    return s if s else None

def make_hash_key(parts: List[Optional[str]]) -> str:
    base = "||".join([p or "" for p in parts])
    return hashlib.md5(base.encode("utf-8")).hexdigest()

def build_full_uid(row: Dict[str, Any]) -> str:
    """
    UID non-null pour MERGE des individus 'complets':
    priorité: num_acte > id > NIPU > hash(nom+date+lieu+sexe)
    """
    if row.get("num_acte"):
        return f"ACTE:{str(row['num_acte']).strip()}"
    if row.get("id"):
        return f"ID:{str(row['id']).strip()}"
    if row.get("NIPU"):
        return f"NIPU:{str(row['NIPU']).strip()}"
    # fallback (rare) : hash sur identifiants "humains"
    return "ROWHASH:" + make_hash_key([
        norm_text(row.get("noms_complet")),
        date_str(row.get("date_naiss")) or date_str(row.get("ne_vers_enf")),
        norm_text(row.get("lieu_naiss")),
        str(row.get("sexe") or "").strip(),
    ])

def build_partial_uid(name: Optional[str],
                      sexe: Optional[str],
                      birth_exact: Optional[str],
                      birth_approx: Optional[str],
                      place: Optional[str]) -> str:
    """
    UID non-null pour MERGE des parents partiels:
    hash(nom_normalisé, sexe, (date_naiss ou ne_vers), lieu)
    """
    key = make_hash_key([
        norm_text(name),
        (str(sexe).strip() if sexe else ""),
        date_str(birth_exact) or date_str(birth_approx) or "",
        norm_text(place),
    ])
    return "PARTIAL:" + key

def sanitize_full_row(src: Tuple) -> Dict[str, Any]:
    """
    Transforme une ligne PostgreSQL (tuple) en dict properties pour Neo4j (full node).
    Convertit sexe -> string '1'/'2' si présent.
    Laisse les champs facultatifs à None.
    """
    data = dict(zip(FIELDS, src))
    # normalisations légères
    if data.get("sexe") is not None:
        data["sexe"] = str(data["sexe"]).strip()
    # dates laissent en string si déjà string; pas de parsing strict ici
    for d in ["date_naiss", "ne_vers_enf", "date_pere", "ne_vers", "date_mere", "ne_vers_mere"]:
        data[d] = date_str(data.get(d))
    # lieux/nom laissent tels quels (brutes) — on pourra normaliser côté requêtes/relations
    return data

def make_partial_parent_props(child: Dict[str, Any], is_father: bool) -> Dict[str, Any]:
    """
    Construit un dict des 18 champs pour un parent 'partiel' à partir des infos de l'enfant.
    On renseigne ce qu'on peut (noms_complet, date_naiss, sexe, lieu_naiss, ne_vers...),
    le reste reste None.
    """
    if is_father:
        name = child.get("noms_pere")
        birth_exact = child.get("date_pere")
        birth_approx = child.get("ne_vers")
        place = child.get("lieu_naiss_pere")
        sexe = "1"
    else:
        name = child.get("noms_mere")
        birth_exact = child.get("date_mere")
        birth_approx = child.get("ne_vers_mere")
        place = child.get("lieu_naiss_mere")
        sexe = "2"

    props = {k: None for k in FIELDS}
    # On mappe les infos disponibles du parent vers les champs de l'individu parent
    props["noms_complet"] = name
    props["date_naiss"] = date_str(birth_exact)
    props["sexe"] = sexe
    props["ne_vers_enf"] = None  # ne_vers_enf = approx de l'enfant (pas du parent)
    props["lieu_naiss"] = place
    # on garde aussi les champs 'ne_vers' (approx parent) car c'est dans les 18 champs
    props["ne_vers"] = date_str(birth_approx)

    # le reste (noms_enfant, prenoms_enfant, noms_pere/mere du parent, etc.) -> None
    return props

# =========================
# POSTGRES
# =========================
def fetch_postgres_rows() -> List[Tuple]:
    with psycopg2.connect(**PG_CONFIG) as conn:
        with conn.cursor() as cur:
            cur.execute(f"SELECT {', '.join(FIELDS)} FROM {SOURCE_TABLE};")
            rows = cur.fetchall()
    return rows

# =========================
# NEO4J
# =========================
def write_nodes(driver, rows: List[Dict[str, Any]]):
    """
    rows: [{uid, partial (bool), ...18 champs...}]
    - MERGE sur uid (jamais null)
    - SET propriétés
    - ajoute label :Partial pour les partiels, :Full pour les complets
    """
    cypher = """
    UNWIND $rows AS row
    MERGE (p:Person {uid: row.uid})
    SET p += row
    FOREACH (_ IN CASE WHEN row.partial THEN [1] ELSE [] END | SET p:Partial)
    FOREACH (_ IN CASE WHEN row.partial THEN [] ELSE [1] END | SET p:Full)
    """
    with driver.session() as session:
        session.run(cypher, rows=rows)

def ensure_constraints(driver):
    cypher = """
    CREATE CONSTRAINT person_uid IF NOT EXISTS
    FOR (p:Person) REQUIRE p.uid IS UNIQUE;
    """
    with driver.session() as session:
        session.run(cypher)

# =========================
# MAIN
# =========================
if __name__ == "__main__":
    t0 = time.time()
    rows = fetch_postgres_rows()
    print(f"PostgreSQL -> {len(rows)} lignes lues en {time.time()-t0:.2f}s")

    # 1) Préparer nœuds complets
    full_nodes: List[Dict[str, Any]] = []
    for r in rows:
        data = sanitize_full_row(r)
        uid = build_full_uid(data)
        node = {k: data.get(k) for k in FIELDS}
        node["uid"] = uid
        node["partial"] = False
        full_nodes.append(node)

    # 2) Préparer nœuds partiels (père & mère) déduits
    partial_nodes_map: Dict[str, Dict[str, Any]] = {}

    for r in rows:
        child = sanitize_full_row(r)

        # Père partiel
        if child.get("noms_pere"):  # on crée un partiel si on a au moins un nom
            puid_f = build_partial_uid(
                name=child.get("noms_pere"),
                sexe="1",
                birth_exact=child.get("date_pere"),
                birth_approx=child.get("ne_vers"),
                place=child.get("lieu_naiss_pere"),
            )
            if puid_f not in partial_nodes_map:
                props_f = make_partial_parent_props(child, is_father=True)
                node_f = {k: props_f.get(k) for k in FIELDS}
                node_f["uid"] = puid_f
                node_f["partial"] = True
                partial_nodes_map[puid_f] = node_f

        # Mère partielle
        if child.get("noms_mere"):
            puid_m = build_partial_uid(
                name=child.get("noms_mere"),
                sexe="2",
                birth_exact=child.get("date_mere"),
                birth_approx=child.get("ne_vers_mere"),
                place=child.get("lieu_naiss_mere"),
            )
            if puid_m not in partial_nodes_map:
                props_m = make_partial_parent_props(child, is_father=False)
                node_m = {k: props_m.get(k) for k in FIELDS}
                node_m["uid"] = puid_m
                node_m["partial"] = True
                partial_nodes_map[puid_m] = node_m

    partial_nodes = list(partial_nodes_map.values())

    print(f"Nœuds complets préparés : {len(full_nodes)}")
    print(f"Nœuds partiels préparés : {len(partial_nodes)}")

    # 3) Envoi Neo4j
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    ensure_constraints(driver)

    # Écrire en batchs
    def chunked(lst, n):
        for i in range(0, len(lst), n):
            yield lst[i:i+n]

    total_written = 0
    for chunk in chunked(full_nodes, BATCH_SIZE):
        write_nodes(driver, chunk)
        total_written += len(chunk)
        print(f"Full batch +{len(chunk)} (total {total_written})")

    total_partial = 0
    for chunk in chunked(partial_nodes, BATCH_SIZE):
        write_nodes(driver, chunk)
        total_partial += len(chunk)
        print(f"Partial batch +{len(chunk)} (total {total_partial})")

    driver.close()
    print(f"Terminé en {time.time()-t0:.2f}s | Full: {len(full_nodes)} | Partials: {len(partial_nodes)}")