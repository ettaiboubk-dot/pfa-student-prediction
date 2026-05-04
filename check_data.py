"""
Script pour vérifier les données en base de données
"""
from src.utils.database import SessionLocal
from src.models.student import Student
from src.models.grade import Grade

db = SessionLocal()

# Compter les étudiants
student_count = db.query(Student).count()
grade_count = db.query(Grade).count()

print(f"📊 Étudiants en base : {student_count}")
print(f"📊 Notes en base : {grade_count}")

if student_count > 0:
    print("\n📋 Premiers étudiants :")
    students = db.query(Student).limit(5).all()
    for s in students:
        grades = db.query(Grade).filter(Grade.student_id == s.id).count()
        print(f"  - {s.prenom} {s.nom} ({s.cne}) - {s.filiere} - {grades} notes")

db.close()
