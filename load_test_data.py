"""
Script de chargement de données de test avec prédictions
"""
import os
os.environ.setdefault("DATABASE_URL", "sqlite:///./test.db")

from sqlalchemy import create_engine
from src.utils.database import Base, SessionLocal
from src.models.student import Student
from src.models.grade import Grade
from src.models.prediction import Prediction
from src.models.user import User, RoleEnum
from passlib.context import CryptContext
import random

# Données de test réalistes
FILIERES = ["ISIC", "CCN", "2ITE", "G2E", "GI", "GC"]
MODULES = {
    "S1": [
        ("Mathematiques_1", 8, 18),
        ("Algorithmique_Prog", 8, 18),
        ("Architecture_Ord", 8, 18),
        ("Electronique_Num", 8, 18),
        ("Reseaux_Info_1", 8, 18),
        ("Anglais_Tech_1", 8, 18),
        ("Francais_Pro_1", 8, 18),
    ],
    "S2": [
        ("Mathematiques_2", 8, 18),
        ("Structures_Donnees", 8, 18),
        ("Systemes_Exploitation", 8, 18),
        ("Bases_Donnees", 8, 18),
        ("Reseaux_Info_2", 8, 18),
        ("Anglais_Tech_2", 8, 18),
        ("Francais_Pro_2", 8, 18),
        ("PFA_2", 8, 18),
    ]
}

NOMS = ["Alaoui", "Benali", "Chouaib", "Douieb", "El Mansouri", "Fassi", "Guibadj"]
PRENOMS = ["Yassine", "Sara", "Ahmed", "Imane", "Karim", "Fatima", "Mohammed"]

def generate_test_data():
    """Generate realistic test data"""
    db = SessionLocal()
    
    # 1. Create all tables first
    Base.metadata.create_all(bind=db.get_bind().engine)
    
    # Clear existing
    db.query(Prediction).delete()
    db.query(Grade).delete()
    db.query(Student).delete()
    db.commit()
    
    pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    # Create 35 students (5 per filière)
    students = []
    cne_counter = 1000000
    
    for filiere in FILIERES:
        for i in range(5):
            cne_counter += 1
            student = Student(
                nom=random.choice(NOMS),
                prenom=random.choice(PRENOMS),
                cne=f"Z{cne_counter}",
                email=f"student{cne_counter}@pfa.edu",
                filiere=filiere,
                annee="1A",
                semestre="S1",
                absences_s1=random.randint(0, 15),
                absences_s2=random.randint(0, 15),
                modules_non_valides=random.randint(0, 3),
                redoublant=random.choice([0, 0, 0, 1]),  # 75% non-redoublant
            )
            db.add(student)
            students.append(student)
    
    db.commit()
    print(f"✓ Created {len(students)} students")
    
    # Create grades for all students
    grade_count = 0
    for student in students:
        # S1 grades
        for module, min_val, max_val in MODULES["S1"]:
            note = round(random.uniform(min_val, max_val), 1)
            grade = Grade(
                student_id=student.id,
                matiere=module,
                note=note,
                semestre="S1"
            )
            db.add(grade)
            grade_count += 1
        
        # S2 grades
        for module, min_val, max_val in MODULES["S2"]:
            note = round(random.uniform(min_val, max_val), 1)
            grade = Grade(
                student_id=student.id,
                matiere=module,
                note=note,
                semestre="S2"
            )
            db.add(grade)
            grade_count += 1
    
    db.commit()
    print(f"✓ Created {grade_count} grades")
    
    # Create predictions for all students with all 3 models
    from src.ml_models.predict import predict as ml_predict
    
    pred_count = 0
    for student in students:
        grades_dict = {}
        all_grades = db.query(Grade).filter(Grade.student_id == student.id).all()
        for g in all_grades:
            grades_dict[g.matiere] = g.note
        
        # Build feature dict
        features = {
            "Absences_S1": float(student.absences_s1 or 0),
            "Absences_S2": float(student.absences_s2 or 0),
            "Modules_Non_Valides": int(student.modules_non_valides or 0),
            "Redoublant": int(student.redoublant or 0),
        }
        
        # Add grades
        for mod, note in grades_dict.items():
            features[mod] = note
        
        # Compute averages
        s1_grades = [g.note for g in all_grades if g.semestre == "S1"]
        s2_grades = [g.note for g in all_grades if g.semestre == "S2"]
        features["Moyenne_S1"] = sum(s1_grades) / len(s1_grades) if s1_grades else 0
        features["Moyenne_S2"] = sum(s2_grades) / len(s2_grades) if s2_grades else 0
        features["Moyenne_Annuelle"] = (features["Moyenne_S1"] + features["Moyenne_S2"]) / 2
        
        # Make predictions with each model
        for model in ["RandomForest", "SVM", "LogisticRegression"]:
            try:
                result = ml_predict(features, modele=model)
                prediction = Prediction(
                    student_id=student.id,
                    modele_utilise=result.get("modele_utilise", model),
                    probabilite_reussite=result.get("probabilite", 0.5),
                    statut_couleur=result.get("statut_couleur", "JAUNE"),
                    note_predite=result.get("note_predite", 10.0),
                )
                db.add(prediction)
                pred_count += 1
            except Exception as e:
                print(f"  Warning: Prediction failed for student {student.id}, model {model}: {e}")
    
    db.commit()
    print(f"✓ Created {pred_count} predictions")
    
    # Verify data
    total_students = db.query(Student).count()
    total_grades = db.query(Grade).count()
    total_preds = db.query(Prediction).count()
    
    print(f"\n📊 Data Summary:")
    print(f"   Students: {total_students}")
    print(f"   Grades: {total_grades}")
    print(f"   Predictions: {total_preds}")
    print(f"   ✓ Database populated successfully!")
    
    db.close()

if __name__ == "__main__":
    print("Loading test data...")
    generate_test_data()
