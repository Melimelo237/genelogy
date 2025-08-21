import random
import pandas as pd
from datetime import datetime, timedelta
from sqlalchemy import create_engine
import os

# --- Listes Cameroun ---
NOMS_FAMILLE_CM = [
    "NGOULA", "MBARGA", "NKOLO", "FOTSO", "ABOUBAKAR",
    "KAMDEM", "NGOUMOU", "TCHATCHOUA", "BASSA", "EKANI"
]
PRENOMS_M_CM = [
    "JEAN", "PAUL", "ALAIN", "YANNICK", "FRANCK",
    "LUC", "PATRICE", "ARNAUD", "DONALD", "EMMANUEL"
]
PRENOMS_F_CM = [
    "MARIE", "CHANTAL", "VALERIE", "SANDRINE", "JEANNETTE",
    "ROSE", "ANNE", "CHRISTELLE", "FLORENCE", "GAËLLE"
]
VILLES_CM = [
    "Yaoundé", "Douala", "Garoua", "Bafoussam", "Bertoua",
    "Ngaoundéré", "Ebolowa", "Maroua", "Kribi", "Limbe"
]
PROFESSIONS_CM = [
    "Enseignant", "Commerçant", "Fonctionnaire", "Agriculteur", "Conducteur",
    "Artisan", "Médecin", "Infirmier", "Étudiant", "Militaire"
]

# --- Config ---
NB_FAMILLES_BASE = 50
MAX_ENFANTS = 4
MAX_GENERATIONS = 4

# --- Connexion PostgreSQL ---
PG_USER = os.getenv("PG_USER", "mass")
PG_PASSWORD = os.getenv("PG_PASSWORD", "")
PG_HOST = os.getenv("PG_HOST", "localhost")
PG_PORT = os.getenv("PG_PORT", "5437")
PG_DATABASE = os.getenv("PG_DATABASE", "bd_national")

engine = create_engine(f"postgresql://{PG_USER}:{PG_PASSWORD}@{PG_HOST}:{PG_PORT}/{PG_DATABASE}")

# --- Fonctions utilitaires ---
def random_birthdate(start_year, end_year):
    start_date = datetime(start_year, 1, 1)
    end_date = datetime(end_year, 12, 31)
    delta = (end_date - start_date).days
    return start_date + timedelta(days=random.randint(0, delta))

def create_person_cameroon(lastname, sexe, birth_year_range):
    prenom = random.choice(PRENOMS_M_CM) if sexe == 1 else random.choice(PRENOMS_F_CM)
    naissance = random_birthdate(*birth_year_range)
    return {
        "noms_complet": f"{lastname} {prenom}",
        "nom_famille": lastname,
        "prenom": prenom,
        "date_naiss": naissance,
        "sexe": sexe,
        "lieu_naiss": random.choice(VILLES_CM),
        "profession": random.choice(PROFESSIONS_CM)
    }

