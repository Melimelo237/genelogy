import pandas as pd
import unicodedata, re
from dateutil import parser
import os

def normalize_name(s):
    if pd.isna(s): return ""
    s = str(s).strip().lower()
    s = unicodedata.normalize('NFKD', s)
    s = ''.join([c for c in s if not unicodedata.combining(c)])
    s = re.sub(r'[^a-z0-9\s]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def parse_date_safe(x):
    try:
        if pd.isna(x): return None
        return parser.parse(str(x)).date()
    except:
        return None

df = pd.read_parquet("migration/output/raw.parquet")

# Nom complet normalisé
df['nom_complet_norm'] = df['nom_complet'].fillna(
    df['noms_enfant'] + ' ' + df['prenoms_enfant']
).apply(normalize_name)

# Dates normalisées
df['date_naiss_parsed'] = df['date_naiss'].apply(parse_date_safe)
df['approx_dob'] = df.apply(
    lambda r: r['date_naiss_parsed'] or parse_date_safe(r['ne_vers']),
    axis=1
)

# Sauvegarde
df.to_parquet("migration/output/clean.parquet", index=False)
print(f"✅ Nettoyage terminé. {len(df)} lignes prêtes pour la déduplication.")