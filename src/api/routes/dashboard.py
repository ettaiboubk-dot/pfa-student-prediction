from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from src.utils.database import get_db
from src.models.student import Student
from src.models.grade import Grade
from src.models.prediction import Prediction
from src.models.intervention import Intervention
from src.models.notification import Notification
from src.auth.dependencies import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

ALL_FILIERES = ["ISIC", "CCN", "2ITE", "GC", "GI", "G2E"]
DEPT_MAPPING = {
    "TRI": ["ISIC", "CCN", "2ITE"],
    "STIN": ["G2E", "GC", "GI"]
}


@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    from src.routers.students import _auto_predict
    
    # 1. Récupérer tous les étudiants
    all_students = db.query(Student).all()
    total_etudiants = len(all_students)
    
    if total_etudiants == 0:
        return {
            "total_etudiants": 0, "taux_reussite": 0, "taux_moyen": 0, "taux_risque": 0,
            "en_surveillance": 0, "a_risque": 0, "predictions_par_filiere": []
        }

    # 2. Récupérer les DERNIÈRES prédictions pour tous les étudiants EN UNE SEULE REQUETE
    latest_pred_subq = (
        db.query(
            Prediction.student_id,
            func.max(Prediction.id).label("max_id")
        )
        .group_by(Prediction.student_id)
        .subquery()
    )

    latest_preds = (
        db.query(Prediction)
        .join(latest_pred_subq, Prediction.id == latest_pred_subq.c.max_id)
        .all()
    )
    
    # Mapper les prédictions par student_id pour accès rapide
    pred_map = {p.student_id: p for p in latest_preds}
    
    # 3. Traiter les résultats
    final_results = []
    for s in all_students:
        pred_obj = pred_map.get(s.id)
        
        if not pred_obj:
            # Aucune prédiction : générer automatiquement
            new_pred = _auto_predict(s.id, db)
            status = new_pred.statut_couleur if new_pred else "NON_EVALUE"
        else:
            # Vérifier la cohérence
            n = pred_obj.note_predite or 12.0
            m_nv = pred_obj.modules_non_valides or 0
            status = pred_obj.statut_couleur
            
            # Nouvelle règle ROUGE < 11
            is_red = (n < 11.0 or m_nv > 3)
            is_green = (n >= 12.0 and m_nv <= 1)
            is_yellow = not is_red and not is_green
            
            # Vérifier l'incohérence
            is_inconsistent = (
                (is_red and status != "ROUGE") or 
                (is_green and status != "VERT") or 
                (is_yellow and status != "JAUNE")
            )
            
            if is_inconsistent:
                # Recalculer si incohérence
                new_pred = _auto_predict(s.id, db)
                status = new_pred.statut_couleur if new_pred else "NON_EVALUE"
        
        final_results.append({"filiere": s.filiere, "status": status})

    # 4. Calcul des totaux
    vert_count = sum(1 for r in final_results if r["status"] == "VERT")
    jaune_count = sum(1 for r in final_results if r["status"] == "JAUNE")
    rouge_count = sum(1 for r in final_results if r["status"] == "ROUGE")

    taux_reussite = round((vert_count / total_etudiants * 100), 1) if total_etudiants > 0 else 0
    taux_moyen = round((jaune_count / total_etudiants * 100), 1) if total_etudiants > 0 else 0
    taux_risque = round((rouge_count / total_etudiants * 100), 1) if total_etudiants > 0 else 0

    # 5. Stats par filière avec MÉTHODE EXACTE
    stats_map = {f: {"reussite": 0, "moyen": 0, "risque": 0} for f in ALL_FILIERES}
    
    # Mapping strict basé sur vos données réelles
    EXACT_MAPPING = {
        "isic": "ISIC",
        "ccn_cybersec": "CCN",
        "ite_genie_info": "2ITE",
        "genie_civil": "GC",
        "genie_industriel": "GI",
        "gee_genie_electrique": "G2E",
    }

    for r in final_results:
        db_filiere = r["filiere"] # On garde le nom brut de la DB
        status = r["status"]
        
        matched_label = EXACT_MAPPING.get(db_filiere)
        
        if matched_label and status in ["VERT", "JAUNE", "ROUGE"]:
            key = "reussite" if status == "VERT" else "moyen" if status == "JAUNE" else "risque"
            stats_map[matched_label][key] += 1

    # Transformer pour le frontend
    predictions_par_filiere = [
        {
            "filiere": f,
            "reussite": stats_map[f]["reussite"],
            "moyen": stats_map[f]["moyen"],
            "risque": stats_map[f]["risque"]
        } for f in ALL_FILIERES
    ]

    return {
        "total_etudiants": total_etudiants,
        "taux_reussite": taux_reussite,
        "taux_moyen": taux_moyen,
        "taux_risque": taux_risque,
        "en_surveillance": jaune_count,
        "a_risque": rouge_count,
        "predictions_par_filiere": predictions_par_filiere,
    }


