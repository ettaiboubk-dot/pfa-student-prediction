"""
Script pour nettoyer et recharger les données
ATTENTION: Cela supprimera toutes les données existantes !
"""
import pandas as pd
from sqlalchemy.orm import Session
from src.utils.database import SessionLocal, engine, Base
from src.models.student import Student
from src.models.grade import Grade

# ÉTAPE 1 : Supprimer et recréer les tables
print("🗑️  Suppression des tables...")
Base.metadata.drop_all(bind=engine)
print("✅ Tables supprimées")

print("🔨 Création des tables...")
Base.metadata.create_all(bind=engine)
print("✅ Tables créées")

# ÉTAPE 2 : Charger les données
print("\n📂 Chargement du CSV...")
try:
    df = pd.read_csv("data/processed/students_clean.csv")
    print(f"✅ CSV chargé avec {len(df)} étudiants")
except Exception as e:
    print(f"❌ Erreur lors de la lecture du CSV: {e}")
    exit(1)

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

print("\n📝 Importation des données...")
count = 0
errors = 0

for idx, row in df.iterrows():
    try:
        cne = str(row["CNE"]).strip()
        nom = str(row["Nom"]).strip()
        prenom = str(row["Prenom"]).strip()
        filiere = str(row.get("Filiere", "CCN")).strip()
        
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
                try:
                    grade = Grade(
                        student_id=student.id,
                        matiere=matiere,
                        note=float(row[col]),
                        semestre="S1",
                        annee_academique="2024-2025"
                    )
                    db.add(grade)
                except Exception as ge:
                    print(f"  ⚠️  Erreur note {matiere} pour {cne}: {ge}")
        
        # Ajouter les notes S2
        for matiere, col in s2_cols.items():
            if col in df.columns and pd.notna(row[col]):
                try:
                    grade = Grade(
                        student_id=student.id,
                        matiere=matiere,
                        note=float(row[col]),
                        semestre="S2",
                        annee_academique="2024-2025"
                    )
                    db.add(grade)
                except Exception as ge:
                    print(f"  ⚠️  Erreur note {matiere} pour {cne}: {ge}")
        
        count += 1
        if count % 50 == 0:
            db.commit()
            print(f"  ✓ {count} étudiants traités...")
        
    except Exception as e:
        errors += 1
        print(f"  ❌ Erreur pour ligne {idx}: {e}")
        db.rollback()
        continue

# Commit final
try:
    db.commit()
    print(f"\n✅ {count} étudiants importés avec succès !")
    print(f"⚠️  {errors} erreurs rencontrées")
except Exception as e:
    print(f"❌ Erreur lors du commit final: {e}")
    db.rollback()
finally:
    db.close()

# Vérification
db = SessionLocal()
total_students = db.query(Student).count()
total_grades = db.query(Grade).count()
print(f"\n📊 Vérification finale:")
print(f"   Étudiants: {total_students}")
print(f"   Notes: {total_grades}")
db.close()
