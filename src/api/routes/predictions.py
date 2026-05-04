from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from src.utils.database import get_db
from src.models.prediction import Prediction
from src.models.student import Student
from src.auth.dependencies import get_current_user
from pydantic import BaseModel
from typing import Optional, List
import os

import pandas as pd
import io
import numpy as np

router = APIRouter(prefix="/predictions", tags=["Predictions"])

# --- Configuration Batch ---
COLUMN_ALIASES = {
    "Mathematiques_1": ["math", "mathematiques", "math1", "maths1"],
    "Algorithmique_Prog": ["algo", "algorithmique", "prog", "sciences"], # On mappe sciences sur algo par défaut
    "Architecture_Ord": ["archi", "architecture", "histoire"], # On mappe histoire sur archi par défaut
    "Electronique_Num": ["elec", "electronique", "num", "physique"],
    "Reseaux_Info_1": ["res", "reseaux", "reseau", "res1"],
    "Mathematiques_2": ["math", "mathematiques", "math2", "maths2"],
    "Structures_Donnees": ["struct", "structure", "donnees"],
    "Systemes_Exploitation": ["syst", "systeme", "exploitation", "se"],
    "Bases_Donnees": ["bas", "base", "donnees", "bd"],
    "Reseaux_Info_2": ["res", "reseaux", "reseau", "res2"],
    "Absences_S1": ["abs1", "abs_s1", "absences_s1", "absences"],
    "Moyenne_S1": ["moy1", "moy_s1", "moyenne_s1", "moyenne_generale", "moyenne"],
    "Absences_S2": ["abs2", "abs_s2", "absences_s2"],
    "Moyenne_S2": ["moy2", "moy_s2", "moyenne_s2"],
    "PFA_2": ["pfa", "projet", "pfa2"],
    "Anglais_Tech_1": ["ang", "anglais", "eng"],
    "Francais_Pro_1": ["fra", "francais", "fr"],
    "Anglais_Tech_2": ["ang", "anglais", "eng"],
    "Francais_Pro_2": ["fra", "francais", "fr"],
    "Modules_Non_Valides": ["nv", "modules_nv", "mnv"],
    "Redoublant": ["red", "redoublant"],
    "Nom": ["nom", "name"],
    "Prenom": ["prenom", "first_name"],
}

S1_FEATURES = ["Mathematiques_1", "Algorithmique_Prog", "Architecture_Ord", "Electronique_Num", "Reseaux_Info_1", "Anglais_Tech_1", "Francais_Pro_1"]
S2_FEATURES = ["Mathematiques_2", "Structures_Donnees", "Systemes_Exploitation", "Bases_Donnees", "Reseaux_Info_2", "Anglais_Tech_2", "Francais_Pro_2"]

# --- Schemas ---
class PredictionCreate(BaseModel):
    student_id: int
    modele_utilise: Optional[str] = "RandomForest"
    probabilite_reussite: Optional[float] = None
    statut_couleur: Optional[str] = None
    note_predite: Optional[float] = None

class StudentFeaturesBase(BaseModel):
    Absences_S1:    Optional[float] = 0.0
    Module_S1_1:    Optional[float] = None
    Module_S1_2:    Optional[float] = None
    Module_S1_3:    Optional[float] = None
    Module_S1_4:    Optional[float] = None
    Module_S1_5:    Optional[float] = None
    Anglais_Tech_1: Optional[float] = None
    Francais_Pro_1: Optional[float] = None
    Moyenne_S1:     Optional[float] = None
    Absences_S2:    Optional[float] = 0.0
    Module_S2_1:    Optional[float] = None
    Module_S2_2:    Optional[float] = None
    Module_S2_3:    Optional[float] = None
    Module_S2_4:    Optional[float] = None
    Module_S2_5:    Optional[float] = None
    Anglais_Tech_2: Optional[float] = None
    Francais_Pro_2: Optional[float] = None
    PFA_2:          Optional[float] = None
    Moyenne_S2:     Optional[float] = None
    Moyenne_Annuelle: Optional[float] = None
    Modules_Non_Valides: Optional[int] = 0
    Redoublant:          Optional[int] = 0
    Redoublant_1A:       Optional[int] = 0
    Participation:       Optional[float] = None
    Filiere_Code:        Optional[int] = 0

class PredictionMLRequest(StudentFeaturesBase):
    student_id: int
    modele_utilise: Optional[str] = "RandomForest"