def create_family(parents, generation, num_acte_start):
    famille_data = []
    pere, mere = parents

    nb_enfants = random.randint(1, MAX_ENFANTS)
    for _ in range(nb_enfants):
        sexe_enfant = random.choice([1, 2])
        birth_year_range = (mere["date_naiss"].year + 18, mere["date_naiss"].year + 40)
        enfant = create_person_cameroon(pere["nom_famille"], sexe_enfant, birth_year_range)

        record = {
            # Champs critiques cohérents
            "noms_complet": enfant["noms_complet"],
            "date_mere": mere["date_naiss"],
            "noms_mere": mere["noms_complet"],
            "date_naiss": enfant["date_naiss"],
            "lieu_naiss": enfant["lieu_naiss"],
            "sexe": sexe_enfant,
            "noms_enfant": pere["nom_famille"],
            "prenoms_enfant": enfant["prenom"],
            "noms_pere": pere["noms_complet"],
            "date_pere": pere["date_naiss"],
            "ne_vers": None,
            "ne_vers_mere": None,
            "num_acte": num_acte_start,
            "ne_vers_enf": None,
            "id": random.randint(100000, 999999),
            "profession_pere": pere["profession"],
            "lieu_naiss_pere": pere["lieu_naiss"],
            "profession_mere": mere["profession"],
            "lieu_naiss_mere": mere["lieu_naiss"],

            # Autres champs (remplis par défaut ou semi-aléatoire)
            "nationalite_mere": "Camerounaise",
            "domicile_mere": mere["lieu_naiss"],
            "declarant": pere["noms_complet"],
            "qualite": "Père",
            "ordering": None,
            "state": None,
            "checked_out": None,
            "created_by": None,
            "num_doc_ref_mere": None,
            "num_dec": None,
            "domicile_pere": pere["lieu_naiss"],
            "path_doc_mere": None,
            "num_doc_ref_pere": None,
            "path_doc_pere": None,
            "path_doc_dec": None,
            "sign_off": None,
            "type_declaration": "Normale",
            "nationalite_pere": "Camerounaise",
            "date_piece_jointe": None,
            "num_piece_jointe": None,
            "secretaire": random.choice(PRENOMS_M_CM) + " " + random.choice(NOMS_FAMILLE_CM),
            "date_operation": datetime.now(),
            "officier": random.choice(PRENOMS_M_CM) + " " + random.choice(NOMS_FAMILLE_CM),
            "doc_ref_mere": None,
            "doc_ref_pere": None,
            "modified_by": None,
            "date_dresse_le": datetime.now(),
            "motif": None,
            "date_renvoi": None,
            "NIPU": None,
            "path_file": None,
            "signature_off": None,
            "signature_sec": None,
            "OriginalMessageOff": None,
            "publicKeyOff": None,
            "sign_sec": None,
            "OriginalMessageSec": None,
            "publicKeySec": None,
            "mentionMarg": None,
            "acte_transcrire": None,
            "dresseletranscript": None,
            "in_progress": None,
            "qlte_declarant": None,
            "assign_state": None,
            "qualite_declarant": None,
            "checked_out_time": None,
            "dec_region": random.choice(VILLES_CM),
            "dn(distinguishName)": None,
            "centre_etat": random.choice(VILLES_CM),
            "date_dec_naiss": enfant["date_naiss"] + timedelta(days=5),
            "rattachement": None,
            "check_source": None,
        }
        famille_data.append((record, enfant))
        num_acte_start += 1

    return famille_data, num_acte_start

# --- Génération ---
all_records = []
num_acte = 100000
generation_parents = []

# Génération 1
for _ in range(NB_FAMILLES_BASE):
    nom_famille = random.choice(NOMS_FAMILLE_CM)
    pere = create_person_cameroon(nom_famille, 1, (1940, 1960))
    mere = create_person_cameroon(nom_famille, 2, (1945, 1965))
    generation_parents.append((pere, mere))

# Générations suivantes
for gen in range(1, MAX_GENERATIONS):
    print(f"Création de la génération {gen+1}...")
    next_generation = []
    for parents in generation_parents:
        famille_data, num_acte = create_family(parents, gen, num_acte)
        for rec, enfant in famille_data:
            all_records.append(rec)
            if gen < MAX_GENERATIONS - 1 and 18 <= datetime.now().year - enfant["date_naiss"].year <= 50:
                conjoint = create_person_cameroon(
                    random.choice(NOMS_FAMILLE_CM),
                    1 if enfant["sexe"] == 2 else 2,
                    (enfant["date_naiss"].year - 5, enfant["date_naiss"].year)
                )
                next_generation.append((enfant, conjoint))
    generation_parents = next_generation

# --- Insertion PostgreSQL ---
df = pd.DataFrame(all_records)
df.to_sql("backup", engine, if_exists="append", index=False)

print(f"{len(df)} enregistrements insérés avec succès sur {MAX_GENERATIONS} générations.")