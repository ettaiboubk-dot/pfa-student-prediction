#!/usr/bin/env python
"""Test the dashboard endpoints"""

from src.utils.database import SessionLocal
from src.models.student import Student
from src.models.grade import Grade
from src.models.prediction import Prediction
from sqlalchemy import func

db = SessionLocal()

# Simulate /dashboard/stats endpoint
print("=" * 60)
print("SIMULATING /dashboard/stats")
print("=" * 60)

all_students = db.query(Student).all()
total_etudiants = len(all_students)
print(f"Total students: {total_etudiants}")

latest_pred_subq = (
    db.query(
        Prediction.student_id,
        func.max(Prediction.id).label("max_id")
    )
    .group_by(Prediction.student_id)
    .subquery()
)

existing_preds = (
    db.query(Prediction.student_id, Prediction.statut_couleur)
    .join(latest_pred_subq, Prediction.id == latest_pred_subq.c.max_id)
    .all()
)

pred_map = {p.student_id: p.statut_couleur for p in existing_preds}
print(f"Predictions found: {len(pred_map)}")

vert_count = sum(1 for r in pred_map.values() if r == "VERT")
jaune_count = sum(1 for r in pred_map.values() if r == "JAUNE")
rouge_count = sum(1 for r in pred_map.values() if r == "ROUGE")

taux_reussite = round((vert_count / total_etudiants * 100), 1) if total_etudiants > 0 else 0
taux_moyen = round((jaune_count / total_etudiants * 100), 1) if total_etudiants > 0 else 0
taux_risque = round((rouge_count / total_etudiants * 100), 1) if total_etudiants > 0 else 0

print(f"VERT: {vert_count} ({taux_reussite}%)")
print(f"JAUNE: {jaune_count} ({taux_moyen}%)")
print(f"ROUGE: {rouge_count} ({taux_risque}%)")

# Simulate /dashboard/analysis endpoint
print("\n" + "=" * 60)
print("SIMULATING /dashboard/analysis")
print("=" * 60)

# Module averages
module_avgs = (
    db.query(Grade.matiere, func.avg(Grade.note).label("moyenne"))
    .group_by(Grade.matiere)
    .all()
)
print(f"Modules found: {len(module_avgs)}")
for m, avg in module_avgs[:5]:
    print(f"  {m}: {avg:.1f}")

# Radar data
categories = {
    "Maths": ["Mathematiques_1", "Mathematiques_2"],
    "Info": ["Algorithmique_Prog", "Structures_Donnees", "Systemes_Exploitation"],
    "Reseaux": ["Reseaux_Info_1", "Reseaux_Info_2"],
    "Langues": ["Anglais_Tech_1", "Anglais_Tech_2", "Francais_Pro_1", "Francais_Pro_2"],
    "BD": ["Bases_Donnees"],
    "PFA": ["PFA_2"],
}
print(f"\nRadar categories: {len(categories)}")
for subject, matieres in categories.items():
    avg_val = (
        db.query(func.avg(Grade.note))
        .filter(Grade.matiere.in_(matieres))
        .scalar()
    )
    avg_display = f"{avg_val:.1f}" if avg_val else "0"
    print(f"  {subject}: {avg_display}")

# Absences distribution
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

print(f"\nAbsences distribution:")
print(f"  0-4h: {abs_0_2}")
print(f"  5-10h: {abs_3_5}")
print(f"  11-20h: {abs_6_10}")
print(f"  >20h: {abs_gt10}")

print("\n✅ All data simulated successfully!")
db.close()