class Prediction3ARequest(StudentFeaturesBase):
    student_id: int
    filiere: str
    modele_utilise: Optional[str] = "RandomForest"
    Absences_S3:    Optional[float] = None
    Module_S3_1:    Optional[float] = None
    Module_S3_2:    Optional[float] = None
    Module_S3_3:    Optional[float] = None
    Module_S3_4:    Optional[float] = None
    Module_S3_5:    Optional[float] = None
    Anglais_Tech_S3: Optional[float] = None
    Francais_Pro_S3: Optional[float] = None
    Absences_S4:    Optional[float] = None
    Module_S4_1:    Optional[float] = None
    Module_S4_2:    Optional[float] = None
    Module_S4_3:    Optional[float] = None
    Module_S4_4:    Optional[float] = None
    Module_S4_5:    Optional[float] = None
    Anglais_Tech_S4: Optional[float] = None
    Francais_Pro_S4: Optional[float] = None
    PFA_4:          Optional[float] = None
    Redoublant_2A:  Optional[int] = 0


# --- Prediction ML ---
@router.post("/ml/predict")
def predict_ml(
    data: PredictionMLRequest,
    db: Session = Depends(get_db),
):
    student = db.query(Student).filter(Student.id == data.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Etudiant non trouve")

    from src.services.prediction_service import ml_service
    from src.ml_models.predict import predict as ml_predict_func
    from src.models.grade import Grade

    # Auto-load grades from DB for the student (real data)
    grades = db.query(Grade).filter(Grade.student_id == data.student_id).all()
    features = {}
    for g in grades:
        features[g.matiere] = g.note
    notes_s1 = [g.note for g in grades if g.semestre == "S1"]
    notes_s2 = [g.note for g in grades if g.semestre == "S2"]
    if notes_s1:
        features["Moyenne_S1"] = sum(notes_s1) / len(notes_s1)
    if notes_s2:
        features["Moyenne_S2"] = sum(notes_s2) / len(notes_s2)
    if notes_s1 and notes_s2:
        features["Moyenne_Annuelle"] = (features["Moyenne_S1"] + features["Moyenne_S2"]) / 2

    # Student-level features (absences, redoublant, etc.)
    features["Absences_S1"] = float(student.absences_s1 or 0)
    features["Absences_S2"] = float(student.absences_s2 or 0)
    features["Modules_Non_Valides"] = int(student.modules_non_valides or 0)
    features["Redoublant"] = int(student.redoublant or 0)
    
    # Résoudre la clé de filière (ex: "ite", "civil")
    filiere_str = (student.filiere or "").lower()
    filiere_key = "ite" # défaut
    for k in ["isic", "ccn", "gee", "civil", "industriel", "ite"]:
        if k in filiere_str:
            filiere_key = k
            break
    features["filiere_key"] = filiere_key

    # Allow frontend overrides for non-zero values
    user_features = data.model_dump(exclude={"student_id", "modele_utilise"})
    for k, v in user_features.items():
        if v is not None and v != 0 and v != 0.0:
            features[k] = v

    result = ml_predict_func(features, modele=data.modele_utilise)

    prediction = Prediction(
        student_id=data.student_id,
        modele_utilise=result["modele_utilise"],
        probabilite_reussite=result["probabilite"],
        statut_couleur=result["statut_couleur"],
        note_predite=result["note_predite"],
    )
    db.add(prediction)
    db.commit()
    db.refresh(prediction)

    return {**result, "prediction_id": prediction.id}


# --- Prediction 3A ---
@router.post("/ml/predict-3a")
def predict_ml_3a(
    data: Prediction3ARequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    student = db.query(Student).filter(Student.id == data.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Etudiant non trouve")

    from src.ml_models.predict import predict_modules_3A

    all_data = data.model_dump(exclude={"student_id", "filiere", "modele_utilise"})

    champs_2A = {"Absences_S3", "Module_S3_1", "Module_S3_2", "Module_S3_3", "Module_S3_4",
                 "Module_S3_5", "Anglais_Tech_S3", "Francais_Pro_S3",
                 "Absences_S4", "Module_S4_1", "Module_S4_2", "Module_S4_3", "Module_S4_4",
                 "Module_S4_5", "Anglais_Tech_S4", "Francais_Pro_S4", "PFA_4", "Redoublant_2A"}
    features_1A = {k: v for k, v in all_data.items() if k not in champs_2A and v is not None}
    features_2A = {k: v for k, v in all_data.items() if k in champs_2A and v is not None}

    if features_2A:
        mapping_2a = {
            "Absences_S3": "Absences_S1", "Absences_S4": "Absences_S2",
            "Module_S3_1": "Module_S1_1", "Module_S3_2": "Module_S1_2",
            "Module_S3_3": "Module_S1_3", "Module_S3_4": "Module_S1_4",
            "Module_S3_5": "Module_S1_5",
            "Module_S4_1": "Module_S2_1", "Module_S4_2": "Module_S2_2",
            "Module_S4_3": "Module_S2_3", "Module_S4_4": "Module_S2_4",
            "Module_S4_5": "Module_S2_5",
            "Anglais_Tech_S3": "Anglais_Tech_1", "Francais_Pro_S3": "Francais_Pro_1",
            "Anglais_Tech_S4": "Anglais_Tech_2", "Francais_Pro_S4": "Francais_Pro_2",
            "PFA_4": "PFA_2", "Redoublant_2A": "Redoublant",
        }
        features_2A = {mapping_2a.get(k, k): v for k, v in features_2A.items()}

    resultats_3A = predict_modules_3A(
        etudiant_1A=features_1A,
        filiere=data.filiere,
        etudiant_2A=features_2A if features_2A else None,
        modele=data.modele_utilise
    )

    return resultats_3A


# --- Batch prediction (JSON) ---
class BatchRequest(BaseModel):
    students: List[PredictionMLRequest]

@router.post("/ml/batch")
def predict_ml_batch(
    data: BatchRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    from src.ml_models.predict import predict as ml_predict
    resultats = []
    for s in data.students:
        student = db.query(Student).filter(Student.id == s.student_id).first()
        if not student:
            resultats.append({"student_id": s.student_id, "error": "Etudiant non trouve"})
            continue
        features = s.model_dump(exclude={"student_id", "modele_utilise"})
        features = {k: (v if v is not None else 0.0) for k, v in features.items()}
        result = ml_predict(features, modele=s.modele_utilise or "RandomForest")
        prediction = Prediction(
            student_id=s.student_id,
            modele_utilise=result["modele_utilise"],
            probabilite_reussite=result["probabilite"],
            statut_couleur=result["statut_couleur"],
            note_predite=result["note_predite"],
        )
        db.add(prediction)
        resultats.append({"student_id": s.student_id, **result})
    db.commit()
    return {"resultats": resultats, "total": len(resultats)}


# --- Batch prediction via CSV file upload (BatchPredictionPage) ---
@router.post("/batch")
async def predict_batch_csv(
    file: UploadFile = File(...),
    modele: str = Form("RandomForest"),
    db: Session = Depends(get_db),
):
    """Prédiction par lot via CSV/Excel avec normalisation intelligente."""
    import pandas as pd
    import io, numpy as np
    from src.ml_models.predict import predict as ml_predict
    
    # Normalisation du nom du modèle (UI -> Backend)
    modele_map = {
        "random forest": "RandomForest",
        "régression logistique": "LogisticRegression",
        "regression logistique": "LogisticRegression",
        "svm": "SVM"
    }
    modele_norm = str(modele).lower().strip()
    modele = modele_map.get(modele_norm, modele)
    
    if not file or not file.filename:
        raise HTTPException(status_code=400, detail="Aucun fichier sélectionné")

    # CRITIQUE : Toujours revenir au début du fichier pour permettre plusieurs prédictions
    await file.seek(0)
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Le fichier est vide")
    
    try:
        filename = file.filename or ""
        if filename.lower().endswith('.csv'):
            # Tentative de lecture robuste
            try:
                df = pd.read_csv(io.BytesIO(content), encoding='utf-8-sig', sep=None, engine='python')
                if len(df.columns) <= 1: # Si échec de détection
                    df = pd.read_csv(io.BytesIO(content), encoding='latin-1', sep=None, engine='python')
            except:
                df = pd.read_csv(io.BytesIO(content), encoding='latin-1', sep=None, engine='python')
        elif filename.lower().endswith(('.xlsx', '.xls')):
            df = pd.read_excel(io.BytesIO(content))
        else:
            raise HTTPException(status_code=400, detail="Format de fichier non supporté. Utilisez CSV ou Excel.")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Erreur de lecture du fichier: {str(e)[:100]}")

    if df.empty:
        raise HTTPException(status_code=400, detail="Le fichier CSV est vide")

    # Normaliser le nom des colonnes
    df.columns = [str(c).strip() for c in df.columns]
    normalized_cols = {str(c).strip().lower(): c for c in df.columns}

    import unicodedata
    def strip_accents(s):
       return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')

    # 1. Normalisation des colonnes (Aliasing Ultra-Souple + Anti-Accents)
    for target, aliases in COLUMN_ALIASES.items():
        if target in df.columns:
            continue
        found = False
        semester_target = "1" if "_1" in target or "S1" in target else ("2" if "_2" in target or "S2" in target else "")
        
        for col_norm, col_orig in normalized_cols.items():
            # Nettoyage total (minuscules, pas d'accents, pas d'espaces)
            col_clean = strip_accents(col_norm).replace('_', '').replace(' ', '').replace('-', '')
            
            for alias in aliases:
                alias_clean = strip_accents(alias).replace('_', '').replace(' ', '').replace('-', '')
                if alias_clean in col_clean:
                    # Vérifier si la colonne précise un semestre
                    has_semester_info = any(x in col_norm for x in ["1", "2", "s1", "s2"])
                    
                    if not has_semester_info or semester_target == "":
                        # On COPIE la colonne au lieu de la renommer pour qu'elle serve à d'autres modules (ex: S1 et S2)
                        df[target] = df[col_orig]
                        found = True
                        break
                    elif semester_target in col_norm or semester_target in col_norm.replace('s', ''):
                        df[target] = df[col_orig]
                        found = True
                        break
            if found: break

    # 1.5 Sécurisation numérique universelle (On convertit TOUT sauf Nom/Prenom)
    for col in df.columns:
        if col.lower() not in ["nom", "prenom", "name", "first_name"]:
            df[col] = pd.to_numeric(df[col].astype(str).str.replace(',', '.').str.strip(), errors='coerce').fillna(0)

    # 2. Recalcul SYSTÉMATIQUE des moyennes à partir des modules (Plus fiable)
    cols_s1 = [c for c in S1_FEATURES if c in df.columns]
    if cols_s1:
        df["Moyenne_S1"] = df[cols_s1].apply(lambda row: row[row > 0].mean() if row[row > 0].any() else 0, axis=1)
    
    cols_s2 = [c for c in S2_FEATURES if c in df.columns]
    if cols_s2:
        df["Moyenne_S2"] = df[cols_s2].apply(lambda row: row[row > 0].mean() if row[row > 0].any() else 0, axis=1)
    
    if "Moyenne_Annuelle" not in df.columns or df["Moyenne_Annuelle"].mean() == 0:
        s1 = df.get("Moyenne_S1", 0)
        s2 = df.get("Moyenne_S2", 0)
        pfa = df.get("PFA_2", 0)
        
        # Si on a S1 et S2/PFA, on fait le calcul pondéré
        if (s2 > 0).any() or (pfa > 0).any():
            df["Moyenne_Annuelle"] = (s1 * 0.4 + s2 * 0.4 + pfa * 0.2)
        else:
            # Sinon (cas de votre fichier), la Moyenne_S1 (qui est la moyenne_generale) devient la moyenne annuelle
            df["Moyenne_Annuelle"] = s1

    try:
        results = []
        for idx, row in df.iterrows():
            features = row.to_dict()
            clean_features = {
                "Absences_S1": 0.0, "Absences_S2": 0.0, 
                "Moyenne_S1": 0.0, "Moyenne_S2": 0.0, 
                "PFA_2": 0.0, "Modules_Non_Valides": 0, "Redoublant": 0
            }
            nb_modules_echoues = 0
            
            for k, v in features.items():
                is_module = k in S1_FEATURES or k in S2_FEATURES or "Module" in str(k)
                
                # Nettoyage
                if pd.isna(v) or v is None: val = 0.0
                else:
                    try: val = float(str(v).replace(',', '.'))
                    except: val = v
                
                clean_features[k] = val
                if is_module and isinstance(val, (int, float)) and 0 < val < 10.0:
                    nb_modules_echoues += 1

            clean_features["Modules_Non_Valides"] = nb_modules_echoues
            
            # Correction CRITIQUE : si on n'a que la moyenne générale, on la répartit pour l'IA
            if clean_features["Moyenne_S2"] == 0 and clean_features["PFA_2"] == 0:
                annuelle = float(row.get("Moyenne_Annuelle", 0))
                if annuelle > 0:
                    clean_features["Moyenne_S1"] = annuelle
                    clean_features["Moyenne_S2"] = annuelle
                    clean_features["PFA_2"] = annuelle
            
            try:
                res = ml_predict(clean_features, modele=modele)
                # Conversion sécurisée en types Python
                final_res = {}
                for rk, rv in res.items():
                    if isinstance(rv, (np.integer, np.int64)): final_res[rk] = int(rv)
                    elif isinstance(rv, (np.floating, np.float64)): final_res[rk] = float(rv)
                    elif isinstance(rv, np.ndarray): final_res[rk] = rv.tolist()
                    else: final_res[rk] = rv
                
                final_res["nom"] = str(features.get("Nom", "Inconnu"))
                final_res["prenom"] = str(features.get("Prenom", ""))
                final_res["student_id"] = str(features.get("CNE") or features.get("ID") or f"Lot_{idx+1}")
                final_res["modele_utilise"] = modele
                
                # Pour le debug : on renvoie ce que le système a "vu"
                final_res["moyenne_s1"] = float(clean_features.get("Moyenne_S1", 0))
                final_res["moyenne_s2"] = float(clean_features.get("Moyenne_S2", 0))
                final_res["pfa"] = float(clean_features.get("PFA_2", 0))
                
                # Ajout du debug complet pour le premier étudiant
                if idx == 0:
                    final_res["debug_features"] = clean_features
                
                results.append(final_res)
            except Exception as e:
                results.append({
                    "student_id": f"Err_{idx+1}", "nom": "Erreur", "statut_couleur": "ROUGE",
                    "note_predite": 0.0, "probabilite": 0.0, "error": str(e)[:50]
                })

        # Diagnostic pour comprendre pourquoi ça reste Rouge
        import datetime
        diagnostic_info = {
            "modele_utilise": modele,
            "heure_calcul": datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3],
            "colonnes_trouvees": df.columns.tolist(),
            "premiere_ligne": df.iloc[0].to_dict() if not df.empty else "Vide",
            "nb_lignes": len(df)
        }

        return {
            "predictions": results, 
            "count": len(results),
            "diagnostic": diagnostic_info
        }

    except Exception as global_e:
        raise HTTPException(status_code=500, detail=f"Erreur interne: {str(global_e)}")


# --- Existing endpoints ---
@router.get("/")
def get_predictions(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return db.query(Prediction).all()

@router.get("/student/{student_id}")
def get_prediction_by_student(student_id: int, db: Session = Depends(get_db)):
    """Return latest prediction per model for a student, with frontend-compatible field names."""
    from sqlalchemy import func
    latest_subq = (
        db.query(
            Prediction.modele_utilise,
            func.max(Prediction.id).label("max_id")
        )
        .filter(Prediction.student_id == student_id)
        .group_by(Prediction.modele_utilise)
        .subquery()
    )
    predictions = (
        db.query(Prediction)
        .join(latest_subq, Prediction.id == latest_subq.c.max_id)
        .all()
    )
    from src.ml_models.predict import classifier_couleur
    results = []
    for p in predictions:
        # Recalcul dynamique de la probabilité (Alignement MAXIMAL 90%)
        raw_proba = p.probabilite_reussite
        note = p.note_predite
        proba_calc = (raw_proba * 0.1) + ((note / 20.0) * 0.9)
        proba_calc = max(0.01, min(1.0, float(proba_calc)))
        
        results.append({
            "id": p.id,
            "student_id": p.student_id,
            "modele_utilise": p.modele_utilise,
            "probabilite": proba_calc,
            "probabilite_reussite": proba_calc,
            "statut_couleur": classifier_couleur(proba_calc, note),
            "note_predite": note,
            "label": classifier_couleur(proba_calc, note),
            "created_at": str(p.created_at) if p.created_at else None,
        })
    return results

@router.post("/")
def create_prediction(data: PredictionCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    student = db.query(Student).filter(Student.id == data.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Etudiant non trouve")
    from src.ml_models.predict import classifier_couleur
    couleur = classifier_couleur(data.probabilite_reussite, None) if data.probabilite_reussite else "JAUNE"
    prediction = Prediction(
        student_id=data.student_id,
        modele_utilise=data.modele_utilise,
        probabilite_reussite=data.probabilite_reussite,
        statut_couleur=couleur,
        note_predite=data.note_predite,
    )
    db.add(prediction)
    db.commit()
    db.refresh(prediction)
    return prediction

@router.get("/dashboard/couleurs")
def get_dashboard_couleurs(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    verts  = db.query(Prediction).filter(Prediction.statut_couleur == "VERT").count()
    jaunes = db.query(Prediction).filter(Prediction.statut_couleur == "JAUNE").count()
    rouges = db.query(Prediction).filter(Prediction.statut_couleur == "ROUGE").count()
    return {
        "VERT": verts, "JAUNE": jaunes, "ROUGE": rouges,
        "total": verts + jaunes + rouges
    }

@router.get("/ml/metriques")
def get_model_metrics(current_user=Depends(get_current_user)):
    import joblib
    models_dir = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))))), "models"
    )
    path = os.path.join(models_dir, "metrics.pkl")
    if not os.path.exists(path):
        raise HTTPException(status_code=503, detail="Metriques non disponibles")
    metrics = joblib.load(path)
    return {"modeles": metrics}
