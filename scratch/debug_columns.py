import pandas as pd
import io
import numpy as np
import traceback

COLUMN_ALIASES = {
    "Mathematiques_1": ["math", "mathematiques", "math1", "maths1"],
    "Moyenne_S1": ["moy1", "moy_s1", "moyenne_s1"],
    "PFA_2": ["pfa", "projet", "pfa2"],
}
S1_FEATURES = ["Mathematiques_1"]

def test_columns_logic():
    print("--- Test de la logique des colonnes ---")
    
    # Simulation d'un CSV avec une virgule ou un texte
    csv_content = "Nom,Maths 1,moy1,pfa\nAhmed,12.5,13,15"
    
    try:
        df = pd.read_csv(io.StringIO(csv_content))
        normalized_cols = {str(c).strip().lower(): c for c in df.columns}
        
        # Simuler la boucle de renommage
        for target, aliases in COLUMN_ALIASES.items():
            found = False
            for col_norm, col_orig in normalized_cols.items():
                for alias in aliases:
                    if alias in col_norm:
                        print(f"Mapping {col_orig} -> {target}")
                        df.rename(columns={col_orig: target}, inplace=True)
                        found = True; break
                if found: break

        # Simuler le calcul qui risque de planter
        print("Calcul de la moyenne S1...")
        cols = [c for c in S1_FEATURES if c in df.columns]
        # On force la conversion en numérique AVANT le calcul
        for c in cols:
            df[c] = pd.to_numeric(df[c].astype(str).str.replace(',', '.'), errors='coerce').fillna(0)
            
        df["Moyenne_S1"] = df[cols].mean(axis=1)
        print("Calcul de la moyenne Annuelle...")
        # CRASH POTENTIEL ICI si PFA_2 n'est pas numérique
        df["Moyenne_Annuelle"] = (df.get("Moyenne_S1", 0) * 0.4 + df.get("Moyenne_S2", 0) * 0.4 + df.get("PFA_2", 0) * 0.2)
        print("Succès !")
        
    except Exception as e:
        traceback.print_exc()

if __name__ == "__main__":
    test_columns_logic()
