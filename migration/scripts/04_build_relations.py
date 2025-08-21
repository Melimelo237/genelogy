import pandas as pd
from rapidfuzz import process, fuzz

df = pd.read_parquet("migration/output/canonical.parquet")

# Liste des personnes uniques
persons = df.groupby('canonical_id').agg({
    'noms_complet_norm': 'first',
    'approx_dob': 'first'
}).reset_index().set_index('canonical_id')

# Lookup nom → canonical_id
name_to_ids = {}
for cid, row in persons.iterrows():
    name_to_ids.setdefault(row['noms_complet_norm'], []).append(cid)

def find_best_match(name_norm, child_dob):
    if not name_norm:
        return None
    if name_norm in name_to_ids:
        return name_to_ids[name_norm][0]
    match = process.extractOne(name_norm, list(persons['nom_complet_norm']), scorer=fuzz.token_set_ratio)
    if match and match[1] >= 85:
        cid = persons[persons['nom_complet_norm'] == match[0]].index[0]
        p_dob = persons.loc[cid, 'approx_dob']
        if p_dob and child_dob and (child_dob - p_dob).days < 12*365:
            return None
        return cid
    return None

relations = []
for _, row in df.iterrows():
    father_id = find_best_match(row.get('noms_pere'), row.get('approx_dob'))
    mother_id = find_best_match(row.get('noms_mere'), row.get('approx_dob'))
    if father_id:
        relations.append((father_id, row['canonical_id'], 'PARENT_OF'))
    if mother_id:
        relations.append((mother_id, row['canonical_id'], 'PARENT_OF'))

rels_df = pd.DataFrame(relations, columns=['start', 'end', 'rel_type'])
rels_df.to_parquet("migration/output/relations.parquet", index=False)
print(f"✅ Relations père/mère créées : {len(rels_df)} liens.")