@router.get("/analysis")
def get_analysis(filiere: str = None, db: Session = Depends(get_db)):
    """Real analysis data for AnalysisPage, optionally filtered by filiere."""
    
    # 1. Base students query
    student_query = db.query(Student)
    if filiere:
        student_query = student_query.filter(Student.filiere == filiere)
    
    target_student_ids = [s.id for s in student_query.all()]
    if not target_student_ids:
        return {"error": "Aucune donnée pour cette sélection"}

    # 2. Latest predictions
    latest_pred_subq = (
        db.query(Prediction.student_id, func.max(Prediction.id).label("max_id"))
        .filter(Prediction.student_id.in_(target_student_ids))
        .group_by(Prediction.student_id).subquery()
    )
    latest_preds = db.query(Prediction).join(latest_pred_subq, Prediction.id == latest_pred_subq.c.max_id).all()

    # 3. Filiere Stats (Global or filtered)
    filiere_stats = []
    filieres_to_show = [filiere] if filiere else ALL_FILIERES
    for f in filieres_to_show:
        f_ids = [s.id for s in db.query(Student.id).filter(Student.filiere == f).all()]
        f_preds = [p for p in latest_preds if p.student_id in f_ids]
        if f_preds or not filiere:
            filiere_stats.append({
                "filiere": f,
                "reussite": sum(1 for p in f_preds if p.statut_couleur == "VERT"),
                "moyen": sum(1 for p in f_preds if p.statut_couleur == "JAUNE"),
                "risque": sum(1 for p in f_preds if p.statut_couleur == "ROUGE"),
            })

    # 4. Department Stats
    dept_stats = []
    for dept, f_list in DEPT_MAPPING.items():
        # Filter the mapping list by the selected filiere if applicable
        current_f_list = [f for f in f_list if not filiere or f == filiere]
        if not current_f_list: continue
        
        d_ids = [s.id for s in db.query(Student.id).filter(Student.filiere.in_(current_f_list)).all()]
        d_preds = [p for p in latest_preds if p.student_id in d_ids]
        dept_stats.append({
            "dept": dept,
            "reussite": sum(1 for p in d_preds if p.statut_couleur == "VERT"),
            "moyen": sum(1 for p in d_preds if p.statut_couleur == "JAUNE"),
            "risque": sum(1 for p in d_preds if p.statut_couleur == "ROUGE"),
        })

    # 5. Module averages (Specific to target students)
    module_avgs = (
        db.query(Grade.matiere, func.avg(Grade.note).label("moyenne"))
        .filter(Grade.student_id.in_(target_student_ids))
        .group_by(Grade.matiere).all()
    )
    module_avg_data = [{"module": m, "moyenne": round(avg, 1)} for m, avg in module_avgs]
    module_avg_data.sort(key=lambda x: x["moyenne"], reverse=True)

    # 6. Radar categories (Dynamic based on modules found)
    # We group modules by keywords to create categories
    cat_keywords = {
        "Maths": ["math", "analys", "algebr"],
        "Informatique": ["prog", "algo", "system", "inform", "web", "logiciel", "pyth", "ia"],
        "Technique": ["electron", "elec", "autom", "mec", "civil", "structure", "beton", "signal"],
        "Reseaux": ["reseau", "telecom", "cyber", "crypt", "protoc"],
        "Management": ["gest", "proj", "rgpd", "pro"],
        "Langues": ["angl", "franc", "arab", "lang"]
    }
    radar_data = []
    for cat_name, keywords in cat_keywords.items():
        relevant_modules = [m for m, _ in module_avgs if any(k in m.lower() for k in keywords)]
        if relevant_modules:
            avg_val = (
                db.query(func.avg(Grade.note))
                .filter(Grade.student_id.in_(target_student_ids))
                .filter(Grade.matiere.in_(relevant_modules))
                .scalar()
            )
            radar_data.append({"subject": cat_name, "score": round(avg_val, 1) if avg_val else 0})

    # 7. Absence distribution
    abs_ranges = {"0-4h": 0, "5-10h": 0, "11-20h": 0, ">20h": 0}
    for s_id in target_student_ids:
        s = db.query(Student).get(s_id)
        total_abs = (s.absences_s1 or 0) + (s.absences_s2 or 0)
        if total_abs <= 4: abs_ranges["0-4h"] += 1
        elif total_abs <= 10: abs_ranges["5-10h"] += 1
        elif total_abs <= 20: abs_ranges["11-20h"] += 1
        else: abs_ranges[">20h"] += 1
    
    absences_data = [{"range": k, "count": v} for k, v in abs_ranges.items()]

    # 8. Performance par Année
    year_stats = []
    all_years = [r[0] for r in db.query(Student.annee).filter(Student.id.in_(target_student_ids)).distinct().all() if r[0]]
    for y in sorted(all_years):
        y_ids = [s.id for s in db.query(Student.id).filter(Student.annee == y, Student.id.in_(target_student_ids)).all()]
        y_preds = [p for p in latest_preds if p.student_id in y_ids]
        year_stats.append({
            "year": f"Année {y}",
            "reussite": sum(1 for p in y_preds if p.statut_couleur == "VERT"),
            "moyen": sum(1 for p in y_preds if p.statut_couleur == "JAUNE"),
            "risque": sum(1 for p in y_preds if p.statut_couleur == "ROUGE"),
        })

    return {
        "filiere_stats": filiere_stats,
        "dept_stats": dept_stats,
        "year_stats": year_stats,
        "module_averages": module_avg_data[:15], # Limit for display
        "radar_data": radar_data,
        "absences_data": absences_data,
    }
