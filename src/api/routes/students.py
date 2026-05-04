from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.utils.database import get_db
from src.models.student import Student
from src.auth.dependencies import get_current_user
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/students", tags=["Students"])

class StudentCreate(BaseModel):
    nom: str
    prenom: str
    email: Optional[str] = None
    filiere: Optional[str] = None
    annee: Optional[str] = None
    semestre: Optional[str] = None

@router.get("/")
def get_students(db: Session = Depends(get_db)):
    return db.query(Student).all()

@router.post("/")
def create_student(data: StudentCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    from src.utils.logger import log_action
    student = Student(**data.model_dump())
    db.add(student)
    db.commit()
    db.refresh(student)
    log_action(db, current_user.id, "ADD_STUDENT", f"Étudiant {student.prenom} {student.nom} (ID: {student.id})")
    return student

@router.get("/{student_id}")
def get_student(student_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    from src.models.grade import Grade
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Étudiant non trouvé")
    
    # Calculer les moyennes depuis les grades
    grades = db.query(Grade).filter(Grade.student_id == student_id).all()
    
    s1_grades = [g.note for g in grades if g.semestre == "S1"]
    s2_grades = [g.note for g in grades if g.semestre == "S2"]
    
    moy_s1 = sum(s1_grades) / len(s1_grades) if s1_grades else 0
    moy_s2 = sum(s2_grades) / len(s2_grades) if s2_grades else 0
    moy_annuelle = (moy_s1 + moy_s2) / 2 if moy_s1 > 0 and moy_s2 > 0 else 0
    
    # Créer un dictionnaire avec les grades par matière
    grades_dict = {g.matiere: g.note for g in grades}
    
    return {
        "id": student.id,
        "nom": student.nom,
        "prenom": student.prenom,
        "cne": student.cne,
        "email": student.email,
        "filiere": student.filiere,
        "annee": student.annee,
        "semestre": student.semestre,
        "absences_s1": student.absences_s1,
        "absences_s2": student.absences_s2,
        "modules_non_valides": student.modules_non_valides,
        "redoublant": student.redoublant,
        "Moyenne_S1": round(moy_s1, 2),
        "Moyenne_S2": round(moy_s2, 2),
        "Moyenne_Annuelle": round(moy_annuelle, 2),
        **grades_dict  # Ajouter toutes les notes par matière
    }

@router.put("/{student_id}")
def update_student(student_id: int, data: StudentCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    from src.utils.logger import log_action
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Étudiant non trouvé")
    for key, value in data.model_dump().items():
        setattr(student, key, value)
    db.commit()
    db.refresh(student)
    log_action(db, current_user.id, "UPDATE_STUDENT", f"Étudiant {student.prenom} {student.nom} (ID: {student.id})")
    return student

@router.delete("/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Étudiant non trouvé")
    db.delete(student)
    db.commit()
    return {"message": "Étudiant supprimé"}