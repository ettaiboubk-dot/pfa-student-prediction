from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from src.utils.database import Base
from datetime import datetime

class ConnectionLog(Base):
    __tablename__ = "connection_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    email = Column(String(255))
    timestamp = Column(DateTime, default=datetime.utcnow)
    ip_address = Column(String(50))
    role = Column(String(50))
    status = Column(String(20)) # SUCCESS, FAILURE

    user = relationship("User")

class ActionLog(Base):
    __tablename__ = "action_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    timestamp = Column(DateTime, default=datetime.utcnow)
    action_type = Column(String(100)) # e.g., "ADD_STUDENT", "UPDATE_PREDICTION"
    target_object = Column(String(255)) # e.g., "Student [CNE: R123456]"
    details = Column(Text)

    user = relationship("User")
