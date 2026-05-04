from src.utils.database import SessionLocal
from src.models.prediction import Prediction
from src.ml_models.predict import classifier_couleur

def cleanup():
    db = SessionLocal()
    try:
        preds = db.query(Prediction).all()
        updated = 0
        for p in preds:
            # Sécurité maximale : Note + Probabilité
            new_color = classifier_couleur(p.probabilite_reussite, p.note_predite)
            if p.statut_couleur != new_color:
                p.statut_couleur = new_color
                updated += 1
        db.commit()
        print(f"SUCCESS: Updated {updated} predictions to match new thresholds.")
    except Exception as e:
        print(f"ERROR: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    cleanup()
