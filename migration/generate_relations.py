# Création relations complexes
import os
from py2neo import Graph
from dotenv import load_dotenv

# Charger variables d'environnement
load_dotenv()

NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USER = os.getenv("NEO4J_USER")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

graph = Graph(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

def create_parent_child_relationships():
    print("👨‍👦 Création des relations PERE_OF (avec gestion des dates manquantes)...")
    # Cas 1: date_pere connue
    graph.run("""
    MATCH (child:Person)
    WHERE child.noms_pere <> "" AND child.date_pere <> ""
    MATCH (father:Person)
    WHERE father.noms = child.noms_pere AND father.date_naiss = child.date_pere
    MERGE (father)-[:PERE_OF]->(child)
    """)
    
    # Cas 2: date_pere manquante → utiliser ne_vers
    graph.run("""
    MATCH (child:Person)
    WHERE child.noms_pere <> "" AND child.date_pere = "" AND child.ne_vers <> ""
    MATCH (father:Person)
    WHERE father.noms = child.noms_pere AND father.date_naiss = child.ne_vers
    MERGE (father)-[:PERE_OF]->(child)
    """)
    print("✅ Relations PERE_OF créées.")

    print("👩‍👧 Création des relations MERE_OF (avec gestion des dates manquantes)...")
    # Cas 1: date_mere connue
    graph.run("""
    MATCH (child:Person)
    WHERE child.noms_mere <> "" AND child.date_mere <> ""
    MATCH (mother:Person)
    WHERE mother.noms = child.noms_mere AND mother.date_naiss = child.date_mere
    MERGE (mother)-[:MERE_OF]->(child)
    """)
    
    # Cas 2: date_mere manquante → utiliser ne_vers_mere
    graph.run("""
    MATCH (child:Person)
    WHERE child.noms_mere <> "" AND child.date_mere = "" AND child.ne_vers_mere <> ""
    MATCH (mother:Person)
    WHERE mother.noms = child.noms_mere AND mother.date_naiss = child.ne_vers_mere
    MERGE (mother)-[:MERE_OF]->(child)
    """)
    print("✅ Relations MERE_OF créées.")


def create_sibling_relationships():
    print("👫 Création des relations FRERE_DE et SOEUR_DE...")

    # Enfants du même père
    graph.run("""
    MATCH (f:Person)-[:PERE_OF]->(c1:Person),
          (f)-[:PERE_OF]->(c2:Person)
    WHERE c1.id < c2.id
    MERGE (c1)-[:SIBLING_OF]->(c2)
    """)

    # Enfants de la même mère
    graph.run("""
    MATCH (m:Person)-[:MERE_OF]->(c1:Person),
          (m)-[:MERE_OF]->(c2:Person)
    WHERE c1.id < c2.id
    MERGE (c1)-[:SIBLING_OF]->(c2)
    """)

    # SIBLING_OF → FRERE_DE ou SOEUR_DE
    graph.run("""
    MATCH (c1:Person)-[:SIBLING_OF]->(c2:Person)
    WHERE c1.sexe = "1"
    MERGE (c1)-[:FRERE_DE]->(c2)
    """)

    graph.run("""
    MATCH (c1:Person)-[:SIBLING_OF]->(c2:Person)
    WHERE c1.sexe = "2"
    MERGE (c1)-[:SOEUR_DE]->(c2)
    """)

    # Nettoyage
    graph.run("MATCH ()-[r:SIBLING_OF]->() DELETE r")

    print("✅ Relations FRERE_DE et SOEUR_DE créées.")


def create_grandparent_relationships():
    print("👴👵 Création des relations GRAND_PERE_DE et GRAND_MERE_DE...")

    # Grand-père par le père
    graph.run("""
    MATCH (gp:Person)-[:PERE_OF]->(p:Person)-[:PERE_OF|MERE_OF]->(c:Person)
    WHERE gp.sexe = "1"
    MERGE (gp)-[:GRAND_PERE_DE]->(c)
    """)

    # Grand-père par la mère
    graph.run("""
    MATCH (gp:Person)-[:PERE_OF]->(m:Person)-[:PERE_OF|MERE_OF]->(c:Person)
    WHERE gp.sexe = "1"
    MERGE (gp)-[:GRAND_PERE_DE]->(c)
    """)

    # Grand-mère par le père
    graph.run("""
    MATCH (gm:Person)-[:MERE_OF]->(p:Person)-[:PERE_OF|MERE_OF]->(c:Person)
    WHERE gm.sexe = "2"
    MERGE (gm)-[:GRAND_MERE_DE]->(c)
    """)

    # Grand-mère par la mère
    graph.run("""
    MATCH (gm:Person)-[:MERE_OF]->(m:Person)-[:PERE_OF|MERE_OF]->(c:Person)
    WHERE gm.sexe = "2"
    MERGE (gm)-[:GRAND_MERE_DE]->(c)
    """)

    print("✅ Relations GRAND_PERE_DE et GRAND_MERE_DE créées.")


if __name__ == "__main__":
    create_parent_child_relationships()
    create_sibling_relationships()
    create_grandparent_relationships()
