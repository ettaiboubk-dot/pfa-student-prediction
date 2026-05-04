import pandas as pd
import io
import os
import sys
import unicodedata

# Ajouter le chemin du projet au PYTHONPATH
sys.path.append(os.getcwd())

from src.api.routes.predictions import COLUMN_ALIASES, S1_FEATURES, S2_FEATURES
from src.ml_models.predict import predict as ml_predict

def strip_accents(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')

def test_models():
    # 1. Charger le fichier du Bureau
    path = r"C:\Users\dell\Desktop\eleves_notes.csv"
    print(f"Lecture de {path}...")
    df = pd.read_csv(path)
    
    # 2. Normalisation (même logique que l'API)
    normalized_cols = {str(c).strip().lower(): c for c in df.columns}
    for target, aliases in COLUMN_ALIASES.items():
        semester_target = "1" if "_1" in target or "S1" in target else ("2" if "_2" in target or "S2" in target else "")
        for col_norm, col_orig in normalized_cols.items():
            col_clean = strip_accents(col_norm).replace('_', '').replace(' ', '').replace('-', '')
            for alias in aliases:
                alias_clean = strip_accents(alias).replace('_', '').replace(' ', '').replace('-', '')
                if alias_clean in col_clean:
                    has_semester_info = any(x in col_norm for x in ["1", "2", "s1", "s2"])
                    if not has_semester_info or semester_target == "":
                        df[target] = df[col_orig]
                    elif semester_target in col_norm or semester_target in col_norm.replace('s', ''):
                        df[target] = df[col_orig]

    # 3. Conversion numérique
    for col in df.columns:
        if col.lower() not in ["nom", "prenom"]:
            df[col] = pd.to_numeric(df[col].astype(str).str.replace(',', '.').str.strip(), errors='coerce').fillna(0)

    # 4. Calcul des moyennes
    cols_s1 = [c for c in S1_FEATURES if c in df.columns]
    df["Moyenne_S1"] = df[cols_s1].mean(axis=1) if cols_s1 else 0
    df["Moyenne_S2"] = 0 # Pas de S2 dans ce fichier
    df["PFA_2"] = 0
    df["Moyenne_Annuelle"] = df["Moyenne_S1"]

    # 5. Lancer les prédictions pour les 3 modèles
    modeles = ["RandomForest", "SVM", "LogisticRegression"]
    print("\n--- RÉSULTATS DE SIMULATION (3 PREMIERS ÉTUDIANTS) ---\n")
    
    for m in modeles:
        print(f"MODÈLE: {m}")
        print("-" * 50)
        for i in range(3):
            row = df.iloc[i]
            features = row.to_dict()
            
            # Injection pour l'IA
            features["Moyenne_S2"] = features["Moyenne_S1"]
            features["PFA_2"] = features["Moyenne_S1"]
            features["Modules_Non_Valides"] = 0
            
            res = ml_predict(features, modele=m)
            print(f"Etudiant: {row['nom']} {row['prenom']} | Note: {res['note_predite']:.2f} | Proba: {res['probabilite']*100:.1f}% | Couleur: {res['statut_couleur']}")
        print("\n")

if __name__ == "__main__":
    test_models()
