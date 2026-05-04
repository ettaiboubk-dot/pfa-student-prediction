from sqlalchemy.orm import Session
from src.models.log import ConnectionLog, ActionLog
from datetime import datetime

def log_connection(db: Session, email: str, role: str, status: str, ip: str = None, user_id: int = None):
    log = ConnectionLog(
        user_id=user_id,
        email=email,
        role=role,
        status=status,
        ip_address=ip,
        timestamp=datetime.utcnow()
    )
    db.add(log)
    db.commit()

def log_action(db: Session, user_id: int, action_type: str, target: str, details: str = None):
    log = ActionLog(
        user_id=user_id,
        action_type=action_type,
        target_object=target,
        details=details,
        timestamp=datetime.utcnow()
    )
    db.add(log)
    db.commit()
