# pour chaque parent, lister enfants puis créer edges parent->child et (optionnel) edges between siblings
import pandas as pd
import os

df = pd.read_parquet("migration/output/canonical.parquet")
rels_df = pd.read_parquet("migration/output/relations.parquet")

# Nodes
nodes = df.groupby('canonical_id').agg({
    'nom_complet': 'first',
    'nom_complet_norm': 'first',
    'approx_dob': 'first',
    'sexe': 'first',
    'id': lambda x: '|'.join(map(str, x)),
    'num_acte': lambda x: '|'.join(map(str, x))
}).reset_index().rename(columns={
    'canonical_id': 'id:ID(Person)',
    'noms_complet': 'full_name',
    'noms_complet_norm': 'full_name_norm',
    'approx_dob': 'dob',
    'sexe': 'sex',
    'id': 'source_ids',
    'num_acte': 'acte_nums'
})

# Rels
rels = rels_df.rename(columns={
    'start': ':START_ID(Person)',
    'end': ':END_ID(Person)',
    'rel_type': ':TYPE'
})

nodes.to_csv("migration/output/nodes.csv", index=False)
rels.to_csv("migration/output/rels.csv", index=False)
print("✅ Export CSV terminé : nodes.csv & rels.csv prêts.")