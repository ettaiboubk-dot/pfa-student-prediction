#!/usr/bin/env python
"""Test script to verify data and generate missing predictions"""

from src.utils.database import SessionLocal
from src.models.student import Student
from src.models.grade import Grade
from src.models.prediction import Prediction
from sqlalchemy import func

db = SessionLocal()

# Check filiere distribution
print("=" * 50)
print("FILIERES:")
print("=" * 50)
filieres = db.query(Student.filiere, func.count(Student.id)).group_by(Student.filiere).all()
for f, count in filieres:
    print(f"  {f}: {count}")

# Check predictions by color
print("\n" + "=" * 50)
print("PREDICTIONS BY COLOR:")
print("=" * 50)
colors = db.query(Prediction.statut_couleur, func.count(Prediction.id)).group_by(Prediction.statut_couleur).all()
for color, count in colors:
    print(f"  {color}: {count}")

# Check module averages
print("\n" + "=" * 50)
print("MODULE AVERAGES:")
print("=" * 50)
modules = db.query(Grade.matiere, func.avg(Grade.note)).group_by(Grade.matiere).all()
for m, avg in sorted(modules):
    print(f"  {m}: {avg:.2f}")

# Check absences distribution
print("\n" + "=" * 50)
print("ABSENCES DISTRIBUTION:")
print("=" * 50)
absences = db.query(func.avg(Student.absences_s1), func.avg(Student.absences_s2)).first()
print(f"  Avg S1: {absences[0]:.2f}h")
print(f"  Avg S2: {absences[1]:.2f}h")

db.close()
print("\n✅ Data check complete!")
