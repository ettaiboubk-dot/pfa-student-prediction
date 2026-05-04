import pandas as pd
import io
import numpy as np
import traceback
from src.ml_models.predict import predict as ml_predict

# Configuration simulée
S1_FEATURES = ["Mathematiques_1", "Algorithmique_Prog", "Architecture_Ord", "Electronique_Num", "Reseaux_Info_1", "Anglais_Tech_1", "Francais_Pro_1"]
S2_FEATURES = ["Mathematiques_2", "Structures_Donnees", "Systemes_Exploitation", "Bases_Donnees", "Reseaux_Info_2", "Anglais_Tech_2", "Francais_Pro_2"]

def test_batch_logic():
    print("--- Démarrage du Diagnostic Profond ---")
    
    # 1. Création d'un CSV de test
    csv_content = """Nom,Prenom,Maths 1,Algo,Archi,Elec,Res 1,Anglais,Fr,Maths 2,Struct,Sys,BD,Res 2,Anglais 2,Fr 2,PFA,Abs1,Abs2
Alaoui,Ahmed,12,14,13,10,11,15,14,12,13,14,15,12,14,13,15,2,1
"""
    try:
        df = pd.read_csv(io.StringIO(csv_content))
        print(f"Fichier lu avec succès: {len(df)} lignes.")
        
        # Simuler la normalisation
        df.columns = [str(c).strip() for c in df.columns]
        
        # Simuler le traitement par lot
        modele = "RandomForest"
        results = []
        
        for idx, row in df.iterrows():
            features = row.to_dict()
            print(f"Traitement ligne {idx+1}...")
            
            clean_features = {
                "Absences_S1": 0.0, "Absences_S2": 0.0, 
                "Moyenne_S1": 0.0, "Moyenne_S2": 0.0, 
                "PFA_2": 0.0, "Modules_Non_Valides": 0, "Redoublant": 0
            }
            
            # Ici on simule le calcul des moyennes (simplifié pour le test)
            clean_features["Moyenne_S1"] = 12.0
            clean_features["Moyenne_S2"] = 12.0
            clean_features["PFA_2"] = 15.0
            
            try:
                print(f"Appel à ml_predict avec {modele}...")
                res = ml_predict(clean_features, modele=modele)
                print("Prédiction réussie !")
            except Exception as e:
                print("!!! ERREUR DANS ml_predict !!!")
                traceback.print_exc()
                
    except Exception as e:
        print("!!! ERREUR GLOBALE !!!")
        traceback.print_exc()

if __name__ == "__main__":
    test_batch_logic()
