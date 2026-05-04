from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.utils.database import get_db
from src.models.user import User, RoleEnum
from src.auth.dependencies import get_current_user
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter(prefix="/users", tags=["User Management"])

class UserUpdate(BaseModel):
    role: Optional[RoleEnum] = None
    is_active: Optional[str] = None

class UserResponse(BaseModel):
    id: int
    nom: str
    prenom: str
    email: str
    role: str
    is_active: str

    class Config:
        from_attributes = True

@router.get("/", response_model=List[UserResponse])
def list_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if "super_admin" not in str(current_user.role):
        raise HTTPException(status_code=403, detail="Accès réservé au Super Admin")
    
    users = db.query(User).all()
    # Explicitly convert to dict to ensure role serialization
    result = []
    for u in users:
        result.append({
            "id": u.id,
            "nom": u.nom,
            "prenom": u.prenom,
            "email": u.email,
            "role": str(u.role.value) if hasattr(u.role, "value") else str(u.role),
            "is_active": str(u.is_active.value) if hasattr(u.is_active, "value") else str(u.is_active)
        })
    return result

@router.put("/{user_id}")
def update_user(
    user_id: int,
    data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != RoleEnum.super_admin:
        raise HTTPException(status_code=403, detail="Accès réservé au Super Admin")
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    if data.role:
        user.role = data.role
    if data.is_active:
        user.is_active = data.is_active
        
    db.commit()
    return {"message": "Utilisateur mis à jour avec succès"}

@router.delete("/{user_id}")
def deactivate_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != RoleEnum.super_admin:
        raise HTTPException(status_code=403, detail="Accès réservé au Super Admin")
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    user.is_active = "NO"
    db.commit()
    return {"message": "Utilisateur désactivé"}
