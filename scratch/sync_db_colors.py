import sys
import os

# Ajouter le chemin du projet
sys.path.append(os.getcwd())

# Import correct de la session
from src.utils.database import SessionLocal
from src.models.prediction import Prediction
from src.ml_models.predict import classifier_couleur

def sync_database_colors():
    db = SessionLocal()
    try:
        predictions = db.query(Prediction).all()
        updated_count = 0
        print(f"Analyse de {len(predictions)} prédictions...")
        
        for p in predictions:
            # Re-calculer la couleur avec les nouvelles règles (>=12 → VERT)
            new_color = classifier_couleur(p.probabilite_reussite, p.note_predite)
            
            if p.statut_couleur != new_color:
                p.statut_couleur = new_color
                updated_count += 1
        
        db.commit()
        print(f"Succès ! {updated_count} prédictions ont été corrigées en base de données.")
    except Exception as e:
        print(f"Erreur : {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    sync_database_colors()
