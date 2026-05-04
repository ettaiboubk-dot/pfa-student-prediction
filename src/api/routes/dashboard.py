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
def get_analysis(db: Session = Depends(get_db)):
    """Real analysis data for AnalysisPage."""

    # Filiere stats from predictions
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

    # Reverse mapping: UI label -> DB value
    DB_MAPPING = {
        "ISIC": "isic",
        "CCN": "ccn_cybersec",
        "2ITE": "ite_genie_info",
        "GC": "genie_civil",
        "GI": "genie_industriel",
        "G2E": "gee_genie_electrique",
    }
    
    filiere_stats = []
    for filiere_ui in ALL_FILIERES:
        filiere_db = DB_MAPPING.get(filiere_ui)
        filiere_ids = [s.id for s in db.query(Student.id).filter(Student.filiere == filiere_db).all()]
        f_preds = [p for p in latest_preds if p.student_id in filiere_ids]
        filiere_stats.append({
            "filiere": filiere_ui,
            "reussite": sum(1 for p in f_preds if p.statut_couleur == "VERT"),
            "moyen": sum(1 for p in f_preds if p.statut_couleur == "JAUNE"),
            "risque": sum(1 for p in f_preds if p.statut_couleur == "ROUGE"),
        })

    # Module averages
    module_avgs = (
        db.query(Grade.matiere, func.avg(Grade.note).label("moyenne"))
        .group_by(Grade.matiere)
        .all()
    )
    module_avg_data = [
        {"module": m, "moyenne": round(avg, 1)}
        for m, avg in module_avgs
    ]

    # Radar: average per category
    categories = {
        "Maths": ["Mathematiques_1", "Mathematiques_2"],
        "Info": ["Algorithmique_Prog", "Structures_Donnees", "Systemes_Exploitation"],
        "Reseaux": ["Reseaux_Info_1", "Reseaux_Info_2"],
        "Langues": ["Anglais_Tech_1", "Anglais_Tech_2", "Francais_Pro_1", "Francais_Pro_2"],
        "BD": ["Bases_Donnees"],
        "PFA": ["PFA_2"],
    }
    radar_data = []
    for subject, matieres in categories.items():
        avg_val = (
            db.query(func.avg(Grade.note))
            .filter(Grade.matiere.in_(matieres))
            .scalar()
        )
        radar_data.append({"subject": subject, "score": round(avg_val, 1) if avg_val else 0})

    # Absence distribution from real student data
    students_all = db.query(Student).all()
    abs_0_2 = 0
    abs_3_5 = 0
    abs_6_10 = 0
    abs_gt10 = 0
    for s in students_all:
        total_abs = (s.absences_s1 or 0) + (s.absences_s2 or 0)
        if total_abs <= 4:
            abs_0_2 += 1
        elif total_abs <= 10:
            abs_3_5 += 1
        elif total_abs <= 20:
            abs_6_10 += 1
        else:
            abs_gt10 += 1

    absences_data = [
        {"range": "0-4h", "count": abs_0_2},
        {"range": "5-10h", "count": abs_3_5},
        {"range": "11-20h", "count": abs_6_10},
        {"range": ">20h", "count": abs_gt10},
    ]

    # Correlation: module averages with prediction success rates
    correlation_data = []
    for m, avg in module_avgs:
        # For each module, find students who have this grade and their prediction status
        students_with_grade = (
            db.query(Grade.student_id, Grade.note)
            .filter(Grade.matiere == m)
            .all()
        )
        if not students_with_grade:
            continue
        grade_ids = [sg.student_id for sg in students_with_grade]
        preds_for_module = [p for p in latest_preds if p.student_id in grade_ids]
        if preds_for_module:
            success_rate = sum(1 for p in preds_for_module if p.statut_couleur == "VERT") / len(preds_for_module)
        else:
            success_rate = 0.0
        impact = "Tres eleve" if success_rate > 0.75 else "Eleve" if success_rate > 0.5 else "Modere" if success_rate > 0.25 else "Faible"
        correlation_data.append({
            "module": m.replace("_", " "),
            "moyenne": round(avg, 1),
            "correlation": round(success_rate, 2),
            "impact": impact,
        })
    correlation_data.sort(key=lambda x: x["correlation"], reverse=True)

    return {
        "filiere_stats": filiere_stats,
        "module_averages": module_avg_data,
        "radar_data": radar_data,
        "absences_data": absences_data,
        "correlation_data": correlation_data,
    }
