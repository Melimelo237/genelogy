import pandas as pd
from rapidfuzz import fuzz
from uuid import uuid4
import os

df = pd.read_parquet("migration/output/clean.parquet")

canonical = {}
records = df.to_dict('records')

for i, r in enumerate(records):
    if i in canonical:
        continue
    cid = "P" + uuid4().hex[:12]
    canonical[i] = cid
    for j in range(i+1, len(records)):
        if j in canonical:
            continue
        score = fuzz.token_set_ratio(
            r['nom_complet_norm'], records[j]['nom_complet_norm']
        )
        # Boost si dates proches
        d1, d2 = r.get('approx_dob'), records[j].get('approx_dob')
        if d1 and d2 and abs((d1 - d2).days) <= 365:
            score += 10
        if score >= 90:
            canonical[j] = cid

df['canonical_id'] = df.index.map(lambda i: canonical.get(i))
df.to_parquet("migration/output/canonical.parquet", index=False)
print(f"✅ Déduplication terminée. {df['canonical_id'].nunique()} individus uniques.")