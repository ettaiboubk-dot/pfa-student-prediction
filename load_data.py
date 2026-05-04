"""
Script pour charger les données du CSV en base de données
Exécuter : python load_data.py
"""
import pandas as pd
from sqlalchemy.orm import Session
from src.utils.database import SessionLocal, engine, Base
from src.models.student import Student
from src.models.grade import Grade

# Créer les tables
Base.metadata.create_all(bind=engine)

# Charger le CSV
df = pd.read_csv("data/processed/students_clean.csv")

db = SessionLocal()

# Colonnes pour S1
s1_cols = {
    "Mathematiques_1": "Module_S1_1",
    "Algorithmique_Prog": "Module_S1_2",
    "Architecture_Ord": "Module_S1_3",
    "Electronique_Num": "Module_S1_4",
    "Reseaux_Info_1": "Module_S1_5",
    "Anglais_Tech_1": "Anglais_Tech_1",
    "Francais_Pro_1": "Francais_Pro_1",
}

# Colonnes pour S2
s2_cols = {
    "Mathematiques_2": "Module_S2_1",
    "Structures_Donnees": "Module_S2_2",
    "Systemes_Exploitation": "Module_S2_3",
    "Bases_Donnees": "Module_S2_4",
    "Reseaux_Info_2": "Module_S2_5",
    "Anglais_Tech_2": "Anglais_Tech_2",
    "Francais_Pro_2": "Francais_Pro_2",
    "PFA_2": "PFA_2",
}

count = 0
skipped = 0
print(f"📊 Total de lignes dans le CSV : {len(df)}")
print(f"📊 Colonnes disponibles : {list(df.columns)[:10]}...")

for idx, row in df.iterrows():
    try:
        cne = str(row["CNE"]).strip()
        nom = str(row["Nom"]).strip()
        prenom = str(row["Prenom"]).strip()
        filiere = str(row.get("Filiere", "CCN")).strip()
        
        # Vérifier si l'étudiant existe
        existing = db.query(Student).filter(Student.cne == cne).first()
        if existing:
            skipped += 1
            continue
        
        # Créer l'étudiant
        student = Student(
            nom=nom,
            prenom=prenom,
            cne=cne,
            email=f"{cne}@ensa.ma",
            filiere=filiere,
            annee="1",
            semestre="S1",
            absences_s1=float(row.get("Absences_S1", 0) or 0),
            absences_s2=float(row.get("Absences_S2", 0) or 0),
            modules_non_valides=int(row.get("Modules_Non_Valides", 0) or 0),
            redoublant=int(row.get("Redoublant", 0) or 0),
        )
        db.add(student)
        db.flush()
        
        # Ajouter les notes S1
        for matiere, col in s1_cols.items():
            if col in df.columns and pd.notna(row[col]):
                grade = Grade(
                    student_id=student.id,
                    matiere=matiere,
                    note=float(row[col]),
                    semestre="S1",
                    annee_academique="2024-2025"
                )
                db.add(grade)
        
        # Ajouter les notes S2
        for matiere, col in s2_cols.items():
            if col in df.columns and pd.notna(row[col]):
                grade = Grade(
                    student_id=student.id,
                    matiere=matiere,
                    note=float(row[col]),
                    semestre="S2",
                    annee_academique="2024-2025"
                )
                db.add(grade)
        
        count += 1
        if count % 20 == 0:
            print(f"Traité {count} étudiants...")
        
    except Exception as e:
        print(f"Erreur pour {row.get('CNE')}: {e}")
        continue

db.commit()
db.close()
print(f"✅ {count} étudiants chargés avec succès !")
print(f"⏭️  {skipped} étudiants ignorés (déjà en base)")
if count == 0 and skipped > 0:
    print(f"💡 Les données sont déjà en base de données. Aucun import nécessaire.")
