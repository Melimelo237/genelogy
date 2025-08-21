from dotenv import load_dotenv
import os
import pandas as pd
from sqlalchemy import create_engine

# Charger les variables d'environnement
load_dotenv()

PG_CONN = f"postgresql://{os.getenv('PG_USER')}:{os.getenv('PG_PASSWORD')}@" \
          f"{os.getenv('PG_HOST')}:{os.getenv('PG_PORT')}/{os.getenv('PG_DATABASE')}"

# Connexion
engine = create_engine(PG_CONN)

# Requête SQL — seulement les colonnes nécessaires
query = """
SELECT id, noms_enfant, prenoms_enfant, nom_complet,
       date_naiss, sexe, noms_pere, date_pere, ne_vers,
       noms_mere, date_mere, ne_vers_mere, num_acte
FROM naissance_propre_backup;
"""

print("📥 Extraction des données...")
df = pd.read_sql(query, engine)
print(f"✅ {len(df)} lignes extraites.")

# Sauvegarde au format parquet (plus rapide que CSV)
os.makedirs("migration/output", exist_ok=True)
df.to_parquet("migration/output/raw.parquet", index=False)
print("💾 Données sauvegardées dans migration/output/raw.parquet")