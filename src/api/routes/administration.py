from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.utils.database import get_db
from src.models.log import ConnectionLog, ActionLog
from src.models.user import User, RoleEnum
from src.auth.dependencies import get_current_user
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

router = APIRouter(prefix="/administration", tags=["Administration"])

class ConnectionLogResponse(BaseModel):
    id: int
    email: str
    timestamp: datetime
    ip_address: Optional[str]
    role: str
    status: str
    user_name: Optional[str]

    class Config:
        from_attributes = True

class ActionLogResponse(BaseModel):
    id: int
    timestamp: datetime
    action_type: str
    target_object: str
    details: Optional[str]
    user_name: str

    class Config:
        from_attributes = True

@router.get("/logs/connections", response_model=List[ConnectionLogResponse])
def get_connection_logs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != RoleEnum.super_admin:
        raise HTTPException(status_code=403, detail="Accès réservé au Super Admin")
    
    logs = db.query(ConnectionLog).order_by(ConnectionLog.timestamp.desc()).limit(100).all()
    
    result = []
    for log in logs:
        user_name = f"{log.user.prenom} {log.user.nom}" if log.user else "Inconnu"
        result.append({
            "id": log.id,
            "email": log.email,
            "timestamp": log.timestamp,
            "ip_address": log.ip_address,
            "role": log.role,
            "status": log.status,
            "user_name": user_name
        })
    return result

@router.get("/logs/actions", response_model=List[ActionLogResponse])
def get_action_logs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != RoleEnum.super_admin:
        raise HTTPException(status_code=403, detail="Accès réservé au Super Admin")
    
    logs = db.query(ActionLog).order_by(ActionLog.timestamp.desc()).limit(100).all()
    
    result = []
    for log in logs:
        user_name = f"{log.user.prenom} {log.user.nom}" if log.user else "Inconnu"
        result.append({
            "id": log.id,
            "timestamp": log.timestamp,
            "action_type": log.action_type,
            "target_object": log.target_object,
            "details": log.details,
            "user_name": user_name
        })
    return result
